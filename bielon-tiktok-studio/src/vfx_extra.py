"""Advanced Extra VFX Primitives for Series 2 (Edits 06–10) & EXTRA Surprises (Edits 11–15).

Includes:
  - Retro 1998 VHS camcorder look & tracking distortion
  - Spider-Verse comic halftone, manga speedlines & diagonal panel splits
  - Arcade fighting game UI (fighter select carousel, HP bars, combo counter)
  - Cyberpunk 2099 biometric laser scanner & neon Matrix rain
  - Luxury 24K Black & Gold color grade + floating golden bokeh orbs
  - EXTRA #1: Living 3D Glossy Magazine Cover with 2.5D head-over-masthead depth
  - EXTRA #2: Glassmorphic iPhone Lock Screen & popping push notifications + glass shatter
  - EXTRA #3: Aged WANTED Bounty Poster with rolling cash odometer & wax stamp
  - EXTRA #4: Physically spinning 3D Vinyl Record + beat-reactive spectrum + Spotify card
  - EXTRA #5: Swirling Fiery Multiverse Spark-Portal wipe + 3x3 9-photo Infinity Wall
"""

from __future__ import annotations

import math
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from assets_prep import PhotoAsset, FONTS_DIR
from vfx_engine import (
    W, H, clamp, lerp, ease_out_expo, ease_out_back, ease_out_cubic, ease_in_cubic,
    render_camera_frame, render_parallax_frame, composite_rgba, VIGNETTE,
)
from typography import get_font, build_styled_text_sprite, _pil_rgba_to_bgra


# ==============================================================================
# 06. RETRO 1998 VHS CAMCORDER
# ==============================================================================

