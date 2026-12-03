"""Specialized VFX & UI Engines for Series 4 & 5 (Edits 21–30).

Ten completely original viral visual engines — all vector-drawn icons (stars,
hearts, crowns, stamps, radars) so zero missing-glyph boxes ever appear:
  21. Swipe Dating/Fight App UI ("MATCH W OKTAGONIE")
  22. Retro OS Overload -> Classic Blue Screen of Death (BSOD) -> Beast Reboot
  23. VIP Champion Passport Booklet + Slamming Ink Customs Stamps
  24. GTA Poster Cel-Shader + 5-Star Wanted HUD + "MISJA ZALICZONA!"
  25. 3D Falling & Developing Instant Polaroid Prints on Dark Desk
  26. FLIR Thermal Infrared Predator Heat-Cam + Temperature Scale HUD
  27. TikTok LIVE Broadcast UI (Viewer Counter, Scrolling Chat, Floating Hearts & Gifts)
  28. TV Weather Alert Studio ("HURAGAN BIELON" Spinning Storm Radar)
  29. Matrix Falling Green Digital Code Rain + Red Pill Break-Out
  30. Luxury Hall of Fame Museum Gallery (Ornate Gold Frames + Spotlights + Brass Plaques)
"""

from __future__ import annotations

import math
from functools import lru_cache
import cv2
import numpy as np
from PIL import Image, ImageDraw

from assets_prep import PhotoAsset
from typography import get_font, build_styled_text_sprite, _pil_rgba_to_bgra
from vfx_engine import (
    W, H, VIGNETTE, clamp, lerp, ease_out_expo, ease_out_cubic, ease_out_back,
    render_camera_frame, composite_rgba,
)


def _draw_star_poly(draw: ImageDraw.ImageDraw, cx: int, cy: int, r_out: int, r_in: int,
                    fill, outline=None) -> None:
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    draw.polygon(pts, fill=fill, outline=outline)


