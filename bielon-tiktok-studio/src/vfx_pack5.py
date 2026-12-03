"""Dedicated VFX & UI Engines for Series 6 & 7 — MEGA EXTRA #21–#30 (Edits 31–40).

All UI elements, icons, stars, dice, envelopes, compasses, flames, and badges are
drawn with crisp procedural vector geometry (zero missing Unicode emoji glyphs),
paired with Polish-complete merged TTF fonts.
"""

from __future__ import annotations

import math
from typing import Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw

from typography import get_font
from vfx_engine import H, W

_FONT_ALIAS = {
    "Anton": "anton",
    "Bangers": "bangers",
    "BarlowCondensed-Black": "barlow_black",
    "BarlowCondensed-BlackItalic": "barlow_italic",
    "BarlowCondensed-Bold": "barlow_bold",
    "Montserrat-Black": "mont_black",
    "Montserrat-Bold": "mont_bold",
}


def load_font(name: str, size: int):
    return get_font(_FONT_ALIAS.get(name, name), size)


def _text_with_outline(draw: ImageDraw.ImageDraw, xy, text: str, font,
                       fill, outline, stroke_width: int = 4, anchor: str = "mm") -> None:
    draw.text(xy, text, font=font, fill=fill, anchor=anchor,
              stroke_width=stroke_width, stroke_fill=outline)


def _pil_from_bgr(frame: np.ndarray) -> Image.Image:
    return Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).convert("RGBA")


def _bgr_from_pil(img: Image.Image) -> np.ndarray:
    return cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR)


