"""Series 6 & 7 — MEGA 10-TKA EXTRA #21–#30 (Edits 31–40).

Ten brand-new viral vertical 9:16 TikTok / Reels / Shorts concepts for Łukasz "Lukas" Bielon:
  31. KARTA HOLO BIELON EX (9999 HP!) — Booster pack tear open -> 3D rainbow holo card -> action
  32. iPHONE FACE ID: ZBYT DUŻA AURA! — iOS lockscreen scan fail -> unlock into Beast Mode
  33. MONOPOLY: AKT WŁASNOŚCI KLATKI — Chance card + Title Deed + double-6 dice -> $1 000 000
  34. START RAKIETY NASA: APOLLO BIELON — T-3..2..1 liftoff fire -> Mach 25 orbital takeover
  35. MANGA & ANIME: SHONEN OVERDRIVE!! — B&W ink manga panels -> Super-Saiyan color burst
  36. KLUB VIP DJ BOOTH: BASS DROP 100% — Neon lasers + 24-band EQ + twin spinning decks
  37. WEHIKUŁ CZASU: 88 MPH — LED Time Circuits + blazing tire tracks + era jump
  38. KUCHNIA MISTRZA: PRZEPIS NA NOKAUT — MasterChef recipe card ticks -> 5 Michelin stars
  39. MAPA SKARBÓW: LEGENDA ZŁOTEJ KLATKI — Parchment route + burning X -> gold legend
  40. GALA OSCARÓW #40: I STATUETKĘ OTRZYMUJE... — Velvet curtain + golden envelope finale!
"""

from __future__ import annotations

import math
from typing import Dict, List

import numpy as np

from assets_prep import PhotoAsset
from scenes import EditSpec, _beat_pulse
from typography import render_kinetic_text
from vfx_engine import (
    H,
    W,
    apply_arena_lighting,
    apply_camera_flash,
    apply_color_grade,
    apply_glitch,
    apply_radial_zoom_blur,
    apply_rgb_split,
    apply_smoke_and_embers,
    ease_out_cubic,
    render_camera_frame,
    render_parallax_frame,
)
from vfx_pack5 import (
    overlay_anime_speedlines,
    overlay_cooking_chef_hud,
    overlay_dj_club_booth,
    overlay_holo_card_scene,
    overlay_iphone_faceid,
    overlay_nasa_launch_hud,
    overlay_oscar_gold_frame,
    overlay_time_machine_88mph,
    render_holo_booster_pack,
    render_monopoly_scene,
    render_oscar_envelope_reveal,
    render_pirate_map_scene,
    stylize_manga_bw,
)


def _bg_gradient(top_bgr, bot_bgr) -> np.ndarray:
    g = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    t = np.array(top_bgr, dtype=np.float32)[None, None, :]
    b = np.array(bot_bgr, dtype=np.float32)[None, None, :]
    return np.broadcast_to(np.clip(t * (1.0 - g) + b * g, 0, 255).astype(np.uint8), (H, W, 3)).copy()


def _title_pair(frame: np.ndarray, main: str, sub: str, local_t: float, dur: float,
                y_main: int = 1520, y_sub: int = 1625,
                style: str = "mma_poster", size_main: int = 86, size_sub: int = 38) -> np.ndarray:
    mapped = "neon_gold" if style == "gold_bevel" else style
    frame = render_kinetic_text(frame, main, local_t, dur, W * 0.5, y_main,
                                style=mapped, font_key="anton", font_size=size_main,
                                enter="slam", exit_fx="zoom_out")
    if sub:
        frame = render_kinetic_text(frame, sub, max(0.0, local_t - 0.12), max(0.5, dur - 0.12),
                                    W * 0.5, y_sub, style="mma_poster", font_key="barlow_black",
                                    font_size=size_sub, enter="slam", exit_fx="zoom_out")
    return frame


def _shot(photo: PhotoAsset, zoom: float, sx: float = 0.0, sy: float = 0.0,
          use_parallax: bool = True) -> np.ndarray:
    if use_parallax and photo.fg_mask is not None:
        return render_parallax_frame(photo, bg_zoom=zoom, fg_zoom=zoom + 0.06,
                                     focus=photo.focus["face"],
                                     bg_shift=(sx * 0.45, sy * 0.45), fg_shift=(sx, sy))
    return render_camera_frame(photo.img, zoom=zoom, focus=photo.focus["face"], shift_x=sx, shift_y=sy)


