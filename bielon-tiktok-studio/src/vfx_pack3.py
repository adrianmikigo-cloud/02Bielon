"""Specialized VFX & UI Engines for Series 3 / EXTRA Pack 2 (Edits 16–20).

Five completely original viral short-form mechanics:
  16. FIFA/UFC 99 OVR Holographic Pack Opening & Walkout Card
  17. Netflix-style Original Series UI + Documentary Trailer Chrome
  18. 4-Channel Arena Security CCTV Monitor Grid + Bodycam Tracking HUD
  19. Spinning 3-Reel Vegas Casino Slot Machine + Golden Coin Fountain
  20. Spinning Breaking-News Front Page Newspaper Coming Alive into Full Color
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


# ==============================================================================
# 16. FIFA / UFC 99 OVR HOLOGRAPHIC COLLECTOR CARD & PACK OPENING
# ==============================================================================

def render_pack_opening_stage(t: float, progress: float) -> np.ndarray:
    """Dramatic glowing gold/crimson booster pack shaking & splitting open with light beams."""
    # Deep radial stadium burst background
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W * 0.5, H * 0.48
    dx, dy = xx - cx, yy - cy
    dist = np.sqrt(dx * dx + dy * dy) / 1100.0
    ang = np.arctan2(dy, dx)
    rays = 0.5 + 0.5 * np.sin(ang * 14.0 + t * 3.8)
    glow = np.exp(-dist * 1.8) * (0.55 + 0.45 * rays) * (0.55 + 0.75 * progress)

    frame = np.zeros((H, W, 3), dtype=np.float32)
    frame[:, :, 0] = 22.0 + glow * 75.0    # B
    frame[:, :, 1] = 16.0 + glow * 195.0   # G
    frame[:, :, 2] = 32.0 + glow * 255.0   # R (rich gold/crimson energy)
    out = np.clip(frame, 0, 255).astype(np.uint8)

    # Metallic booster pack in center, vibrating faster as progress -> 1
    shake = int(18.0 * (progress ** 2) * math.sin(t * 75.0))
    pw, ph = 520, 790
    x0 = W // 2 - pw // 2 + shake
    y0 = H // 2 - ph // 2 - 40
    scale = 1.0 + 0.14 * (progress ** 2)

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    hw, hh = int(pw * scale * 0.5), int(ph * scale * 0.5)
    px0, py0 = W // 2 + shake - hw, H // 2 - 40 - hh
    px1, py1 = W // 2 + shake + hw, H // 2 - 40 + hh

    # Outer golden aura
    draw.rounded_rectangle((px0 - 14, py0 - 14, px1 + 14, py1 + 14), radius=34,
                           fill=(255, 195, 35, int(90 + 130 * progress)))
    # Pack body
    draw.rounded_rectangle((px0, py0, px1, py1), radius=26,
                           fill=(18, 20, 32, 255), outline=(255, 212, 65, 255), width=8)
    # Crimson diagonal accent bands
    draw.polygon([(px0 + 12, py0 + 170), (px1 - 12, py0 + 80), (px1 - 12, py0 + 200), (px0 + 12, py0 + 290)],
                 fill=(220, 24, 48, 235))
    draw.polygon([(px0 + 12, py1 - 210), (px1 - 12, py1 - 300), (px1 - 12, py1 - 220), (px0 + 12, py1 - 130)],
                 fill=(255, 204, 40, 210))

    f_big = get_font("anton", 108)
    f_sub = get_font("barlow_black", 48)
    f_ovr = get_font("anton", 140)
    for txt, fnt, yy_t, col in [
        ("LEGEND PACK", f_sub, py0 + 46, (255, 218, 80, 255)),
        ("BIELON", f_big, py0 + 305, (255, 255, 255, 255)),
        ("99+", f_ovr, py0 + 435, (255, 215, 50, 255)),
        ("PRIME MMA • ICON", f_sub, py1 - 102, (245, 245, 255, 240)),
    ]:
        bb = draw.textbbox((0, 0), txt, font=fnt)
        tw = bb[2] - bb[0]
        draw.text((W // 2 + shake - tw // 2 - bb[0], yy_t - bb[1]), txt, font=fnt, fill=col)

    # Energy cracks bursting across pack in final 35%
    if progress > 0.55:
        cp = clamp((progress - 0.55) / 0.45)
        for angle_d in (-35, 18, 65, 145, 215, -110):
            rad = math.radians(angle_d)
            ex = int(W // 2 + math.cos(rad) * 460 * cp)
            ey = int(H // 2 - 40 + math.sin(rad) * 460 * cp)
            draw.line([(W // 2, H // 2 - 40), (ex, ey)], fill=(255, 245, 180, 255), width=int(6 + 10 * cp))

    out = composite_rgba(out, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)
    # White explosion right at pack pop
    if progress > 0.85:
        fp = clamp((progress - 0.85) / 0.15)
        out = np.clip(out.astype(np.float32) + fp * 215.0, 0, 255).astype(np.uint8)
    return out


def render_ultimate_card_frame(
    photo: PhotoAsset,
    t: float,
    local_t: float,
    ovr: int,
    tier_label: str,
    tier_theme: str,  # "gold" | "diamond" | "icon"
    stats: list[tuple[str, int]],
    bottom_caption: str,
) -> np.ndarray:
    """Renders a 3D tilting holographic FIFA/UFC Ultimate Card with live foil shimmer & ticking stats."""
    # Rich blurred stadium backdrop tinted by tier
    bg = render_camera_frame(photo.img, zoom=1.24 + 0.03 * math.sin(t * 2.5), focus=photo.focus["face"])
    bg = cv2.GaussianBlur(bg, (39, 39), 0).astype(np.float32) * 0.38
    if tier_theme == "diamond":
        bg[:, :, 0] += 48.0
        bg[:, :, 1] += 28.0
    elif tier_theme == "icon":
        bg[:, :, 2] += 46.0
        bg[:, :, 1] += 30.0
    else:
        bg[:, :, 2] += 35.0
        bg[:, :, 1] += 24.0
    out = np.clip(bg * VIGNETTE, 0, 255).astype(np.uint8)

    # Radial spotlight rays behind card
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.arctan2(yy - H * 0.45, xx - W * 0.5)
    dist = np.sqrt((xx - W * 0.5) ** 2 + (yy - H * 0.45) ** 2) / 920.0
    rays = np.exp(-dist * 1.6) * (0.5 + 0.5 * np.sin(ang * 12.0 - t * 2.2))
    ray_col = (255, 225, 90) if tier_theme == "diamond" else ((80, 200, 255) if tier_theme == "gold" else (70, 195, 255))
    out_f = out.astype(np.float32)
    for c in range(3):
        out_f[:, :, c] += rays * ray_col[c] * 0.34
    out = np.clip(out_f, 0, 255).astype(np.uint8)

    # Card canvas (820 x 1220) with shield crest silhouette
    cw, ch = 820, 1220
    card = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    draw = ImageDraw.Draw(card)

    # Shield polygon shape (iconic Ultimate Team silhouette!)
    pts = [
        (75, 42), (cw // 2, 12), (cw - 75, 42),
        (cw - 24, 155), (cw - 24, ch - 190),
        (cw // 2, ch - 18), (24, ch - 190), (24, 155),
    ]
    if tier_theme == "diamond":
        fill_c, rim_c, acc_c, text_c = (18, 28, 62, 250), (95, 232, 255, 255), (255, 215, 65, 255), (255, 255, 255, 255)
    elif tier_theme == "icon":
        fill_c, rim_c, acc_c, text_c = (28, 20, 14, 252), (255, 212, 72, 255), (245, 42, 58, 255), (255, 245, 210, 255)
    else:
        fill_c, rim_c, acc_c, text_c = (38, 28, 12, 250), (248, 198, 52, 255), (255, 230, 120, 255), (255, 248, 220, 255)

    draw.polygon(pts, fill=fill_c, outline=rim_c)
    # Thick metallic border by drawing polygon outline width via line loop
    for i in range(len(pts)):
        draw.line([pts[i], pts[(i + 1) % len(pts)]], fill=rim_c, width=12)

    # Top tier ribbon
    f_tier = get_font("barlow_black", 36)
    bb = draw.textbbox((0, 0), tier_label, font=f_tier)
    draw.text((cw // 2 - (bb[2] - bb[0]) // 2 - bb[0], 54 - bb[1]), tier_label, font=f_tier, fill=acc_c)

    # Portrait cropped crisply in right-center of shield
    port = render_camera_frame(photo.img, zoom=1.18, focus=photo.focus["face"], out_w=475, out_h=565)
    port_rgb = cv2.cvtColor(port, cv2.COLOR_BGR2RGB)
    port_pil = Image.fromarray(port_rgb).convert("RGBA")
    # Soft bottom fade on portrait so it melts seamlessly into the name plate
    alpha = np.full((565, 475), 255, dtype=np.uint8)
    fade_y = np.linspace(255, 0, 120, dtype=np.uint8)
    alpha[-120:, :] = fade_y[:, None]
    # Rounded corner mask
    m_im = Image.fromarray(alpha)
    port_pil.putalpha(m_im)
    card.paste(port_pil, (295, 118), port_pil)

    # Left column: Giant OVR rating + MMA role + Polish flag bars!
    ovr_val = int(lerp(max(70, ovr - 18), ovr, ease_out_expo(clamp(local_t / 0.75))))
    f_ovr = get_font("anton", 162)
    f_pos = get_font("barlow_black", 58)
    draw.text((78, 145), str(ovr_val), font=f_ovr, fill=rim_c)
    draw.text((92, 332), "MMA", font=f_pos, fill=text_c)
    draw.line([(72, 412), (248, 412)], fill=rim_c, width=4)
    # Polish flag (white + crimson)
    draw.rectangle((92, 438, 224, 478), fill=(250, 250, 252, 255))
    draw.rectangle((92, 478, 224, 518), fill=(224, 24, 46, 255))
    draw.rectangle((92, 438, 224, 518), outline=rim_c, width=3)
    draw.text((90, 535), "PRIME", font=get_font("barlow_black", 44), fill=acc_c)

    # Name plate banner
    draw.rectangle((56, 682, cw - 56, 790), fill=(10, 12, 18, 225), outline=rim_c, width=4)
    f_name = get_font("anton", 82)
    nb = draw.textbbox((0, 0), "LUKAS BIELON", font=f_name)
    draw.text((cw // 2 - (nb[2] - nb[0]) // 2 - nb[0], 700 - nb[1]), "LUKAS BIELON", font=f_name, fill=(255, 255, 255, 255))

    # 2-column 6-stat grid (live ticking up!)
    draw.line([(cw // 2, 818), (cw // 2, 1082)], fill=rim_c, width=3)
    f_val = get_font("anton", 58)
    f_lbl = get_font("barlow_black", 38)
    p_stat = ease_out_expo(clamp((local_t - 0.15) / 0.85))
    for i, (lbl, target_v) in enumerate(stats[:6]):
        col = i % 2
        row = i // 2
        sx = 92 if col == 0 else cw // 2 + 44
        sy = 824 + row * 86
        v_now = int(lerp(55, target_v, p_stat))
        draw.text((sx, sy), f"{v_now}", font=f_val, fill=rim_c)
        draw.text((sx + 92, sy + 14), lbl, font=f_lbl, fill=text_c)

    card_bgra = _pil_rgba_to_bgra(card)

    # Diagonal holographic foil sweep across the card!
    sweep_pos = ((t * 0.85) % 1.8) - 0.4
    yy_c, xx_c = np.mgrid[0:ch, 0:cw].astype(np.float32)
    diag = (xx_c / cw * 0.7 + yy_c / ch * 0.3)
    foil = np.exp(-((diag - sweep_pos) / 0.10) ** 2) * 0.65
    mask_a = card_bgra[:, :, 3] > 30
    for c in range(3):
        ch_f = card_bgra[:, :, c].astype(np.float32)
        ch_f[mask_a] = np.clip(ch_f[mask_a] + foil[mask_a] * 210.0, 0, 255)
        card_bgra[:, :, c] = ch_f.astype(np.uint8)

    # Scale pop-in + gentle 3D hover bob
    sc = lerp(0.55, 1.0, ease_out_back(clamp(local_t / 0.55)))
    bob_y = math.sin(t * 2.8) * 14.0
    if abs(sc - 1.0) > 0.01:
        nw, nh = max(20, int(cw * sc)), max(20, int(ch * sc))
        card_bgra = cv2.resize(card_bgra, (nw, nh), interpolation=cv2.INTER_AREA)

    out = composite_rgba(out, card_bgra, W * 0.5, 845 + bob_y)

    # Bottom caption banner
    bot_sp = build_styled_text_sprite(bottom_caption, style="neon_gold", font_key="anton", font_size=76, max_width=940)
    out = composite_rgba(out, bot_sp, W * 0.5, 1625)
    return out


# ==============================================================================
# 17. NETFLIX-STYLE ORIGINAL SERIES UI + DOCUMENTARY TRAILER CHROME
# ==============================================================================

def render_streaming_ui_intro(photo: PhotoAsset, t: float, dur: float) -> np.ndarray:
    """Authentic dark streaming platform hero screen with Play button press & zoom-in."""
    p = clamp(t / dur)
    # Click animation happens around 72% -> 100% zooms into the trailer!
    zoom = 1.06 + 0.12 * p + (0.45 * ease_out_expo(clamp((p - 0.78) / 0.22)) if p > 0.78 else 0.0)
    frame = render_camera_frame(photo.img, zoom=zoom, focus=photo.focus["face"])
    # Rich dark gradient fade at bottom half for crisp UI readability
    grad = np.linspace(0.0, 1.0, H, dtype=np.float32)
    dark = np.clip((grad - 0.36) / 0.44, 0.0, 0.94)[:, None, None]
    frame = (frame.astype(np.float32) * (1.0 - dark) + np.array([10.0, 10.0, 14.0]) * dark).astype(np.uint8)

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Top-left iconic Crimson "B" ribbon + "BIELON+"
    draw.rounded_rectangle((56, 74, 128, 164), radius=14, fill=(229, 9, 20, 255))
    f_b = get_font("anton", 76)
    draw.text((73, 76), "B", font=f_b, fill=(255, 255, 255, 255))
    draw.text((148, 96), "SERIAL ORYGINALNY", font=get_font("barlow_black", 42), fill=(225, 225, 232, 235))

    # Hero Series Title
    f_title = get_font("anton", 148)
    f_sub = get_font("barlow_black", 52)
    t1 = "BIELON"
    bb = draw.textbbox((0, 0), t1, font=f_title)
    draw.text((W // 2 - (bb[2] - bb[0]) // 2 - bb[0], 985 - bb[1]), t1, font=f_title, fill=(255, 255, 255, 255))
    t2 = "KRÓL KLATKI"
    bb2 = draw.textbbox((0, 0), t2, font=f_sub)
    draw.text((W // 2 - (bb2[2] - bb2[0]) // 2 - bb2[0], 1165 - bb2[1]), t2, font=f_sub, fill=(229, 9, 20, 255))

    # Metadata row: 99% trafności • 2026 • 16+ • 1 Sezon • 4K
    f_meta = get_font("mont_bold", 30)
    draw.text((112, 1252), "99% trafności", font=f_meta, fill=(70, 211, 105, 255))
    draw.text((370, 1252), "2026", font=f_meta, fill=(215, 218, 226, 255))
    draw.rounded_rectangle((470, 1246, 548, 1292), radius=8, outline=(180, 185, 198, 220), width=3)
    draw.text((484, 1251), "16+", font=f_meta, fill=(235, 235, 240, 255))
    draw.text((572, 1252), "1 Sezon", font=f_meta, fill=(215, 218, 226, 255))
    draw.rounded_rectangle((724, 1246, 956, 1292), radius=8, outline=(180, 185, 198, 220), width=3)
    draw.text((742, 1251), "4K ULTRA HD", font=f_meta, fill=(235, 235, 240, 255))

    # Big White "▶ Odtwórz" button (pulses crimson on click at p > 0.65!)
    clicked = p > 0.65
    btn_fill = (229, 9, 20, 255) if clicked else (255, 255, 255, 255)
    btn_txt = (255, 255, 255, 255) if clicked else (12, 12, 16, 255)
    pad = 10 if clicked else 0
    draw.rounded_rectangle((94 + pad, 1345 + pad // 2, W - 94 - pad, 1465 - pad // 2), radius=16, fill=btn_fill)
    # Play triangle + label
    draw.polygon([(356, 1380), (356, 1430), (398, 1405)], fill=btn_txt)
    draw.text((424, 1378), "Odtwórz zwiastun", font=get_font("barlow_black", 48), fill=btn_txt)

    # Secondary button "+ Moja lista"
    draw.rounded_rectangle((94, 1495, W - 94, 1598), radius=16, fill=(42, 44, 54, 225))
    draw.text((342, 1522), "+  Moja lista   •   #1 w Polsce", font=get_font("mont_bold", 34), fill=(240, 242, 248, 245))

    # Fade UI out cleanly on final zoom-in
    ui = _pil_rgba_to_bgra(im)
    if p > 0.80:
        a = clamp(1.0 - (p - 0.80) / 0.20)
        ui[:, :, 3] = (ui[:, :, 3].astype(np.float32) * a).astype(np.uint8)
    return composite_rgba(frame, ui, W * 0.5, H * 0.5)


def apply_docu_trailer_chrome(frame: np.ndarray, episode_tag: str) -> np.ndarray:
    """Adds sleek cinema letterbox bars, subtle crimson B-watermark, and documentary tag."""
    out = frame.copy()
    # Moody cinema grade
    f = out.astype(np.float32)
    f = (f - 124.0) * 1.18 + 116.0
    f[:, :, 0] *= 0.94
    f[:, :, 2] *= 1.06
    out = np.clip(f * VIGNETTE, 0, 255).astype(np.uint8)
    # Top/bottom cinema matte
    out[:125, :] = (6, 6, 8)
    out[H - 125:, :] = (6, 6, 8)

    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((48, 36, 102, 102), radius=10, fill=(229, 9, 20, 245))
    draw.text((61, 38), "B", font=get_font("anton", 54), fill=(255, 255, 255, 255))
    draw.text((120, 50), episode_tag, font=get_font("barlow_black", 36), fill=(235, 235, 242, 235))
    draw.text((W - 268, 52), "BIELON+ ORIGINAL", font=get_font("mont_bold", 24), fill=(229, 9, 20, 235))
    return composite_rgba(out, _pil_rgba_to_bgra(im), W * 0.5, H * 0.5)


# ==============================================================================
# 18. 4-CHANNEL ARENA SECURITY CCTV MONITOR GRID & TRACKING HUD
# ==============================================================================

def _cctv_tint(img: np.ndarray, t: float, cam_id: str, alert_text: str | None = None) -> np.ndarray:
    """Applies realistic night-vision security camera look + scanlines + REC timestamp."""
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    # Slight greenish-teal surveillance night-vision tint
    out = np.zeros_like(img, dtype=np.float32)
    out[:, :, 0] = gray * 0.86
    out[:, :, 1] = np.clip(gray * 1.08 + 8.0, 0, 255)
    out[:, :, 2] = gray * 0.82
    # Scanlines
    out[::3, :, :] *= 0.82
    # Mild sensor noise
    rng = np.random.default_rng(int(t * 30) + len(cam_id))
    noise = rng.integers(-14, 15, (img.shape[0] // 2, img.shape[1] // 2, 1), dtype=np.int16)
    noise = cv2.resize(noise.astype(np.float32), (img.shape[1], img.shape[0]), interpolation=cv2.INTER_NEAREST)
    out = np.clip(out + noise[:, :, None], 0, 255).astype(np.uint8)

    h, w = out.shape[:2]
    # Crisp corner HUD via PIL for Polish diacritics
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    f_cam = get_font("barlow_black", max(24, w // 24))
    draw.rectangle((14, 14, min(w - 14, 14 + w // 2), 14 + max(38, w // 16)), fill=(0, 0, 0, 175))
    draw.text((24, 18), cam_id, font=f_cam, fill=(130, 255, 165, 255))
    if int(t * 2.5) % 2 == 0:
        r = max(8, w // 80)
        draw.ellipse((w - 115, 22, w - 115 + r * 2, 22 + r * 2), fill=(255, 35, 45, 255))
    draw.text((w - 86, 18), "REC", font=f_cam, fill=(255, 255, 255, 240))

    secs = int(t)
    ms = int((t - secs) * 30)
    ts = f"2026-12-03  22:14:{secs:02d}:{ms:02d}"
    draw.text((22, h - max(42, w // 18)), ts, font=get_font("mont_bold", max(18, w // 34)), fill=(220, 255, 225, 230))

    if alert_text:
        draw.rectangle((18, h - 125, w - 18, h - 62), fill=(215, 20, 35, 225))
        ab = draw.textbbox((0, 0), alert_text, font=get_font("barlow_black", max(26, w // 24)))
        draw.text((w // 2 - (ab[2] - ab[0]) // 2 - ab[0], h - 118 - ab[1]),
                  alert_text, font=get_font("barlow_black", max(26, w // 24)), fill=(255, 255, 255, 255))

    return composite_rgba(out, _pil_rgba_to_bgra(im), w * 0.5, h * 0.5)


def render_cctv_quad(photos: dict[int, PhotoAsset], t: float, active_cam: int) -> np.ndarray:
    """Renders 4 live Arena CCTV feeds (2x2) with flashing red motion-alert box on active cam."""
    cw, ch = W // 2, H // 2
    feeds = [
        (5, "CAM-01 • SZATNIA"),
        (4, "CAM-02 • WAŻENIE"),
        (6, "CAM-03 • TUNEL"),
        (2, "CAM-04 • OKTAGON"),
    ]
    canvas = np.zeros((H, W, 3), dtype=np.uint8)
    for idx, (pid, label) in enumerate(feeds):
        r, c = divmod(idx, 2)
        tile = render_camera_frame(photos[pid].img, zoom=1.12 + 0.06 * math.sin(t * 1.4 + idx),
                                   focus=photos[pid].focus["face"], out_w=cw, out_h=ch)
        tile = _cctv_tint(tile, t, label)
        if idx == active_cam:
            # Flashing red border around active breach camera
            if int(t * 8) % 2 == 0:
                cv2.rectangle(tile, (4, 4), (cw - 5, ch - 5), (40, 30, 255), 10)
        canvas[r * ch:(r + 1) * ch, c * cw:(c + 1) * cw] = tile

    # Monitor grid divider lines
    cv2.line(canvas, (W // 2, 0), (W // 2, H), (22, 34, 26), 6)
    cv2.line(canvas, (0, H // 2), (W, H // 2), (22, 34, 26), 6)
    return canvas


def render_cctv_single(photo: PhotoAsset, t: float, cam_id: str, alert: str, zoom: float = 1.20) -> np.ndarray:
    """Full-screen zoomed security camera feed with green biometric tracking box."""
    raw = render_camera_frame(photo.img, zoom=zoom, focus=photo.focus["face"])
    out = _cctv_tint(raw, t, cam_id, alert_text=alert)
    # Green motion tracking box around fighter's upper torso/head
    bx0, by0, bx1, by1 = 210, 310, W - 210, 1140
    L = 55
    col = (90, 255, 130)
    for x0, y0, sx, sy in [(bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)]:
        cv2.line(out, (x0, y0), (x0 + sx * L, y0), col, 5)
        cv2.line(out, (x0, y0), (x0, y0 + sy * L), col, 5)
    return out


# ==============================================================================
# 19. SPINNING 3-REEL VEGAS CASINO SLOT MACHINE (777 MEGA JACKPOT!)
# ==============================================================================

_RNG_COIN = np.random.default_rng(777)
N_COINS = 70
COINS = np.column_stack([
    _RNG_COIN.uniform(40, W - 40, N_COINS),       # x
    _RNG_COIN.uniform(-400, 200, N_COINS),        # y0
    _RNG_COIN.uniform(450, 1050, N_COINS),        # fall speed
    _RNG_COIN.uniform(22, 42, N_COINS),           # radius
    _RNG_COIN.uniform(0, 6.28, N_COINS),          # spin phase
])


def draw_gold_coin_rain(frame: np.ndarray, t: float) -> np.ndarray:
    """Shower of gleaming 3D spinning gold casino coins!"""
    out = frame.copy()
    for i in range(N_COINS):
        x, y0, spd, rad, ph = COINS[i]
        y = int((y0 + t * spd) % (H + 200)) - 100
        if y < -60 or y > H + 60:
            continue
        rx = max(4, int(rad * abs(math.cos(t * 7.5 + ph))))
        ry = int(rad)
        cv2.ellipse(out, (int(x), y), (rx, ry), 0, 0, 360, (30, 190, 255), -1, cv2.LINE_AA)
        cv2.ellipse(out, (int(x), y), (max(2, rx - 5), max(2, ry - 5)), 0, 0, 360, (80, 232, 255), 3, cv2.LINE_AA)
    return out


def render_slot_machine(
    photos: dict[int, PhotoAsset],
    t: float,
    reel_locked: tuple[bool, bool, bool],
    final_ids: tuple[int, int, int],
    jackpot: bool,
    headline: str,
) -> np.ndarray:
    """Gleaming Vegas Neon Slot Machine with 3 spinning vertical Bielon reels!"""
    # Deep velvet crimson/gold casino background
    out = np.zeros((H, W, 3), dtype=np.uint8)
    out[:, :] = (16, 10, 32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.exp(-((xx - W * 0.5) ** 2 + (yy - H * 0.48) ** 2) / (2.0 * 440.0 ** 2))
    f = out.astype(np.float32)
    f[:, :, 2] += glow * (155.0 if jackpot else 90.0)
    f[:, :, 1] += glow * (115.0 if jackpot else 35.0)
    out = np.clip(f, 0, 255).astype(np.uint8)

    # Outer Vegas chase-light bulbs along frame edges!
    bulb_step = 72
    phase = int(t * (14 if jackpot else 6))
    idx_b = 0
    for bx in range(36, W, bulb_step):
        for by in (36, H - 36):
            lit = (idx_b + phase) % 2 == 0
            col = (55, 225, 255) if lit else (35, 35, 65)
            cv2.circle(out, (bx, by), 14 if lit else 10, col, -1, cv2.LINE_AA)
            idx_b += 1
    for by in range(108, H - 72, bulb_step):
        for bx in (36, W - 36):
            lit = (idx_b + phase) % 2 == 0
            col = (55, 225, 255) if lit else (35, 35, 65)
            cv2.circle(out, (bx, by), 14 if lit else 10, col, -1, cv2.LINE_AA)
            idx_b += 1

    # Slot cabinet window (3 vertical reels: 3 x 276px wide, 680px tall)
    cab_x0, cab_y0, cab_x1, cab_y1 = 84, 520, W - 84, 1260
    cv2.rectangle(out, (cab_x0 - 16, cab_y0 - 16), (cab_x1 + 16, cab_y1 + 16), (42, 198, 255), -1)
    cv2.rectangle(out, (cab_x0, cab_y0), (cab_x1, cab_y1), (10, 10, 14), -1)

    reel_w = (cab_x1 - cab_x0 - 36) // 3
    reel_h = cab_y1 - cab_y0 - 24
    strip_ids = [1, 2, 3, 4, 5, 6, 7, 8, 9]

    for r_i in range(3):
        rx0 = cab_x0 + 12 + r_i * (reel_w + 6)
        ry0 = cab_y0 + 12
        if reel_locked[r_i]:
            pid = final_ids[r_i]
            tile = render_camera_frame(photos[pid].img, zoom=1.18, focus=photos[pid].focus["face"],
                                       out_w=reel_w, out_h=reel_h)
            # Locked golden highlight rim
            cv2.rectangle(tile, (2, 2), (reel_w - 3, reel_h - 3), (50, 220, 255), 6)
        else:
            # Spinning vertical strip with motion blur!
            speed = 24.0 + r_i * 5.0
            pos = (t * speed + r_i * 2.7) % len(strip_ids)
            i0 = int(pos) % len(strip_ids)
            i1 = (i0 + 1) % len(strip_ids)
            frac = pos - int(pos)
            t0 = render_camera_frame(photos[strip_ids[i0]].img, zoom=1.15, focus=photos[strip_ids[i0]].focus["face"], out_w=reel_w, out_h=reel_h)
            t1 = render_camera_frame(photos[strip_ids[i1]].img, zoom=1.15, focus=photos[strip_ids[i1]].focus["face"], out_w=reel_w, out_h=reel_h)
            cut_y = int(frac * reel_h)
            tile = np.vstack([t1[reel_h - cut_y:, :], t0[:reel_h - cut_y, :]]) if cut_y > 0 else t0
            # Vertical spin blur
            k = np.zeros((27, 27), dtype=np.float32)
            k[:, 13] = 1.0 / 27.0
            tile = cv2.filter2D(tile, -1, k)

        # Cylindrical glass drum shading top & bottom
        shade = np.ones((reel_h, 1, 1), dtype=np.float32)
        edge = np.linspace(0.32, 1.0, 90, dtype=np.float32)
        shade[:90, 0, 0] = edge
        shade[-90:, 0, 0] = edge[::-1]
        tile = np.clip(tile.astype(np.float32) * shade, 0, 255).astype(np.uint8)
        out[ry0:ry0 + reel_h, rx0:rx0 + reel_w] = tile

    # Center crimson payline laser across all 3 reels!
    mid_y = (cab_y0 + cab_y1) // 2
    cv2.line(out, (cab_x0 - 24, mid_y), (cab_x1 + 24, mid_y), (50, 45, 255), 5)

    # Top Vegas Marquee sign + bottom payout display
    top_sp = build_styled_text_sprite("777 BIELON CASINO", style="neon_gold", font_key="anton", font_size=112, max_width=920)
    out = composite_rgba(out, top_sp, W * 0.5, 290)
    sub_sp = build_styled_text_sprite(headline, style="flame" if jackpot else "red_banner",
                                      font_key="barlow_black", font_size=82 if jackpot else 64, max_width=940)
    out = composite_rgba(out, sub_sp, W * 0.5, 1455)

    if jackpot:
        out = draw_gold_coin_rain(out, t)
    return out


# ==============================================================================
# 20. SPINNING BREAKING-NEWS NEWSPAPER ("PRZEGLĄD KLATKI")
# ==============================================================================

def render_newspaper_page(
    photo: PhotoAsset,
    local_t: float,
    dur: float,
    headline: str,
    subhead: str,
    edition: str,
) -> np.ndarray:
    """Spinning Hollywood front-page newspaper that slaps in, then the photo comes ALIVE in full color!"""
    # Phase 1 (0..0.65s): spinning fly-in from tiny -> full screen!
    # Phase 2 (0.65..2.8s): crisp front page; photo gradually transitions from newsprint B&W -> vivid FULL COLOR!
    # Phase 3 (2.8..dur): photo zooms out of the page into full-screen vivid highlight!
    p_spin = clamp(local_t / 0.62)
    p_color = clamp((local_t - 0.85) / 0.90)

    # Build full newspaper sheet (1080 x 1920)
    paper = Image.new("RGB", (W, H), (232, 224, 206))
    draw = ImageDraw.Draw(paper)
    # Classic double newspaper border
    draw.rectangle((34, 42, W - 34, H - 42), outline=(26, 24, 22), width=8)
    draw.rectangle((48, 56, W - 48, H - 56), outline=(26, 24, 22), width=3)

    # Masthead: PRZEGLĄD KLATKI
    f_mast = get_font("anton", 112)
    mb = draw.textbbox((0, 0), "PRZEGLĄD KLATKI", font=f_mast)
    draw.text((W // 2 - (mb[2] - mb[0]) // 2 - mb[0], 82 - mb[1]), "PRZEGLĄD KLATKI", font=f_mast, fill=(22, 20, 18))
    draw.line([(64, 226), (W - 64, 226)], fill=(22, 20, 18), width=5)
    f_ed = get_font("mont_bold", 26)
    draw.text((74, 238), edition, font=f_ed, fill=(55, 48, 40))
    draw.text((W - 355, 238), "WYDANIE SPECJALNE", font=f_ed, fill=(195, 20, 32))
    draw.line([(64, 282), (W - 64, 282)], fill=(22, 20, 18), width=3)

    # Giant screaming breaking-news headline (up to 2 lines)
    f_hl = get_font("anton", 96)
    y_hl = 315
    for line in headline.split("\n"):
        hb = draw.textbbox((0, 0), line, font=f_hl)
        draw.text((W // 2 - (hb[2] - hb[0]) // 2 - hb[0], y_hl - hb[1]), line, font=f_hl, fill=(18, 16, 15))
        y_hl += 108

    # Crimson breaking-news subhead ribbon
    draw.rectangle((64, y_hl + 14, W - 64, y_hl + 86), fill=(208, 22, 34))
    f_sh = get_font("barlow_black", 44)
    sb = draw.textbbox((0, 0), subhead, font=f_sh)
    draw.text((W // 2 - (sb[2] - sb[0]) // 2 - sb[0], y_hl + 24 - sb[1]), subhead, font=f_sh, fill=(255, 255, 255))

    # Feature photo embedded in newspaper (starts B&W newsprint, blooms to vivid FULL COLOR!)
    px0, py0, pw, ph = 82, y_hl + 114, W - 164, 860
    port = render_camera_frame(photo.img, zoom=1.12 + 0.08 * p_color, focus=photo.focus["face"], out_w=pw, out_h=ph)
    gray = cv2.cvtColor(cv2.cvtColor(port, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    blended = cv2.addWeighted(gray, 1.0 - p_color, port, p_color, 0.0)
    paper_bgr = cv2.cvtColor(np.array(paper), cv2.COLOR_RGB2BGR)
    paper_bgr[py0:py0 + ph, px0:px0 + pw] = blended
    cv2.rectangle(paper_bgr, (px0, py0), (px0 + pw, py0 + ph), (22, 20, 18), 6)

    # Bottom newspaper filler columns (authentic print texture)
    im_foot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    df = ImageDraw.Draw(im_foot)
    f_col = get_font("barlow_bold", 30)
    y_f = py0 + ph + 28
    cols = [
        "EKSPERCI ZGODNI: BIELON PRZEJĄŁ CAŁĄ GALĘ.",
        "KIBICE W HALI NIE SIADAJĄ OD PIERWSZEJ SEKUNDY.",
        "TRENER: „Z TAKĄ ENERGIĄ NIE MA MOCNYCH!”",
    ]
    for ln in cols:
        if y_f < H - 85:
            df.text((84, y_f), ln, font=f_col, fill=(36, 32, 28, 240))
            y_f += 42
    paper_bgr = composite_rgba(paper_bgr, _pil_rgba_to_bgra(im_foot), W * 0.5, H * 0.5)

    # Subtle newsprint paper grain
    rng = np.random.default_rng(2026)
    gr = rng.integers(-10, 11, (H // 2, W // 2, 1), dtype=np.int16)
    gr = cv2.resize(gr.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
    paper_bgr = np.clip(paper_bgr.astype(np.float32) + gr[:, :, None], 0, 255).astype(np.uint8)

    # Phase 1: Classic spinning newspaper fly-in!
    if p_spin < 1.0:
        scale = lerp(0.12, 1.0, ease_out_expo(p_spin))
        angle = lerp(720.0, 0.0, ease_out_cubic(p_spin))
        M = cv2.getRotationMatrix2D((W * 0.5, H * 0.5), angle, scale)
        bg = np.full((H, W, 3), (18, 16, 15), dtype=np.uint8)
        return cv2.warpAffine(paper_bgr, M, (W, H), dst=bg, borderMode=cv2.BORDER_TRANSPARENT)

    # Phase 3: Photo dramatically zooms OUT of the newspaper into full-screen live color!
    if local_t > dur - 1.55:
        pz = ease_out_cubic(clamp((local_t - (dur - 1.55)) / 0.85))
        live = render_camera_frame(photo.img, zoom=lerp(1.18, 1.38, pz), focus=photo.focus["face"])
        # Zoom newspaper into photo frame + crossfade cleanly to full live color
        M = cv2.getRotationMatrix2D((W * 0.5, py0 + ph * 0.5), 0.0, lerp(1.0, 1.72, pz))
        zoomed_paper = cv2.warpAffine(paper_bgr, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(zoomed_paper, 1.0 - pz, live, pz, 0.0)

    return paper_bgr
