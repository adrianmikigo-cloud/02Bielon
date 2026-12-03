"""High-speed OpenCV/NumPy VFX & Camera Engine (1080x1920 @ 30fps).

Implements genuine 2.5D depth parallax (with behind-subject compositing),
directional & radial motion blur, RGB glitch tearing, volumetric arena
spotlights, procedural smoke & rising embers, photographic flashes,
sports broadcast HUDs, shockwaves, confetti, and 5 bespoke color grades.
"""

from __future__ import annotations

import math
import cv2
import numpy as np

W, H = 1080, 1920
FPS = 30

# ---------- Easing & Physics Curves (inspired by animation-vocabulary & choreograph) ----------

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if x < lo else (hi if x > hi else x)

def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t

def ease_out_cubic(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3

def ease_in_cubic(t: float) -> float:
    t = clamp(t)
    return t ** 3

def ease_in_out_cubic(t: float) -> float:
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2

def ease_out_expo(t: float) -> float:
    t = clamp(t)
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def ease_out_back(t: float, overshoot: float = 1.70158) -> float:
    t = clamp(t)
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + overshoot * ((t - 1.0) ** 2)

def spring_impact(t: float, freq: float = 18.0, decay: float = 7.5) -> float:
    """Damped spring oscillation starting at 1.0 and decaying toward 0."""
    if t < 0.0:
        return 0.0
    return math.exp(-decay * t) * math.cos(freq * t)

def camera_shake_offset(t_since_hit: float, amp: float = 28.0, decay: float = 10.0) -> tuple[float, float, float]:
    """Return (dx, dy, angle_deg) shake for a bass impact hit."""
    if t_since_hit < 0.0 or t_since_hit > 0.6:
        return 0.0, 0.0, 0.0
    env = math.exp(-decay * t_since_hit)
    dx = amp * env * math.sin(t_since_hit * 68.0)
    dy = amp * 0.85 * env * math.cos(t_since_hit * 53.0 + 0.7)
    ang = (amp * 0.075) * env * math.sin(t_since_hit * 44.0)
    return dx, dy, ang


# ---------- Precomputed Reusable Buffers (Vignette, Smoke Noise, Particles) ----------

def _make_vignette(w: int, h: int) -> np.ndarray:
    y, x = np.ogrid[:h, :w]
    nx = (x - w * 0.5) / (w * 0.55)
    ny = (y - h * 0.5) / (h * 0.55)
    r2 = nx * nx + ny * ny
    vig = np.clip(1.0 - 0.52 * (r2 ** 1.35), 0.18, 1.0).astype(np.float32)
    return vig[:, :, None]

VIGNETTE = _make_vignette(W, H)

def _make_smoke_texture(size: int = 360) -> np.ndarray:
    rng = np.random.default_rng(42)
    acc = np.zeros((size, size), dtype=np.float32)
    for freq, weight in [(4, 0.50), (8, 0.28), (16, 0.14), (32, 0.08)]:
        grid = rng.uniform(0.0, 1.0, (freq, freq)).astype(np.float32)
        up = cv2.resize(grid, (size, size), interpolation=cv2.INTER_CUBIC)
        acc += up * weight
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return np.clip((acc - 0.35) * 1.85, 0.0, 1.0).astype(np.float32)

SMOKE_TEX = _make_smoke_texture(360)

# Deterministic ember particle field (x0, y0, speed_y, drift_x, radius, phase, hue)
_RNG_EMBERS = np.random.default_rng(2026)
N_EMBERS = 75
EMBERS = np.column_stack([
    _RNG_EMBERS.uniform(0.0, W, N_EMBERS),
    _RNG_EMBERS.uniform(0.0, H, N_EMBERS),
    _RNG_EMBERS.uniform(220.0, 580.0, N_EMBERS),
    _RNG_EMBERS.uniform(-70.0, 70.0, N_EMBERS),
    _RNG_EMBERS.uniform(2.5, 7.5, N_EMBERS),
    _RNG_EMBERS.uniform(0.0, 6.28, N_EMBERS),
    _RNG_EMBERS.uniform(0.0, 1.0, N_EMBERS),
])

# Deterministic confetti field
_RNG_CONF = np.random.default_rng(777)
N_CONF = 64
CONFETTI = np.column_stack([
    _RNG_CONF.uniform(0.1, 0.9, N_CONF),       # x0
    _RNG_CONF.uniform(-0.2, 0.15, N_CONF),     # y0
    _RNG_CONF.uniform(-280.0, 280.0, N_CONF),  # vx
    _RNG_CONF.uniform(500.0, 1250.0, N_CONF),  # vy
    _RNG_CONF.uniform(14.0, 30.0, N_CONF),     # size
    _RNG_CONF.uniform(0.0, 6.28, N_CONF),      # phase
    _RNG_CONF.integers(0, 5, N_CONF),          # color idx
])
CONFETTI_COLORS = [
    (40, 215, 255),   # Gold
    (55, 65, 255),    # Red
    (255, 255, 255),  # White
    (255, 220, 40),   # Cyan
    (60, 235, 130),   # Green
]


# ---------- Core Camera & 2.5D Parallax ----------

def _cover_matrix(src_w: int, src_h: int, zoom: float, fx: float, fy: float,
                  angle_deg: float = 0.0, shift_x: float = 0.0, shift_y: float = 0.0,
                  out_w: int = W, out_h: int = H) -> np.ndarray:
    """Build 2x3 affine matrix mapping source image into out_w x out_h with strict no-reflection cover fit."""
    # Account for rotation + shake so source corners NEVER fall outside image bounds
    rad = math.radians(angle_deg)
    abs_c, abs_s = abs(math.cos(rad)), abs(math.sin(rad))
    eff_w = out_w * abs_c + out_h * abs_s + abs(shift_x) * 2.0 + 16.0
    eff_h = out_w * abs_s + out_h * abs_c + abs(shift_y) * 2.0 + 16.0
    min_cover = max(eff_w / float(src_w), eff_h / float(src_h))
    base_scale = max(out_w / float(src_w), out_h / float(src_h))
    scale = max(min_cover, base_scale * max(1.02, zoom))

    cx = clamp(fx, 0.05, 0.95) * src_w
    cy = clamp(fy, 0.05, 0.95) * src_h

    # Strictly clamp focal center inside safe interior so ZERO border reflection occurs
    half_w = (eff_w * 0.5) / scale
    half_h = (eff_h * 0.5) / scale
    if half_w < src_w * 0.5:
        cx = clamp(cx, half_w, src_w - half_w)
    else:
        cx = src_w * 0.5
    if half_h < src_h * 0.5:
        cy = clamp(cy, half_h, src_h - half_h)
    else:
        cy = src_h * 0.5

    ca = math.cos(rad) * scale
    sa = math.sin(rad) * scale

    tx = out_w * 0.5 + shift_x - (ca * cx - sa * cy)
    ty = out_h * 0.5 + shift_y - (sa * cx + ca * cy)
    return np.array([[ca, -sa, tx], [sa, ca, ty]], dtype=np.float32)


def render_camera_frame(img: np.ndarray, zoom: float = 1.08,
                        focus: tuple[float, float] = (0.5, 0.45),
                        angle_deg: float = 0.0,
                        shift_x: float = 0.0, shift_y: float = 0.0,
                        out_w: int = W, out_h: int = H) -> np.ndarray:
    h, w = img.shape[:2]
    M = _cover_matrix(w, h, zoom, focus[0], focus[1], angle_deg, shift_x, shift_y, out_w, out_h)
    return cv2.warpAffine(img, M, (out_w, out_h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)


def composite_rgba(dst_bgr: np.ndarray, src_rgba: np.ndarray,
                   cx: float, cy: float, scale: float = 1.0,
                   angle_deg: float = 0.0, opacity: float = 1.0,
                   additive: bool = False) -> np.ndarray:
    """Fast affine composite of a BGRA/RGBA overlay onto dst_bgr centered at (cx, cy)."""
    if opacity <= 0.005 or scale <= 0.01:
        return dst_bgr
    sh, sw = src_rgba.shape[:2]
    dh, dw = dst_bgr.shape[:2]

    # Fast axis-aligned path when no rotation and scale ~= 1.0
    if abs(angle_deg) < 0.05 and abs(scale - 1.0) < 0.005:
        x0 = int(round(cx - sw * 0.5))
        y0 = int(round(cy - sh * 0.5))
        x1, y1 = x0 + sw, y0 + sh
        ix0, iy0 = max(0, x0), max(0, y0)
        ix1, iy1 = min(dw, x1), min(dh, y1)
        if ix1 <= ix0 or iy1 <= iy0:
            return dst_bgr
        sx0, sy0 = ix0 - x0, iy0 - y0
        sx1, sy1 = sx0 + (ix1 - ix0), sy0 + (iy1 - iy0)
        patch = src_rgba[sy0:sy1, sx0:sx1]
        alpha = (patch[:, :, 3:4].astype(np.float32) * (opacity / 255.0))
        rgb = patch[:, :, :3].astype(np.float32)
        roi = dst_bgr[iy0:iy1, ix0:ix1].astype(np.float32)
        if additive:
            blended = np.clip(roi + rgb * alpha, 0, 255)
        else:
            blended = roi * (1.0 - alpha) + rgb * alpha
        dst_bgr[iy0:iy1, ix0:ix1] = blended.astype(np.uint8)
        return dst_bgr

    # Scaled / rotated affine path into minimal bounding box
    rad = math.radians(angle_deg)
    ca = math.cos(rad) * scale
    sa = math.sin(rad) * scale
    # Bounding corners in destination space
    hw, hh = sw * 0.5, sh * 0.5
    corners_x = [cx + ca * dx - sa * dy for dx in (-hw, hw) for dy in (-hh, hh)]
    corners_y = [cy + sa * dx + ca * dy for dx in (-hw, hw) for dy in (-hh, hh)]
    ix0 = max(0, int(math.floor(min(corners_x))) - 2)
    iy0 = max(0, int(math.floor(min(corners_y))) - 2)
    ix1 = min(dw, int(math.ceil(max(corners_x))) + 2)
    iy1 = min(dh, int(math.ceil(max(corners_y))) + 2)
    if ix1 <= ix0 or iy1 <= iy0:
        return dst_bgr

    bw, bh = ix1 - ix0, iy1 - iy0
    M = np.array([
        [ca, -sa, (cx - ix0) - (ca * hw - sa * hh)],
        [sa, ca, (cy - iy0) - (sa * hw + ca * hh)],
    ], dtype=np.float32)
    warped = cv2.warpAffine(src_rgba, M, (bw, bh), flags=cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    alpha = warped[:, :, 3:4].astype(np.float32) * (opacity / 255.0)
    rgb = warped[:, :, :3].astype(np.float32)
    roi = dst_bgr[iy0:iy1, ix0:ix1].astype(np.float32)
    if additive:
        blended = np.clip(roi + rgb * alpha, 0, 255)
    else:
        blended = roi * (1.0 - alpha) + rgb * alpha
    dst_bgr[iy0:iy1, ix0:ix1] = blended.astype(np.uint8)
    return dst_bgr


def render_parallax_frame(photo, bg_zoom: float, fg_zoom: float,
                          focus: tuple[float, float],
                          bg_shift: tuple[float, float] = (0.0, 0.0),
                          fg_shift: tuple[float, float] = (0.0, 0.0),
                          angle_deg: float = 0.0,
                          mid_layer_fn=None) -> np.ndarray:
    """True 2.5D parallax: background -> optional mid-layer (behind-subject text!) -> foreground."""
    h, w = photo.img.shape[:2]
    M_bg = _cover_matrix(w, h, bg_zoom, focus[0], focus[1], angle_deg * 0.5, bg_shift[0], bg_shift[1])
    bg = cv2.warpAffine(photo.bg_clean, M_bg, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)

    if mid_layer_fn is not None:
        bg = mid_layer_fn(bg)

    M_fg = _cover_matrix(w, h, fg_zoom, focus[0], focus[1], angle_deg, fg_shift[0], fg_shift[1])
    fg = cv2.warpAffine(photo.img, M_fg, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    alpha = cv2.warpAffine(photo.fg_mask, M_fg, (W, H), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=0.0)
    a3 = alpha[:, :, None]
    comp = bg.astype(np.float32) * (1.0 - a3) + fg.astype(np.float32) * a3
    return np.clip(comp, 0, 255).astype(np.uint8)


# ---------- Visual Effects ----------

def apply_motion_blur(frame: np.ndarray, dx: float, dy: float, strength: float = 1.0) -> np.ndarray:
    """Fast directional motion blur for whip-pans and impact transitions."""
    mag = math.hypot(dx, dy) * strength
    if mag < 3.0:
        return frame
    k = int(min(35, max(5, round(mag))))
    if k % 2 == 0:
        k += 1
    kernel = np.zeros((k, k), dtype=np.float32)
    ang = math.atan2(dy, dx)
    c = k // 2
    for i in range(-c, c + 1):
        px = int(round(c + i * math.cos(ang)))
        py = int(round(c + i * math.sin(ang)))
        if 0 <= px < k and 0 <= py < k:
            kernel[py, px] = 1.0
    s = kernel.sum()
    if s > 0:
        kernel /= s
    return cv2.filter2D(frame, -1, kernel)


def apply_radial_zoom_blur(frame: np.ndarray, strength: float = 0.25) -> np.ndarray:
    """Multi-scale zoom-burst blur for hyper-zoom impacts."""
    if strength <= 0.02:
        return frame
    small = cv2.resize(frame, (W // 2, H // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    acc = small.copy()
    sh, sw = small.shape[:2]
    scales = [1.0 + strength * 0.06 * i for i in range(1, 5)]
    for sc in scales:
        M = cv2.getRotationMatrix2D((sw * 0.5, sh * 0.5), 0.0, sc)
        acc += cv2.warpAffine(small, M, (sw, sh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    acc /= (1.0 + len(scales))
    blurred = cv2.resize(np.clip(acc, 0, 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    blend = clamp(strength * 1.4, 0.0, 0.72)
    return cv2.addWeighted(frame, 1.0 - blend, blurred, blend, 0)


def apply_rgb_split(frame: np.ndarray, shift_px: int = 10) -> np.ndarray:
    """Chromatic aberration RGB horizontal split."""
    if shift_px <= 0:
        return frame
    out = frame.copy()
    s = min(45, int(shift_px))
    # Shift red right, blue left
    out[:, s:, 2] = frame[:, :-s, 2]
    out[:, :-s, 0] = frame[:, s:, 0]
    return out


def apply_glitch(frame: np.ndarray, intensity: float = 0.6, seed: int = 0) -> np.ndarray:
    """Digital glitch: horizontal slice displacement + RGB split + scanline tear."""
    if intensity <= 0.02:
        return frame
    rng = np.random.default_rng(seed)
    out = apply_rgb_split(frame, int(6 + 22 * intensity))
    n_slices = int(5 + 16 * intensity)
    for _ in range(n_slices):
        y = int(rng.integers(0, H - 80))
        bh = int(rng.integers(12, int(40 + 95 * intensity)))
        dx = int(rng.integers(-int(90 * intensity), int(90 * intensity) + 1))
        if dx != 0:
            out[y:y + bh] = np.roll(out[y:y + bh], dx, axis=1)
        if rng.random() < 0.35 * intensity:
            # Neon cyan or red glitch bar
            color = np.array([255, 220, 40], dtype=np.uint8) if rng.random() < 0.5 else np.array([60, 30, 255], dtype=np.uint8)
            out[y:y + min(bh, 14)] = cv2.addWeighted(out[y:y + min(bh, 14)], 0.55,
                                                     np.broadcast_to(color, out[y:y + min(bh, 14)].shape), 0.45, 0)
    # Subtle horizontal CRT scanlines
    scan_alpha = 0.16 * intensity
    out[::4] = (out[::4].astype(np.float32) * (1.0 - scan_alpha)).astype(np.uint8)
    return out


def apply_arena_lighting(frame: np.ndarray, t: float, mode: str = "crimson", intensity: float = 0.55) -> np.ndarray:
    """Volumetric red/white/cyan arena spotlight sweeps from top corners."""
    if intensity <= 0.01:
        return frame
    sh, sw = H // 4, W // 4
    light = np.zeros((sh, sw, 3), dtype=np.float32)
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)

    # Beam 1 sweeping from top-left
    ang1 = 0.52 + 0.32 * math.sin(t * 1.9)
    dx1, dy1 = xx - sw * 0.12, yy + 20.0
    dist1 = np.abs(dx1 * math.cos(ang1) - dy1 * math.sin(ang1))
    beam1 = np.exp(-(dist1 ** 2) / (2.0 * (22.0 + 0.12 * dy1) ** 2)) * np.clip(1.0 - yy / (sh * 1.15), 0.0, 1.0)

    # Beam 2 sweeping from top-right
    ang2 = -0.52 + 0.30 * math.cos(t * 2.3 + 1.1)
    dx2, dy2 = xx - sw * 0.88, yy + 20.0
    dist2 = np.abs(dx2 * math.cos(ang2) - dy2 * math.sin(ang2))
    beam2 = np.exp(-(dist2 ** 2) / (2.0 * (22.0 + 0.12 * dy2) ** 2)) * np.clip(1.0 - yy / (sh * 1.15), 0.0, 1.0)

    if mode == "crimson":
        c1, c2 = np.array([35, 45, 255]), np.array([220, 230, 255])
    elif mode == "neon":
        c1, c2 = np.array([255, 215, 20]), np.array([75, 30, 255])
    elif mode == "broadcast":
        c1, c2 = np.array([255, 165, 50]), np.array([245, 245, 255])
    else:  # crazy strobe
        pulse = 0.5 + 0.5 * math.sin(t * 14.0)
        c1 = np.array([40, 40, 255]) if pulse > 0.5 else np.array([255, 220, 30])
        c2 = np.array([255, 230, 60]) if pulse > 0.5 else np.array([50, 30, 255])

    light += beam1[:, :, None] * c1[None, None, :] * (0.65 * intensity)
    light += beam2[:, :, None] * c2[None, None, :] * (0.55 * intensity)

    # Bottom red/neon atmospheric glow
    bot_glow = np.clip((yy - sh * 0.58) / (sh * 0.42), 0.0, 1.0) ** 1.8
    light += bot_glow[:, :, None] * c1[None, None, :] * (0.35 * intensity)

    light_up = cv2.resize(light, (W, H), interpolation=cv2.INTER_LINEAR)
    out = np.clip(frame.astype(np.float32) + light_up, 0, 255).astype(np.uint8)
    return out


def apply_smoke_and_embers(frame: np.ndarray, t: float, smoke_intensity: float = 0.35,
                           ember_intensity: float = 0.8,
                           smoke_color: tuple[int, int, int] = (55, 55, 175)) -> np.ndarray:
    """Drifting lower-arena smoke + rising glowing orange/red sparks."""
    out = frame.astype(np.float32)
    if smoke_intensity > 0.01:
        sx = int((t * 38.0) % SMOKE_TEX.shape[1])
        sy = int((t * 18.0) % SMOKE_TEX.shape[0])
        rolled = np.roll(np.roll(SMOKE_TEX, sx, axis=1), -sy, axis=0)
        smoke_full = cv2.resize(rolled, (W, H // 2), interpolation=cv2.INTER_LINEAR)
        # Fade smoke upward smoothly from bottom
        grad = np.linspace(0.0, 1.0, H // 2, dtype=np.float32)[:, None] ** 1.3
        alpha = smoke_full * grad * smoke_intensity
        col = np.array(smoke_color, dtype=np.float32)[None, None, :]
        out[H // 2:] = np.clip(out[H // 2:] + alpha[:, :, None] * col, 0, 255)

    res = out.astype(np.uint8)
    if ember_intensity > 0.01:
        ember_layer = np.zeros((H, W, 3), dtype=np.uint8)
        for i in range(N_EMBERS):
            x0, y0, vy, vx, rad, phase, hue = EMBERS[i]
            y = int((y0 - t * vy) % H)
            x = int((x0 + vx * t + 34.0 * math.sin(t * 2.6 + phase)) % W)
            flicker = 0.55 + 0.45 * math.sin(t * 11.0 + phase * 3.0)
            b = int(30 * flicker)
            g = int((95 + 145 * hue) * flicker)
            r = int(255 * flicker)
            r_px = max(2, int(rad))
            cv2.circle(ember_layer, (x, y), r_px * 2, (b // 3, g // 2, r // 2), -1, cv2.LINE_AA)
            cv2.circle(ember_layer, (x, y), r_px, (b, g, r), -1, cv2.LINE_AA)
        ember_glow = cv2.GaussianBlur(ember_layer, (11, 11), 0)
        combined = cv2.addWeighted(ember_layer, 0.9, ember_glow, 0.8, 0)
        res = cv2.addWeighted(res, 1.0, combined, ember_intensity, 0)
    return res


def apply_camera_flash(frame: np.ndarray, intensity: float) -> np.ndarray:
    """Bright white photographic flash bloom."""
    if intensity <= 0.01:
        return frame
    a = clamp(intensity, 0.0, 0.92)
    white = np.full_like(frame, 255)
    return cv2.addWeighted(frame, 1.0 - a, white, a, 0)


def apply_color_grade(frame: np.ndarray, grade: str = "mma_crimson", grain: float = 0.03) -> np.ndarray:
    """Bespoke color grading + cinema vignette + optional fine grain."""
    f = frame.astype(np.float32)
    if grade == "mma_crimson":
        # Punchy contrast, rich shadows, warm tungsten/red highlights, crisp cool mid-shadows
        f = (f - 120.0) * 1.16 + 114.0
        f[:, :, 2] *= 1.08   # R
        f[:, :, 1] *= 0.96   # G
        f[:, :, 0] *= 0.94   # B
        f *= VIGNETTE
    elif grade == "meme_vibrant":
        # Bright, snappy, saturated TikTok pop look
        f = (f - 124.0) * 1.10 + 130.0
        hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.18, 0, 255)
        f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
        f *= (0.35 + 0.65 * VIGNETTE)
    elif grade == "cyber_neon":
        # Deep darks, boosted cyan & magenta/red neon contrast
        f = (f - 126.0) * 1.22 + 116.0
        f[:, :, 0] *= 1.10   # B/cyan lift
        f[:, :, 2] *= 1.08   # R lift
        f[:, :, 1] *= 0.95
        f *= VIGNETTE
    elif grade == "broadcast_clean":
        # Crisp TV sports broadcast contrast
        f = (f - 125.0) * 1.08 + 126.0
        f *= (0.45 + 0.55 * VIGNETTE)
    elif grade == "crazy_contrast":
        # Hyper-punchy high-clarity adrenaline look
        f = (f - 122.0) * 1.26 + 118.0
        f[:, :, 2] *= 1.07
        f[:, :, 0] *= 1.04
        f *= VIGNETTE

    if grain > 0.005:
        # Lightweight fast tiled film grain
        noise = np.random.randint(-12, 13, (H // 2, W // 2, 1), dtype=np.int16)
        noise_up = cv2.resize(noise, (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]
        f += noise_up * (grain * 18.0)

    return np.clip(f, 0, 255).astype(np.uint8)


def draw_shockwave_ring(frame: np.ndarray, center: tuple[int, int], progress: float,
                        color: tuple[int, int, int] = (70, 90, 255)) -> np.ndarray:
    """Expanding radial shockwave ring on bass hits."""
    if progress <= 0.0 or progress >= 1.0:
        return frame
    p = ease_out_expo(progress)
    radius = int(40 + p * 780)
    thickness = max(2, int((1.0 - progress) * 28))
    overlay = frame.copy()
    cv2.circle(overlay, center, radius, color, thickness, cv2.LINE_AA)
    cv2.circle(overlay, center, max(10, int(radius * 0.86)), (255, 255, 255), max(1, thickness // 3), cv2.LINE_AA)
    alpha = (1.0 - progress) * 0.72
    return cv2.addWeighted(frame, 1.0 - alpha, overlay, alpha, 0)


def draw_confetti(frame: np.ndarray, progress: float) -> np.ndarray:
    """Burst of colorful victory confetti."""
    if progress <= 0.0 or progress >= 1.0:
        return frame
    out = frame.copy()
    t = progress * 2.2
    for i in range(N_CONF):
        x0, y0, vx, vy, sz, phase, cidx = CONFETTI[i]
        x = int(x0 * W + vx * t + 35 * math.sin(t * 6.0 + phase))
        y = int(y0 * H + vy * t + 180 * t * t)
        if 0 <= x < W and 0 <= y < H:
            col = CONFETTI_COLORS[int(cidx) % len(CONFETTI_COLORS)]
            w_r = max(4, int(sz * abs(math.cos(t * 7.0 + phase))))
            h_r = int(sz * 0.55)
            cv2.rectangle(out, (x - w_r // 2, y - h_r // 2), (x + w_r // 2, y + h_r // 2), col, -1)
    return out


def draw_letterbox(frame: np.ndarray, bar_h: int) -> np.ndarray:
    """Cinematic top/bottom black bars that can slam open on bass drops."""
    if bar_h <= 0:
        return frame
    out = frame.copy()
    bh = min(H // 3, int(bar_h))
    out[:bh, :] = 0
    out[H - bh:, :] = 0
    # Subtle red hairline edge
    cv2.line(out, (0, bh), (W, bh), (45, 45, 230), 2)
    cv2.line(out, (0, H - bh), (W, H - bh), (45, 45, 230), 2)
    return out


def draw_sports_hud(frame: np.ndarray, t: float, target_xy: tuple[int, int] | None = None,
                    accent: tuple[int, int, int] = (50, 50, 255),
                    rec_label: str = "PRIME MMA • CAM 01") -> np.ndarray:
    """Animated tactical fighter HUD: corner brackets, spinning reticle, pulse bars."""
    out = frame.copy()
    m = 56
    bl = 52
    # Corner viewfinder brackets
    for (x0, y0, sx, sy) in [(m, m + 90, 1, 1), (W - m, m + 90, -1, 1),
                             (m, H - m - 140, 1, -1), (W - m, H - m - 140, -1, -1)]:
        cv2.line(out, (x0, y0), (x0 + sx * bl, y0), accent, 4, cv2.LINE_AA)
        cv2.line(out, (x0, y0), (x0, y0 + sy * bl), accent, 4, cv2.LINE_AA)

    # Animated targeting reticle around focal point (eyes/face/tattoo)
    if target_xy is not None:
        tx, ty = target_xy
        rad = int(125 + 10 * math.sin(t * 7.0))
        rot = int((t * 110.0) % 360)
        cv2.ellipse(out, (tx, ty), (rad, rad), rot, 0, 70, accent, 4, cv2.LINE_AA)
        cv2.ellipse(out, (tx, ty), (rad, rad), rot, 120, 190, (255, 255, 255), 3, cv2.LINE_AA)
        cv2.ellipse(out, (tx, ty), (rad, rad), rot, 240, 310, accent, 4, cv2.LINE_AA)
        # Crosshair ticks
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            cv2.line(out, (tx + dx * (rad - 16), ty + dy * (rad - 16)),
                     (tx + dx * (rad + 22), ty + dy * (rad + 22)), (255, 255, 255), 3, cv2.LINE_AA)

    # Top-left pulsing REC / LIVE pill (PIL rendered for full Polish diacritics!)
    blink = int(t * 2.5) % 2 == 0
    pill = _get_hud_pill(rec_label, accent, blink)
    out = composite_rgba(out, pill, 66 + pill.shape[1] * 0.5, 190)

    # Animated audio visualizer bars top-right
    for i in range(8):
        bh = int(10 + 30 * abs(math.sin(t * (7.0 + i * 1.1) + i * 0.8)))
        bx = W - 190 + i * 15
        cv2.rectangle(out, (bx, 212 - bh), (bx + 9, 212), accent if i % 2 == 0 else (255, 255, 255), -1)

    return out


from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
from assets_prep import FONTS_DIR


@lru_cache(maxsize=64)
def _get_hud_pill(label: str, accent_bgr: tuple[int, int, int], blink: bool) -> np.ndarray:
    font = ImageFont.truetype(str(FONTS_DIR / "BarlowCondensed-Bold.ttf"), 30)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = dummy.textbbox((0, 0), label, font=font)
    tw = bb[2] - bb[0]
    pw = max(280, tw + 74)
    ph = 52
    im = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    acc_rgb = (accent_bgr[2], accent_bgr[1], accent_bgr[0], 255)
    draw.rounded_rectangle((0, 0, pw - 1, ph - 1), radius=10, fill=(14, 16, 24, 228), outline=acc_rgb, width=3)
    if blink:
        draw.ellipse((16, 16, 36, 36), fill=(245, 36, 48, 255))
    draw.text((48, 9 - bb[1]), label, font=font, fill=(245, 245, 250, 255))
    arr = np.array(im, dtype=np.uint8)
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGRA)