# =====================================================================
# EDIT 31: KARTA HOLO BIELON EX (9999 HP!)
# =====================================================================
def render_edit_31(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 132.0, 6.0)

    if t < 3.6:
        rip = max(0.0, min(1.0, (t - 1.5) / 1.9))
        frame = render_holo_booster_pack(t, rip)
        if t > 3.25:
            frame = apply_camera_flash(frame, (t - 3.25) / 0.35 * 0.92)
        return frame

    if t < 12.2:
        bg = _bg_gradient((48, 16, 62), (16, 12, 34))
        bg = apply_arena_lighting(bg, t, mode="gold", intensity=0.55)
        if t < 6.4:
            p_img, sub = photos[1].img, "MISTRZ KLATKI"
        elif t < 9.3:
            p_img, sub = photos[4].img, "OGIEŃ I SIŁA"
        else:
            p_img, sub = photos[2].img, "TRYB BESTII"
        yaw = math.sin(t * 2.4) * 20.0
        pitch = math.cos(t * 1.9) * 8.0
        frame = overlay_holo_card_scene(bg, p_img, t, yaw, pitch, scale=0.94 + 0.04 * bp, subtitle=sub)
        if abs(t - 3.6) < 0.30 or abs(t - 6.4) < 0.24 or abs(t - 9.3) < 0.24:
            frame = apply_camera_flash(frame, 0.55)
        frame = _title_pair(frame, "KARTA SECRET RARE!", "BIELON EX • HP 9999 • HOLO",
                            t - 3.6, 8.6, y_main=168, y_sub=254, style="gold_bevel", size_main=76, size_sub=38)
        return frame

    # Full-screen holographic battle climax (12.2..22.0s)
    cuts = [(12.2, 14.3, 1), (14.3, 16.4, 3), (16.4, 18.5, 6), (18.5, 22.0, 2)]
    pid, t0 = 2, 18.5
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.08 + lt * 0.045 + bp * 0.05, sx=math.sin(t * 2.5) * 18)
    frame = apply_color_grade(frame, "cyber_neon", grain=0.015)
    frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.22, ember_intensity=0.85, smoke_color=(35, 125, 190))
    if lt < 0.20:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.20) * 0.65)
    if t >= 18.5:
        frame = _title_pair(frame, "WYGRYWASZ WALKĘ!", "BIELON EX • #031 SECRET RARE",
                            t - 18.5, 3.6, y_main=1545, y_sub=1650, style="gold_bevel", size_main=84, size_sub=40)
    return frame


# =====================================================================
# EDIT 32: iPHONE FACE ID ("BŁĄD: ZBYT DUŻA AURA!")
# =====================================================================
def render_edit_32(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 122.0, 6.0)

    if t < 11.4:
        bg = _shot(photos[2 if t < 5.0 else 3], 1.05 + t * 0.01, use_parallax=False)
        bg = apply_color_grade(bg, "broadcast_clean", grain=0.0)
        if t < 4.2:
            state, notifs, shake = "scanning", (1 if t < 1.5 else (2 if t < 2.8 else 3)), 0
        elif t < 7.6:
            state, notifs = "error", 3
            shake = int(math.sin((t - 4.2) * 52.0) * 24 * max(0.0, 1.0 - (t - 4.2) * 1.4))
        elif t < 9.6:
            state, notifs, shake = "scanning", 3, 0
        else:
            state, notifs, shake = "unlocked", 3, 0
        frame = overlay_iphone_faceid(bg, t, state=state, notif_count=notifs, shake_px=shake)
        if t > 10.95:
            frame = apply_camera_flash(frame, (t - 10.95) / 0.45 * 0.85)
        return frame

    # Unlocked -> full-screen sleek Beast Mode showcase!
    cuts = [(11.4, 13.8, 1), (13.8, 16.2, 4), (16.2, 18.6, 6), (18.6, 22.0, 2)]
    pid, t0 = 2, 18.6
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.06 + lt * 0.045 + bp * 0.045, sx=math.cos(t * 2.2) * 16)
    frame = apply_color_grade(frame, "mma_crimson", grain=0.015)
    frame = apply_arena_lighting(frame, t, mode="cyan_red", intensity=0.50)
    if lt < 0.18:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.18) * 0.55)
    if t >= 18.6:
        frame = _title_pair(frame, "AURA: 1000%", "TELEFON ODBLOKOWANY • LUKAS BIELON",
                            t - 18.6, 3.5, y_main=1545, y_sub=1650, style="neon_cyan", size_main=92, size_sub=38)
    else:
        frame = _title_pair(frame, "TRYB BESTII AKTYWNY", "FACE ID ZATWIERDZIŁO MISTRZA",
                            t - 11.4, 7.2, y_main=225, y_sub=310, style="neon_cyan", size_main=76, size_sub=36)
    return frame


# =====================================================================
# EDIT 33: MONOPOLY MILLIONAIRE TITLE DEED & DICE
# =====================================================================
def render_edit_33(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 124.0, 6.0)

    if t < 5.6:
        cash = int(min(1000000, 150000 + (t / 4.2) * 850000))
        frame = render_monopoly_scene(photos[5].img, t, mode="chance", cash_val=cash)
        if t > 5.25:
            frame = apply_camera_flash(frame, (t - 5.25) / 0.35 * 0.80)
        return frame

    if t < 13.0:
        p = photos[2].img if t < 9.2 else photos[6].img
        frame = render_monopoly_scene(p, t, mode="deed", cash_val=1000000)
        if abs(t - 5.6) < 0.25 or abs(t - 9.2) < 0.25:
            frame = apply_camera_flash(frame, 0.45)
        return frame

    # Luxury gold champion victory montage!
    cuts = [(13.0, 15.6, 5), (15.6, 18.2, 1), (18.2, 22.0, 4)]
    pid, t0 = 4, 18.2
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.07 + lt * 0.04 + bp * 0.045)
    frame = apply_color_grade(frame, "mma_crimson", grain=0.015)
    frame = apply_arena_lighting(frame, t, mode="gold", intensity=0.55)
    frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.22, ember_intensity=0.80, smoke_color=(35, 125, 190))
    if lt < 0.20:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.20) * 0.55)
    frame = _title_pair(frame, "CAŁA ARENA MOJA!", "MONOPOL NA NOKAUT • $1 000 000",
                        t - 13.0, 9.1, y_main=1545, y_sub=1650, style="gold_bevel", size_main=86, size_sub=38)
    return frame


