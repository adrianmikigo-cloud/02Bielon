"""Broadcast & Viral TikTok Kinetic Typography, Comic Graphics & TV Broadcast Engine.

All fonts include full Polish diacritics (Ą Ć Ę Ł Ń Ó Ś Ź Ż).
Sprites are rendered crisp via PIL + OpenCV glow/bevel/gradient shaders and
cached for blazing 30fps compositing.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from assets_prep import FONTS_DIR
from vfx_engine import (
    W, H, clamp, lerp, ease_out_expo, ease_out_back, ease_in_cubic,
    ease_out_cubic, composite_rgba,
)

FONT_MAP = {
    "anton": FONTS_DIR / "Anton-Regular.ttf",
    "bangers": FONTS_DIR / "Bangers-Regular.ttf",
    "barlow_black": FONTS_DIR / "BarlowCondensed-Black.ttf",
    "barlow_italic": FONTS_DIR / "BarlowCondensed-BlackItalic.ttf",
    "barlow_bold": FONTS_DIR / "BarlowCondensed-Bold.ttf",
    "mont_black": FONTS_DIR / "Montserrat-Black.ttf",
    "mont_bold": FONTS_DIR / "Montserrat-Bold.ttf",
}


@lru_cache(maxsize=128)
def get_font(key: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_MAP[key]), size)


def _pil_rgba_to_bgra(im: Image.Image) -> np.ndarray:
    arr = np.array(im.convert("RGBA"), dtype=np.uint8)
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGRA)


def _measure_multiline(lines: list[str], font: ImageFont.FreeTypeFont, line_gap: int = 12) -> tuple[int, int, list[tuple[int, int]]]:
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    boxes = []
    max_w = 0
    total_h = 0
    for i, line in enumerate(lines):
        bbox = dummy.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        boxes.append((lw, lh, bbox[0], bbox[1]))
        max_w = max(max_w, lw)
        total_h += lh + (line_gap if i < len(lines) - 1 else 0)
    return max_w, total_h, boxes


@lru_cache(maxsize=256)
def build_styled_text_sprite(text: str, style: str = "mma_poster",
                             font_key: str = "anton", font_size: int = 128,
                             max_width: int = 920) -> np.ndarray:
    """Render high-impact stylized text as a BGRA sprite (cached)."""
    lines = text.split("\n")
    # Auto-shrink font if a line exceeds max_width
    sz = font_size
    while sz > 36:
        font = get_font(font_key, sz)
        mw, _, _ = _measure_multiline(lines, font)
        if mw <= max_width:
            break
        sz = int(sz * 0.90)

    font = get_font(font_key, sz)
    line_gap = max(10, int(sz * 0.14))
    mw, mh, boxes = _measure_multiline(lines, font, line_gap)
    pad = int(sz * 0.65)
    cw, ch = mw + pad * 2, mh + pad * 2

    # Base text alpha mask
    mask_im = Image.new("L", (cw, ch), 0)
    mdraw = ImageDraw.Draw(mask_im)
    y_cursor = pad
    line_positions = []
    for line, (lw, lh, bx0, by0) in zip(lines, boxes):
        lx = (cw - lw) // 2 - bx0
        ly = y_cursor - by0
        mdraw.text((lx, ly), line, font=font, fill=255)
        line_positions.append((line, lx, ly))
        y_cursor += lh + line_gap

    alpha_u8 = np.array(mask_im, dtype=np.uint8)
    canvas = np.zeros((ch, cw, 4), dtype=np.uint8)

    if style == "metallic3d":
        # 3D extruded dark steel depth layers
        depth_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        ddraw = ImageDraw.Draw(depth_im)
        for d in range(14, 0, -1):
            shade = int(28 + (14 - d) * 6)
            for line, lx, ly in line_positions:
                ddraw.text((lx + d // 2, ly + d), line, font=font,
                           fill=(shade, shade + 4, shade + 12, 235),
                           stroke_width=5, stroke_fill=(12, 12, 18, 255))
        depth_bgra = _pil_rgba_to_bgra(depth_im)

        # Chrome silver-to-steel vertical gradient fill
        grad = np.zeros((ch, cw, 3), dtype=np.uint8)
        yy = np.linspace(0.0, 1.0, ch, dtype=np.float32)[:, None]
        # Classic chrome horizon band reflection
        band = np.where(yy < 0.46, 255 - yy * 90,
                        np.where(yy < 0.54, 110 + (yy - 0.46) * 1400, 235 - (yy - 0.54) * 180))
        band = np.clip(band, 90, 255).astype(np.uint8)
        grad[:, :, 0] = np.clip(band.astype(np.int32) + 8, 0, 255).astype(np.uint8)
        grad[:, :, 1] = band
        grad[:, :, 2] = band

        # Crisp dark outline
        stroke_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stroke_im)
        for line, lx, ly in line_positions:
            sdraw.text((lx, ly), line, font=font, fill=(255, 255, 255, 255),
                       stroke_width=7, stroke_fill=(16, 18, 24, 255))
        stroke_bgra = _pil_rgba_to_bgra(stroke_im)

        # Subtle crimson backlight glow
        glow = cv2.GaussianBlur(alpha_u8, (35, 35), 0)
        canvas[:, :, 2] = np.clip(glow.astype(np.int32) * 1.1, 0, 255).astype(np.uint8)
        canvas[:, :, 3] = np.clip(glow.astype(np.int32) * 0.55, 0, 255).astype(np.uint8)

        # Stack: glow -> 3D extrusion -> outline -> chrome face
        canvas = _alpha_over_bgra(canvas, depth_bgra)
        canvas = _alpha_over_bgra(canvas, stroke_bgra)
        face = np.zeros((ch, cw, 4), dtype=np.uint8)
        face[:, :, :3] = grad
        face[:, :, 3] = alpha_u8
        canvas = _alpha_over_bgra(canvas, face)
        return canvas

    elif style in ("neon_red", "neon_cyan", "neon_gold"):
        if style == "neon_red":
            core = (235, 240, 255)
            mid = (50, 45, 255)
            outer = (30, 10, 220)
        elif style == "neon_cyan":
            core = (255, 255, 245)
            mid = (255, 225, 35)
            outer = (230, 140, 10)
        else:
            core = (235, 252, 255)
            mid = (30, 200, 255)
            outer = (15, 110, 240)

        g_big = cv2.GaussianBlur(alpha_u8, (65, 65), 0).astype(np.float32) / 255.0
        g_mid = cv2.GaussianBlur(alpha_u8, (25, 25), 0).astype(np.float32) / 255.0
        g_core = alpha_u8.astype(np.float32) / 255.0

        for c in range(3):
            val = g_big * outer[c] * 1.15 + g_mid * mid[c] * 1.25 + g_core * core[c]
            canvas[:, :, c] = np.clip(val, 0, 255).astype(np.uint8)
        a = np.clip(g_big * 0.85 + g_mid * 0.95 + g_core, 0.0, 1.0)
        canvas[:, :, 3] = (a * 255).astype(np.uint8)
        return canvas

    elif style == "flame":
        # Fiery white-yellow-orange-red vertical flame gradient + blazing orange halo
        g_outer = cv2.GaussianBlur(alpha_u8, (55, 55), 0).astype(np.float32) / 255.0
        g_inner = cv2.GaussianBlur(alpha_u8, (21, 21), 0).astype(np.float32) / 255.0
        # Shift outer glow slightly upward like rising heat
        g_outer = np.roll(g_outer, -10, axis=0)

        canvas[:, :, 0] = np.clip(g_outer * 10 + g_inner * 20, 0, 255).astype(np.uint8)
        canvas[:, :, 1] = np.clip(g_outer * 75 + g_inner * 160, 0, 255).astype(np.uint8)
        canvas[:, :, 2] = np.clip(g_outer * 255 + g_inner * 255, 0, 255).astype(np.uint8)
        canvas[:, :, 3] = np.clip((g_outer * 0.85 + g_inner * 0.9) * 255, 0, 255).astype(np.uint8)

        # Dark char outline
        stroke_im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stroke_im)
        for line, lx, ly in line_positions:
            sdraw.text((lx, ly), line, font=font, fill=(255, 255, 255, 255),
                       stroke_width=8, stroke_fill=(25, 10, 5, 255))
        canvas = _alpha_over_bgra(canvas, _pil_rgba_to_bgra(stroke_im))

        # Fire gradient face (top: blazing red-orange -> bottom: molten gold-white)
        yy = np.linspace(0.0, 1.0, ch, dtype=np.float32)[:, None]
        face = np.zeros((ch, cw, 4), dtype=np.uint8)
        face[:, :, 2] = 255
        face[:, :, 1] = np.clip(45 + yy * 210, 0, 255).astype(np.uint8)
        face[:, :, 0] = np.clip(np.maximum(0.0, yy - 0.55) * 420, 0, 220).astype(np.uint8)
        face[:, :, 3] = alpha_u8
        canvas = _alpha_over_bgra(canvas, face)
        return canvas

    elif style == "behind_outline":
        # Huge poster typography designed to live BEHIND Łukasz in 2.5D parallax
        im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        for line, lx, ly in line_positions:
            draw.text((lx + 6, ly + 8), line, font=font, fill=(0, 0, 0, 180))
            draw.text((lx, ly), line, font=font, fill=(245, 245, 250, 235),
                      stroke_width=6, stroke_fill=(220, 30, 45, 255))
        return _pil_rgba_to_bgra(im)

    elif style == "comic_yellow":
        # Bold comic yellow with thick black ink outline & offset hard shadow
        im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        for line, lx, ly in line_positions:
            draw.text((lx + 10, ly + 10), line, font=font, fill=(10, 10, 14, 255),
                      stroke_width=10, stroke_fill=(10, 10, 14, 255))
            draw.text((lx, ly), line, font=font, fill=(255, 224, 30, 255),
                      stroke_width=10, stroke_fill=(12, 12, 16, 255))
        return _pil_rgba_to_bgra(im)

    else:  # "mma_poster" / "white_impact" / "red_banner"
        im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        draw = ImageDraw.Draw(im)
        if style == "red_banner":
            # Skewed/angled red sports banner behind crisp white bold letters
            bx0, by0 = pad - 34, pad - 18
            bx1, by1 = cw - pad + 34, ch - pad + 20
            poly = [(bx0 + 22, by0), (bx1 + 10, by0), (bx1 - 22, by1), (bx0 - 10, by1)]
            draw.polygon([(p[0] + 8, p[1] + 10) for p in poly], fill=(0, 0, 0, 200))
            draw.polygon(poly, fill=(225, 24, 42, 245), outline=(255, 255, 255, 230))
            for line, lx, ly in line_positions:
                draw.text((lx + 3, ly + 4), line, font=font, fill=(0, 0, 0, 190))
                draw.text((lx, ly), line, font=font, fill=(255, 255, 255, 255))
        else:
            # High-contrast MMA poster white + crimson drop shadow
            for line, lx, ly in line_positions:
                draw.text((lx + 8, ly + 10), line, font=font, fill=(215, 20, 40, 245),
                          stroke_width=8, stroke_fill=(12, 12, 18, 255))
                draw.text((lx, ly), line, font=font, fill=(255, 255, 255, 255),
                          stroke_width=8, stroke_fill=(12, 12, 18, 255))
        return _pil_rgba_to_bgra(im)


def _alpha_over_bgra(dst: np.ndarray, src: np.ndarray) -> np.ndarray:
    """Porter-Duff src-over-dst for two same-sized BGRA uint8 arrays."""
    sa = src[:, :, 3:4].astype(np.float32) / 255.0
    da = dst[:, :, 3:4].astype(np.float32) / 255.0
    out_a = sa + da * (1.0 - sa)
    safe_a = np.maximum(out_a, 1e-5)
    out_rgb = (src[:, :, :3].astype(np.float32) * sa + dst[:, :, :3].astype(np.float32) * da * (1.0 - sa)) / safe_a
    out = np.zeros_like(dst)
    out[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
    out[:, :, 3:4] = np.clip(out_a * 255.0, 0, 255).astype(np.uint8)
    return out


def draw_metallic_sheen(sprite_bgra: np.ndarray, progress: float) -> np.ndarray:
    """Sweep a crisp diagonal specular light bar across metallic 3D text."""
    h, w = sprite_bgra.shape[:2]
    out = sprite_bgra.copy()
    band_x = int(lerp(-w * 0.3, w * 1.3, progress))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.abs((xx - band_x) + (yy - h * 0.5) * 0.45)
    sheen = np.exp(-(dist ** 2) / (2.0 * (w * 0.055) ** 2))
    mask = (sprite_bgra[:, :, 3].astype(np.float32) / 255.0) * sheen * 165.0
    for c in range(3):
        out[:, :, c] = np.clip(out[:, :, c].astype(np.float32) + mask, 0, 255).astype(np.uint8)
    return out


def render_kinetic_text(frame: np.ndarray, text: str, local_t: float, duration: float,
                        cx: float, cy: float,
                        style: str = "mma_poster", font_key: str = "anton",
                        font_size: int = 120,
                        enter: str = "slam", exit_fx: str = "zoom_out",
                        angle_deg: float = 0.0) -> np.ndarray:
    """Render an animated title with choreographed entrance, hold, and exit."""
    if local_t < 0.0 or local_t > duration:
        return frame

    enter_dur = min(0.38, duration * 0.28)
    exit_dur = min(0.32, duration * 0.24)
    exit_start = max(enter_dur, duration - exit_dur)

    # Letter-by-letter staggered reveal mode
    if enter == "letters" and local_t < enter_dur * 1.65:
        chars = list(text)
        n = max(1, len(chars))
        p_all = clamp(local_t / (enter_dur * 1.55))
        # Non-uniform organic reveal (faster at start, snappy finish)
        shown = max(1, int(math.ceil(ease_out_cubic(p_all) * n)))
        visible = text[:shown]
        sp = build_styled_text_sprite(visible, style=style, font_key=font_key, font_size=font_size)
        return composite_rgba(frame, sp, cx, cy, scale=1.0, angle_deg=angle_deg, opacity=1.0)

    sprite = build_styled_text_sprite(text, style=style, font_key=font_key, font_size=font_size)

    # Metallic sweeping specular reflection during hold
    if style == "metallic3d":
        sheen_p = clamp((local_t - enter_dur * 0.6) / max(0.4, duration * 0.65))
        sprite = draw_metallic_sheen(sprite, sheen_p)

    # Shatter fragment exit!
    if exit_fx == "shatter" and local_t >= exit_start:
        ep = clamp((local_t - exit_start) / max(0.05, exit_dur))
        return _render_shatter(frame, sprite, cx, cy, ep)

    # Entrance transforms
    scale = 1.0
    ox, oy = 0.0, 0.0
    op = 1.0
    ang = angle_deg

    if local_t < enter_dur:
        p = clamp(local_t / enter_dur)
        if enter == "slide_left":
            ox = lerp(-W * 1.05, 0.0, ease_out_expo(p))
            op = clamp(p * 3.0)
        elif enter == "slide_right":
            ox = lerp(W * 1.05, 0.0, ease_out_expo(p))
            op = clamp(p * 3.0)
        elif enter == "slide_up":
            oy = lerp(340.0, 0.0, ease_out_expo(p))
            op = clamp(p * 2.5)
        elif enter == "slam":
            scale = lerp(2.65, 1.0, ease_out_expo(p))
            op = clamp(p * 4.0)
        elif enter == "point_zoom":
            scale = max(0.04, ease_out_back(p, overshoot=1.45))
            op = clamp(p * 2.5)
        elif enter == "pop":
            scale = max(0.05, ease_out_back(p, overshoot=2.2))
            ang = angle_deg + lerp(-12.0, 0.0, ease_out_cubic(p))
            op = clamp(p * 3.5)
    elif local_t >= exit_start:
        ep = clamp((local_t - exit_start) / max(0.05, exit_dur))
        e = ease_in_cubic(ep)
        if exit_fx == "slide_right":
            ox = lerp(0.0, W * 1.05, e)
            op = 1.0 - ep
        elif exit_fx == "slide_down":
            oy = lerp(0.0, 300.0, e)
            op = 1.0 - ep
        elif exit_fx == "zoom_out":
            scale = lerp(1.0, 1.38, e)
            op = 1.0 - ep
        else:
            op = 1.0 - ep
    else:
        # Subtle living breath / pulse while held so text never feels dead
        hold_t = local_t - enter_dur
        scale = 1.0 + 0.018 * math.sin(hold_t * 6.0)

    return composite_rgba(frame, sprite, cx + ox, cy + oy, scale=scale, angle_deg=ang, opacity=op)


def _render_shatter(frame: np.ndarray, sprite: np.ndarray, cx: float, cy: float, progress: float) -> np.ndarray:
    """Break a text sprite into flying rotating fragments on exit."""
    sh, sw = sprite.shape[:2]
    cols, rows = 5, 3
    cw, ch = sw // cols, sh // rows
    out = frame
    e = ease_in_cubic(progress)
    op = max(0.0, 1.0 - progress * 1.15)
    rng = np.random.default_rng(1337)
    for r in range(rows):
        for c in range(cols):
            piece = sprite[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw]
            if piece.size == 0 or piece[:, :, 3].max() < 20:
                continue
            px0 = cx - sw * 0.5 + (c + 0.5) * cw
            py0 = cy - sh * 0.5 + (r + 0.5) * ch
            vx = (c - cols * 0.5 + 0.5) * 190.0 + rng.uniform(-70, 70)
            vy = (r - rows * 0.5 + 0.5) * 160.0 - 110.0 + rng.uniform(-60, 60)
            rot = rng.uniform(-85, 85) * e
            out = composite_rgba(out, piece, px0 + vx * e, py0 + vy * e + 220 * e * e,
                                 scale=1.0 - 0.25 * e, angle_deg=rot, opacity=op)
    return out


# ---------- Comic & TikTok Meme Graphics ----------

@lru_cache(maxsize=64)
def build_comic_burst_sprite(word: str, bg_color: tuple[int, int, int] = (255, 220, 25),
                             text_color: tuple[int, int, int] = (225, 20, 35),
                             size: int = 380) -> np.ndarray:
    """Classic comic-book jagged starburst badge (POP!, BOOM!, WHAT?!, WOW!)."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    cx, cy = size // 2, size // 2
    pts = []
    spikes = 14
    for i in range(spikes * 2):
        ang = (i / (spikes * 2)) * math.tau
        rad = size * (0.45 if i % 2 == 0 else 0.30)
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    # Shadow starburst
    draw.polygon([(x + 10, y + 12) for x, y in pts], fill=(10, 10, 14, 240))
    # Main starburst
    draw.polygon(pts, fill=(*bg_color, 255), outline=(12, 12, 16, 255))
    # Thick outline via line loop
    draw.line(pts + [pts[0]], fill=(12, 12, 16, 255), width=8)

    font = get_font("bangers", int(size * 0.27))
    bbox = draw.textbbox((0, 0), word, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = cx - tw // 2 - bbox[0]
    ty = cy - th // 2 - bbox[1] - 4
    draw.text((tx + 4, ty + 5), word, font=font, fill=(10, 10, 14, 255), stroke_width=7, stroke_fill=(10, 10, 14, 255))
    draw.text((tx, ty), word, font=font, fill=(*text_color, 255), stroke_width=5, stroke_fill=(255, 255, 255, 255))
    return _pil_rgba_to_bgra(im)


def render_comic_burst(frame: np.ndarray, word: str, local_t: float, duration: float,
                       cx: float, cy: float, bg_color=(255, 220, 25),
                       text_color=(225, 20, 35), size: int = 360, tilt: float = -10.0) -> np.ndarray:
    if local_t < 0.0 or local_t > duration:
        return frame
    sp = build_comic_burst_sprite(word, bg_color=bg_color, text_color=text_color, size=size)
    p_in = clamp(local_t / 0.24)
    p_out = clamp((duration - local_t) / 0.20)
    sc = ease_out_back(p_in, overshoot=2.6) * min(1.0, p_out)
    wiggle = tilt + 4.0 * math.sin(local_t * 16.0)
    return composite_rgba(frame, sp, cx, cy, scale=max(0.01, sc), angle_deg=wiggle, opacity=min(1.0, p_out))


@lru_cache(maxsize=64)
def build_speech_bubble_sprite(text: str, tail_side: str = "left", font_size: int = 44) -> np.ndarray:
    """Crisp white comic speech bubble with black ink border & speech tail."""
    font = get_font("mont_black", font_size)
    lines = text.split("\n")
    mw, mh, boxes = _measure_multiline(lines, font, line_gap=10)
    bw = mw + 84
    bh = mh + 68
    cw, ch = bw + 40, bh + 72
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    x0, y0, x1, y1 = 20, 16, 20 + bw, 16 + bh
    # Drop shadow
    draw.rounded_rectangle((x0 + 8, y0 + 10, x1 + 8, y1 + 10), radius=34, fill=(10, 10, 15, 220))
    # Tail polygon
    if tail_side == "left":
        tail = [(x0 + 48, y1 - 6), (x0 + 18, y1 + 48), (x0 + 96, y1 - 6)]
    else:
        tail = [(x1 - 96, y1 - 6), (x1 - 18, y1 + 48), (x1 - 48, y1 - 6)]
    draw.polygon([(p[0] + 6, p[1] + 8) for p in tail], fill=(10, 10, 15, 220))
    draw.rounded_rectangle((x0, y0, x1, y1), radius=34, fill=(255, 255, 255, 255), outline=(14, 14, 18, 255), width=7)
    draw.polygon(tail, fill=(255, 255, 255, 255), outline=(14, 14, 18, 255))
    # Cover seam inside bubble
    draw.line([tail[0], tail[2]], fill=(255, 255, 255, 255), width=10)

    yc = y0 + 32
    for line, (lw, lh, bx0, by0) in zip(lines, boxes):
        lx = (x0 + x1 - lw) // 2 - bx0
        draw.text((lx, yc - by0), line, font=font, fill=(16, 16, 22, 255))
        yc += lh + 10
    return _pil_rgba_to_bgra(im)


def render_speech_bubble(frame: np.ndarray, text: str, local_t: float, duration: float,
                         cx: float, cy: float, tail_side: str = "left", font_size: int = 44) -> np.ndarray:
    if local_t < 0.0 or local_t > duration:
        return frame
    sp = build_speech_bubble_sprite(text, tail_side=tail_side, font_size=font_size)
    p_in = clamp(local_t / 0.26)
    p_out = clamp((duration - local_t) / 0.22)
    sc = ease_out_back(p_in, overshoot=2.0) * min(1.0, p_out)
    return composite_rgba(frame, sp, cx, cy, scale=max(0.01, sc), angle_deg=0.0, opacity=min(1.0, p_out))


@lru_cache(maxsize=64)
def build_meme_card_sprite(caption: str, badge: str = "", font_size: int = 52) -> np.ndarray:
    """TikTok-style top white/black punchy meme caption banner readable on phones."""
    font = get_font("mont_black", font_size)
    lines = caption.split("\n")
    mw, mh, boxes = _measure_multiline(lines, font, line_gap=12)
    card_w = min(940, max(620, mw + 84))
    card_h = mh + 64 + (44 if badge else 0)
    cw, ch = card_w + 30, card_h + 36
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    x0, y0, x1, y1 = 15, 18, 15 + card_w, 18 + card_h
    draw.rounded_rectangle((x0 + 6, y0 + 8, x1 + 6, y1 + 8), radius=26, fill=(0, 0, 0, 185))
    draw.rounded_rectangle((x0, y0, x1, y1), radius=26, fill=(252, 252, 255, 248), outline=(18, 18, 24, 255), width=5)

    yc = y0 + 28
    if badge:
        bf = get_font("barlow_black", 30)
        bb = draw.textbbox((0, 0), badge, font=bf)
        bw = bb[2] - bb[0] + 34
        bx0 = (x0 + x1 - bw) // 2
        draw.rounded_rectangle((bx0, yc - 6, bx0 + bw, yc + 32), radius=12, fill=(225, 28, 42, 255))
        draw.text((bx0 + 17 - bb[0], yc - 2 - bb[1]), badge, font=bf, fill=(255, 255, 255, 255))
        yc += 48

    for line, (lw, lh, bx0, by0) in zip(lines, boxes):
        lx = (x0 + x1 - lw) // 2 - bx0
        draw.text((lx, yc - by0), line, font=font, fill=(14, 14, 20, 255))
        yc += lh + 12

    return _pil_rgba_to_bgra(im)


def render_meme_card(frame: np.ndarray, caption: str, local_t: float, duration: float,
                     cy: float = 340, badge: str = "", font_size: int = 48) -> np.ndarray:
    if local_t < 0.0 or local_t > duration:
        return frame
    sp = build_meme_card_sprite(caption, badge=badge, font_size=font_size)
    p_in = clamp(local_t / 0.25)
    p_out = clamp((duration - local_t) / 0.20)
    oy = lerp(-120.0, 0.0, ease_out_back(p_in, overshoot=1.3))
    return composite_rgba(frame, sp, W * 0.5, cy + oy, scale=1.0, opacity=min(1.0, p_in * 3.0, p_out))


def draw_animated_arrow(frame: np.ndarray, start: tuple[int, int], end: tuple[int, int],
                        t: float, label: str = "", color: tuple[int, int, int] = (30, 225, 255)) -> np.ndarray:
    """Bouncing comic arrow pointing at Łukasz's face, hands, or tattoos."""
    out = frame.copy()
    bounce = math.sin(t * 14.0) * 14.0
    dx, dy = end[0] - start[0], end[1] - start[1]
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    p1 = (int(start[0] + ux * bounce), int(start[1] + uy * bounce))
    p2 = (int(end[0] + ux * bounce), int(end[1] + uy * bounce))
    cv2.arrowedLine(out, p1, p2, (12, 12, 16), 16, cv2.LINE_AA, tipLength=0.28)
    cv2.arrowedLine(out, p1, p2, color, 9, cv2.LINE_AA, tipLength=0.28)
    if label:
        sp = build_styled_text_sprite(label, style="comic_yellow", font_key="bangers", font_size=54, max_width=420)
        out = composite_rgba(out, sp, start[0], start[1] - 46, scale=1.0)
    return out


def draw_power_meter(frame: np.ndarray, progress: float, cy: int = 1470, label: str = "PEWNOŚĆ SIEBIE") -> np.ndarray:
    """Hilarious animated meter that blasts past 100% straight to 1000%!"""
    out = frame.copy()
    p = ease_out_expo(clamp(progress))
    pct = int(lerp(12, 1000, p))
    x0, x1 = 110, W - 110
    y0, y1 = cy, cy + 54
    cv2.rectangle(out, (x0 - 8, y0 - 8), (x1 + 8, y1 + 8), (10, 10, 16), -1)
    cv2.rectangle(out, (x0 - 8, y0 - 8), (x1 + 8, y1 + 8), (255, 255, 255), 3)
    fill_x = int(lerp(x0, x1, clamp(p * 1.15)))
    # Color shifts green -> gold -> blazing red as it overloads!
    col = (40, 230, 80) if pct < 150 else ((30, 200, 255) if pct < 500 else (40, 45, 255))
    cv2.rectangle(out, (x0, y0), (fill_x, y1), col, -1)
    sp = build_styled_text_sprite(f"{label}: {pct}%", style="comic_yellow", font_key="anton", font_size=62, max_width=880)
    out = composite_rgba(out, sp, W * 0.5, cy - 58, scale=1.0 + (0.08 if pct > 800 else 0.0))
    return out


# ---------- Sports Broadcast TV Graphics (Edit 04: BIELON SHOW) ----------

@lru_cache(maxsize=64)
def build_lower_third_sprite(kicker: str, headline: str) -> np.ndarray:
    """ESPN / Prime MMA TV broadcast lower-third banner."""
    cw, ch = 960, 200
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Kicker pill
    draw.polygon([(20, 12), (430, 12), (410, 62), (20, 62)], fill=(225, 22, 42, 255))
    kf = get_font("barlow_black", 36)
    draw.text((40, 16), kicker, font=kf, fill=(255, 255, 255, 255))

    # Main dark glass bar with glowing gold/red left edge
    draw.polygon([(20, 66), (940, 66), (912, 178), (20, 178)], fill=(12, 15, 26, 238))
    draw.rectangle((20, 66, 34, 178), fill=(255, 198, 25, 255))
    draw.line([(20, 66), (940, 66)], fill=(255, 255, 255, 180), width=3)

    # Headline text (auto-fit)
    sz = 54
    while sz > 28:
        hf = get_font("barlow_black", sz)
        bb = draw.textbbox((0, 0), headline, font=hf)
        if (bb[2] - bb[0]) <= 840:
            break
        sz -= 4
    hf = get_font("barlow_black", sz)
    bb = draw.textbbox((0, 0), headline, font=hf)
    th = bb[3] - bb[1]
    draw.text((54, 66 + (112 - th) // 2 - bb[1]), headline, font=hf, fill=(255, 255, 255, 255))
    return _pil_rgba_to_bgra(im)


def render_lower_third(frame: np.ndarray, kicker: str, headline: str,
                       local_t: float, duration: float, cy: float = 1495) -> np.ndarray:
    if local_t < 0.0 or local_t > duration:
        return frame
    sp = build_lower_third_sprite(kicker, headline)
    p_in = clamp(local_t / 0.32)
    p_out = clamp((duration - local_t) / 0.25)
    ox = lerp(-W, 0.0, ease_out_expo(p_in))
    if local_t > duration - 0.25:
        ox = lerp(0.0, -W, 1.0 - p_out)
    return composite_rgba(frame, sp, W * 0.5 + ox, cy, scale=1.0, opacity=1.0)


@lru_cache(maxsize=8)
def _build_ticker_strip(text: str) -> np.ndarray:
    font = get_font("barlow_bold", 34)
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    bb = dummy.textbbox((0, 0), text, font=font)
    tw = bb[2] - bb[0] + 90
    im = Image.new("RGBA", (tw, 56), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.text((20, 8 - bb[1]), text, font=font, fill=(255, 255, 255, 255))
    return _pil_rgba_to_bgra(im)


def draw_news_ticker(frame: np.ndarray, t: float, ticker_text: str) -> np.ndarray:
    """Live scrolling sports news ticker along the bottom broadcast safe edge."""
    out = frame.copy()
    y0, y1 = 1665, 1730
    cv2.rectangle(out, (0, y0), (W, y1), (14, 16, 26), -1)
    cv2.line(out, (0, y0), (W, y0), (40, 40, 235), 4)
    strip = _build_ticker_strip(ticker_text)
    sw = strip.shape[1]
    offset = int((t * 240.0) % sw)
    # Tile horizontally across W
    x = -offset
    while x < W:
        out = composite_rgba(out, strip, x + sw * 0.5, (y0 + y1) * 0.5)
        x += sw
    # Left solid "PILNE" red badge
    cv2.rectangle(out, (0, y0), (195, y1), (42, 22, 225), -1)
    badge = build_styled_text_sprite("BIELON TV", style="mma_poster", font_key="barlow_black", font_size=34, max_width=180)
    out = composite_rgba(out, badge, 98, (y0 + y1) * 0.5)
    return out


def draw_stat_bars(frame: np.ndarray, progress: float, stats: list[tuple[str, float, str]], y_top: int = 1120) -> np.ndarray:
    """Animated fighter Tale-of-the-Tape horizontal stat bars."""
    out = frame.copy()
    p = ease_out_expo(clamp(progress))
    # Translucent dark panel
    panel = out.copy()
    panel_h = len(stats) * 96 + 56
    cv2.rectangle(panel, (68, y_top - 24), (W - 68, y_top + panel_h), (10, 14, 24), -1)
    out = cv2.addWeighted(out, 0.25, panel, 0.75, 0)
    cv2.rectangle(out, (68, y_top - 24), (W - 68, y_top + panel_h), (55, 185, 255), 3)

    for i, (name, val, disp) in enumerate(stats):
        row_y = y_top + 18 + i * 96
        lbl = build_styled_text_sprite(f"{name}   {disp}", style="mma_poster", font_key="barlow_black", font_size=40, max_width=860)
        out = composite_rgba(out, lbl, W * 0.5, row_y + 12)
        bx0, bx1 = 104, W - 104
        by0, by1 = row_y + 42, row_y + 66
        cv2.rectangle(out, (bx0, by0), (bx1, by1), (36, 42, 58), -1)
        fill = int(lerp(bx0, bx1, clamp(val * p)))
        col = (40, 200, 255) if i < len(stats) - 1 else (45, 50, 255)
        cv2.rectangle(out, (bx0, by0), (fill, by1), col, -1)
    return out