def apply_vhs_look(frame: np.ndarray, t: float, tracking: float = 0.25,
                   rec_time_s: float = 0.0, date_str: str = "DEC 03 1998") -> np.ndarray:
    """Authentic 90s VHS tape look: analog chroma bleed, tracking band, VCR OSD."""
    out = frame.copy()
    # Slight VHS horizontal softening + chroma lag (shift red/blue channels)
    hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1].astype(np.int32) * 0.85, 0, 255).astype(np.uint8)
    out = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
    # Warm 90s tint & lifted blacks
    f = out.astype(np.float32)
    f = f * 0.90 + np.array([12.0, 14.0, 22.0], dtype=np.float32)
    out = np.clip(f, 0, 255).astype(np.uint8)

    # Analog RGB bleed
    s = 6
    out[:, s:, 2] = cv2.addWeighted(out[:, s:, 2], 0.55, out[:, :-s, 2], 0.45, 0)
    out[:, :-s, 0] = cv2.addWeighted(out[:, :-s, 0], 0.55, out[:, s:, 0], 0.45, 0)

    # Drifting VHS tracking distortion band
    if tracking > 0.05:
        band_y = int(((t * 170.0) % (H - 120)))
        bh = int(32 + 50 * tracking)
        for dy in range(0, bh, 4):
            y = min(H - 1, band_y + dy)
            shift = int(math.sin(dy * 0.5 + t * 25.0) * 28.0 * tracking)
            out[y] = np.roll(out[y], shift, axis=0)
        # White static specks inside tracking band
        rng = np.random.default_rng(int(t * 30))
        noise = rng.integers(0, 256, (bh, W // 4, 1), dtype=np.uint8)
        noise_up = cv2.resize(noise, (W, bh), interpolation=cv2.INTER_NEAREST)
        mask = (noise_up > 235)
        out[band_y:band_y + bh][mask] = 235

    # Subtle scanlines
    out[::3] = (out[::3].astype(np.float32) * 0.84).astype(np.uint8)

    # VCR OSD overlay ("PLAY ▶" top-left, "SP 00:00:xx" & date bottom-left)
    mins = int(rec_time_s // 60)
    secs = int(rec_time_s % 60)
    tc = f"SP  00:{mins:02d}:{secs:02d}"
    osd = _build_vhs_osd(tc, date_str, int(t * 2) % 2 == 0)
    out = composite_rgba(out, osd, W * 0.5, H * 0.5)
    return out


def _build_vhs_osd(tc: str, date_str: str, blink: bool) -> np.ndarray:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    f_big = get_font("barlow_black", 52)
    f_sm = get_font("barlow_bold", 42)
    # PLAY indicator
    txt = "PLAY  >" if blink else "PLAY"
    draw.text((74, 152), txt, font=f_big, fill=(0, 0, 0, 200))
    draw.text((70, 148), txt, font=f_big, fill=(235, 255, 235, 230))
    draw.text((W - 280, 152), "VHS HI-FI", font=f_sm, fill=(0, 0, 0, 200))
    draw.text((W - 284, 148), "VHS HI-FI", font=f_sm, fill=(235, 255, 235, 220))
    # Bottom timestamp + 1998 date
    draw.text((74, 1612), tc, font=f_sm, fill=(0, 0, 0, 200))
    draw.text((70, 1608), tc, font=f_sm, fill=(235, 255, 235, 225))
    draw.text((74, 1666), date_str, font=f_sm, fill=(0, 0, 0, 200))
    draw.text((70, 1662), date_str, font=f_sm, fill=(255, 205, 95, 230))
    return _pil_rgba_to_bgra(im)


# ==============================================================================
# 07. SPIDER-VERSE COMIC BOOK + HALFTONE + MANGA SPEEDLINES
# ==============================================================================

def _make_halftone_dots() -> np.ndarray:
    grid = np.ones((H // 2, W // 2), dtype=np.float32)
    for y in range(6, H // 2, 12):
        for x in range(6, W // 2, 12):
            cv2.circle(grid, (x + (6 if (y // 12) % 2 else 0), y), 3, 0.78, -1)
    return cv2.resize(grid, (W, H), interpolation=cv2.INTER_NEAREST)[:, :, None]

HALFTONE_MASK = _make_halftone_dots()


def apply_comic_halftone(frame: np.ndarray, strength: float = 0.65) -> np.ndarray:
    """Spider-Verse comic book shader: bold ink edges + saturated poster pop + Ben-Day dots."""
    small = cv2.resize(frame, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    edges = cv2.adaptiveThreshold(cv2.medianBlur(gray, 5), 255,
                                  cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 7)
    edges_up = cv2.resize(edges, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255.0
    # Boost saturation & contrast slightly
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.32, 0, 255)
    pop = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    # Apply Ben-Day halftone pattern on darker regions + ink outlines
    ink = 1.0 - (1.0 - edges_up[:, :, None]) * (0.58 * strength)
    dots = 1.0 - (1.0 - HALFTONE_MASK) * (0.55 * strength)
    out = np.clip(pop * ink * dots, 0, 255).astype(np.uint8)
    return out


def draw_speedlines(frame: np.ndarray, t: float, center: tuple[int, int] = (W // 2, H // 2),
                    color: tuple[int, int, int] = (255, 255, 255), count: int = 44) -> np.ndarray:
    """Animated radial manga/anime action speedlines around center."""
    overlay = frame.copy()
    rot_off = (t * 2.2) % math.tau
    for i in range(count):
        ang = rot_off + (i / count) * math.tau + 0.04 * math.sin(i * 3.7)
        r_in = 320 + (i % 5) * 45 + int(40 * math.sin(t * 18.0 + i))
        r_out = 1280
        p1 = (int(center[0] + r_in * math.cos(ang)), int(center[1] + r_in * math.sin(ang)))
        p2 = (int(center[0] + r_out * math.cos(ang)), int(center[1] + r_out * math.sin(ang)))
        thick = 3 + (i % 4) * 2
        cv2.line(overlay, p1, p2, color, thick, cv2.LINE_AA)
    return cv2.addWeighted(frame, 0.55, overlay, 0.45, 0)


def render_diagonal_comic_split(img_top: np.ndarray, img_bot: np.ndarray, tilt_px: int = 130) -> np.ndarray:
    """Two-panel diagonal comic book page layout with thick black gutter & white border."""
    yy, xx = np.mgrid[0:H, 0:W]
    line_y = (H * 0.50) + (xx - W * 0.5) * (tilt_px / (W * 0.5))
    mask = (yy < line_y)[:, :, None]
    out = np.where(mask, img_top, img_bot)
    # Thick black comic panel divider
    p1 = (0, int(H * 0.50 - tilt_px))
    p2 = (W, int(H * 0.50 + tilt_px))
    cv2.line(out, p1, p2, (255, 255, 255), 34, cv2.LINE_AA)
    cv2.line(out, p1, p2, (12, 12, 16), 20, cv2.LINE_AA)
    # Outer comic page frame
    cv2.rectangle(out, (18, 18), (W - 18, H - 18), (255, 255, 255), 24)
    cv2.rectangle(out, (30, 30), (W - 30, H - 30), (12, 12, 16), 10)
    return out


def render_comic_caption_box(frame: np.ndarray, text: str, local_t: float, duration: float,
                             cx: float = W * 0.5, cy: float = 280) -> np.ndarray:
    """Classic yellow comic narrator rectangle box (`TYMCZASEM W KLATCE…`)."""
    if local_t < 0.0 or local_t > duration:
        return frame
    sp = _build_comic_box(text)
    p_in = clamp(local_t / 0.22)
    p_out = clamp((duration - local_t) / 0.18)
    ox = lerp(-W * 0.8, 0.0, ease_out_expo(p_in))
    return composite_rgba(frame, sp, cx + ox, cy, opacity=min(1.0, p_out))


@lru_cache(maxsize=32)
def _build_comic_box(text: str) -> np.ndarray:
    font = get_font("bangers", 56)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = dummy.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = min(940, tw + 76), th + 48
    im = Image.new("RGBA", (bw + 24, bh + 24), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle((18, 18, 18 + bw, 18 + bh), fill=(12, 12, 16, 255))
    draw.rectangle((6, 6, 6 + bw, 6 + bh), fill=(255, 224, 35, 255), outline=(12, 12, 16, 255), width=7)
    draw.text((6 + (bw - tw) // 2 - bb[0], 6 + (bh - th) // 2 - bb[1] - 2), text, font=font, fill=(14, 14, 20, 255))
    return _pil_rgba_to_bgra(im)


# ==============================================================================
# 08. ARCADE FIGHTING GAME UI (HP BARS, FIGHTER SELECT, COMBO COUNTER)
# ==============================================================================

def draw_arcade_hud(frame: np.ndarray, t: float, p1_hp: float = 1.0, p2_hp: float = 0.25,
                    timer_val: int = 99, combo: int = 0) -> np.ndarray:
    """Mortal Kombat / Tekken arcade health bars, timer & glowing combo counter."""
    out = frame.copy()
    # Top arcade bar backing
    bar_y0, bar_y1 = 155, 205
    # Left bar (LUKAS BIELON)
    cv2.rectangle(out, (44, bar_y0 - 6), (468, bar_y1 + 6), (12, 12, 18), -1)
    cv2.rectangle(out, (44, bar_y0 - 6), (468, bar_y1 + 6), (255, 220, 40), 4)
    w1 = int(414 * clamp(p1_hp))
    cv2.rectangle(out, (49, bar_y0), (49 + w1, bar_y1), (50, 235, 95), -1)

    # Right bar (RYWAL)
    cv2.rectangle(out, (W - 468, bar_y0 - 6), (W - 44, bar_y1 + 6), (12, 12, 18), -1)
    cv2.rectangle(out, (W - 468, bar_y0 - 6), (W - 44, bar_y1 + 6), (255, 220, 40), 4)
    w2 = int(414 * clamp(p2_hp))
    cv2.rectangle(out, (W - 49 - w2, bar_y0), (W - 49, bar_y1), (45, 50, 245), -1)

    # Center round timer badge
    cv2.rectangle(out, (482, 140), (W - 482, 224), (16, 16, 28), -1)
    cv2.rectangle(out, (482, 140), (W - 482, 224), (50, 210, 255), 4)
    sp_t = build_styled_text_sprite(f"{timer_val:02d}", style="comic_yellow", font_key="anton", font_size=64, max_width=100)
    out = composite_rgba(out, sp_t, W * 0.5, 182)

    # Fighter names below bars
    n1 = build_styled_text_sprite("P1: LUKAS BIELON", style="mma_poster", font_key="barlow_black", font_size=34, max_width=400)
    n2 = build_styled_text_sprite("CPU: RYWAL", style="mma_poster", font_key="barlow_black", font_size=34, max_width=320)
    out = composite_rgba(out, n1, 215, 238)
    out = composite_rgba(out, n2, W - 175, 238)

    if combo > 0:
        pulse = 1.0 + 0.08 * math.sin(t * 20.0)
        cb = build_styled_text_sprite(f"{combo} HIT\nCOMBO!", style="flame", font_key="bangers", font_size=92, max_width=380)
        out = composite_rgba(out, cb, 220, 520, scale=pulse, angle_deg=-8.0)
    return out


def draw_fighter_carousel(frame: np.ndarray, photos: dict[int, PhotoAsset],
                          active_idx: int, skin_ids: list[int], t: float) -> np.ndarray:
    """Bottom glowing arcade character-skin selector row."""
    out = frame.copy()
    n = len(skin_ids)
    box_w, box_h = 165, 210
    gap = 20
    total_w = n * box_w + (n - 1) * gap
    x_start = (W - total_w) // 2
    y0 = 1485

    # Dark strip behind carousel
    panel = out.copy()
    cv2.rectangle(panel, (32, y0 - 28), (W - 32, y0 + box_h + 28), (10, 12, 22), -1)
    out = cv2.addWeighted(out, 0.25, panel, 0.75, 0)

    for i, pid in enumerate(skin_ids):
        bx = x_start + i * (box_w + gap)
        thumb = render_camera_frame(photos[pid].img, zoom=1.18, focus=photos[pid].focus["face"],
                                    out_w=box_w, out_h=box_h)
        if i != active_idx:
            thumb = (thumb.astype(np.float32) * 0.48).astype(np.uint8)
        out[y0:y0 + box_h, bx:bx + box_w] = thumb
        col = (35, 225, 255) if i == active_idx else (90, 95, 115)
        thick = 8 if i == active_idx else 3
        cv2.rectangle(out, (bx, y0), (bx + box_w, y0 + box_h), col, thick)
        if i == active_idx:
            tag = build_styled_text_sprite("P1", style="comic_yellow", font_key="anton", font_size=40, max_width=80)
            out = composite_rgba(out, tag, bx + box_w * 0.5, y0 - 20 + 6 * math.sin(t * 14.0))
    return out


# ==============================================================================
# 09. CYBERPUNK 2099 BIOMETRIC LASER SCANNER & MATRIX DATA RAIN
# ==============================================================================

_RNG_MAT = np.random.default_rng(2099)
N_MAT = 34
MAT_COLS = np.column_stack([
    np.linspace(26, W - 26, N_MAT),
    _RNG_MAT.uniform(0, H, N_MAT),
    _RNG_MAT.uniform(320, 740, N_MAT),
    _RNG_MAT.uniform(120, 340, N_MAT),
])


def apply_cyber_scan(frame: np.ndarray, t: float, scan_y_norm: float) -> np.ndarray:
    """Teal/magenta Cyberpunk 2099 grade + laser biometric sweep + falling neon rain."""
    f = frame.astype(np.float32)
    f = (f - 122.0) * 1.20 + 112.0
    f[:, :, 0] *= 1.16  # cyan/blue lift
    f[:, :, 1] *= 1.03
    f[:, :, 2] *= 0.96
    f *= VIGNETTE
    out = np.clip(f, 0, 255).astype(np.uint8)

    # Neon cyan falling data streaks along edges
    rain = np.zeros_like(out)
    for i in range(N_MAT):
        x, y0, spd, length = MAT_COLS[i]
        # Concentrate rain near left & right margins so face stays crisp
        if 240 < x < W - 240 and i % 3 != 0:
            continue
        y_head = int((y0 + t * spd) % (H + length))
        y_tail = max(0, y_head - int(length))
        cv2.line(rain, (int(x), y_tail), (int(x), min(H - 1, y_head)), (255, 225, 35), 2, cv2.LINE_AA)
        if 0 <= y_head < H:
            cv2.circle(rain, (int(x), y_head), 4, (255, 255, 255), -1)
    out = cv2.addWeighted(out, 1.0, rain, 0.45, 0)

    # Horizontal laser biometric scanner beam
    sy = int(clamp(scan_y_norm, 0.08, 0.92) * H)
    beam = np.zeros_like(out)
    cv2.rectangle(beam, (0, max(0, sy - 38)), (W, min(H, sy + 38)), (255, 210, 25), -1)
    beam = cv2.GaussianBlur(beam, (0, 0), 22)
    out = cv2.addWeighted(out, 1.0, beam, 0.65, 0)
    cv2.line(out, (0, sy), (W, sy), (255, 255, 255), 5)
    # Biometric grid box around scan line
    cv2.rectangle(out, (190, max(120, sy - 110)), (W - 190, min(H - 120, sy + 110)), (255, 220, 40), 2)
    return out


# ==============================================================================
# 10. LUXURY 24K BLACK & GOLD + FLOATING GOLDEN BOKEH
# ==============================================================================

_RNG_BOKEH = np.random.default_rng(2400)
N_BOKEH = 26
BOKEH = np.column_stack([
    _RNG_BOKEH.uniform(0, W, N_BOKEH),
    _RNG_BOKEH.uniform(0, H, N_BOKEH),
    _RNG_BOKEH.uniform(35, 110, N_BOKEH),
    _RNG_BOKEH.uniform(18, 62, N_BOKEH),
    _RNG_BOKEH.uniform(0, 6.28, N_BOKEH),
])


def apply_gold_luxury(frame: np.ndarray, t: float) -> np.ndarray:
    """Obsidian black & 24K liquid gold cinema grade with soft floating bokeh orbs."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    # Blend original skin warmth (38%) with rich black-to-gold duotone (62%)
    gold_map = np.zeros((H, W, 3), dtype=np.float32)
    gold_map[:, :, 0] = np.clip((gray ** 1.35) * 95.0, 0, 255)   # B
    gold_map[:, :, 1] = np.clip((gray ** 1.05) * 208.0, 0, 255)  # G
    gold_map[:, :, 2] = np.clip((gray ** 0.90) * 255.0, 0, 255)  # R
    orig = frame.astype(np.float32)
    mix = (orig * 0.42 + gold_map * 0.58) * VIGNETTE
    out = np.clip((mix - 110.0) * 1.15 + 108.0, 0, 255).astype(np.uint8)

    # Floating warm golden bokeh circles
    layer = np.zeros((H // 2, W // 2, 3), dtype=np.uint8)
    for i in range(N_BOKEH):
        x0, y0, spd, rad, ph = BOKEH[i]
        x = int(((x0 + 38.0 * math.sin(t * 0.9 + ph)) % W) * 0.5)
        y = int(((y0 - t * spd) % H) * 0.5)
        r = max(6, int(rad * 0.5))
        cv2.circle(layer, (x, y), r, (30, 175, 255), -1, cv2.LINE_AA)
    layer = cv2.GaussianBlur(layer, (25, 25), 0)
    layer_up = cv2.resize(layer, (W, H), interpolation=cv2.INTER_LINEAR)
    out = cv2.addWeighted(out, 1.0, layer_up, 0.36, 0)
    # Thin luxury gold frame border
    cv2.rectangle(out, (36, 120), (W - 36, H - 150), (45, 195, 245), 3)
    return out


# ==============================================================================
# 11. EXTRA #1 — LIVING 3D GLOSSY MAGAZINE COVER (HEAD OVER MASTHEAD!)
# ==============================================================================

@lru_cache(maxsize=8)
def _build_magazine_masthead(title: str) -> np.ndarray:
    im = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    f = get_font("anton", 235)
    bb = draw.textbbox((0, 0), title, font=f)
    tw = bb[2] - bb[0]
    lx = (W - tw) // 2 - bb[0]
    draw.text((lx + 8, 58 - bb[1]), title, font=f, fill=(0, 0, 0, 150))
    draw.text((lx, 50 - bb[1]), title, font=f, fill=(242, 34, 48, 250))
    return _pil_rgba_to_bgra(im)


@lru_cache(maxsize=16)
def _build_magazine_chrome(issue_tag: str, left_blurb: str, right_blurb: str, bottom_title: str) -> np.ndarray:
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    # Crisp magazine white outer frame
    draw.rectangle((22, 22, W - 22, H - 22), outline=(255, 255, 255, 230), width=10)
    # Top issue strip
    f_top = get_font("mont_bold", 28)
    draw.rectangle((34, 34, W - 34, 86), fill=(12, 14, 22, 220))
    draw.text((54, 44), issue_tag, font=f_top, fill=(255, 210, 45, 255))
    draw.text((W - 315, 44), "CENA: BEZCENNE", font=f_top, fill=(255, 255, 255, 235))

    # Left cover story callout
    f_h = get_font("barlow_black", 46)
    f_s = get_font("mont_bold", 28)
    draw.rounded_rectangle((46, 860, 410, 1085), radius=16, fill=(10, 12, 20, 190))
    draw.rectangle((46, 860, 58, 1085), fill=(245, 35, 50, 255))
    y = 876
    for idx, line in enumerate(left_blurb.split("\n")):
        draw.text((74, y), line, font=f_h if idx == 0 else f_s,
                  fill=(255, 215, 45, 255) if idx == 0 else (245, 245, 252, 255))
        y += 50 if idx == 0 else 36

    # Right cover callout badge
    draw.ellipse((W - 295, 760, W - 45, 1010), fill=(235, 28, 45, 242), outline=(255, 255, 255, 255), width=6)
    yc = 825
    for line in right_blurb.split("\n"):
        bb = draw.textbbox((0, 0), line, font=f_h)
        lw = bb[2] - bb[0]
        draw.text((W - 170 - lw // 2 - bb[0], yc - bb[1]), line, font=f_h, fill=(255, 255, 255, 255))
        yc += 52

    # Bottom huge feature cover headline
    f_bot = get_font("anton", 88)
    bb = draw.textbbox((0, 0), bottom_title, font=f_bot)
    tw = bb[2] - bb[0]
    bx = (W - tw) // 2 - bb[0]
    draw.rectangle((34, 1525, W - 34, 1695), fill=(10, 12, 20, 210))
    draw.text((bx + 4, 1554 - bb[1]), bottom_title, font=f_bot, fill=(0, 0, 0, 200))
    draw.text((bx, 1550 - bb[1]), bottom_title, font=f_bot, fill=(255, 255, 255, 255))

    # Realistic magazine barcode bottom-left
    draw.rectangle((56, 1718, 256, 1852), fill=(255, 255, 255, 248))
    rng = np.random.default_rng(77)
    x_bar = 72
    while x_bar < 240:
        bw = int(rng.choice([2, 3, 5, 7]))
        draw.rectangle((x_bar, 1730, min(242, x_bar + bw), 1824), fill=(12, 12, 14, 255))
        x_bar += bw + int(rng.choice([2, 4, 6]))
    draw.text((76, 1826), "9 772026 100008", font=get_font("barlow_bold", 22), fill=(12, 12, 14, 255))
    return _pil_rgba_to_bgra(im)


def render_magazine_cover(photo: PhotoAsset, local_t: float, duration: float,
                          masthead: str, issue_tag: str, left_blurb: str,
                          right_blurb: str, bottom_title: str,
                          use_parallax: bool = True) -> np.ndarray:
    """Glossy 3D magazine cover where Łukasz pops IN FRONT of the masthead + glass glare sweep!"""
    p = clamp(local_t / duration)
    zoom = lerp(1.06, 1.18, ease_out_cubic(p))
    mh_sp = _build_magazine_masthead(masthead)

    if use_parallax:
        def behind_masthead(bg_img: np.ndarray) -> np.ndarray:
            return composite_rgba(bg_img, mh_sp, W * 0.5, 285)
        frame = render_parallax_frame(photo, bg_zoom=zoom * 0.96, fg_zoom=zoom * 1.06,
                                      focus=photo.focus["full"],
                                      bg_shift=(lerp(-14, 14, p), 0),
                                      fg_shift=(lerp(12, -12, p), 0),
                                      mid_layer_fn=behind_masthead)
    else:
        frame = render_camera_frame(photo.img, zoom=zoom, focus=photo.focus["full"])
        frame = composite_rgba(frame, mh_sp, W * 0.5, 265)

    chrome = _build_magazine_chrome(issue_tag, left_blurb, right_blurb, bottom_title)
    frame = composite_rgba(frame, chrome, W * 0.5, H * 0.5)

    # Diagonal glossy magazine-paper specular sheen sweeping across cover!
    sheen_x = lerp(-W * 0.4, W * 1.4, clamp(local_t / max(0.8, duration * 0.85)))
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4.0
    dist = np.abs((xx - sheen_x) + (yy - H * 0.5) * 0.45)
    glare = np.exp(-(dist ** 2) / (2.0 * 95.0 ** 2)) * 90.0
    glare_up = cv2.resize(glare, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
    frame = np.clip(frame.astype(np.float32) + glare_up, 0, 255).astype(np.uint8)
    return frame


# ==============================================================================
# 12. EXTRA #2 — IPHONE LOCK SCREEN & POPPING PUSH NOTIFICATIONS
# ==============================================================================

@lru_cache(maxsize=32)
def _build_notification_card(app: str, sender: str, msg: str, time_lbl: str, alert: bool = False) -> np.ndarray:
    cw, ch = 940, 176
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    bg = (195, 24, 38, 238) if alert else (24, 28, 42, 232)
    border = (255, 215, 65, 255) if alert else (255, 255, 255, 75)
    draw.rounded_rectangle((6, 6, cw - 6, ch - 6), radius=34, fill=bg, outline=border, width=4)
    # App icon circle
    icon_col = (255, 210, 35, 255) if alert else (38, 185, 255, 255)
    draw.rounded_rectangle((32, 36, 128, 132), radius=24, fill=icon_col)
    f_ic = get_font("anton", 50)
    draw.text((54, 46), "!" if alert else app[:1], font=f_ic, fill=(14, 16, 24, 255))
    # Sender & message
    draw.text((152, 28), f"{app.upper()}  •  {sender}", font=get_font("mont_bold", 28),
              fill=(255, 230, 130, 255) if alert else (155, 195, 255, 255))
    draw.text((cw - 140, 28), time_lbl, font=get_font("mont_bold", 24), fill=(210, 215, 230, 200))
    draw.text((152, 74), msg, font=get_font("mont_black", 36), fill=(255, 255, 255, 255))
    return _pil_rgba_to_bgra(im)


def render_phone_notifications(frame: np.ndarray, t: float,
                               items: list[tuple[float, str, str, str, str, bool]]) -> np.ndarray:
    """Stack glassmorphic iPhone lock-screen notifications sliding in with spring bounce."""
    out = frame.copy()
    # Top lock screen clock
    clk = build_styled_text_sprite("21:37", style="mma_poster", font_key="mont_black", font_size=132, max_width=500)
    date_sp = build_styled_text_sprite("CZWARTEK, 3 GRUDNIA • PRIME MMA NIGHT", style="mma_poster",
                                       font_key="barlow_bold", font_size=36, max_width=880)
    out = composite_rgba(out, date_sp, W * 0.5, 215)
    out = composite_rgba(out, clk, W * 0.5, 315)

    # Render visible notifications stacked from top to bottom
    visible = [it for it in items if t >= it[0]]
    for idx, (ts, app, sender, msg, tlbl, alert) in enumerate(visible[-5:]):
        dt = t - ts
        p = clamp(dt / 0.30)
        sc = ease_out_back(p, overshoot=1.35)
        cy = 530 + idx * 194
        card = _build_notification_card(app, sender, msg, tlbl, alert)
        out = composite_rgba(out, card, W * 0.5, cy, scale=sc, opacity=clamp(p * 3.0))
    return out


def draw_glass_crack(frame: np.ndarray, center: tuple[int, int] = (W // 2, H // 2),
                     intensity: float = 1.0) -> np.ndarray:
    """Radial cracked smartphone screen impact overlay."""
    if intensity <= 0.02:
        return frame
    ov = frame.copy()
    rng = np.random.default_rng(404)
    for i in range(18):
        ang = (i / 18.0) * math.tau + rng.uniform(-0.12, 0.12)
        px, py = center
        for step in range(6):
            r = (step + 1) * rng.uniform(110, 185)
            nx = int(center[0] + r * math.cos(ang + rng.uniform(-0.08, 0.08)))
            ny = int(center[1] + r * math.sin(ang + rng.uniform(-0.08, 0.08)))
            cv2.line(ov, (px, py), (nx, ny), (255, 255, 255), max(1, 5 - step), cv2.LINE_AA)
            px, py = nx, ny
    for rad in (95, 210, 360):
        cv2.circle(ov, center, rad, (240, 248, 255), 2, cv2.LINE_AA)
    return cv2.addWeighted(frame, 1.0 - 0.72 * intensity, ov, 0.72 * intensity, 0)


# ==============================================================================
# 13. EXTRA #3 — AGED WESTERN / ANIME WANTED BOUNTY POSTER
# ==============================================================================

def _make_parchment_bg() -> np.ndarray:
    rng = np.random.default_rng(1885)
    base = np.zeros((H, W, 3), dtype=np.float32)
    base[:, :, 0] = 148.0  # B
    base[:, :, 1] = 198.0  # G
    base[:, :, 2] = 228.0  # R
    noise = cv2.resize(rng.uniform(-22, 22, (H // 8, W // 8, 1)).astype(np.float32), (W, H))
    base += noise[:, :, None]
    # Burnt dark vignette edges
    y, x = np.ogrid[:H, :W]
    nx = (x - W * 0.5) / (W * 0.50)
    ny = (y - H * 0.5) / (H * 0.50)
    edge = np.clip(1.0 - 0.62 * ((nx * nx + ny * ny) ** 1.6), 0.20, 1.0).astype(np.float32)
    return np.clip(base * edge[:, :, None], 0, 255).astype(np.uint8)

PARCHMENT_BG = _make_parchment_bg()


def render_wanted_poster(photo: PhotoAsset, local_t: float, duration: float,
                         bounty_val: int, crime_text: str, stamp_text: str = "") -> np.ndarray:
    """Warm sepia WANTED bounty poster with rolling cash counter & slamming red stamp!"""
    out = PARCHMENT_BG.copy()
    # Decorative double poster border
    cv2.rectangle(out, (48, 95), (W - 48, H - 125), (38, 52, 76), 10)
    cv2.rectangle(out, (66, 113), (W - 66, H - 143), (38, 52, 76), 4)

    # WANTED header
    hdr = build_styled_text_sprite("WANTED", style="mma_poster", font_key="anton", font_size=175, max_width=880)
    sub = build_styled_text_sprite("ŻYWY LUB W KLATCE • LUKAS BIELON", style="red_banner", font_key="barlow_black", font_size=50, max_width=900)
    out = composite_rgba(out, hdr, W * 0.5, 225)
    out = composite_rgba(out, sub, W * 0.5, 350)

    # Framed sepia portrait of Łukasz inside poster window!
    pw, ph = 820, 760
    px0, py0 = (W - pw) // 2, 415
    zoom = lerp(1.08, 1.24, clamp(local_t / duration))
    portrait = render_camera_frame(photo.img, zoom=zoom, focus=photo.focus["face"], out_w=pw, out_h=ph)
    # Vintage warm sepia grade
    g = cv2.cvtColor(portrait, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sepia = np.zeros_like(portrait, dtype=np.float32)
    sepia[:, :, 0] = np.clip(g * 0.62, 0, 255)
    sepia[:, :, 1] = np.clip(g * 0.85, 0, 255)
    sepia[:, :, 2] = np.clip(g * 1.05, 0, 255)
    portrait_mix = cv2.addWeighted(portrait, 0.35, sepia.astype(np.uint8), 0.65, 0)
    out[py0:py0 + ph, px0:px0 + pw] = portrait_mix
    cv2.rectangle(out, (px0 - 6, py0 - 6), (px0 + pw + 6, py0 + ph + 6), (34, 46, 68), 10)

    # Rolling bounty cash odometer
    cash_str = f"NAGRODA: {bounty_val:,} $".replace(",", " ")
    cash_sp = build_styled_text_sprite(cash_str, style="comic_yellow", font_key="anton", font_size=92, max_width=920)
    out = composite_rgba(out, cash_sp, W * 0.5, 1300)

    # Crime / Charge description
    cr_sp = build_styled_text_sprite(crime_text, style="mma_poster", font_key="barlow_black", font_size=56, max_width=900)
    out = composite_rgba(out, cr_sp, W * 0.5, 1465)

    # Slamming red ink stamp!
    if stamp_text and local_t > 0.45:
        sp_in = clamp((local_t - 0.45) / 0.22)
        sc = lerp(2.8, 1.0, ease_out_expo(sp_in))
        st_sp = _build_red_stamp(stamp_text)
        out = composite_rgba(out, st_sp, W * 0.5 + 110, 990, scale=sc, angle_deg=-16.0, opacity=0.92)
    return out


@lru_cache(maxsize=16)
def _build_red_stamp(text: str) -> np.ndarray:
    font = get_font("anton", 76)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = dummy.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = tw + 68, th + 48
    im = Image.new("RGBA", (bw + 20, bh + 20), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    col = (210, 22, 34, 240)
    draw.rounded_rectangle((10, 10, 10 + bw, 10 + bh), radius=16, outline=col, width=10)
    draw.text((10 + (bw - tw) // 2 - bb[0], 10 + (bh - th) // 2 - bb[1] - 4), text, font=font, fill=col)
    return _pil_rgba_to_bgra(im)


# ==============================================================================
# 14. EXTRA #4 — SPINNING 3D VINYL RECORD + AUDIO SPECTRUM + SPOTIFY CARD
# ==============================================================================

def _build_vinyl_sprite(center_photo: np.ndarray, size: int = 620) -> np.ndarray:
    """Create a realistic grooved glossy black vinyl record with Łukasz on the center label."""
    im = np.zeros((size, size, 4), dtype=np.uint8)
    c = size // 2
    r_outer = c - 8
    cv2.circle(im, (c, c), r_outer, (16, 16, 20, 255), -1, cv2.LINE_AA)
    # Subtle micro-grooves
    for rad in range(int(r_outer * 0.42), r_outer - 8, 7):
        col = 34 if (rad // 7) % 2 == 0 else 22
        cv2.circle(im, (c, c), rad, (col, col, col + 6, 255), 1, cv2.LINE_AA)
    # Specular glossy light wedge
    cv2.ellipse(im, (c, c), (r_outer - 16, r_outer - 16), -35, 0, 32, (90, 95, 110, 90), 34, cv2.LINE_AA)
    cv2.ellipse(im, (c, c), (r_outer - 16, r_outer - 16), 145, 0, 32, (90, 95, 110, 90), 34, cv2.LINE_AA)

    # Center label circular crop of Łukasz
    r_lbl = int(r_outer * 0.38)
    lbl = cv2.resize(center_photo, (r_lbl * 2, r_lbl * 2), interpolation=cv2.INTER_AREA)
    yy, xx = np.ogrid[-r_lbl:r_lbl, -r_lbl:r_lbl]
    cmask = (xx * xx + yy * yy) <= (r_lbl * r_lbl)
    roi = im[c - r_lbl:c + r_lbl, c - r_lbl:c + r_lbl]
    roi[cmask, :3] = lbl[cmask]
    roi[cmask, 3] = 255
    cv2.circle(im, (c, c), r_lbl, (40, 200, 255, 255), 5, cv2.LINE_AA)
    # Spindle hole
    cv2.circle(im, (c, c), 14, (10, 10, 14, 255), -1, cv2.LINE_AA)
    return im


def render_vinyl_stage(bg_photo: np.ndarray, sleeve_photo: np.ndarray,
                       t: float, bpm: float, track_title: str, artist: str,
                       progress: float) -> np.ndarray:
    """Spotify Canvas / Album Drop: spinning vinyl + beat-reactive circular visualizer + player UI."""
    # Blurred moody dark backdrop
    bg = cv2.GaussianBlur(cv2.resize(bg_photo, (W // 4, H // 4)), (21, 21), 0)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
    out = (bg.astype(np.float32) * 0.42).astype(np.uint8)

    beat = (t * (bpm / 60.0)) % 1.0
    bp = math.exp(-6.0 * beat)

    # Beat-reactive circular neon audio spectrum behind vinyl!
    cx, cy = W // 2, 740
    n_bars = 48
    for i in range(n_bars):
        ang = (i / n_bars) * math.tau + t * 0.35
        amp = 32 + 125 * bp * (0.45 + 0.55 * abs(math.sin(t * 9.0 + i * 0.55)))
        r0 = 285
        r1 = int(r0 + amp)
        p1 = (int(cx + r0 * math.cos(ang)), int(cy + r0 * math.sin(ang)))
        p2 = (int(cx + r1 * math.cos(ang)), int(cy + r1 * math.sin(ang)))
        col = (60, 235, 110) if i % 2 == 0 else (255, 215, 40)
        cv2.line(out, p1, p2, col, 7, cv2.LINE_AA)

    # Spinning vinyl disc sliding slightly right from album sleeve
    vinyl = _build_vinyl_sprite(sleeve_photo, size=560)
    out = composite_rgba(out, vinyl, cx + 145, cy, scale=1.0 + 0.03 * bp, angle_deg=(t * 135.0) % 360.0)

    # Crisp square album cover sleeve slightly left
    sw = 510
    sleeve = cv2.resize(sleeve_photo, (sw, sw), interpolation=cv2.INTER_AREA)
    sx0, sy0 = cx - 340, cy - sw // 2
    cv2.rectangle(out, (sx0 + 14, sy0 + 18), (sx0 + sw + 14, sy0 + sw + 18), (6, 6, 10), -1)
    out[sy0:sy0 + sw, sx0:sx0 + sw] = sleeve
    cv2.rectangle(out, (sx0, sy0), (sx0 + sw, sy0 + sw), (255, 255, 255), 4)

    # Bottom Spotify-style Glass Player Card
    py0, py1 = 1230, 1665
    panel = out.copy()
    cv2.rectangle(panel, (64, py0), (W - 64, py1), (14, 18, 28), -1)
    out = cv2.addWeighted(out, 0.25, panel, 0.75, 0)
    cv2.rectangle(out, (64, py0), (W - 64, py1), (60, 225, 115), 3)

    t_sp = build_styled_text_sprite(track_title, style="mma_poster", font_key="mont_black", font_size=52, max_width=860)
    a_sp = build_styled_text_sprite(artist, style="neon_cyan", font_key="barlow_bold", font_size=40, max_width=860)
    out = composite_rgba(out, t_sp, W * 0.5, py0 + 86)
    out = composite_rgba(out, a_sp, W * 0.5, py0 + 158)

    # Playback progress bar
    bx0, bx1 = 112, W - 112
    by = py0 + 235
    cv2.line(out, (bx0, by), (bx1, by), (70, 78, 95), 10, cv2.LINE_AA)
    px = int(lerp(bx0, bx1, clamp(progress)))
    cv2.line(out, (bx0, by), (px, by), (60, 235, 115), 10, cv2.LINE_AA)
    cv2.circle(out, (px, by), 16, (255, 255, 255), -1, cv2.LINE_AA)

    # Play button & audio bars at bottom of card
    cv2.circle(out, (W // 2, py0 + 345), 48, (60, 235, 115), -1, cv2.LINE_AA)
    cv2.rectangle(out, (W // 2 - 16, py0 + 325), (W // 2 - 5, py0 + 365), (12, 16, 22), -1)
    cv2.rectangle(out, (W // 2 + 5, py0 + 325), (W // 2 + 16, py0 + 365), (12, 16, 22), -1)
    return out


# ==============================================================================
# 15. EXTRA #5 — MULTIVERSE SPARK-PORTAL WIPE + 3x3 ALL-9-PHOTOS INFINITY WALL
# ==============================================================================

def render_portal_transition(bg_frame: np.ndarray, next_frame: np.ndarray,
                             portal_progress: float, t: float,
                             center: tuple[int, int] = (W // 2, H // 2)) -> np.ndarray:
    """Dr. Strange fiery spinning spark-portal opening to reveal the next Bielon Universe!"""
    p = ease_out_expo(clamp(portal_progress))
    radius = int(lerp(18, 1220, p))
    yy, xx = np.ogrid[:H, :W]
    dist = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2)
    mask = np.clip((radius - dist) / 18.0, 0.0, 1.0)[:, :, None]
    out = (bg_frame.astype(np.float32) * (1.0 - mask) + next_frame.astype(np.float32) * mask).astype(np.uint8)

    # Fiery spinning spark ring right along portal circumference!
    if 20 < radius < 1180:
        ring = np.zeros_like(out)
        cv2.circle(ring, center, radius, (25, 135, 255), 22, cv2.LINE_AA)
        cv2.circle(ring, center, radius, (110, 235, 255), 8, cv2.LINE_AA)
        # Tangential flying sparks!
        for i in range(42):
            ang = (i / 42.0) * math.tau + t * 6.5
            px = int(center[0] + radius * math.cos(ang))
            py = int(center[1] + radius * math.sin(ang))
            tx = int(px - 52.0 * math.sin(ang) + 22.0 * math.cos(ang))
            ty = int(py + 52.0 * math.cos(ang) + 22.0 * math.sin(ang))
            cv2.line(ring, (px, py), (tx, ty), (40, 190, 255), 4, cv2.LINE_AA)
        glow = cv2.GaussianBlur(ring, (25, 25), 0)
        out = cv2.addWeighted(out, 1.0, cv2.addWeighted(ring, 0.9, glow, 0.9, 0), 0.95, 0)
    return out


def render_multiverse_grid(photos: dict[int, PhotoAsset], t: float, bp: float) -> np.ndarray:
    """3x3 Infinity Wall uniting ALL 9 BielonIMG photos simultaneously with glowing borders!"""
    out = np.zeros((H, W, 3), dtype=np.uint8)
    tw, th = W // 3, H // 3
    active = int(t * 8.0) % 9
    for idx in range(9):
        r, c = idx // 3, idx % 3
        pid = idx + 1
        zoom = 1.16 + (0.14 * bp if idx == active else 0.04 * math.sin(t * 4.0 + idx))
        tile = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus["face"],
                                   out_w=tw, out_h=th)
        out[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = tile
        col = (40, 225, 255) if idx == active else (55, 50, 235)
        cv2.rectangle(out, (c * tw + 2, r * th + 2), ((c + 1) * tw - 2, (r + 1) * th - 2), col, 5 if idx == active else 2)
    return out


def draw_lightning_arc(frame: np.ndarray, p1: tuple[int, int], p2: tuple[int, int],
                       seed: int, color: tuple[int, int, int] = (255, 220, 60)) -> np.ndarray:
    """Jagged electric multiverse lightning bolt across screen."""
    rng = np.random.default_rng(seed)
    pts = [p1]
    steps = 10
    for s in range(1, steps):
        f = s / steps
        x = int(lerp(p1[0], p2[0], f) + rng.uniform(-55, 55))
        y = int(lerp(p1[1], p2[1], f) + rng.uniform(-55, 55))
        pts.append((x, y))
    pts.append(p2)
    layer = np.zeros_like(frame)
    for a, b in zip(pts[:-1], pts[1:]):
        cv2.line(layer, a, b, color, 12, cv2.LINE_AA)
        cv2.line(layer, a, b, (255, 255, 255), 4, cv2.LINE_AA)
    glow = cv2.GaussianBlur(layer, (19, 19), 0)
    return cv2.addWeighted(frame, 1.0, cv2.addWeighted(layer, 0.9, glow, 0.9, 0), 0.85, 0)