# =====================================================================
# EDIT 34: START RAKIETY NASA ("APOLLO BIELON")
# =====================================================================
def render_edit_34(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 128.0, 6.0)

    if t < 5.0:
        sec = 3 - int(t / 1.25)
        cd = f"T - {max(1, sec)}..." if t < 3.75 else "ZAPŁON!!"
        thrust = 0.0 if t < 3.5 else (t - 3.5) / 1.5
        shake = thrust * 24.0
        frame = _shot(photos[2 if t < 2.5 else 1], 1.06 + thrust * 0.14,
                      sx=math.sin(t * 58.0) * shake, sy=math.cos(t * 47.0) * shake, use_parallax=False)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.01)
        frame = overlay_nasa_launch_hud(frame, t, alt_km=thrust * 14.0, mach=thrust * 2.8,
                                        countdown=cd, thrust=thrust)
        if t > 4.65:
            frame = apply_camera_flash(frame, (t - 4.65) / 0.35 * 0.85)
        return frame

    # High-velocity climb through atmosphere into deep space orbit!
    p_climb = min(1.0, (t - 5.0) / 15.0)
    alt_km = 14.0 + (p_climb ** 1.6) * 406.0
    mach = 2.8 + (p_climb ** 1.25) * 22.2
    cuts = [(5.0, 8.2, 1), (8.2, 11.4, 4), (11.4, 14.6, 6), (14.6, 17.8, 3), (17.8, 22.0, 2)]
    pid, t0 = 2, 17.8
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.08 + lt * 0.05 + bp * 0.04, sy=-lt * 16.0)
    frame = apply_color_grade(frame, "cyber_neon" if t > 11.4 else "mma_crimson", grain=0.015)
    if lt < 0.22:
        frame = apply_radial_zoom_blur(frame, 0.35)
        frame = apply_camera_flash(frame, (1.0 - lt / 0.22) * 0.55)
    cd = "POZA ORBITĄ!!" if t > 15.0 else ("PRZEKROCZONO MACH 10!" if t > 9.5 else "START UDANY!")
    frame = overlay_nasa_launch_hud(frame, t, alt_km=alt_km, mach=mach,
                                    countdown=cd, thrust=max(0.18, 1.0 - p_climb * 0.72))
    if t >= 17.8:
        frame = _title_pair(frame, "KOSMICZNY POZIOM!", "APOLLO BIELON • 420 KM NAD ZIEMIĄ",
                            t - 17.8, 4.3, y_main=1480, y_sub=1580, style="neon_cyan", size_main=86, size_sub=36)
    return frame


# =====================================================================
# EDIT 35: MANGA & ANIME ("SHONEN OVERDRIVE!!")
# =====================================================================
def render_edit_35(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 148.0, 6.0)

    # Phase 1 (0..8.0s): High-contrast Japanese B&W Manga panels!
    if t < 8.0:
        if t < 2.7:
            pid, word = 1, "BUM!!"
        elif t < 5.3:
            pid, word = 4, "CIOS!!"
        else:
            pid, word = 2, "MOC 9000!!"
        frame = _shot(photos[pid], 1.08 + (t % 2.7) * 0.06 + bp * 0.04, use_parallax=False)
        frame = stylize_manga_bw(frame)
        aura = 0.0 if t < 6.0 else (t - 6.0) / 2.0
        frame = overlay_anime_speedlines(frame, t, color_mode=False, sfx_word=word, aura_level=aura)
        if t > 7.65:
            frame = apply_camera_flash(frame, (t - 7.65) / 0.35 * 0.95)
        return frame

    # Phase 2 (8.0..22.0s): Super-Saiyan Full Color Anime Overdrive!
    cuts = [(8.0, 10.6, 1), (10.6, 13.2, 6), (13.2, 15.8, 3), (15.8, 18.4, 4), (18.4, 22.0, 2)]
    pid, t0 = 2, 18.4
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.10 + lt * 0.055 + bp * 0.06, sx=math.sin(t * 4.5) * 20)
    frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
    frame = overlay_anime_speedlines(frame, t, color_mode=True,
                                     sfx_word="OVERDRIVE!!" if t < 18.4 else "LEGENDARY!!",
                                     aura_level=0.85 + 0.15 * bp)
    if lt < 0.18:
        frame = apply_rgb_split(frame, 14)
        frame = apply_camera_flash(frame, (1.0 - lt / 0.18) * 0.65)
    if t >= 18.4:
        frame = _title_pair(frame, "SHONEN BIELON!", "POZIOM MOCY: NIESKOŃCZONOŚĆ",
                            t - 18.4, 3.7, y_main=1565, y_sub=1665, style="gold_bevel", size_main=88, size_sub=38)
    return frame