def _draw_heart(draw: ImageDraw.ImageDraw, cx: int, cy: int, size: int, fill) -> None:
    r = size // 3
    draw.ellipse((cx - size // 2, cy - size // 2, cx - size // 2 + r * 2, cy - size // 2 + r * 2), fill=fill)
    draw.ellipse((cx + size // 2 - r * 2, cy - size // 2, cx + size // 2, cy - size // 2 + r * 2), fill=fill)
    draw.polygon([
        (cx - size // 2 + 2, cy - size // 6),
        (cx + size // 2 - 2, cy - size // 6),
        (cx, cy + size // 2),
    ], fill=fill)


# ==============================================================================
# 21. SWIPE MATCH APP UI ("MATCH W OKTAGONIE")
# ==============================================================================

def render_swipe_card_stage(
    photo: PhotoAsset,
    local_t: float,
    dur: float,
    name_line: str,
    bio_line: str,
    swipe_dir: str,  # "left" | "super"
) -> np.ndarray:
    """Modern swipe-card app UI with animated tilted card swipe & NOPE / SUPER LIKE stamp."""
    # Sleek dark gradient app background
    bg = np.zeros((H, W, 3), dtype=np.uint8)
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    bg[:, :, 0] = np.clip(28 + yy * 16, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip(16 + yy * 10, 0, 255).astype(np.uint8)
    bg[:, :, 2] = np.clip(22 + yy * 34, 0, 255).astype(np.uint8)

    # Top app header + bottom action buttons
    im_ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    du = ImageDraw.Draw(im_ui)
    f_logo = get_font("anton", 66)
    lb = du.textbbox((0, 0), "FIGHTMATCH", font=f_logo)
    du.text((W // 2 - (lb[2] - lb[0]) // 2 - lb[0], 92 - lb[1]), "FIGHTMATCH", font=f_logo, fill=(255, 65, 105, 255))

    # Bottom circular action buttons (X, Star, Heart)
    btn_y = 1715
    for bx, br, bcol, kind in [
        (275, 72, (255, 72, 95, 255), "x"),
        (540, 82, (40, 195, 255, 255), "star"),
        (805, 72, (45, 225, 135, 255), "heart"),
    ]:
        du.ellipse((bx - br, btn_y - br, bx + br, btn_y + br), fill=(24, 26, 38, 245), outline=bcol, width=6)
        if kind == "x":
            du.line([(bx - 24, btn_y - 24), (bx + 24, btn_y + 24)], fill=bcol, width=10)
            du.line([(bx + 24, btn_y - 24), (bx - 24, btn_y + 24)], fill=bcol, width=10)
        elif kind == "star":
            _draw_star_poly(du, bx, btn_y, 38, 17, fill=bcol)
        else:
            _draw_heart(du, bx, btn_y + 2, 54, fill=bcol)
    out = composite_rgba(bg, _pil_rgba_to_bgra(im_ui), W * 0.5, H * 0.5)

    # Build the swipe card (920 x 1340)
    cw, ch = 920, 1340
    port = render_camera_frame(photo.img, zoom=1.15, focus=photo.focus["face"], out_w=cw, out_h=ch)
    # Dark bottom gradient for name/bio readability
    g = np.clip((np.linspace(0, 1, ch, dtype=np.float32) - 0.56) / 0.44, 0, 0.90)[:, None, None]
    port = (port.astype(np.float32) * (1.0 - g) + np.array([12.0, 12.0, 16.0]) * g).astype(np.uint8)

    card_pil = Image.fromarray(cv2.cvtColor(port, cv2.COLOR_BGR2RGB)).convert("RGBA")
    dc = ImageDraw.Draw(card_pil)
    dc.rounded_rectangle((6, 6, cw - 6, ch - 6), radius=34, outline=(255, 255, 255, 160), width=8)
    dc.text((48, ch - 235), name_line, font=get_font("anton", 76), fill=(255, 255, 255, 255))
    dc.text((48, ch - 132), bio_line, font=get_font("barlow_bold", 42), fill=(220, 226, 240, 245))
    # Green online dot
    dc.ellipse((48, ch - 68, 72, ch - 44), fill=(50, 235, 130, 255))
    dc.text((86, ch - 75), "AKTYWNY W KLATCE • 0 KM STĄD", font=get_font("mont_bold", 26), fill=(150, 255, 195, 255))

    # Swipe animation in last 38% of duration
    p_sw = clamp((local_t - dur * 0.58) / (dur * 0.42))
    shift_x, shift_y, ang = 0.0, 0.0, 0.0
    if p_sw > 0.0:
        if swipe_dir == "left":
            shift_x = -lerp(0, 950, p_sw * p_sw)
            ang = lerp(0, -18.0, p_sw)
            # Red NOPE stamp
            dc.rounded_rectangle((cw - 360, 75, cw - 45, 200), radius=16, outline=(255, 55, 75, 255), width=10)
            dc.text((cw - 325, 92), "NIE DZIŚ!", font=get_font("anton", 78), fill=(255, 55, 75, 255))
        else:
            shift_y = -lerp(0, 420, p_sw * p_sw)
            # Cyan SUPER LIKE stamp
            dc.rounded_rectangle((170, 560, cw - 170, 710), radius=20, fill=(10, 20, 45, 200), outline=(45, 215, 255, 255), width=10)
            dc.text((225, 588), "SUPER LIKE!", font=get_font("anton", 96), fill=(45, 215, 255, 255))

    card_bgra = _pil_rgba_to_bgra(card_pil)
    if abs(ang) > 0.2:
        M = cv2.getRotationMatrix2D((cw * 0.5, ch * 0.5), ang, 1.0)
        card_bgra = cv2.warpAffine(card_bgra, M, (cw, ch), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return composite_rgba(out, card_bgra, W * 0.5 + shift_x, 900 + shift_y)


# ==============================================================================
# 22. CLASSIC BLUE SCREEN OF DEATH (BSOD) -> BEAST MODE REBOOT
# ==============================================================================

def render_bsod_screen(t: float, progress: float) -> np.ndarray:
    """Authentic hilarious Windows Blue Screen of Death caused by BIELON.EXE overload!"""
    out = np.full((H, W, 3), (185, 92, 16), dtype=np.uint8)  # Iconic BSOD blue (BGR)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.text((86, 215), ":(", font=get_font("mont_bold", 240), fill=(255, 255, 255, 255))

    lines = [
        "Twój system MMA napotkał problem,",
        "z którym nie potrafi sobie poradzić.",
        "",
        "Wykryto przeciążenie charyzmą: 1000%",
        "Proces krytyczny: BIELON_BEAST.EXE",
    ]
    y = 560
    f_body = get_font("mont_bold", 42)
    for ln in lines:
        draw.text((86, y), ln, font=f_body, fill=(245, 248, 255, 250))
        y += 62

    pct = min(100, int(progress * 104))
    draw.text((86, 945), f"Restartowanie w trybie bestii: {pct}%", font=get_font("anton", 60), fill=(255, 232, 85, 255))
    # Progress bar
    draw.rounded_rectangle((86, 1045, W - 86, 1098), radius=12, outline=(255, 255, 255, 220), width=4)
    fw = int((W - 184) * (pct / 100.0))
    if fw > 6:
        draw.rounded_rectangle((92, 1051, 92 + fw, 1092), radius=8, fill=(255, 255, 255, 245))

    # Fake QR block + stop code
    draw.rectangle((86, 1215, 266, 1395), fill=(255, 255, 255, 255))
    rng = np.random.default_rng(404)
    for r in range(7):
        for c in range(7):
            if rng.random() > 0.42:
                draw.rectangle((100 + c * 22, 1229 + r * 22, 120 + c * 22, 1249 + r * 22), fill=(16, 92, 185, 255))
    draw.text((298, 1230), "KOD ZATRZYMANIA:", font=get_font("mont_bold", 30), fill=(220, 235, 255, 240))
    draw.text((298, 1278), "BIELON_TOO_STRONG_ERROR", font=get_font("barlow_black", 46), fill=(255, 255, 255, 255))
    draw.text((298, 1344), "RYWAL_NOT_FOUND_404", font=get_font("mont_bold", 30), fill=(255, 224, 95, 255))

    out = composite_rgba(out, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)
    # Glitch flicker right before reboot explodes!
    if progress > 0.85 and int(t * 24) % 2 == 0:
        out = np.roll(out, 28, axis=1)
    return out


# ==============================================================================
# 23. VIP CHAMPION PASSPORT BOOKLET + SLAMMING INK STAMPS
# ==============================================================================

def render_passport_page(
    photo: PhotoAsset,
    local_t: float,
    stamp_text: str,
    visa_zone: str,
    stamp_color_rgb: tuple[int, int, int] = (210, 26, 42),
) -> np.ndarray:
    """Open luxury gold-accented Champion Passport with biometric photo & slamming ink stamp!"""
    # Cream security-pattern passport background
    im = Image.new("RGB", (W, H), (235, 228, 212))
    draw = ImageDraw.Draw(im)
    # Guilloche subtle concentric ellipses for official passport authenticity
    for r in range(120, 880, 46):
        draw.ellipse((W // 2 - r, H // 2 - int(r * 1.3), W // 2 + r, H // 2 + int(r * 1.3)),
                     outline=(214, 206, 190), width=2)

    # Navy/gold passport header banner
    draw.rectangle((42, 62, W - 42, 232), fill=(20, 32, 62))
    draw.rectangle((42, 62, W - 42, 232), outline=(218, 178, 66), width=8)
    f_hdr = get_font("anton", 86)
    hb = draw.textbbox((0, 0), "PASZPORT MISTRZA", font=f_hdr)
    draw.text((W // 2 - (hb[2] - hb[0]) // 2 - hb[0], 96 - hb[1]), "PASZPORT MISTRZA", font=f_hdr, fill=(242, 204, 88))

    # Top passport data section (left photo + right fields)
    draw.rectangle((56, 268, W - 56, 945), fill=(246, 241, 228), outline=(45, 58, 92), width=4)
    f_k = get_font("mont_bold", 24)
    f_v = get_font("barlow_black", 44)
    fields = [
        ("NAZWISKO / SURNAME", "BIELON"),
        ("IMIĘ / GIVEN NAME", "LUKAS"),
        ("STATUS / RANK", "KRÓL KLATKI"),
        ("STREFA / ZONE", visa_zone),
        ("WAŻNOŚĆ / EXPIRY", "BEZ LIMITU"),
    ]
    fy = 296
    for k, v in fields:
        draw.text((495, fy), k, font=f_k, fill=(105, 112, 128))
        draw.text((495, fy + 28), v, font=f_v, fill=(22, 32, 56))
        fy += 124

    # Machine-readable passport zone (MRZ) at bottom
    draw.rectangle((56, 1650, W - 56, 1835), fill=(246, 241, 228), outline=(45, 58, 92), width=3)
    f_mrz = get_font("mont_bold", 32)
    draw.text((84, 1682), "P<POLBIELON<<LUKAS<<<<<<<<<<<<<<<<<<", font=f_mrz, fill=(26, 30, 42))
    draw.text((84, 1748), "999999999POL2612039M9912319<<<<<<01", font=f_mrz, fill=(26, 30, 42))

    # Lower visa stamp area
    draw.rectangle((56, 978, W - 56, 1618), fill=(242, 236, 222), outline=(145, 138, 122), width=3)
    draw.text((86, 1002), "WIZY I PIECZĘCIE GALI / ARENA VISAS", font=get_font("mont_bold", 26), fill=(115, 108, 96))

    bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
    # Paste biometric portrait on left
    port = render_camera_frame(photo.img, zoom=1.18, focus=photo.focus["face"], out_w=395, out_h=595)
    bgr[310:310 + 595, 80:80 + 395] = port
    cv2.rectangle(bgr, (80, 310), (80 + 395, 310 + 595), (26, 38, 68), 5)

    # Heavy animated customs stamp slamming onto the Visa page!
    if local_t > 0.35:
        sp = clamp((local_t - 0.35) / 0.25)
        sc = lerp(2.3, 1.0, ease_out_expo(sp))
        st_im = Image.new("RGBA", (780, 320), (0, 0, 0, 0))
        ds = ImageDraw.Draw(st_im)
        col = (*stamp_color_rgb, 232)
        ds.rounded_rectangle((18, 18, 762, 302), radius=28, outline=col, width=14)
        ds.rounded_rectangle((36, 36, 744, 284), radius=18, outline=col, width=5)
        f_st = get_font("anton", 96)
        sb = ds.textbbox((0, 0), stamp_text, font=f_st)
        ds.text((390 - (sb[2] - sb[0]) // 2 - sb[0], 98 - sb[1]), stamp_text, font=f_st, fill=col)
        ds.text((238, 224), "PRIME MMA • 03.12.2026", font=get_font("mont_bold", 26), fill=col)
        st_bgra = _pil_rgba_to_bgra(st_im)
        M = cv2.getRotationMatrix2D((390, 160), -11.0, sc)
        st_bgra = cv2.warpAffine(st_bgra, M, (780, 320), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        bgr = composite_rgba(bgr, st_bgra, W * 0.5, 1300)

    return bgr


# ==============================================================================
# 24. GTA POSTER CEL-SHADE + 5-STAR WANTED HUD + "MISJA ZALICZONA!"
# ==============================================================================

def apply_gta_look(frame: np.ndarray, stars_lit: int, cash: int) -> np.ndarray:
    """Rich Grand Theft Auto loading-screen painterly illustration + top-right 5-star HUD."""
    # Warm stylized bilateral illustration + subtle ink contours
    small = cv2.resize(frame, (540, 960), interpolation=cv2.INTER_AREA)
    paint = cv2.bilateralFilter(small, 7, 65, 65)
    paint = cv2.resize(paint, (W, H), interpolation=cv2.INTER_LINEAR)
    # Warm Sunset Vice/Los Santos grade
    f = paint.astype(np.float32)
    f = (f - 122.0) * 1.18 + 124.0
    f[:, :, 2] *= 1.10
    f[:, :, 1] *= 1.03
    f[:, :, 0] *= 0.90
    out = np.clip(f * VIGNETTE, 0, 255).astype(np.uint8)

    # Crisp dark comic poster border
    cv2.rectangle(out, (20, 20), (W - 20, H - 20), (14, 14, 18), 18)

    # Classic GTA Top-Right HUD: Green Cash + 5 Wanted Stars!
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    cash_str = f"${cash:,}".replace(",", " ")
    f_cash = get_font("anton", 76)
    cb = draw.textbbox((0, 0), cash_str, font=f_cash)
    cx_r = W - 64 - (cb[2] - cb[0]) - cb[0]
    draw.text((cx_r + 4, 72 - cb[1]), cash_str, font=f_cash, fill=(0, 0, 0, 210))
    draw.text((cx_r, 68 - cb[1]), cash_str, font=f_cash, fill=(92, 214, 108, 255))

    for i in range(5):
        sx = W - 92 - (4 - i) * 74
        sy = 205
        lit = i < stars_lit
        _draw_star_poly(draw, sx, sy, 32, 14,
                        fill=(255, 218, 52, 255) if lit else (30, 32, 42, 170),
                        outline=(0, 0, 0, 220))
    return composite_rgba(out, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)


# ==============================================================================
# 25. 3D FALLING & DEVELOPING INSTANT POLAROID PRINTS
# ==============================================================================

def _build_polaroid_card(photo: PhotoAsset, caption: str, develop: float) -> np.ndarray:
    """Single crisp white-bordered Polaroid print developing from dark film -> vivid color."""
    pw, ph = 640, 780
    card = np.full((ph, pw, 4), (242, 245, 248, 255), dtype=np.uint8)  # warm white paper BGRA
    port = render_camera_frame(photo.img, zoom=1.16, focus=photo.focus["face"], out_w=568, out_h=568)
    # Developing chemical exposure ramp (dark cool tint -> full vibrant print!)
    dev = clamp(develop)
    port_f = port.astype(np.float32) * lerp(0.18, 1.0, dev)
    port = np.clip(port_f, 0, 255).astype(np.uint8)
    card[36:36 + 568, 36:36 + 568, :3] = port
    card[36:36 + 568, 36:36 + 568, 3] = 255

    # Subtle paper shadow border + handwritten caption on bottom margin
    im_t = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
    dt = ImageDraw.Draw(im_t)
    dt.rectangle((0, 0, pw - 1, ph - 1), outline=(195, 190, 182, 255), width=6)
    f_cap = get_font("barlow_italic", 50)
    bb = dt.textbbox((0, 0), caption, font=f_cap)
    dt.text((pw // 2 - (bb[2] - bb[0]) // 2 - bb[0], 662 - bb[1]), caption, font=f_cap, fill=(28, 30, 38, 255))
    return composite_rgba(card[:, :, :3], _pil_rgba_to_bgra(im_t), pw * 0.5, ph * 0.5)


def render_polaroid_desk(
    photos: dict[int, PhotoAsset],
    t: float,
    drops: list[tuple[float, int, str, float, float, float]],
) -> np.ndarray:
    """Dark warm wooden studio desk where instant Polaroids drop, bounce & develop!"""
    # Rich dark warm studio desk surface with soft overhead spotlight
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    spot = np.exp(-((xx - W * 0.5) ** 2 + (yy - H * 0.48) ** 2) / (2.0 * 620.0 ** 2))
    out = np.zeros((H, W, 3), dtype=np.float32)
    out[:, :, 0] = 18.0 + spot * 28.0
    out[:, :, 1] = 22.0 + spot * 36.0
    out[:, :, 2] = 28.0 + spot * 48.0
    out = np.clip(out, 0, 255).astype(np.uint8)

    for drop_t, pid, cap, cx, cy, tilt in drops:
        if t < drop_t:
            continue
        lt = t - drop_t
        p = clamp(lt / 0.55)
        sc = lerp(1.85, 1.0, ease_out_expo(p))
        dev = clamp((lt - 0.15) / 1.1)
        card_bgr = _build_polaroid_card(photos[pid], cap, dev)
        ph, pw = card_bgr.shape[:2]
        # Add solid alpha channel + drop shadow canvas
        pad = 90
        canvas = np.zeros((ph + pad * 2, pw + pad * 2, 4), dtype=np.uint8)
        # Soft dark drop shadow
        cv2.rectangle(canvas, (pad + 14, pad + 20), (pad + pw + 14, pad + ph + 20), (0, 0, 0, 145), -1)
        canvas[:, :, 3] = cv2.GaussianBlur(canvas[:, :, 3], (31, 31), 0)
        canvas[pad:pad + ph, pad:pad + pw, :3] = card_bgr
        canvas[pad:pad + ph, pad:pad + pw, 3] = 255
        ch_c, cw_c = canvas.shape[:2]
        M = cv2.getRotationMatrix2D((cw_c * 0.5, ch_c * 0.5), tilt + lerp(16.0, 0.0, ease_out_cubic(p)), sc)
        rot = cv2.warpAffine(canvas, M, (cw_c, ch_c), borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        out = composite_rgba(out, rot, cx, cy)
    return out


# ==============================================================================
# 26. FLIR THERMAL INFRARED PREDATOR HEAT-CAM
# ==============================================================================

def apply_thermal_predator(frame: np.ndarray, t: float, temp_c: float, label: str) -> np.ndarray:
    """FLIR Infrared Thermal Vision + temperature scale bar + heat-lock crosshair."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    therm = cv2.applyColorMap(gray, cv2.COLORMAP_INFERNO)
    # Subtle scanlines
    therm[::4, :, :] = (therm[::4, :, :].astype(np.float32) * 0.88).astype(np.uint8)

    # Right-edge FLIR temperature color bar
    bar_h = 560
    grad = np.linspace(255, 0, bar_h, dtype=np.uint8)[:, None]
    bar = cv2.applyColorMap(np.repeat(grad, 34, axis=1), cv2.COLORMAP_INFERNO)
    bx, by = W - 82, 540
    therm[by:by + bar_h, bx:bx + 34] = bar
    cv2.rectangle(therm, (bx, by), (bx + 34, by + bar_h), (255, 255, 255), 3)

    # Center Predator triangle/crosshair lock
    cx, cy = W // 2, 760
    cv2.circle(therm, (cx, cy), 128, (255, 255, 255), 3, cv2.LINE_AA)
    cv2.line(therm, (cx - 175, cy), (cx - 105, cy), (255, 255, 255), 3)
    cv2.line(therm, (cx + 105, cy), (cx + 175, cy), (255, 255, 255), 3)
    cv2.line(therm, (cx, cy - 175), (cx, cy - 105), (255, 255, 255), 3)
    cv2.line(therm, (cx, cy + 105), (cx, cy + 175), (255, 255, 255), 3)

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle((48, 86, 460, 166), fill=(0, 0, 0, 175), outline=(255, 195, 45, 255), width=3)
    draw.text((68, 102), f"FLIR CAM • {temp_c:05.1f} C", font=get_font("barlow_black", 46), fill=(255, 215, 65, 255))
    draw.text((bx - 76, by - 40), "999 C", font=get_font("mont_bold", 26), fill=(255, 235, 120, 255))
    draw.text((bx - 64, by + bar_h + 10), "20 C", font=get_font("mont_bold", 26), fill=(160, 190, 255, 255))
    draw.rectangle((48, 178, 590, 236), fill=(215, 24, 38, 210))
    draw.text((66, 186), label, font=get_font("barlow_black", 36), fill=(255, 255, 255, 255))
    return composite_rgba(therm, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)


# ==============================================================================
# 27. TIKTOK LIVE BROADCAST UI + FLYING HEARTS + GIFT BANNERS
# ==============================================================================

_RNG_HRT = np.random.default_rng(100)
N_HRTS = 26
HRTS = np.column_stack([
    _RNG_HRT.uniform(W - 185, W - 45, N_HRTS),
    _RNG_HRT.uniform(0, 780, N_HRTS),
    _RNG_HRT.uniform(220, 480, N_HRTS),
    _RNG_HRT.uniform(34, 62, N_HRTS),
    _RNG_HRT.integers(0, 4, N_HRTS),
])


def apply_tiktok_live_ui(
    frame: np.ndarray,
    t: float,
    viewers_k: float,
    gift_banner: tuple[str, str, str] | None,  # (sender, gift_name, multiplier)
    chat_lines: list[tuple[str, str]],
) -> np.ndarray:
    """Authentic TikTok LIVE overlay with viewer pill, gift combo banner, chat & floating hearts."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Top-left host pill + LIVE badge
    draw.rounded_rectangle((36, 74, 495, 166), radius=46, fill=(10, 12, 18, 175))
    draw.ellipse((48, 84, 128, 164), fill=(238, 29, 82, 255), outline=(255, 255, 255, 240), width=4)
    draw.text((71, 95), "LB", font=get_font("anton", 48), fill=(255, 255, 255, 255))
    draw.text((146, 86), "lukas.bielon", font=get_font("barlow_black", 38), fill=(255, 255, 255, 255))
    draw.text((146, 128), "999.9K POLUBIEŃ", font=get_font("mont_bold", 22), fill=(255, 212, 80, 255))

    # Top-right LIVE + viewer counter
    draw.rounded_rectangle((W - 350, 82, W - 210, 152), radius=16, fill=(238, 29, 82, 255))
    draw.text((W - 325, 92), "LIVE", font=get_font("anton", 44), fill=(255, 255, 255, 255))
    draw.rounded_rectangle((W - 196, 82, W - 36, 152), radius=16, fill=(10, 12, 18, 185))
    draw.text((W - 178, 96), f"{viewers_k:.1f}K", font=get_font("barlow_black", 40), fill=(255, 255, 255, 255))

    # Flying Gift Combo Banner!
    if gift_banner:
        sender, gname, mult = gift_banner
        draw.rounded_rectangle((36, 1080, 845, 1215), radius=66, fill=(16, 12, 28, 215),
                               outline=(255, 208, 48, 255), width=5)
        # Golden gift star icon
        draw.ellipse((54, 1096, 158, 1200), fill=(255, 195, 35, 255))
        _draw_star_poly(draw, 106, 1148, 36, 16, fill=(220, 24, 48, 255))
        draw.text((178, 1100), sender, font=get_font("mont_bold", 28), fill=(255, 224, 90, 255))
        draw.text((178, 1138), f"wysłał: {gname}", font=get_font("barlow_black", 40), fill=(255, 255, 255, 255))
        draw.text((662, 1102), mult, font=get_font("anton", 76), fill=(255, 215, 45, 255))

    # Live scrolling fan comments bottom-left
    cy = 1280
    f_u = get_font("mont_bold", 26)
    f_m = get_font("barlow_bold", 34)
    for user, msg in chat_lines:
        draw.rounded_rectangle((36, cy, 780, cy + 72), radius=24, fill=(10, 12, 18, 165))
        draw.text((56, cy + 16), f"{user}:", font=f_u, fill=(95, 232, 255, 255))
        uw = draw.textbbox((0, 0), f"{user}: ", font=f_u)[2]
        draw.text((62 + uw, cy + 12), msg, font=f_m, fill=(255, 255, 255, 250))
        cy += 84

    # Floating colorful hearts rising on bottom-right!
    h_cols = [(255, 45, 95, 235), (255, 195, 40, 235), (50, 225, 255, 235), (255, 95, 215, 235)]
    for i in range(N_HRTS):
        hx, hy0, spd, sz, ci = HRTS[i]
        y_pos = 1810 - int((hy0 + t * spd) % 740)
        x_wob = int(hx + math.sin(t * 4.5 + i) * 26.0)
        _draw_heart(draw, x_wob, y_pos, int(sz), fill=h_cols[int(ci)])

    return composite_rgba(frame, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)


# ==============================================================================
# 28. TV WEATHER ALERT STUDIO ("HURAGAN BIELON")
# ==============================================================================

def apply_weather_storm_hud(frame: np.ndarray, t: float, wind_kmh: int, alert_line: str) -> np.ndarray:
    """Dramatic Storm-Blue TV Weather Alert overlay with spinning radar sweep & Category 5 gauge."""
    # Electric storm blue-slate grade
    f = frame.astype(np.float32)
    f[:, :, 0] *= 1.18
    f[:, :, 1] *= 1.02
    f[:, :, 2] *= 0.90
    out = np.clip(f * VIGNETTE, 0, 255).astype(np.uint8)

    # Diagonal rain streaks!
    rng = np.random.default_rng(int(t * 30))
    for _ in range(95):
        rx = int(rng.integers(0, W))
        ry = int(rng.integers(0, H))
        cv2.line(out, (rx, ry), (rx - 22, ry + 78), (220, 235, 255), 2, cv2.LINE_AA)

    # Spinning Weather Radar widget top-right!
    rcx, rcy, rr = W - 165, 265, 120
    cv2.circle(out, (rcx, rcy), rr, (18, 32, 22), -1, cv2.LINE_AA)
    for r_ring in (40, 80, 120):
        cv2.circle(out, (rcx, rcy), r_ring, (75, 225, 120), 2, cv2.LINE_AA)
    ang = t * 4.5
    cv2.line(out, (rcx, rcy), (int(rcx + math.cos(ang) * rr), int(rcy + math.sin(ang) * rr)), (80, 255, 140), 5, cv2.LINE_AA)
    # Red storm core blip pulsing in center
    cv2.circle(out, (rcx, rcy), int(26 + 10 * abs(math.sin(t * 6.0))), (40, 45, 255), -1, cv2.LINE_AA)

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    # Top breaking weather alert bar
    draw.rectangle((0, 56, W, 134), fill=(220, 22, 34, 245))
    draw.text((46, 68), "ALERT POGODOWY RCB • KATEGORIA 5", font=get_font("anton", 54), fill=(255, 255, 255, 255))

    # Wind speed gauge pill top-left
    draw.rounded_rectangle((36, 165, 480, 318), radius=20, fill=(10, 16, 30, 215), outline=(65, 205, 255, 255), width=4)
    draw.text((60, 178), "SIŁA UDERZENIA WIATRU", font=get_font("mont_bold", 24), fill=(120, 225, 255, 255))
    draw.text((60, 214), f"{wind_kmh} KM/H", font=get_font("anton", 82), fill=(255, 220, 55, 255))

    # Bottom TV lower-third weather banner
    draw.rectangle((0, 1635, W, 1785), fill=(10, 14, 28, 232))
    draw.rectangle((0, 1635, W, 1647), fill=(255, 208, 40, 255))
    ab = draw.textbbox((0, 0), alert_line, font=get_font("anton", 66))
    draw.text((W // 2 - (ab[2] - ab[0]) // 2 - ab[0], 1675 - ab[1]), alert_line, font=get_font("anton", 66), fill=(255, 255, 255, 255))
    return composite_rgba(out, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)


# ==============================================================================
# 29. MATRIX FALLING GREEN CODE RAIN + SILHOUETTE EMERGENCE
# ==============================================================================

_RNG_MX = np.random.default_rng(1999)
N_MX = 44
MX_COLS = np.column_stack([
    np.linspace(14, W - 14, N_MX),
    _RNG_MX.uniform(0, H, N_MX),
    _RNG_MX.uniform(360, 880, N_MX),
    _RNG_MX.uniform(220, 560, N_MX),
])


def apply_matrix_code(frame: np.ndarray, t: float, mix_color: float = 0.0) -> np.ndarray:
    """Transforms portrait into glowing Matrix green code vision, optionally breaking into full color."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
    mat = np.zeros_like(frame, dtype=np.float32)
    mat[:, :, 0] = gray * 0.16
    mat[:, :, 1] = np.clip(gray * 1.18 + 10.0, 0, 255)
    mat[:, :, 2] = gray * 0.14
    mat = np.clip(mat * VIGNETTE, 0, 255).astype(np.uint8)

    # Cascading digital code streaks + glowing green/white leading glyphs
    rain = np.zeros_like(mat)
    for i in range(N_MX):
        x, y0, spd, length = MX_COLS[i]
        yh = int((y0 + t * spd) % (H + length))
        yt = max(0, yh - int(length))
        cv2.line(rain, (int(x), yt), (int(x), min(H - 1, yh)), (25, 195, 55), 3)
        # Dotted code blocks along column
        for yy_b in range(yt, min(H - 12, yh), 26):
            cv2.rectangle(rain, (int(x) - 5, yy_b), (int(x) + 5, yy_b + 12), (45, 235, 85), -1)
        if 0 <= yh < H:
            cv2.circle(rain, (int(x), yh), 7, (220, 255, 225), -1)
    mat = cv2.addWeighted(mat, 1.0, rain, 0.58, 0.0)

    if mix_color > 0.0:
        return cv2.addWeighted(mat, 1.0 - mix_color, frame, mix_color, 0.0)
    return mat


# ==============================================================================
# 30. LUXURY HALL OF FAME 3D MUSEUM GALLERY (ORNATE GOLD FRAMES)
# ==============================================================================

def render_museum_frame(
    photo: PhotoAsset,
    t: float,
    local_t: float,
    dur: float,
    artwork_title: str,
    artwork_sub: str,
) -> np.ndarray:
    """Dark velvet luxury Hall of Fame gallery with spotlight, ornate gold frame & brass plaque."""
    # Deep burgundy/charcoal museum wall with warm overhead gallery cone spotlight!
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = (xx - W * 0.5) / (360.0 + yy * 0.24)
    cone = np.exp(-0.5 * dx * dx) * np.clip(1.15 - yy / 2100.0, 0.2, 1.0)
    wall = np.zeros((H, W, 3), dtype=np.float32)
    wall[:, :, 0] = 14.0 + cone * 28.0
    wall[:, :, 1] = 15.0 + cone * 36.0
    wall[:, :, 2] = 22.0 + cone * 52.0
    out = np.clip(wall, 0, 255).astype(np.uint8)

    # Ornate multi-tier gold museum picture frame (820 x 1040)
    p = clamp(local_t / dur)
    zoom_in = lerp(1.04, 1.24, p)
    fx0, fy0, fw, fh = 130, 290, 820, 1020
    # Soft drop shadow on museum wall
    cv2.rectangle(out, (fx0 + 22, fy0 + 28), (fx0 + fw + 22, fy0 + fh + 28), (6, 6, 8), -1)
    # Outer ornate antique gold molding
    cv2.rectangle(out, (fx0 - 38, fy0 - 38), (fx0 + fw + 38, fy0 + fh + 38), (42, 168, 224), -1)
    cv2.rectangle(out, (fx0 - 24, fy0 - 24), (fx0 + fw + 24, fy0 + fh + 24), (24, 108, 152), 10)
    cv2.rectangle(out, (fx0 - 10, fy0 - 10), (fx0 + fw + 10, fy0 + fh + 10), (75, 220, 255), 8)

    # Masterpiece portrait inside the golden frame!
    port = render_camera_frame(photo.img, zoom=zoom_in, focus=photo.focus["face"], out_w=fw, out_h=fh)
    # Warm golden museum lighting sheen
    pf = port.astype(np.float32)
    pf[:, :, 2] *= 1.06
    pf[:, :, 1] *= 1.02
    out[fy0:fy0 + fh, fx0:fx0 + fw] = np.clip(pf, 0, 255).astype(np.uint8)

    # Engraved Brass Museum Plaque underneath the frame!
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    px0, py0, px1, py1 = 165, 1415, W - 165, 1620
    draw.rounded_rectangle((px0, py0, px1, py1), radius=14, fill=(32, 24, 12, 245), outline=(232, 192, 72, 255), width=6)
    # Brass corner rivets
    for rx, ry in [(px0 + 22, py0 + 22), (px1 - 22, py0 + 22), (px0 + 22, py1 - 22), (px1 - 22, py1 - 22)]:
        draw.ellipse((rx - 7, ry - 7, rx + 7, ry + 7), fill=(245, 212, 95, 255))

    f_pt = get_font("anton", 66)
    tb = draw.textbbox((0, 0), artwork_title, font=f_pt)
    draw.text((W // 2 - (tb[2] - tb[0]) // 2 - tb[0], py0 + 36 - tb[1]), artwork_title, font=f_pt, fill=(255, 224, 112, 255))
    f_ps = get_font("mont_bold", 30)
    sb = draw.textbbox((0, 0), artwork_sub, font=f_ps)
    draw.text((W // 2 - (sb[2] - sb[0]) // 2 - sb[0], py0 + 132 - sb[1]), artwork_sub, font=f_ps, fill=(235, 228, 210, 245))

    # Top gallery title ribbon
    top_t = "HALL OF FAME • GALERIA LEGENDY"
    f_top = get_font("barlow_black", 44)
    gb = draw.textbbox((0, 0), top_t, font=f_top)
    draw.text((W // 2 - (gb[2] - gb[0]) // 2 - gb[0], 130 - gb[1]), top_t, font=f_top, fill=(245, 208, 95, 245))

    return composite_rgba(out, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)