def _draw_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_out: float, r_in: float,
               fill, outline=None, width: int = 2, rot: float = -math.pi / 2) -> None:
    pts = []
    for i in range(10):
        ang = rot + i * math.pi / 5.0
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=fill, outline=outline)
    if outline and width > 1:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def _place_card_perspective(canvas: np.ndarray, card_rgba: np.ndarray,
                            cx: float, cy: float, w: float, h: float,
                            yaw_deg: float = 0.0, pitch_deg: float = 0.0,
                            roll_deg: float = 0.0, scale: float = 1.0) -> np.ndarray:
    """Warp an RGBA card onto canvas with clean 3D tilt + drop shadow."""
    ch, cw = card_rgba.shape[:2]
    src = np.array([[0, 0], [cw, 0], [cw, ch], [0, ch]], dtype=np.float32)

    hw = w * 0.5 * scale
    hh = h * 0.5 * scale
    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    roll = math.radians(roll_deg)

    # 3D corners
    corners = np.array([
        [-hw, -hh, 0.0],
        [hw, -hh, 0.0],
        [hw, hh, 0.0],
        [-hw, hh, 0.0],
    ], dtype=np.float32)

    # Rotation matrices
    cyaw, syaw = math.cos(yaw), math.sin(yaw)
    cpit, spit = math.cos(pitch), math.sin(pitch)
    crol, srol = math.cos(roll), math.sin(roll)

    Rz = np.array([[crol, -srol, 0], [srol, crol, 0], [0, 0, 1]], dtype=np.float32)
    Ry = np.array([[cyaw, 0, syaw], [0, 1, 0], [-syaw, 0, cyaw]], dtype=np.float32)
    Rx = np.array([[1, 0, 0], [0, cpit, -spit], [0, spit, cpit]], dtype=np.float32)

    rot = corners @ (Rz @ Ry @ Rx).T
    focal = 1800.0
    dst = np.zeros((4, 2), dtype=np.float32)
    for i in range(4):
        z = focal + rot[i, 2]
        f = focal / max(200.0, z)
        dst[i, 0] = cx + rot[i, 0] * f
        dst[i, 1] = cy + rot[i, 1] * f

    M = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(card_rgba, M, (W, H), flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    alpha = warped[:, :, 3:4].astype(np.float32) / 255.0

    # Soft shadow shifted down-right
    sh_a = np.roll(np.roll(alpha[:, :, 0], 26, axis=0), 18, axis=1)
    sh_a = cv2.GaussianBlur(sh_a, (31, 31), 0)[:, :, None] * 0.58
    out = canvas.astype(np.float32) * (1.0 - sh_a)
    fg_bgr = cv2.cvtColor(warped[:, :, :3], cv2.COLOR_RGB2BGR).astype(np.float32)
    out = out * (1.0 - alpha) + fg_bgr * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


# =====================================================================
# 31. HOLOGRAPHIC COLLECTIBLE MONSTER CARD (BIELON EX — 9999 HP!)
# =====================================================================
def render_holo_booster_pack(t: float, rip_progress: float) -> np.ndarray:
    """Silver foil collectible booster pack tearing open horizontally."""
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    # Cosmic radial glow background
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.sqrt(((xx - W * 0.5) / 540.0) ** 2 + ((yy - H * 0.5) / 860.0) ** 2)
    glow = np.clip(1.0 - dist * 0.82, 0.0, 1.0)
    bg[:, :, 0] = np.clip(35 + 140 * glow, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip(18 + 65 * glow, 0, 255).astype(np.uint8)
    bg[:, :, 2] = np.clip(70 + 185 * glow, 0, 255).astype(np.uint8)

    img = _pil_from_bgr(bg)
    draw = ImageDraw.Draw(img, "RGBA")

    # Radiant burst rays behind pack
    for i in range(18):
        ang = i * (2 * math.pi / 18) + t * 0.45
        p1 = (W * 0.5, H * 0.5)
        p2 = (W * 0.5 + math.cos(ang - 0.07) * 1200, H * 0.5 + math.sin(ang - 0.07) * 1200)
        p3 = (W * 0.5 + math.cos(ang + 0.07) * 1200, H * 0.5 + math.sin(ang + 0.07) * 1200)
        draw.polygon([p1, p2, p3], fill=(255, 220, 90, 26))

    # Booster pack body (silver/gold foil)
    px0, px1 = 175, W - 175
    py0, py1 = 310, H - 310
    rip_y = py0 + 175
    tear_offset = int(rip_progress * 260)

    # Bottom pack body
    draw.rounded_rectangle([px0, rip_y + tear_offset // 4, px1, py1 + tear_offset // 4],
                           radius=18, fill=(28, 36, 78, 255), outline=(255, 215, 70, 255), width=8)
    # Metallic foil sheen diagonal
    sheen_x = int(px0 + ((t * 420) % (px1 - px0 + 300)) - 150)
    draw.polygon([(sheen_x, rip_y), (sheen_x + 120, rip_y), (sheen_x - 80, py1), (sheen_x - 200, py1)],
                 fill=(255, 255, 255, 42))

    # Pack text
    f_big = load_font("Anton", 104)
    f_med = load_font("BarlowCondensed-Black", 52)
    f_sm = load_font("Montserrat-Bold", 34)
    _text_with_outline(draw, (W // 2, 740), "BIELON EX", f_big, (255, 225, 65, 255), (15, 18, 45, 255), 8, "mm")
    _text_with_outline(draw, (W // 2, 855), "EDYCJA MISTRZOWSKA #031", f_med, (255, 255, 255, 255), (15, 18, 45, 255), 5, "mm")
    _text_with_outline(draw, (W // 2, 955), "1 KARTA SECRET RARE HOLO", f_sm, (120, 235, 255, 255), (10, 14, 30, 255), 4, "mm")

    # Golden emblem circle
    draw.ellipse([W // 2 - 115, 1060, W // 2 + 115, 1290], fill=(235, 65, 45, 255), outline=(255, 220, 75, 255), width=8)
    draw.rectangle([W // 2 - 115, 1165, W // 2 + 115, 1185], fill=(20, 20, 30, 255))
    draw.ellipse([W // 2 - 34, 1141, W // 2 + 34, 1209], fill=(255, 255, 255, 255), outline=(20, 20, 30, 255), width=7)

    # Top crimp strip tearing off!
    top_dx = int(rip_progress * 420)
    top_dy = int(-rip_progress * 210)
    draw.rounded_rectangle([px0 + top_dx, py0 + top_dy, px1 + top_dx, rip_y + top_dy],
                           radius=12, fill=(210, 220, 238, 255), outline=(255, 215, 70, 255), width=6)
    for x in range(px0 + 18 + top_dx, px1 - 18 + top_dx, 20):
        draw.line([(x, py0 + 12 + top_dy), (x, py0 + 60 + top_dy)], fill=(135, 148, 172, 255), width=4)
    _text_with_outline(draw, (W // 2 + top_dx, (py0 + rip_y) // 2 + 18 + top_dy),
                       "OTWÓRZ PACZKĘ!", f_sm, (25, 32, 65, 255), (255, 255, 255, 255), 3, "mm")

    # Blinding golden light beam pouring out of tear!
    if rip_progress > 0.05:
        a = int(min(255, rip_progress * 320))
        beam_h = int(28 + rip_progress * 260)
        draw.ellipse([px0 - 60, rip_y - beam_h, px1 + 60, rip_y + beam_h], fill=(255, 245, 180, a))

    return _bgr_from_pil(img)


def build_holo_card_rgba(portrait_bgr: np.ndarray, t: float, subtitle: str = "MISTRZ KLATKI",
                         atk1: str = "NOKAUT KLATKI", dmg1: str = "999",
                         atk2: str = "CHARYZMA SHOW", dmg2: str = "MAX") -> np.ndarray:
    """Create a high-res 740x1040 holographic collectible card RGBA with rainbow foil sheen."""
    cw, ch = 740, 1040
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card, "RGBA")

    # Outer metallic gold border
    draw.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=38, fill=(250, 205, 65, 255), outline=(255, 248, 190, 255), width=6)
    # Inner cosmic dark-crimson foil body
    draw.rounded_rectangle([24, 24, cw - 25, ch - 25], radius=26, fill=(32, 16, 48, 255), outline=(255, 218, 95, 255), width=4)

    # Top header bar
    f_stage = load_font("Montserrat-Black", 24)
    f_name = load_font("Anton", 56)
    f_hp = load_font("BarlowCondensed-Black", 52)
    f_hp_lbl = load_font("Montserrat-Bold", 24)

    draw.rounded_rectangle([42, 42, 230, 82], radius=16, fill=(255, 208, 45, 255))
    draw.text((136, 62), "STAGE 2 EX", font=f_stage, fill=(24, 14, 38, 255), anchor="mm")
    _text_with_outline(draw, (246, 64), "BIELON", f_name, (255, 255, 255, 255), (20, 10, 35, 255), 5, "lm")
    draw.text((cw - 188, 66), "HP", font=f_hp_lbl, fill=(255, 210, 85, 255), anchor="rm")
    _text_with_outline(draw, (cw - 58, 64), "9999", f_hp, (255, 95, 75, 255), (255, 255, 255, 255), 4, "rm")

    # Artwork frame (650 x 470)
    ax0, ay0, ax1, ay1 = 45, 104, cw - 45, 574
    pw, ph = ax1 - ax0, ay1 - ay0
    src_h, src_w = portrait_bgr.shape[:2]
    scale = max(pw / src_w, ph / src_h)
    nw, nh = int(src_w * scale), int(src_h * scale)
    rs = cv2.resize(portrait_bgr, (nw, nh), interpolation=cv2.INTER_AREA)
    x0 = (nw - pw) // 2
    y0 = max(0, int((nh - ph) * 0.16))
    crop = rs[y0:y0 + ph, x0:x0 + pw]
    art_pil = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).convert("RGBA")
    card.paste(art_pil, (ax0, ay0))
    draw.rectangle([ax0, ay0, ax1, ay1], outline=(255, 224, 102, 255), width=7)

    # Subtitle ribbon below art
    draw.rounded_rectangle([54, 586, cw - 54, 628], radius=12, fill=(255, 212, 70, 255))
    f_sub = load_font("Montserrat-Black", 25)
    draw.text((cw // 2, 607), f"TYP: OGIEŃ / WALKA  •  {subtitle}", font=f_sub, fill=(25, 14, 38, 255), anchor="mm")

    # Attack rows
    f_atk = load_font("BarlowCondensed-Black", 44)
    f_desc = load_font("Montserrat-Bold", 22)
    f_dmg = load_font("Anton", 50)

    # Attack 1
    for j in range(3):
        cx_orb = 72 + j * 42
        draw.ellipse([cx_orb - 16, 668, cx_orb + 16, 700], fill=(255, 95, 35, 255), outline=(255, 240, 175, 255), width=3)
    draw.text((208, 684), atk1, font=f_atk, fill=(255, 255, 255, 255), anchor="lm")
    draw.text((cw - 56, 684), dmg1, font=f_dmg, fill=(255, 215, 65, 255), anchor="rm")
    draw.text((60, 732), "Natychmiastowa dominacja w stójce i owacja całej hali.", font=f_desc, fill=(205, 210, 232, 255), anchor="lm")
    draw.line([(54, 766), (cw - 54, 766)], fill=(255, 212, 80, 95), width=2)

    # Attack 2
    for j in range(3):
        cx_orb = 72 + j * 42
        draw.ellipse([cx_orb - 16, 798, cx_orb + 16, 830], fill=(70, 200, 255, 255), outline=(255, 255, 255, 255), width=3)
    draw.text((208, 814), atk2, font=f_atk, fill=(255, 255, 255, 255), anchor="lm")
    draw.text((cw - 56, 814), dmg2, font=f_dmg, fill=(105, 245, 255, 255), anchor="rm")
    draw.text((60, 862), "Przeciwnik traci pewność siebie już na ważeniu.", font=f_desc, fill=(205, 210, 232, 255), anchor="lm")

    # Footer rarity & stars
    draw.rounded_rectangle([46, 916, cw - 46, 992], radius=16, fill=(20, 12, 34, 235), outline=(255, 210, 75, 180), width=3)
    for s in range(3):
        _draw_star(draw, 84 + s * 38, 954, 15, 7, (255, 225, 70, 255))
    f_foot = load_font("Montserrat-Black", 24)
    draw.text((206, 954), "SECRET RARE • #031 • BIELON MMA", font=f_foot, fill=(255, 230, 125, 255), anchor="lm")

    # Dynamic holographic rainbow prism foil shimmer sweeping diagonally!
    arr = np.array(card)
    yy, xx = np.mgrid[0:ch, 0:cw]
    phase = (xx * 0.011 + yy * 0.008 - t * 3.8)
    band = np.exp(-((np.sin(phase) - 0.65) ** 2) * 14.0)
    r_foil = (0.5 + 0.5 * np.sin(phase * 2.2)) * 255.0
    g_foil = (0.5 + 0.5 * np.sin(phase * 2.2 + 2.1)) * 255.0
    b_foil = (0.5 + 0.5 * np.sin(phase * 2.2 + 4.2)) * 255.0
    foil_mask = (band * 0.42 * (arr[:, :, 3] > 200)).astype(np.float32)

    rgb = arr[:, :, :3].astype(np.float32)
    rgb[:, :, 0] = np.clip(rgb[:, :, 0] + r_foil * foil_mask, 0, 255)
    rgb[:, :, 1] = np.clip(rgb[:, :, 1] + g_foil * foil_mask, 0, 255)
    rgb[:, :, 2] = np.clip(rgb[:, :, 2] + b_foil * foil_mask, 0, 255)
    arr[:, :, :3] = rgb.astype(np.uint8)
    return arr


def overlay_holo_card_scene(bg: np.ndarray, portrait: np.ndarray, t: float,
                            yaw_deg: float, pitch_deg: float, scale: float = 1.0,
                            subtitle: str = "MISTRZ KLATKI") -> np.ndarray:
    card = build_holo_card_rgba(portrait, t, subtitle=subtitle)
    out = _place_card_perspective(bg, card, W * 0.5, H * 0.51, 740, 1040,
                                  yaw_deg=yaw_deg, pitch_deg=pitch_deg, scale=scale)
    # Floating golden holo sparkles
    img = _pil_from_bgr(out)
    draw = ImageDraw.Draw(img, "RGBA")
    for i in range(14):
        sx = int((i * 193 + t * 90) % W)
        sy = int((i * 317 - t * 140) % H)
        pulse = 0.5 + 0.5 * math.sin(t * 7.5 + i * 1.7)
        if pulse > 0.35:
            _draw_star(draw, sx, sy, 14 * pulse, 5 * pulse, (255, 240, 150, int(230 * pulse)))
    return _bgr_from_pil(img)


# =====================================================================
# 32. iPHONE FACE ID LOCKSCREEN ("BŁĄD: ZBYT DUŻA AURA!")
# =====================================================================
def overlay_iphone_faceid(frame: np.ndarray, t: float, state: str = "scanning",
                          notif_count: int = 3, shake_px: int = 0) -> np.ndarray:
    """Sleek iOS Lock Screen with Face ID scanner, notifications, and unlock state."""
    img = _pil_from_bgr(frame)
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle glass darkening on lock screen (keeps wallpaper clearly visible!)
    draw.rectangle([0, 0, W, H], fill=(10, 14, 24, 42))

    # Top status bar + Dynamic Island
    f_stat = load_font("Montserrat-Bold", 30)
    draw.text((88, 62), "5G", font=f_stat, fill=(255, 255, 255, 235), anchor="lm")
    draw.rounded_rectangle([W // 2 - 145, 38, W // 2 + 145, 92], radius=27, fill=(6, 6, 10, 255))
    # Camera lens dot inside Dynamic Island
    draw.ellipse([W // 2 + 78, 52, W // 2 + 104, 78], fill=(22, 40, 75, 255), outline=(45, 75, 130, 255), width=2)
    # Battery icon
    draw.rounded_rectangle([W - 142, 48, W - 72, 78], radius=6, outline=(255, 255, 255, 230), width=3)
    draw.rounded_rectangle([W - 136, 54, W - 82, 72], radius=3, fill=(85, 240, 125, 255))
    draw.rectangle([W - 70, 57, W - 64, 69], fill=(255, 255, 255, 230))

    # Lock icon above clock
    lx = W // 2 + shake_px
    ly = 165
    is_unlocked = (state == "unlocked")
    shackle_off = -18 if is_unlocked else 0
    draw.arc([lx - 20 + shackle_off, ly - 38, lx + 20 + shackle_off, ly + 2], start=180, end=360,
             fill=(255, 255, 255, 245), width=6)
    draw.rounded_rectangle([lx - 26, ly - 16, lx + 26, ly + 26], radius=9,
                           fill=(80, 245, 130, 255) if is_unlocked else (255, 255, 255, 240))

    # iOS Date & Huge Clock
    f_date = load_font("Montserrat-Bold", 38)
    f_clock = load_font("BarlowCondensed-Black", 188)
    draw.text((W // 2, 238), "Czwartek, 3 grudnia", font=f_date, fill=(240, 244, 255, 235), anchor="mm")
    _text_with_outline(draw, (W // 2, 365), "21:37", f_clock, (255, 255, 255, 250), (0, 0, 0, 120), 6, "mm")

    # Face ID Reticle Card in center
    cx, cy = W // 2 + shake_px, 760
    box_r = 165
    if state == "error":
        accent = (255, 72, 82, 255)
        label = "BŁĄD: ZBYT DUŻA AURA!"
        sub = "CZUJNIK PRZECIĄŻONY CHARYZMĄ"
    elif state == "unlocked":
        accent = (65, 245, 135, 255)
        label = "WYKRYTO MISTRZA!"
        sub = "ODBLOKOWANO • TRYB BESTII"
    else:
        accent = (80, 215, 255, 255)
        label = "SKANOWANIE FACE ID..."
        sub = "WERYFIKACJA TOŻSAMOŚCI BIELONA"

    draw.rounded_rectangle([cx - 390, cy - 210, cx + 390, cy + 235], radius=42,
                           fill=(14, 18, 30, 205), outline=accent, width=5)

    # Corner brackets inside Face ID box
    blen = 44
    x0, y0, x1, y1 = cx - 108, cy - 160, cx + 108, cy + 56
    for (bx, by, dx, dy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        draw.line([(bx, by), (bx + dx * blen, by)], fill=accent, width=8)
        draw.line([(bx, by), (bx, by + dy * blen)], fill=accent, width=8)

    # Animated scanline or checkmark / X
    if state == "scanning":
        sy = int(y0 + 18 + (0.5 + 0.5 * math.sin(t * 7.0)) * (y1 - y0 - 36))
        draw.line([(x0 + 12, sy), (x1 - 12, sy)], fill=(120, 240, 255, 255), width=6)
        # Minimalist face grid dots
        draw.ellipse([cx - 34, cy - 92, cx - 22, cy - 80], fill=accent)
        draw.ellipse([cx + 22, cy - 92, cx + 34, cy - 80], fill=accent)
        draw.arc([cx - 38, cy - 58, cx + 38, cy - 8], start=15, end=165, fill=accent, width=6)
    elif state == "error":
        draw.line([(cx - 42, cy - 95), (cx + 42, cy - 11)], fill=accent, width=10)
        draw.line([(cx + 42, cy - 95), (cx - 42, cy - 11)], fill=accent, width=10)
    else:
        draw.line([(cx - 46, cy - 50), (cx - 10, cy - 14), (cx + 52, cy - 86)], fill=accent, width=11)

    f_lbl = load_font("BarlowCondensed-Black", 52)
    f_sub = load_font("Montserrat-Bold", 25)
    draw.text((cx, cy + 122), label, font=f_lbl, fill=accent, anchor="mm")
    draw.text((cx, cy + 178), sub, font=f_sub, fill=(235, 240, 255, 230), anchor="mm")

    # Notification stack at bottom
    notifs = [
        ("GALA MMA • TERAZ", "MAIN EVENT GOTOWY! Cała hala czeka na Lukasa.", (255, 195, 55, 255)),
        ("RYWAL • 2 MIN TEMU", "Ej, możemy jednak przełożyć tę walkę?...", (255, 90, 95, 255)),
        ("FANI TIKTOK • 5 MIN TEMU", "99.9K polubień — BIELON TO KRÓL SHOW!", (75, 215, 255, 255)),
    ]
    f_nt = load_font("Montserrat-Black", 24)
    f_nb = load_font("Montserrat-Bold", 28)
    for idx in range(min(notif_count, len(notifs))):
        title, body, col = notifs[idx]
        ny = 1140 + idx * 168
        draw.rounded_rectangle([68, ny, W - 68, ny + 144], radius=30,
                               fill=(26, 30, 44, 215), outline=(255, 255, 255, 45), width=2)
        draw.rounded_rectangle([96, ny + 32, 168, ny + 104], radius=18, fill=col)
        draw.text((132, ny + 68), "M" if idx == 0 else ("!" if idx == 1 else "T"),
                  font=load_font("Anton", 44), fill=(15, 18, 28, 255), anchor="mm")
        draw.text((196, ny + 48), title, font=f_nt, fill=col, anchor="lm")
        draw.text((196, ny + 96), body, font=f_nb, fill=(245, 247, 255, 245), anchor="lm")

    # Home indicator pill
    draw.rounded_rectangle([W // 2 - 190, H - 56, W // 2 + 190, H - 40], radius=8, fill=(255, 255, 255, 220))
    return _bgr_from_pil(img)


# =====================================================================
# 33. MONOPOLY MILLIONAIRE TITLE DEED & DICE
# =====================================================================
def draw_die(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, value: int, angle_deg: float = 0.0) -> None:
    hs = size // 2
    draw.rounded_rectangle([cx - hs, cy - hs, cx + hs, cy + hs], radius=22,
                           fill=(252, 248, 238, 255), outline=(35, 30, 26, 255), width=6)
    pip_r = max(8, size // 11)
    off = size // 4
    layouts = {
        1: [(0, 0)],
        2: [(-off, -off), (off, off)],
        3: [(-off, -off), (0, 0), (off, off)],
        4: [(-off, -off), (off, -off), (-off, off), (off, off)],
        5: [(-off, -off), (off, -off), (0, 0), (-off, off), (off, off)],
        6: [(-off, -off), (off, -off), (-off, 0), (off, 0), (-off, off), (off, off)],
    }
    for dx, dy in layouts.get(value, layouts[6]):
        col = (210, 38, 42, 255) if value == 6 else (28, 28, 36, 255)
        draw.ellipse([cx + dx - pip_r, cy + dy - pip_r, cx + dx + pip_r, cy + dy + pip_r], fill=col)


def render_monopoly_scene(portrait: np.ndarray, t: float, mode: str = "chance",
                          cash_val: int = 1000000) -> np.ndarray:
    """Luxury emerald board with Chance card OR Title Deed card + banknotes + double-6 dice."""
    # Emerald felt background
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    rad = np.sqrt(((xx - W * 0.5) / 620.0) ** 2 + ((yy - H * 0.5) / 960.0) ** 2)
    g = np.clip(1.0 - rad * 0.65, 0.2, 1.0)
    bg[:, :, 0] = (32 * g).astype(np.uint8)
    bg[:, :, 1] = (108 * g).astype(np.uint8)
    bg[:, :, 2] = (24 * g).astype(np.uint8)

    img = _pil_from_bgr(bg)
    draw = ImageDraw.Draw(img, "RGBA")

    # Board border tiles subtle pattern
    draw.rectangle([38, 38, W - 38, H - 38], outline=(235, 215, 145, 180), width=6)
    draw.rectangle([56, 56, W - 56, H - 56], outline=(235, 215, 145, 95), width=2)

    # Floating crisp $1000 banknotes in background
    f_bill = load_font("Anton", 44)
    for i in range(6):
        bx = int(120 + (i * 190 + t * 85) % (W - 240))
        by = int((i * 340 + t * 190) % H)
        draw.rounded_rectangle([bx - 95, by - 44, bx + 95, by + 44], radius=10,
                               fill=(228, 240, 195, 220), outline=(45, 105, 55, 255), width=4)
        draw.text((bx, by), "$1000", font=f_bill, fill=(32, 92, 42, 255), anchor="mm")

    if mode == "chance":
        # Orange CHANCE ("SZANSA") card
        cw, ch = 840, 560
        cx, cy = W // 2, H // 2 - 40
        x0, y0, x1, y1 = cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2
        draw.rounded_rectangle([x0 + 18, y0 + 22, x1 + 18, y1 + 22], radius=28, fill=(0, 0, 0, 130))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(250, 142, 32, 255), outline=(255, 245, 225, 255), width=10)
        draw.rounded_rectangle([x0 + 22, y0 + 22, x1 - 22, y1 - 22], radius=18, outline=(45, 25, 10, 220), width=4)
        _text_with_outline(draw, (cx, y0 + 102), "KARTA SZANSY", load_font("Anton", 88), (255, 255, 255, 255), (30, 18, 10, 255), 6, "mm")
        f_txt = load_font("Montserrat-Black", 38)
        draw.text((cx, y0 + 245), "WCHODZISZ DO KLATKI MMA.", font=f_txt, fill=(28, 16, 8, 255), anchor="mm")
        draw.text((cx, y0 + 308), "RYWAL ODDAJE PAS BEZ WALKI!", font=f_txt, fill=(28, 16, 8, 255), anchor="mm")
        draw.rounded_rectangle([x0 + 85, y0 + 382, x1 - 85, y0 + 486], radius=20, fill=(25, 20, 18, 255))
        draw.text((cx, y0 + 434), f"POBIERZ ${cash_val:,}".replace(",", " "),
                  font=load_font("BarlowCondensed-Black", 60), fill=(255, 220, 65, 255), anchor="mm")
    else:
        # Luxury Blue/Gold Title Deed ("AKT WŁASNOŚCI") with Bielon photo!
        cw, ch = 820, 1240
        cx, cy = W // 2, H // 2 - 20
        x0, y0, x1, y1 = cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2
        draw.rounded_rectangle([x0 + 20, y0 + 24, x1 + 20, y1 + 24], radius=28, fill=(0, 0, 0, 145))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=28, fill=(250, 247, 236, 255), outline=(28, 28, 34, 255), width=10)
        # Royal blue top header banner
        draw.rounded_rectangle([x0 + 26, y0 + 26, x1 - 26, y0 + 225], radius=16, fill=(22, 74, 185, 255), outline=(255, 212, 65, 255), width=5)
        draw.text((cx, y0 + 78), "AKT WŁASNOŚCI  •  MAIN EVENT", font=load_font("Montserrat-Black", 28), fill=(255, 222, 95, 255), anchor="mm")
        _text_with_outline(draw, (cx, y0 + 158), "KLATKA BIELONA", load_font("Anton", 76), (255, 255, 255, 255), (12, 28, 72, 255), 5, "mm")

        # Portrait inset
        px0, py0, px1, py1 = x0 + 62, y0 + 258, x1 - 62, y0 + 798
        pw, ph = px1 - px0, py1 - py0
        sh, sw = portrait.shape[:2]
        sc = max(pw / sw, ph / sh)
        rs = cv2.resize(portrait, (int(sw * sc), int(sh * sc)), interpolation=cv2.INTER_AREA)
        crop = rs[max(0, int((rs.shape[0] - ph) * 0.16)):max(0, int((rs.shape[0] - ph) * 0.16)) + ph,
                  (rs.shape[1] - pw) // 2:(rs.shape[1] - pw) // 2 + pw]
        img.paste(Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).convert("RGBA"), (px0, py0))
        draw.rectangle([px0, py0, px1, py1], outline=(28, 28, 34, 255), width=6)

        # Deed rent table
        f_row = load_font("Montserrat-Bold", 32)
        f_val = load_font("BarlowCondensed-Black", 42)
        rows = [
            ("WŁAŚCICIEL:", "ŁUKASZ „LUKAS” BIELON"),
            ("CZYNSZ PODSTAWOWY:", "100% NOKAUT"),
            ("Z HOTELEM VIP:", "$1 000 000 + PAS"),
            ("HIPOTEKA:", "NIE NA SPRZEDAŻ!"),
        ]
        for idx, (k, v) in enumerate(rows):
            ry = y0 + 862 + idx * 84
            draw.text((x0 + 66, ry), k, font=f_row, fill=(45, 45, 55, 255), anchor="lm")
            draw.text((x1 - 66, ry), v, font=f_val, fill=(22, 74, 185, 255) if idx < 3 else (205, 38, 42, 255), anchor="rm")
            if idx < 3:
                draw.line([(x0 + 62, ry + 40), (x1 - 62, ry + 40)], fill=(205, 198, 180, 255), width=2)

    # Rolling 3D dice at bottom!
    d1 = 6 if t > 3.2 else (int(t * 14) % 6 + 1)
    d2 = 6 if t > 3.4 else (int(t * 17 + 2) % 6 + 1)
    draw_die(draw, W // 2 - 115, H - 175, 138, d1)
    draw_die(draw, W // 2 + 115, H - 175, 138, d2)

    # Top cash counter
    draw.rounded_rectangle([W // 2 - 280, 78, W // 2 + 280, 162], radius=24, fill=(18, 48, 28, 235), outline=(255, 215, 70, 255), width=4)
    draw.text((W // 2, 120), f"BANK: ${cash_val:,}".replace(",", " "),
              font=load_font("Anton", 52), fill=(255, 228, 90, 255), anchor="mm")
    return _bgr_from_pil(img)


# =====================================================================
# 34. SPACE ROCKET LAUNCH NASA ("APOLLO BIELON")
# =====================================================================
def overlay_nasa_launch_hud(frame: np.ndarray, t: float, alt_km: float, mach: float,
                            countdown: str, thrust: float = 0.0) -> np.ndarray:
    """Mission Control HUD + plasma rocket exhaust flame + orbital starfield."""
    out = frame.copy()

    # Rocket thruster fire erupting from bottom during liftoff!
    if thrust > 0.02:
        yy, xx = np.mgrid[0:H, 0:W]
        cx = W * 0.5 + math.sin(t * 38.0) * 18.0
        plume_h = 340 + thrust * 680
        dy = np.clip((H - yy) / plume_h, 0.0, 1.5)
        dx = np.abs(xx - cx) / (150.0 + dy * 380.0)
        flame = np.clip((1.0 - dy * 0.85) * np.exp(-dx * dx * 2.2) * thrust * 1.4, 0.0, 1.0)
        # White-hot core -> orange -> red
        add = np.zeros_like(out, dtype=np.float32)
        add[:, :, 2] = flame * 255.0
        add[:, :, 1] = np.clip(flame * 210.0, 0, 255)
        add[:, :, 0] = np.clip((flame ** 2.2) * 230.0, 0, 255)
        out = np.clip(out.astype(np.float32) + add, 0, 255).astype(np.uint8)

    img = _pil_from_bgr(out)
    draw = ImageDraw.Draw(img, "RGBA")

    # Starfield sparks when high altitude
    if alt_km > 80.0:
        a_star = int(min(230, (alt_km - 80.0) * 1.2))
        for i in range(42):
            sx = int((i * 197 + 43) % W)
            sy = int((i * 311 + t * 180) % (H // 2 + 200))
            r = 2 + (i % 3)
            draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(235, 245, 255, a_star))

    # Top NASA Mission Control bar
    draw.rectangle([0, 0, W, 168], fill=(10, 18, 36, 210))
    draw.line([(0, 168), (W, 168)], fill=(65, 185, 255, 220), width=4)
    # Red NASA-style round meatball emblem
    draw.ellipse([48, 34, 146, 132], fill=(22, 68, 175, 255), outline=(255, 255, 255, 240), width=4)
    draw.arc([34, 62, 160, 110], start=195, end=350, fill=(240, 52, 52, 255), width=6)
    draw.text((97, 83), "MMA", font=load_font("Anton", 34), fill=(255, 255, 255, 255), anchor="mm")

    draw.text((174, 62), "CENTRUM LOTÓW  •  APOLLO BIELON-34", font=load_font("Montserrat-Black", 30),
              fill=(130, 225, 255, 255), anchor="lm")
    draw.text((174, 114), "STATUS: SILNIKI NA 100% MOCY", font=load_font("BarlowCondensed-Bold", 38),
              fill=(255, 255, 255, 245), anchor="lm")

    # Countdown / phase pill
    if countdown:
        draw.rounded_rectangle([W // 2 - 385, 206, W // 2 + 385, 316], radius=24,
                               fill=(12, 20, 42, 228), outline=(255, 165, 45, 255), width=5)
        _text_with_outline(draw, (W // 2, 261), countdown, load_font("Anton", 58),
                           (255, 225, 80, 255), (20, 10, 5, 255), 5, "mm")

    # Telemetry boxes at bottom
    draw.rectangle([0, H - 235, W, H], fill=(8, 15, 32, 220))
    draw.line([(0, H - 235), (W, H - 235)], fill=(65, 185, 255, 210), width=4)

    f_lbl = load_font("Montserrat-Bold", 24)
    f_val = load_font("BarlowCondensed-Black", 62)
    metrics = [
        ("WYSOKOŚĆ", f"{alt_km:05.1f} KM", (95, 235, 255, 255)),
        ("PRĘDKOŚĆ", f"MACH {mach:04.1f}", (255, 195, 65, 255)),
        ("PRZECIĄŻENIE", f"{min(12.0, 1.0 + mach * 0.44):.1f} G", (255, 95, 85, 255)),
    ]
    for i, (lbl, val, col) in enumerate(metrics):
        mx = 180 + i * 360
        draw.text((mx, H - 182), lbl, font=f_lbl, fill=(185, 205, 230, 230), anchor="mm")
        draw.text((mx, H - 110), val, font=f_val, fill=col, anchor="mm")

    return _bgr_from_pil(img)


# =====================================================================
# 35. ANIME & MANGA B&W SPEEDLINES -> SHONEN COLOR OVERDRIVE
# =====================================================================
def stylize_manga_bw(frame: np.ndarray) -> np.ndarray:
    """High-contrast Japanese Manga ink & halftone screentone black-and-white look."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # Boost contrast
    clahe = cv2.createCLAHE(clipLimit=3.2, tileGridSize=(8, 8)).apply(gray)
    # Ink edges
    edges = cv2.adaptiveThreshold(cv2.medianBlur(clahe, 5), 255,
                                  cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 6)
    # Subtle halftone dot grid in midtones
    yy, xx = np.mgrid[0:H, 0:W]
    dots = (((xx % 8) < 4) & ((yy % 8) < 4)).astype(np.uint8) * 255
    manga = np.where(clahe > 165, 248, np.where(clahe < 72, 16, np.where(dots > 0, 215, 72))).astype(np.uint8)
    manga = cv2.bitwise_and(manga, edges)
    return cv2.cvtColor(manga, cv2.COLOR_GRAY2BGR)


def overlay_anime_speedlines(frame: np.ndarray, t: float, color_mode: bool = False,
                             sfx_word: str = "BOOM!!", aura_level: float = 0.0) -> np.ndarray:
    """Radial anime action speedlines + golden Super-Saiyan aura lightning + bold SFX burst."""
    img = _pil_from_bgr(frame)
    draw = ImageDraw.Draw(img, "RGBA")

    cx, cy = W // 2, H // 2
    n_lines = 72
    for i in range(n_lines):
        ang = (i / n_lines) * 2 * math.pi + math.sin(t * 14.0 + i) * 0.015
        r_in = 290 + ((i * 73 + int(t * 240)) % 240)
        r_out = 1280
        p1 = (cx + math.cos(ang - 0.012) * r_out, cy + math.sin(ang - 0.012) * r_out)
        p2 = (cx + math.cos(ang + 0.012) * r_out, cy + math.sin(ang + 0.012) * r_out)
        p3 = (cx + math.cos(ang) * r_in, cy + math.sin(ang) * r_in)
        col = (255, 225, 75, 165) if (color_mode and i % 3 == 0) else (
            (255, 255, 255, 145) if color_mode else (15, 15, 18, 225)
        )
        draw.polygon([p1, p2, p3], fill=col)

    # Super-Saiyan electric aura jagged bolts
    if aura_level > 0.05:
        for b in range(7):
            ang = b * (2 * math.pi / 7) + t * 3.8
            pts = []
            for s in range(6):
                rr = 260 + s * 115
                jit = math.sin(t * 32.0 + b * 4.1 + s * 2.7) * 42.0
                pts.append((cx + math.cos(ang) * rr - math.sin(ang) * jit,
                            cy + math.sin(ang) * rr + math.cos(ang) * jit))
            draw.line(pts, fill=(255, 235, 90, int(235 * aura_level)), width=9)
            draw.line(pts, fill=(255, 255, 255, int(210 * aura_level)), width=3)

    # Manga gutter frame border
    if not color_mode:
        draw.rectangle([24, 24, W - 24, H - 24], outline=(10, 10, 12, 255), width=22)

    # Bold angled anime SFX word burst
    if sfx_word:
        f_sfx = load_font("Bangers", 136)
        fill = (255, 230, 55, 255) if color_mode else (255, 52, 58, 255)
        _text_with_outline(draw, (W // 2, 295), sfx_word, f_sfx, fill, (12, 12, 16, 255), 11, "mm")

    return _bgr_from_pil(img)


# =====================================================================
# 36. DJ CLUB VIP BOOTH — LASERS + TWIN DECKS + 24-BAND EQUALIZER
# =====================================================================
def overlay_dj_club_booth(frame: np.ndarray, t: float, beat_env: float,
                          phase_label: str = "BASS DROP 100%") -> np.ndarray:
    """Crisscrossing neon club lasers + 24-band spectrum equalizer + twin spinning DJ decks."""
    out = frame.astype(np.float32)

    # Add sweeping additive neon laser beams from top corners
    laser_layer = np.zeros_like(frame)
    colors = [(255, 40, 220), (255, 220, 30), (60, 255, 190), (255, 80, 50)]
    for i in range(8):
        src_x = 80 if i % 2 == 0 else W - 80
        ang = 0.35 + (i % 4) * 0.24 + math.sin(t * 2.8 + i * 1.1) * 0.28
        if i % 2 == 1:
            ang = math.pi - ang
        end_x = int(src_x + math.cos(ang) * 1950)
        end_y = int(40 + math.sin(ang) * 1950)
        col = colors[i % len(colors)]
        cv2.line(laser_layer, (src_x, 40), (end_x, end_y), col, int(6 + beat_env * 8), cv2.LINE_AA)
    laser_glow = cv2.GaussianBlur(laser_layer, (31, 31), 0)
    out = np.clip(out + laser_layer * 0.55 + laser_glow * 0.85, 0, 255).astype(np.uint8)

    img = _pil_from_bgr(out)
    draw = ImageDraw.Draw(img, "RGBA")

    # Top DJ Club VIP banner
    draw.rounded_rectangle([66, 62, W - 66, 152], radius=24, fill=(10, 8, 24, 210), outline=(255, 45, 185, 255), width=4)
    draw.text((108, 107), "KLUB VIP  •  130.0 BPM", font=load_font("Montserrat-Black", 30),
              fill=(80, 245, 255, 255), anchor="lm")
    draw.text((W - 108, 107), phase_label, font=load_font("BarlowCondensed-Black", 44),
              fill=(255, 220, 65, 255), anchor="rm")

    # Bottom DJ Controller Deck Console
    deck_y = H - 355
    draw.rectangle([0, deck_y, W, H], fill=(12, 10, 22, 232))
    draw.line([(0, deck_y), (W, deck_y)], fill=(70, 235, 255, 255), width=5)

    # 24-band reactive equalizer right above DJ console!
    n_bars = 24
    bar_w = (W - 120) // n_bars
    for i in range(n_bars):
        wave = 0.3 + 0.7 * abs(math.sin(t * (7.5 + (i % 5) * 1.4) + i * 0.55))
        bh = int((35 + 165 * wave * (0.55 + 0.55 * beat_env)))
        bx0 = 60 + i * bar_w + 5
        bx1 = bx0 + bar_w - 10
        col = (60, 240, 255, 230) if i < 8 else ((255, 65, 195, 230) if i < 16 else (255, 215, 55, 230))
        draw.rounded_rectangle([bx0, deck_y - bh - 12, bx1, deck_y - 12], radius=6, fill=col)

    # Twin spinning jog wheels (DECK A & DECK B)
    for idx, (jx, ring_col, lbl) in enumerate([(225, (65, 235, 255, 255), "DECK A"), (W - 225, (255, 55, 190, 255), "DECK B")]):
        jy = H - 178
        r = 128
        draw.ellipse([jx - r, jy - r, jx + r, jy + r], fill=(22, 22, 34, 255), outline=ring_col, width=8)
        draw.ellipse([jx - 84, jy - 84, jx + 84, jy + 84], fill=(14, 14, 22, 255), outline=(255, 255, 255, 90), width=3)
        ang = t * (4.2 if idx == 0 else -4.2)
        px = jx + math.cos(ang) * 102
        py = jy + math.sin(ang) * 102
        draw.line([(jx, jy), (px, py)], fill=ring_col, width=7)
        draw.text((jx, jy), lbl, font=load_font("Montserrat-Black", 26), fill=(255, 255, 255, 245), anchor="mm")

    # Center mixer faders
    for f_idx, fx in enumerate([W // 2 - 75, W // 2, W // 2 + 75]):
        draw.line([(fx, deck_y + 62), (fx, H - 74)], fill=(75, 78, 98, 255), width=8)
        fy = int(deck_y + 110 + math.sin(t * 4.5 + f_idx * 1.9) * 58)
        draw.rounded_rectangle([fx - 22, fy - 14, fx + 22, fy + 14], radius=6, fill=(255, 225, 75, 255))

    return _bgr_from_pil(img)


# =====================================================================
# 37. TIME TRAVEL DELOREAN 88 MPH ("POWRÓT MISTRZA")
# =====================================================================
def overlay_time_machine_88mph(frame: np.ndarray, t: float, mph: int,
                               dest_text: str = "MAIN EVENT 2026",
                               present_text: str = "TRYB BESTII",
                               flux_bolt: float = 0.0) -> np.ndarray:
    """Iconic 3-row LED Time Circuits + 88 MPH speedometer + blazing fire tracks & flux lightning."""
    out = frame.copy()

    # Twin orange fire tracks along lower road + electric cyan flux bolts along outer edges!
    if flux_bolt > 0.05:
        img_fx = _pil_from_bgr(out)
        d_fx = ImageDraw.Draw(img_fx, "RGBA")
        # Twin perspective flame tire-tracks sweeping from below torso to bottom corners
        for x_dir in (-1, 1):
            pts = []
            for s in range(9):
                u = s / 8.0
                yy = 1220 + u * 700
                xx = W // 2 + x_dir * (195 + u * 270) + math.sin(t * 28 + s) * 10
                pts.append((xx, yy))
            d_fx.line(pts, fill=(255, 110, 20, int(230 * flux_bolt)), width=34)
            d_fx.line(pts, fill=(255, 240, 130, int(245 * flux_bolt)), width=12)
        # Electric cyan flux bolts strictly along left & right frame borders (keeps face 100% clear!)
        for b, bx_base in enumerate([58, 128, W - 128, W - 58]):
            pts = []
            for s in range(7):
                pts.append((bx_base + math.sin(t * 40 + b * 1.9 + s * 2.3) * 38, 350 + s * 250))
            d_fx.line(pts, fill=(95, 225, 255, int(225 * flux_bolt)), width=7)
            d_fx.line(pts, fill=(255, 255, 255, int(200 * flux_bolt)), width=3)
        out = _bgr_from_pil(img_fx)

    img = _pil_from_bgr(out)
    draw = ImageDraw.Draw(img, "RGBA")

    # Top brushed-metal Time Circuits panel
    draw.rounded_rectangle([42, 46, W - 42, 344], radius=20, fill=(24, 26, 32, 238), outline=(140, 148, 165, 255), width=5)
    rows = [
        ("CEL PODRÓŻY", dest_text, (255, 72, 55, 255)),
        ("CZAS OBECNY", present_text, (75, 255, 110, 255)),
        ("OSTATNI NOKAUT", "00:12 • R1", (255, 198, 45, 255)),
    ]
    f_rl = load_font("Montserrat-Black", 22)
    f_rv = load_font("BarlowCondensed-Black", 54)
    for idx, (lbl, val, col) in enumerate(rows):
        ry = 98 + idx * 88
        draw.rounded_rectangle([68, ry - 32, 315, ry + 32], radius=8, fill=(10, 10, 14, 255))
        draw.text((191, ry), lbl, font=f_rl, fill=(215, 220, 232, 235), anchor="mm")
        draw.rounded_rectangle([332, ry - 34, W - 68, ry + 34], radius=8, fill=(8, 10, 12, 255), outline=(65, 70, 82, 255), width=2)
        draw.text((W // 2 + 132, ry), val, font=f_rv, fill=col, anchor="mm")

    # Bottom glowing red LED Speedometer (88 MPH!)
    draw.rounded_rectangle([W // 2 - 260, H - 258, W // 2 + 260, H - 68], radius=24,
                           fill=(18, 18, 24, 240), outline=(255, 145, 40, 255) if mph >= 88 else (120, 130, 150, 255), width=6)
    f_spd = load_font("Anton", 118)
    spd_col = (255, 230, 75, 255) if mph >= 88 else (255, 70, 50, 255)
    _text_with_outline(draw, (W // 2 - 58, H - 164), f"{mph:02d}", f_spd, spd_col, (0, 0, 0, 255), 5, "mm")
    draw.text((W // 2 + 115, H - 182), "MPH", font=load_font("BarlowCondensed-Black", 56), fill=(240, 245, 255, 245), anchor="mm")
    draw.text((W // 2 + 115, H - 120), "SKOK!" if mph >= 88 else "ROZRUCH",
              font=load_font("Montserrat-Black", 26), fill=(95, 235, 255, 255), anchor="mm")

    return _bgr_from_pil(img)


# =====================================================================
# 38. MASTERCHEF COOKING SHOW PARODY ("PRZEPIS NA NOKAUT")
# =====================================================================
def overlay_cooking_chef_hud(frame: np.ndarray, t: float, checked_count: int,
                             show_served: bool = False) -> np.ndarray:
    """MasterChef TV broadcast header + ticking recipe card + sizzling flame flare + 5 Michelin stars."""
    out = frame.copy()

    # Sizzling warm flame glow at bottom when "PODAJEMY NA GORĄCO!"
    if show_served:
        yy, xx = np.mgrid[0:H, 0:W]
        fl = np.clip((yy - (H - 540)) / 540.0, 0.0, 1.0) ** 1.7
        flicker = 0.8 + 0.2 * math.sin(t * 24.0)
        add = np.zeros_like(out, dtype=np.float32)
        add[:, :, 2] = fl * 215.0 * flicker
        add[:, :, 1] = fl * 125.0 * flicker
        add[:, :, 0] = fl * 20.0 * flicker
        out = np.clip(out.astype(np.float32) + add, 0, 255).astype(np.uint8)

    img = _pil_from_bgr(out)
    draw = ImageDraw.Draw(img, "RGBA")

    # Top MasterChef gold-burgundy TV banner
    draw.rounded_rectangle([46, 56, W - 46, 178], radius=26, fill=(132, 22, 34, 238), outline=(255, 212, 85, 255), width=5)
    # Minimalist chef hat vector on left
    hx, hy = 128, 118
    draw.ellipse([hx - 34, hy - 38, hx - 2, hy - 6], fill=(255, 255, 255, 255))
    draw.ellipse([hx - 18, hy - 48, hx + 18, hy - 10], fill=(255, 255, 255, 255))
    draw.ellipse([hx + 2, hy - 38, hx + 34, hy - 6], fill=(255, 255, 255, 255))
    draw.rectangle([hx - 24, hy - 14, hx + 24, hy + 26], fill=(255, 255, 255, 255))
    draw.line([(hx - 24, hy + 14), (hx + 24, hy + 14)], fill=(132, 22, 34, 255), width=4)

    draw.text((196, 94), "KUCHNIA MISTRZA  •  ODCINEK #38", font=load_font("Montserrat-Black", 27),
              fill=(255, 222, 110, 255), anchor="lm")
    draw.text((196, 140), "PRZEPIS NA IDEALNY NOKAUT", font=load_font("BarlowCondensed-Black", 48),
              fill=(255, 255, 255, 255), anchor="lm")

    # Recipe checklist card on lower half
    if not show_served:
        ingredients = [
            "200g CZYSTEJ CHARYZMY",
            "500g CIĘŻKIEJ RĘKI",
            "SZCZYPTA LUZU I HUMORU",
            "ZERO LITOŚCI W KLATCE!",
        ]
        cy0 = H - 565
        draw.rounded_rectangle([62, cy0, W - 62, H - 82], radius=30,
                               fill=(250, 245, 232, 235), outline=(185, 138, 52, 255), width=6)
        draw.text((W // 2, cy0 + 54), "SKŁADNIKI MISTRZA:", font=load_font("Anton", 52),
                  fill=(132, 22, 34, 255), anchor="mm")
        f_ing = load_font("BarlowCondensed-Black", 46)
        for idx, text in enumerate(ingredients):
            iy = cy0 + 132 + idx * 88
            done = idx < checked_count
            bx0, by0 = 108, iy - 26
            draw.rounded_rectangle([bx0, by0, bx0 + 52, by0 + 52], radius=10,
                                   fill=(42, 168, 76, 255) if done else (230, 222, 205, 255),
                                   outline=(45, 38, 30, 255), width=4)
            if done:
                draw.line([(bx0 + 11, by0 + 27), (bx0 + 22, by0 + 39), (bx0 + 41, by0 + 14)],
                          fill=(255, 255, 255, 255), width=7)
            draw.text((186, iy), text, font=f_ing,
                      fill=(28, 22, 18, 255) if done else (125, 118, 108, 255), anchor="lm")
    else:
        # 5 Golden Michelin Stars + Served Hot Badge
        draw.rounded_rectangle([76, H - 350, W - 76, H - 96], radius=32,
                               fill=(24, 14, 14, 228), outline=(255, 212, 70, 255), width=6)
        for s in range(5):
            _draw_star(draw, W // 2 - 200 + s * 100, H - 278, 34, 15, (255, 218, 65, 255), (140, 85, 10, 255), 3)
        _text_with_outline(draw, (W // 2, H - 178), "PODAJEMY NA GORĄCO!", load_font("Anton", 68),
                           (255, 255, 255, 255), (130, 20, 20, 255), 6, "mm")
        draw.text((W // 2, H - 122), "5 GWIAZDEK MICHELIN  •  SMAK ZWYCIĘSTWA",
                  font=load_font("Montserrat-Black", 26), fill=(255, 220, 95, 255), anchor="mm")

    return _bgr_from_pil(img)


# =====================================================================
# 39. PIRATE TREASURE MAP ("LEGENDA ZŁOTEJ KLATKI")
# =====================================================================
def render_pirate_map_scene(portrait: np.ndarray, t: float, progress: float) -> np.ndarray:
    """Aged parchment treasure map with compass rose, animated red route trail, and burning X reveal."""
    # Parchment base with aged vignette
    yy, xx = np.mgrid[0:H, 0:W]
    rad = np.sqrt(((xx - W * 0.5) / 620.0) ** 2 + ((yy - H * 0.5) / 1020.0) ** 2)
    vig = np.clip(1.0 - (rad ** 2) * 0.42, 0.35, 1.0)
    grain = (np.sin(xx * 0.04) * np.cos(yy * 0.03) * 10.0)
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    bg[:, :, 2] = np.clip((228 + grain) * vig, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip((196 + grain) * vig, 0, 255).astype(np.uint8)
    bg[:, :, 0] = np.clip((142 + grain) * vig, 0, 255).astype(np.uint8)

    img = _pil_from_bgr(bg)
    draw = ImageDraw.Draw(img, "RGBA")

    # Nautical latitude/longitude map grid
    for gx in range(120, W, 180):
        draw.line([(gx, 60), (gx, H - 60)], fill=(115, 82, 46, 55), width=2)
    for gy in range(120, H, 180):
        draw.line([(60, gy), (W - 60, gy)], fill=(115, 82, 46, 55), width=2)
    draw.rectangle([44, 44, W - 44, H - 44], outline=(92, 58, 28, 220), width=8)
    draw.rectangle([62, 62, W - 62, H - 62], outline=(92, 58, 28, 160), width=3)

    # Top title banner
    draw.rounded_rectangle([108, 86, W - 108, 212], radius=16, fill=(78, 46, 20, 235), outline=(245, 198, 72, 255), width=5)
    _text_with_outline(draw, (W // 2, 149), "MAPA SKARBÓW BIELONA", load_font("Anton", 66),
                       (255, 224, 110, 255), (28, 16, 6, 255), 5, "mm")

    # Styled island contours
    islands = [
        ([(96, 1410), (310, 1330), (470, 1470), (365, 1630), (110, 1590)], "ZATOKA TRENINGU", (282, 1490)),
        ([(600, 1020), (860, 960), (968, 1130), (850, 1265), (610, 1185)], "WYSPA SHOW", (785, 1110)),
    ]
    f_isl = load_font("Montserrat-Black", 24)
    for poly, name, center in islands:
        draw.polygon(poly, fill=(195, 160, 104, 210), outline=(92, 58, 28, 230))
        draw.line(poly + [poly[0]], fill=(92, 58, 28, 230), width=5)
        draw.text(center, name, font=f_isl, fill=(58, 32, 12, 255), anchor="mm")

    # Animated red dotted treasure route curving up to giant X!
    route = [
        (280, 1500), (410, 1410), (540, 1340), (675, 1255),
        (765, 1135), (710, 990), (605, 865), (540, 740),
    ]
    n_vis = max(1, int(progress * len(route)))
    for i in range(n_vis - 1):
        p0, p1 = route[i], route[i + 1]
        for k in range(4):
            u0 = k / 4.0
            u1 = (k + 0.55) / 4.0
            q0 = (p0[0] + (p1[0] - p0[0]) * u0, p0[1] + (p1[1] - p0[1]) * u0)
            q1 = (p0[0] + (p1[0] - p0[0]) * u1, p0[1] + (p1[1] - p0[1]) * u1)
            draw.line([q0, q1], fill=(195, 28, 28, 240), width=12)

    # Central circular medallion / giant burning X revealing Bielon's gold portrait!
    cx, cy = W // 2, 610
    med_r = 295
    if progress > 0.55:
        open_p = min(1.0, (progress - 0.55) / 0.35)
        r_now = int(med_r * open_p)
        if r_now > 24:
            # Circular crop of portrait (exact 2*r_now x 2*r_now!)
            sh, sw = portrait.shape[:2]
            diam = 2 * r_now
            sc = max(diam / sw, diam / sh)
            nw, nh = max(diam, int(math.ceil(sw * sc))), max(diam, int(math.ceil(sh * sc)))
            rs = cv2.resize(portrait, (nw, nh), interpolation=cv2.INTER_AREA)
            y0 = max(0, min(nh - diam, int((nh - diam) * 0.16)))
            x0 = max(0, (nw - diam) // 2)
            crop = rs[y0:y0 + diam, x0:x0 + diam]
            if crop.shape[0] != diam or crop.shape[1] != diam:
                crop = cv2.resize(crop, (diam, diam), interpolation=cv2.INTER_AREA)
            pil_c = Image.fromarray(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)).convert("RGBA")
            mask = Image.new("L", (diam, diam), 0)
            ImageDraw.Draw(mask).ellipse([0, 0, diam, diam], fill=255)
            img.paste(pil_c, (cx - r_now, cy - r_now), mask)
            draw.ellipse([cx - r_now, cy - r_now, cx + r_now, cy + r_now], outline=(255, 198, 45, 255), width=14)
            draw.ellipse([cx - r_now - 10, cy - r_now - 10, cx + r_now + 10, cy + r_now + 10], outline=(255, 95, 20, 220), width=6)
    else:
        # Giant pulsing red X marks the spot!
        xr = int(115 + 14 * math.sin(t * 9.0))
        draw.line([(cx - xr, cy - xr), (cx + xr, cy + xr)], fill=(205, 26, 26, 245), width=28)
        draw.line([(cx + xr, cy - xr), (cx - xr, cy + xr)], fill=(205, 26, 26, 245), width=28)
        draw.text((cx, cy + 175), "SKARB MISTRZA", font=load_font("Anton", 62), fill=(155, 24, 20, 255), anchor="mm")

    # Rotating Brass Compass Rose in bottom-right corner
    rx, ry = W - 210, H - 225
    cr = 126
    draw.ellipse([rx - cr, ry - cr, rx + cr, ry + cr], fill=(64, 42, 18, 225), outline=(245, 198, 72, 255), width=6)
    ang = math.sin(t * 2.1) * 0.45
    _draw_star(draw, rx, ry, 96, 26, (255, 212, 85, 255), (50, 28, 10, 255), 3, rot=ang - math.pi / 2)
    draw.text((rx, ry - 105), "N", font=load_font("Anton", 34), fill=(255, 245, 210, 255), anchor="mm")

    return _bgr_from_pil(img)


# =====================================================================
# 40. OSCAR AWARDS GOLD GALA (#40 GRAND FINALE — GOLDEN ENVELOPE!)
# =====================================================================
def render_oscar_envelope_reveal(t: float, open_p: float) -> np.ndarray:
    """Luxury Art-Deco Oscar Gold Stage with velvet curtain & opening golden winner envelope."""
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    yy, xx = np.mgrid[0:H, 0:W]
    rad = np.sqrt(((xx - W * 0.5) / 580.0) ** 2 + ((yy - H * 0.45) / 920.0) ** 2)
    g = np.clip(1.0 - rad * 0.78, 0.08, 1.0)
    bg[:, :, 2] = np.clip(82 * g, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip(58 * g, 0, 255).astype(np.uint8)
    bg[:, :, 0] = np.clip(18 * g, 0, 255).astype(np.uint8)

    img = _pil_from_bgr(bg)
    draw = ImageDraw.Draw(img, "RGBA")

    # Art-Deco sunburst golden lines
    for i in range(24):
        ang = i * (2 * math.pi / 24) + t * 0.12
        p1 = (W // 2, H // 2 - 80)
        p2 = (W // 2 + math.cos(ang) * 1300, H // 2 - 80 + math.sin(ang) * 1300)
        draw.line([p1, p2], fill=(255, 215, 95, 38), width=6)

    # Red velvet stage curtains on left & right parting
    curt_w = int(195 * (1.0 - open_p * 0.65))
    if curt_w > 12:
        draw.rectangle([0, 0, curt_w, H], fill=(118, 12, 24, 245))
        draw.rectangle([W - curt_w, 0, W, H], fill=(118, 12, 24, 245))
        draw.line([(curt_w, 0), (curt_w, H)], fill=(255, 212, 85, 230), width=6)
        draw.line([(W - curt_w, 0), (W - curt_w, H)], fill=(255, 212, 85, 230), width=6)

    # Header gala crest
    _text_with_outline(draw, (W // 2, 210), "GALA OSCARÓW MMA", load_font("Anton", 90),
                       (255, 224, 110, 255), (28, 16, 4, 255), 7, "mm")
    draw.text((W // 2, 292), "EDYCJA JUBILEUSZOWA  •  #40", font=load_font("Montserrat-Black", 34),
              fill=(255, 244, 200, 235), anchor="mm")

    # Golden envelope in center
    ex0, ey0, ex1, ey1 = 130, 820, W - 130, 1340
    ecx = W // 2

    # Winner card sliding UP out of envelope!
    card_lift = int(open_p * 370)
    cy0 = ey0 + 40 - card_lift
    cy1 = ey1 - 40 - card_lift
    draw.rounded_rectangle([ex0 + 44, cy0, ex1 - 44, cy1], radius=20,
                           fill=(252, 246, 226, 255), outline=(218, 170, 52, 255), width=8)
    draw.text((ecx, cy0 + 82), "I STATUETKĘ OTRZYMUJE...", font=load_font("Montserrat-Black", 30),
              fill=(135, 92, 18, 255), anchor="mm")
    _text_with_outline(draw, (ecx, cy0 + 188), "LUKAS BIELON", load_font("Anton", 88),
                       (28, 18, 8, 255), (255, 215, 85, 255), 5, "mm")
    draw.text((ecx, cy0 + 275), "NAJLEPSZY SHOWMAN & MISTRZ KLATKI", font=load_font("BarlowCondensed-Black", 38),
              fill=(165, 32, 32, 255), anchor="mm")

    # Envelope front pocket (covers lower part of card)
    draw.rounded_rectangle([ex0, ey0, ex1, ey1], radius=24, fill=(215, 164, 48, 255), outline=(255, 235, 145, 255), width=6)
    draw.polygon([(ex0, ey0), (ecx, ey0 + 245), (ex1, ey0), (ex1, ey1), (ex0, ey1)], fill=(195, 144, 34, 255))
    draw.line([(ex0, ey0), (ecx, ey0 + 245), (ex1, ey0)], fill=(255, 235, 150, 255), width=6)

    # Wax seal circle in center of envelope
    draw.ellipse([ecx - 64, ey0 + 182, ecx + 64, ey0 + 310], fill=(158, 18, 28, 255), outline=(255, 220, 100, 255), width=5)
    draw.text((ecx, ey0 + 246), "#40", font=load_font("Anton", 52), fill=(255, 228, 115, 255), anchor="mm")

    # Floating gold bokeh particles
    for i in range(28):
        bx = int((i * 157 + math.sin(t * 1.4 + i) * 60) % W)
        by = int((i * 223 + t * 130) % H)
        br = 6 + (i % 4) * 5
        draw.ellipse([bx - br, by - br, bx + br, by + br], fill=(255, 225, 110, 140))

    return _bgr_from_pil(img)


def overlay_oscar_gold_frame(frame: np.ndarray, t: float, badge_text: str = "OSCAR MMA #40",
                             headline: str = "ABSOLUTNA LEGENDA") -> np.ndarray:
    """Art-Deco golden Oscar stage frame with falling gold confetti & grand title ribbon."""
    img = _pil_from_bgr(frame)
    draw = ImageDraw.Draw(img, "RGBA")

    # Art-Deco double gold frame
    draw.rectangle([34, 34, W - 34, H - 34], outline=(255, 214, 88, 220), width=6)
    draw.rectangle([50, 50, W - 50, H - 50], outline=(255, 238, 165, 145), width=2)

    # Golden falling confetti ribbons
    for i in range(36):
        cx = int((i * 139 + math.sin(t * 2.5 + i * 0.9) * 55) % W)
        cy = int((i * 197 + t * (210 + (i % 5) * 45)) % H)
        cw = 12 + (i % 3) * 6
        ch = 20 + (i % 4) * 5
        col = (255, 224, 92, 220) if i % 2 == 0 else (255, 248, 200, 205)
        draw.rectangle([cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2], fill=col)

    # Top Oscar Crest pill
    draw.rounded_rectangle([W // 2 - 270, 74, W // 2 + 270, 152], radius=38,
                           fill=(22, 16, 8, 225), outline=(255, 215, 82, 255), width=4)
    _draw_star(draw, W // 2 - 220, 113, 18, 8, (255, 220, 82, 255))
    _draw_star(draw, W // 2 + 220, 113, 18, 8, (255, 220, 82, 255))
    draw.text((W // 2, 113), badge_text, font=load_font("Montserrat-Black", 30), fill=(255, 232, 130, 255), anchor="mm")

    # Bottom luxury gala nameplate
    draw.rounded_rectangle([74, H - 252, W - 74, H - 82], radius=24,
                           fill=(18, 12, 6, 232), outline=(255, 214, 82, 255), width=5)
    _text_with_outline(draw, (W // 2, H - 190), headline, load_font("Anton", 68),
                       (255, 228, 112, 255), (20, 12, 4, 255), 5, "mm")
    draw.text((W // 2, H - 118), "ŁUKASZ „LUKAS” BIELON  •  GALA MISTRZÓW  •  EDYCJA #40",
              font=load_font("Montserrat-Bold", 26), fill=(248, 240, 210, 235), anchor="mm")

    return _bgr_from_pil(img)