# =====================================================================
# EDIT 36: KLUB VIP DJ BOOTH ("BASS DROP 100%")
# =====================================================================
def render_edit_36(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 130.0, 6.0)

    cuts = [
        (0.0, 3.6, 8, "ROZGRZEWKA VIP"),
        (3.6, 5.5, 5, "PODKRĘCAMY BAS"),
        (5.5, 7.5, 7, "DROP ZA 3... 2... 1..."),
        (7.5, 10.5, 1, "BASS DROP 100%!!"),
        (10.5, 13.5, 3, "CAŁY KLUB SKACZE!"),
        (13.5, 16.5, 6, "LASER SHOW BIELON"),
        (16.5, 22.0, 2, "KRÓL NOCY & KLATKI"),
    ]
    pid, t0, lbl = 2, 16.5, "KRÓL NOCY & KLATKI"
    for a, b, p, l in cuts:
        if a <= t < b:
            pid, t0, lbl = p, a, l
            break
    lt = t - t0
    drop_active = t >= 7.5
    zoom = 1.07 + lt * 0.04 + (bp * 0.07 if drop_active else bp * 0.025)
    frame = _shot(photos[pid], zoom, sx=math.sin(t * 2.6) * 22 if drop_active else 0.0, use_parallax=False)
    frame = apply_color_grade(frame, "cyber_neon", grain=0.01)
    if drop_active and lt < 0.22:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.22) * 0.65)
        frame = apply_rgb_split(frame, 12)
    frame = overlay_dj_club_booth(frame, t, bp if drop_active else bp * 0.45, phase_label=lbl)
    if t >= 16.5:
        frame = _title_pair(frame, "BIELON VIP CLUB!", "NAJGRUBSZY DROP W MIEŚCIE",
                            t - 16.5, 5.6, y_main=1270, y_sub=1360, style="neon_cyan", size_main=84, size_sub=38)
    return frame


# =====================================================================
# EDIT 37: WEHIKUŁ CZASU — 88 MPH ("POWRÓT MISTRZA")
# =====================================================================
def render_edit_37(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 126.0, 6.0)

    if t < 6.8:
        mph = int(min(88, 32 + (t / 6.2) * 58))
        flux = max(0.0, (t - 5.2) / 1.6)
        pid = 5 if t < 3.4 else 8
        frame = _shot(photos[pid], 1.05 + (t / 6.8) * 0.14,
                      sx=math.sin(t * 42.0) * flux * 18.0, use_parallax=False)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.01)
        frame = overlay_time_machine_88mph(frame, t, mph=mph,
                                           dest_text="MAIN EVENT 2026",
                                           present_text="ROZPĘDZANIE...",
                                           flux_bolt=flux)
        if t > 6.45:
            frame = apply_camera_flash(frame, (t - 6.45) / 0.35 * 0.95)
        return frame

    eras = [
        (6.8, 10.2, 4, "1985 • KLASYK", "mma_crimson"),
        (10.2, 13.6, 3, "2005 • ULICA", "cyber_neon"),
        (13.6, 17.0, 1, "2026 • MAIN EVENT", "meme_vibrant"),
        (17.0, 22.0, 2, "PRZYSZŁOŚĆ: MISTRZ!", "crazy_contrast"),
    ]
    pid, t0, era_lbl, grade = 2, 17.0, "PRZYSZŁOŚĆ: MISTRZ!", "crazy_contrast"
    for a, b, p, el, gr in eras:
        if a <= t < b:
            pid, t0, era_lbl, grade = p, a, el, gr
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.08 + lt * 0.045 + bp * 0.045)
    frame = apply_color_grade(frame, grade, grain=0.01)
    flux = max(0.25, 1.0 - lt * 1.4)
    if lt < 0.24:
        frame = apply_glitch(frame, 0.55, seed=int(t * 30))
        frame = apply_camera_flash(frame, (1.0 - lt / 0.24) * 0.65)
    frame = overlay_time_machine_88mph(frame, t, mph=88, dest_text="MAIN EVENT 2026",
                                       present_text=era_lbl, flux_bolt=flux)
    if t >= 17.0:
        frame = _title_pair(frame, "POWRÓT MISTRZA!", "88 MPH PROSTO DO KLATKI",
                            t - 17.0, 5.1, y_main=1485, y_sub=1578, style="gold_bevel", size_main=84, size_sub=38)
    return frame


# =====================================================================
# EDIT 38: KUCHNIA MISTRZA ("PRZEPIS NA NOKAUT")
# =====================================================================
def render_edit_38(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 116.0, 6.0)

    if t < 11.2:
        steps = [
            (0.0, 2.8, 7, 1),
            (2.8, 5.6, 5, 2),
            (5.6, 8.4, 8, 3),
            (8.4, 11.2, 1, 4),
        ]
        pid, t0, chk = 1, 8.4, 4
        for a, b, p, c in steps:
            if a <= t < b:
                pid, t0, chk = p, a, c
                break
        lt = t - t0
        frame = _shot(photos[pid], 1.06 + lt * 0.035 + bp * 0.03, sy=-45.0, use_parallax=False)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        if lt < 0.16:
            frame = apply_camera_flash(frame, (1.0 - lt / 0.16) * 0.40)
        return overlay_cooking_chef_hud(frame, t, checked_count=chk, show_served=False)

    cuts = [(11.2, 14.5, 4), (14.5, 17.8, 6), (17.8, 22.0, 2)]
    pid, t0 = 2, 17.8
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.07 + lt * 0.04 + bp * 0.045, sx=math.sin(t * 2.1) * 16)
    frame = apply_color_grade(frame, "mma_crimson", grain=0.015)
    frame = apply_arena_lighting(frame, t, mode="gold", intensity=0.50)
    frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.20, ember_intensity=0.85, smoke_color=(35, 125, 190))
    if lt < 0.20:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.20) * 0.60)
    return overlay_cooking_chef_hud(frame, t, checked_count=4, show_served=True)


# =====================================================================
# EDIT 39: MAPA SKARBÓW ("LEGENDA ZŁOTEJ KLATKI")
# =====================================================================
def render_edit_39(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 122.0, 6.0)

    if t < 11.4:
        prog = min(1.0, t / 10.2)
        p = photos[2].img if t < 8.5 else photos[1].img
        frame = render_pirate_map_scene(p, t, progress=prog)
        if t > 11.0:
            frame = apply_camera_flash(frame, (t - 11.0) / 0.40 * 0.90)
        return frame

    cuts = [(11.4, 14.4, 1), (14.4, 17.4, 6), (17.4, 22.0, 2)]
    pid, t0 = 2, 17.4
    for a, b, p in cuts:
        if a <= t < b:
            pid, t0 = p, a
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.07 + lt * 0.045 + bp * 0.04, sx=math.cos(t * 2.0) * 16)
    frame = apply_color_grade(frame, "mma_crimson", grain=0.015)
    frame = apply_arena_lighting(frame, t, mode="gold", intensity=0.60)
    frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.22, ember_intensity=0.90, smoke_color=(35, 125, 190))
    if lt < 0.22:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.22) * 0.60)
    frame = _title_pair(frame, "SKARB ODNALEZIONY!", "LEGENDA ZŁOTEJ KLATKI • BIELON",
                        t - 11.4, 10.7, y_main=1545, y_sub=1650, style="gold_bevel", size_main=84, size_sub=38)
    return frame


# =====================================================================
# EDIT 40: GALA OSCARÓW #40 ("I STATUETKĘ OTRZYMUJE...")
# =====================================================================
def render_edit_40(t: float, photos: Dict[int, PhotoAsset]) -> np.ndarray:
    bp = _beat_pulse(t, 94.0, 6.0)

    if t < 6.4:
        open_p = ease_out_cubic(max(0.0, min(1.0, (t - 1.4) / 3.8)))
        frame = render_oscar_envelope_reveal(t, open_p)
        if t > 6.0:
            frame = apply_camera_flash(frame, (t - 6.0) / 0.40 * 0.92)
        return frame

    stages = [
        (6.4, 10.2, 5, "OSCAR MMA #40", "CHARYZMA ROKU"),
        (10.2, 14.0, 3, "GALA MISTRZÓW", "KRÓL SHOW & KLATKI"),
        (14.0, 17.8, 1, "ZWYCIĘZCA KATEGORII", "NAJLEPSZY MAIN EVENT"),
        (17.8, 23.0, 2, "EDYCJA #40 • FINAŁ", "ABSOLUTNA LEGENDA"),
    ]
    pid, t0, badge, head = 2, 17.8, "EDYCJA #40 • FINAŁ", "ABSOLUTNA LEGENDA"
    for a, b, p, ba, he in stages:
        if a <= t < b:
            pid, t0, badge, head = p, a, ba, he
            break
    lt = t - t0
    frame = _shot(photos[pid], 1.05 + lt * 0.032 + bp * 0.025, sx=math.sin(t * 1.4) * 14)
    frame = apply_color_grade(frame, "broadcast_clean", grain=0.01)
    frame = apply_arena_lighting(frame, t, mode="gold", intensity=0.58)
    if lt < 0.25:
        frame = apply_camera_flash(frame, (1.0 - lt / 0.25) * 0.55)
    frame = overlay_oscar_gold_frame(frame, t, badge_text=badge, headline=head)
    return frame


def get_pack5_edits() -> List[EditSpec]:
    return [
        EditSpec(
            id="31_pokemon_card_holo", filename="31_POKEMON_CARD_HOLO.mp4",
            title="MEGA #21: KARTA HOLO EX",
            subtitle="Booster pack rozrywa się na żywo → Karta BIELON EX (9999 HP!) (132 BPM)",
            style_code="Seria 6 MEGA — 3D Rainbow Holo Card",
            audio_style="pokemon_chiptune", bpm=132.0, duration=22.0, cover_time=5.4,
            sfx_events=[(1.5, "riser", 0.75), (3.5, "impact-bass-1", 0.96), (3.6, "sparkle", 0.90),
                        (6.4, "whoosh-short", 0.80), (9.3, "whoosh-short", 0.80),
                        (12.2, "impact-bass-2", 0.95), (18.5, "chime", 0.85)],
            shots_summary=[
                {"time": "0.0–3.6s", "photo": "Booster Pack", "fx": "Srebrna paczka kolekcjonerska rozrywa się błyskiem światła", "text": "OTWÓRZ PACZKĘ! • BIELON EX"},
                {"time": "3.6–12.2s", "photo": "BielonIMG/1,4,2", "fx": "Tęczowa karta holograficzna 3D kołysząca się w świetle (HP 9999)", "text": "KARTA SECRET RARE • BIELON EX #031"},
                {"time": "12.2–22.0s", "photo": "BielonIMG/1,3,6,2", "fx": "Pełnoekranowy finał z paralaksą 2.5D i złotymi iskrami", "text": "WYGRYWASZ WALKĘ! • BIELON EX"},
            ],
            render_fn=render_edit_31,
        ),
        EditSpec(
            id="32_apple_faceid_unlock", filename="32_APPLE_FACEID_UNLOCK.mp4",
            title="MEGA #22: iPHONE FACE ID",
            subtitle="Face ID nie wytrzymuje aury → ODBLOKOWANO TRYB BESTII! (122 BPM)",
            style_code="Seria 6 MEGA — iOS Lockscreen & Face ID",
            audio_style="apple_tech", bpm=122.0, duration=22.0, cover_time=5.4,
            sfx_events=[(1.5, "notification", 0.85), (2.8, "notification", 0.85), (4.2, "error", 0.95),
                        (9.6, "ping", 0.85), (11.4, "impact-bass-1", 0.95), (18.6, "impact-bass-2", 0.90)],
            shots_summary=[
                {"time": "0.0–4.2s", "photo": "BielonIMG/7.jpg", "fx": "Ekran blokady iOS z powiadomieniami od Gali MMA i rywala", "text": "SKANOWANIE FACE ID…"},
                {"time": "4.2–7.6s", "photo": "BielonIMG/3.jpg", "fx": "Wstrząs błędu czerwonego skanera", "text": "BŁĄD: ZBYT DUŻA AURA!"},
                {"time": "7.6–11.4s", "photo": "BielonIMG/3.jpg", "fx": "Zielona weryfikacja i otwarcie kłódki", "text": "WYKRYTO MISTRZA • ODBLOKOWANO!"},
                {"time": "11.4–22.0s", "photo": "BielonIMG/1,4,6,2", "fx": "Pełnoekranowy Tryb Bestii 2.5D", "text": "AURA: 1000% • LUKAS BIELON"},
            ],
            render_fn=render_edit_32,
        ),
        EditSpec(
            id="33_monopoly_millionaire_deed", filename="33_MONOPOLY_MILLIONAIRE_DEED.mp4",
            title="MEGA #23: MONOPOLY KLATKI",
            subtitle="Karta Szansy + Dublet 6-6 + Akt Własności całej Areny MMA! (124 BPM)",
            style_code="Seria 6 MEGA — Monopoly Title Deed & Dice",
            audio_style="monopoly_swing", bpm=124.0, duration=22.0, cover_time=7.6,
            sfx_events=[(0.4, "whoosh-short", 0.78), (3.2, "pop", 0.85), (3.4, "pop", 0.85),
                        (5.6, "impact-bass-1", 0.92), (9.2, "whoosh", 0.75),
                        (13.0, "impact-bass-2", 0.96), (18.2, "chime", 0.85)],
            shots_summary=[
                {"time": "0.0–5.6s", "photo": "BielonIMG/5.jpg", "fx": "Pomarańczowa Karta Szansy + latające banknoty $1000 + rzut kostką 6-6", "text": "KARTA SZANSY • POBIERZ $1 000 000"},
                {"time": "5.6–13.0s", "photo": "BielonIMG/2,6", "fx": "Akt Własności: KLATKA BIELONA z tabelą czynszu", "text": "AKT WŁASNOŚCI • MAIN EVENT"},
                {"time": "13.0–22.0s", "photo": "BielonIMG/5,1,4", "fx": "Złoty finał zwycięstwa + iskry", "text": "CAŁA ARENA MOJA! • $1 000 000"},
            ],
            render_fn=render_edit_33,
        ),
        EditSpec(
            id="34_space_rocket_launch_nasa", filename="34_SPACE_ROCKET_LAUNCH_NASA.mp4",
            title="MEGA #24: RAKIETA NASA",
            subtitle="Odliczanie T-3..2..1 ZAPŁON! → Mach 25 prosto na orbitę! (128 BPM)",
            style_code="Seria 6 MEGA — NASA Rocket Launch HUD",
            audio_style="space_synthwave", bpm=128.0, duration=22.0, cover_time=6.4,
            sfx_events=[(0.3, "riser", 0.85), (3.7, "impact-bass-1", 0.98), (5.0, "impact-bass-2", 0.95),
                        (11.4, "whoosh-cinematic", 0.82), (17.8, "sparkle", 0.85)],
            shots_summary=[
                {"time": "0.0–5.0s", "photo": "BielonIMG/2,1", "fx": "Centrum Lotów APOLLO BIELON-34: odliczanie T-3..2..1 + ogień silników", "text": "T-3… T-2… T-1… ZAPŁON!!"},
                {"time": "5.0–17.8s", "photo": "BielonIMG/1,4,6,3", "fx": "Lot na wysokość 420 KM z prędkością MACH 25 + gwiazdy", "text": "PRZEKROCZONO MACH 10 • POZA ORBITĄ!"},
                {"time": "17.8–22.0s", "photo": "BielonIMG/2.jpg", "fx": "Orbitalny finał z telemetrią NASA", "text": "KOSMICZNY POZIOM • APOLLO BIELON"},
            ],
            render_fn=render_edit_34,
        ),
        EditSpec(
            id="35_anime_manga_speedlines", filename="35_ANIME_MANGA_SPEEDLINES.mp4",
            title="MEGA #25: MANGA & ANIME",
            subtitle="Czarno-biała Manga pęka od aury → SHONEN OVERDRIVE!! (148 BPM)",
            style_code="Seria 6 MEGA — B&W Manga to Anime Burst",
            audio_style="anime_rock", bpm=148.0, duration=22.0, cover_time=9.4,
            sfx_events=[(0.2, "impact-bass-1", 0.82), (2.7, "impact-bass-1", 0.85), (5.3, "riser", 0.82),
                        (8.0, "impact-bass-2", 0.98), (13.2, "whoosh-short", 0.82), (18.4, "sparkle", 0.88)],
            shots_summary=[
                {"time": "0.0–8.0s", "photo": "BielonIMG/1,4,2", "fx": "Japoński tusz, raster halftone i czarno-białe linie prędkości", "text": "BUM!! • CIOS!! • MOC 9000!!"},
                {"time": "8.0–18.4s", "photo": "BielonIMG/1,6,3,4", "fx": "Złota aura błyskawic rozrywa stronę w hiper-nasycone Anime!", "text": "OVERDRIVE!!"},
                {"time": "18.4–22.0s", "photo": "BielonIMG/2.jpg", "fx": "Finał Shonen Legendary z paralaksą 2.5D", "text": "SHONEN BIELON • POZIOM MOCY ∞"},
            ],
            render_fn=render_edit_35,
        ),
        EditSpec(
            id="36_dj_club_vinyl_equalizer", filename="36_DJ_CLUB_VINYL_EQUALIZER.mp4",
            title="MEGA #26: KLUB VIP DJ",
            subtitle="Lasery, 24-pasmowy equalizer i twin decki DJ na dropie 130 BPM!",
            style_code="Seria 7 MEGA — VIP Club Laser DJ Booth",
            audio_style="club_edm", bpm=130.0, duration=22.0, cover_time=9.0,
            sfx_events=[(5.5, "riser", 0.90), (7.5, "impact-bass-1", 0.98), (10.5, "whoosh-short", 0.78),
                        (13.5, "whoosh-short", 0.78), (16.5, "impact-bass-2", 0.92)],
            shots_summary=[
                {"time": "0.0–7.5s", "photo": "BielonIMG/8,5,7", "fx": "Rozgrzewka w Klubie VIP + odliczanie dropu na deckach A/B", "text": "DROP ZA 3… 2… 1…"},
                {"time": "7.5–16.5s", "photo": "BielonIMG/1,3,6", "fx": "Krzyżujące się lasery neonowe + 24-pasmowy equalizer na bicie", "text": "BASS DROP 100%!! • LASER SHOW"},
                {"time": "16.5–22.0s", "photo": "BielonIMG/2.jpg", "fx": "Klubowy finał VIP", "text": "BIELON VIP CLUB • KRÓL NOCY"},
            ],
            render_fn=render_edit_36,
        ),
        EditSpec(
            id="37_time_travel_delorean_88mph", filename="37_TIME_TRAVEL_DELOREAN_88MPH.mp4",
            title="MEGA #27: WEHIKUŁ 88 MPH",
            subtitle="Panel LED Time Circuits + 88 MPH + płonące ślady opon do 2026! (126 BPM)",
            style_code="Seria 7 MEGA — 88 MPH Time Machine HUD",
            audio_style="retrowave_88", bpm=126.0, duration=22.0, cover_time=8.2,
            sfx_events=[(4.8, "riser", 0.85), (6.8, "impact-bass-1", 0.98), (10.2, "glitch-1", 0.85),
                        (13.6, "glitch-2", 0.85), (17.0, "impact-bass-2", 0.94)],
            shots_summary=[
                {"time": "0.0–6.8s", "photo": "BielonIMG/5,8", "fx": "Licznik LED rozpędza się z 32 do 88 MPH + narastające błyskawice", "text": "CEL: MAIN EVENT 2026 • 88 MPH!"},
                {"time": "6.8–17.0s", "photo": "BielonIMG/4,3,1", "fx": "Płonące ślady opon + skok przez epoki 1985 → 2005 → 2026", "text": "1985 KLASYK → 2005 ULICA → 2026 MAIN EVENT"},
                {"time": "17.0–22.0s", "photo": "BielonIMG/2.jpg", "fx": "Finał przyszłości mistrza", "text": "POWRÓT MISTRZA • 88 MPH"},
            ],
            render_fn=render_edit_37,
        ),
        EditSpec(
            id="38_cooking_show_chef_menu", filename="38_COOKING_SHOW_CHEF_MENU.mp4",
            title="MEGA #28: KUCHNIA MISTRZA",
            subtitle="Parodia MasterChef: Przepis na Nokaut → 5 Gwiazdek Michelin! (116 BPM)",
            style_code="Seria 7 MEGA — MasterChef Recipe Parody",
            audio_style="cooking_funk", bpm=116.0, duration=22.0, cover_time=13.5,
            sfx_events=[(0.4, "pop", 0.78), (2.8, "pop", 0.82), (5.6, "pop", 0.82),
                        (8.4, "ping", 0.88), (11.2, "impact-bass-1", 0.95), (17.8, "chime", 0.90)],
            shots_summary=[
                {"time": "0.0–11.2s", "photo": "BielonIMG/7,5,8,1", "fx": "Karta przepisu odhacza 4 składniki mistrza (charyzma, ciężka ręka, luz, zero litości)", "text": "KUCHNIA MISTRZA • PRZEPIS NA NOKAUT"},
                {"time": "11.2–22.0s", "photo": "BielonIMG/4,6,2", "fx": "Ognisty blask patelni + 5 złotych gwiazdek Michelin", "text": "PODAJEMY NA GORĄCO! • 5 GWIAZDEK"},
            ],
            render_fn=render_edit_38,
        ),
        EditSpec(
            id="39_pirate_treasure_map_legend", filename="39_PIRATE_TREASURE_MAP_LEGEND.mp4",
            title="MEGA #29: MAPA SKARBÓW",
            subtitle="Pergaminowy szlak z różą wiatrów do znaku X: Skarb Mistrza! (122 BPM)",
            style_code="Seria 7 MEGA — Pirate Treasure Map Reveal",
            audio_style="pirate_epic", bpm=122.0, duration=22.0, cover_time=9.2,
            sfx_events=[(0.5, "whoosh-cinematic", 0.75), (5.8, "riser", 0.82),
                        (11.4, "impact-bass-1", 0.96), (14.4, "whoosh-short", 0.78), (17.4, "chime", 0.88)],
            shots_summary=[
                {"time": "0.0–11.4s", "photo": "BielonIMG/2,1", "fx": "Postarzany pergamin z obracającym się kompasem i czerwoną trasą do znaku X", "text": "MAPA SKARBÓW BIELONA • X = SKARB MISTRZA"},
                {"time": "11.4–22.0s", "photo": "BielonIMG/1,6,2", "fx": "Złota eksplozja skarbu + iskry + finał legendy", "text": "SKARB ODNALEZIONY • ZŁOTA KLATKA"},
            ],
            render_fn=render_edit_39,
        ),
        EditSpec(
            id="40_oscar_awards_gala_gold", filename="40_OSCAR_AWARDS_GALA_GOLD.mp4",
            title="MEGA #30: GALA OSCARÓW #40",
            subtitle="Wielki jubileusz #40! Złota koperta: I Statuetkę Otrzymuje… LUKAS BIELON! (94 BPM)",
            style_code="Seria 7 MEGA — Oscar Gold Gala #40 Finale",
            audio_style="oscar_orchestra", bpm=94.0, duration=23.0, cover_time=4.8,
            sfx_events=[(1.2, "riser", 0.78), (4.6, "sparkle", 0.90), (6.4, "impact-bass-1", 0.95),
                        (10.2, "whoosh-cinematic", 0.72), (14.0, "whoosh-cinematic", 0.72),
                        (17.8, "chime", 0.92), (17.9, "impact-bass-2", 0.92)],
            shots_summary=[
                {"time": "0.0–6.4s", "photo": "Złota Koperta", "fx": "Rozsuwająca się bordowa kurtyna i otwierana złota koperta z pieczęcią #40", "text": "I STATUETKĘ OTRZYMUJE… LUKAS BIELON"},
                {"time": "6.4–17.8s", "photo": "BielonIMG/5,3,1", "fx": "Scena Art-Deco w złotych reflektorach i deszczu konfetti", "text": "CHARYZMA ROKU • KRÓL SHOW • MAIN EVENT"},
                {"time": "17.8–23.0s", "photo": "BielonIMG/2.jpg", "fx": "Wielki jubileuszowy finał #40", "text": "ABSOLUTNA LEGENDA • EDYCJA #40"},
            ],
            render_fn=render_edit_40,
        ),
    ]
