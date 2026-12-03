"""Series 2 (Edits 06–10) & EXTRA 5 Surprise Concepts (Edits 11–15).

All 10 edits use BielonIMG 1–9 directly and introduce 10 brand-new visual
formats: VHS 1998, Spider-Verse Comic, Arcade Fighter Select, Cyberpunk 2099,
24K Luxury Gold, 3D Glossy Magazine Cover, iPhone Notification POV,
Western/Anime WANTED Bounty Poster, Spinning Vinyl Spotify Canvas, and
Multiverse Spark-Portal Rush + 3x3 All-9-Photos Infinity Wall!
"""

from __future__ import annotations

import math
import cv2
import numpy as np

from assets_prep import PhotoAsset
from scenes import EditSpec, _beat_pulse, _flash_from_cuts, _shake_from_hits
from vfx_engine import (
    W, H, clamp, lerp, ease_out_expo, ease_out_cubic, ease_in_out_cubic,
    render_camera_frame, apply_motion_blur, apply_radial_zoom_blur,
    apply_rgb_split, apply_glitch, apply_arena_lighting, apply_smoke_and_embers,
    apply_camera_flash, apply_color_grade, draw_shockwave_ring, draw_confetti,
    draw_sports_hud, composite_rgba,
)
from typography import (
    build_styled_text_sprite, render_kinetic_text, render_comic_burst,
    render_speech_bubble, render_meme_card,
)
from vfx_extra import (
    apply_vhs_look, apply_comic_halftone, draw_speedlines,
    render_diagonal_comic_split, render_comic_caption_box,
    draw_arcade_hud, draw_fighter_carousel, apply_cyber_scan,
    apply_gold_luxury, render_magazine_cover, render_phone_notifications,
    draw_glass_crack, render_wanted_poster, render_vinyl_stage,
    render_portal_transition, render_multiverse_grid, draw_lightning_arc,
)


# ==============================================================================
# EDIT 06 — BIELON 1998 • VHS TAPE (Retro 90s Underground Fight Club, 22s)
# ==============================================================================

def render_edit_06(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 118.0
    cuts = [0.0, 4.2, 8.6, 13.0, 17.4]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=18.0)
    bp = _beat_pulse(t, bpm, 6.0)

    if t < 4.2:
        p = clamp(t / 4.2)
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.10, 1.38, ease_in_out_cubic(p)),
                                    focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_vhs_look(frame, t, tracking=0.55 if t < 0.7 else 0.18, rec_time_s=t)
        frame = render_kinetic_text(frame, "TAŚMA ZNALEZIONA\nNA STRYCHU", t - 0.2, 3.8,
                                    W * 0.5, 1360, style="comic_yellow", font_key="barlow_black",
                                    font_size=88, enter="slide_left", exit_fx="slide_right")
    elif t < 8.6:
        lt = t - 4.2
        p = clamp(lt / 4.4)
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.42, 1.12, ease_out_cubic(p)) + 0.03 * bp,
                                    focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_vhs_look(frame, t, tracking=0.75 if lt < 0.4 else 0.22, rec_time_s=t)
        frame = render_kinetic_text(frame, "ROK 1998\nKLATKA BEZ ZASAD", lt - 0.15, 4.1,
                                    W * 0.5, 1370, style="red_banner", font_key="anton",
                                    font_size=88, enter="slam", exit_fx="zoom_out")
    elif t < 13.0:
        lt = t - 8.6
        p = clamp(lt / 4.4)
        frame = render_camera_frame(photos[6].img, zoom=lerp(1.08, 1.38, p) + 0.03 * bp,
                                    focus=photos[6].focus["eyes"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_vhs_look(frame, t, tracking=0.75 if lt < 0.4 else 0.20, rec_time_s=t)
        frame = render_kinetic_text(frame, "KLASYK, KTÓRY\nNIE STARZEJE SIĘ NIGDY", lt - 0.15, 4.1,
                                    W * 0.5, 1370, style="mma_poster", font_key="barlow_black",
                                    font_size=76, enter="letters", exit_fx="slide_down")
    elif t < 17.4:
        lt = t - 13.0
        p = clamp(lt / 4.4)
        frame = render_camera_frame(photos[5].img, zoom=lerp(1.28, 1.06, ease_out_cubic(p)),
                                    focus=photos[5].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_vhs_look(frame, t, tracking=0.65 if lt < 0.4 else 0.18, rec_time_s=t)
        frame = render_kinetic_text(frame, "STARA SZKOŁA\nNOWA ENERGIA", lt - 0.15, 4.1,
                                    W * 0.5, 1360, style="neon_gold", font_key="anton",
                                    font_size=96, enter="point_zoom", exit_fx="zoom_out")
    else:
        lt = t - 17.4
        p = clamp(lt / 4.6)
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 1.1))) + 0.025 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_vhs_look(frame, t, tracking=0.85 if lt < 0.45 else 0.15, rec_time_s=t)
        frame = render_kinetic_text(frame, "LUKAS BIELON\nOLD SCHOOL", lt - 0.15, 4.3,
                                    W * 0.5, 1330, style="metallic3d", font_key="anton",
                                    font_size=118, enter="slam", exit_fx="shatter")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.14, peak=0.55))


# ==============================================================================
# EDIT 07 — KOMIKS: KAPITAN BIELON (Spider-Verse Pop-Art Comic Book, 22s)
# ==============================================================================

def render_edit_07(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 132.0
    cuts = [0.0, 4.2, 8.8, 13.2, 17.6]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=26.0)
    bp = _beat_pulse(t, bpm, 7.0)

    if t < 4.2:
        p = clamp(t / 4.2)
        frame = render_camera_frame(photos[8].img, zoom=lerp(1.06, 1.32, p), focus=photos[8].focus["face"])
        frame = apply_comic_halftone(frame, strength=0.72)
        frame = render_comic_caption_box(frame, "ROZDZIAŁ 1: SPOKÓJ PRZED BURZĄ…", t, 4.0, cy=260)
        frame = render_speech_bubble(frame, "SERIO CHCESZ\nZACZYNAĆ?!", t - 0.8, 3.2, cx=660, cy=1430, tail_side="left", font_size=42)

    elif t < 8.8:
        # DIAGONAL 2-PANEL COMIC PAGE SPLIT (IMG 6 top vs IMG 2 bottom)!
        lt = t - 4.2
        p = clamp(lt / 4.6)
        top_p = apply_comic_halftone(render_camera_frame(photos[6].img, zoom=lerp(1.12, 1.32, p), focus=(0.50, 0.48)), 0.78)
        bot_p = apply_comic_halftone(render_camera_frame(photos[2].img, zoom=lerp(1.06, 1.24, p) + 0.04 * bp, focus=(0.50, 0.16)), 0.78)
        frame = render_diagonal_comic_split(top_p, bot_p, tilt_px=135)
        frame = render_comic_caption_box(frame, "ALE GDY DZWONI PIERWSZY GONG…", lt, 4.4, cy=230)
        frame = render_comic_burst(frame, "BAM!", lt - 0.25, 4.0, cx=815, cy=960, size=340, tilt=15.0)

    elif t < 13.2:
        # MANGA SPEEDLINES + KAPOW! on IMG 4!
        lt = t - 8.8
        zoom = lerp(1.58, 1.14, ease_out_expo(clamp(lt / 0.6))) + 0.05 * bp
        frame = render_camera_frame(photos[4].img, zoom=zoom, focus=photos[4].focus["full"],
                                    angle_deg=ang - 4.0, shift_x=dx, shift_y=dy)
        frame = apply_comic_halftone(frame, 0.80)
        frame = draw_speedlines(frame, t, center=(W // 2, 760), color=(45, 225, 255), count=50)
        frame = render_comic_burst(frame, "KAPOW!", lt - 0.1, 4.0, cx=260, cy=560,
                                   bg_color=(255, 224, 30), text_color=(220, 20, 35), size=390, tilt=-14.0)
        frame = render_kinetic_text(frame, "KAPITAN BIELON!", lt - 0.25, 4.0,
                                    W * 0.5, 1410, style="comic_yellow", font_key="bangers",
                                    font_size=132, enter="pop", exit_fx="zoom_out")

    elif t < 17.6:
        lt = t - 13.2
        zoom = lerp(1.42, 1.10, ease_out_expo(clamp(lt / 0.5))) + 0.04 * bp
        frame = render_camera_frame(photos[3].img, zoom=zoom, focus=photos[3].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_comic_halftone(frame, 0.72)
        frame = draw_speedlines(frame, t, center=(W // 2, 740), color=(255, 255, 255), count=38)
        frame = render_comic_caption_box(frame, "PUBLICZNOŚĆ SZALEJE!", lt, 4.2, cy=250)
        frame = render_comic_burst(frame, "K.O.!", lt - 0.2, 3.8, cx=825, cy=610,
                                   bg_color=(50, 235, 255), text_color=(16, 16, 22), size=340, tilt=12.0)

    else:
        lt = t - 17.6
        zoom = lerp(1.50, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp
        frame = render_camera_frame(photos[1].img, zoom=zoom, focus=photos[1].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_comic_halftone(frame, 0.68)
        frame = draw_confetti(frame, clamp(lt / 4.4))
        cv2.rectangle(frame, (18, 18), (W - 18, H - 18), (255, 255, 255), 24)
        cv2.rectangle(frame, (30, 30), (W - 30, H - 30), (12, 12, 16), 10)
        frame = render_kinetic_text(frame, "THE BIELON\nCOMICS #1", lt - 0.1, 4.1,
                                    W * 0.5, 1340, style="comic_yellow", font_key="bangers",
                                    font_size=126, enter="pop", exit_fx="zoom_out")
        frame = render_comic_caption_box(frame, "CIĄG DALSZY NASTĄPI…", lt - 0.6, 3.7, cy=250)

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.14, peak=0.65))


# ==============================================================================
# EDIT 08 — CHOOSE YOUR FIGHTER (Mortal Kombat / Tekken Arcade Select, 23s)
# ==============================================================================

def render_edit_08(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 140.0
    skin_ids = [8, 2, 3, 5, 6]
    skin_names = [
        "SKIN 1: WAKACYJNY LUZ",
        "SKIN 2: TRYB BESTII",
        "SKIN 3: KRÓL SHOW",
        "SKIN 4: NEON BOSS",
        "SKIN 5: LEGEND MODE",
    ]
    hits = [0.0, 1.9, 3.8, 5.7, 7.6, 9.6, 11.2, 14.0, 16.5, 19.0]
    dx, dy, ang = _shake_from_hits(t, hits, amp=26.0)
    bp = _beat_pulse(t, bpm, 7.5)

    if t < 9.6:
        # 0.0-9.6s CHARACTER SELECT SCREEN cycling through 5 Bielon skins!
        idx = min(4, int(t / 1.92))
        st = t - idx * 1.92
        pid = skin_ids[idx]
        zoom = lerp(1.32, 1.10, ease_out_expo(clamp(st / 0.45))) + 0.03 * bp
        frame = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus["face"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.0)
        frame = apply_arena_lighting(frame, t, "neon", 0.55)
        hdr = build_styled_text_sprite("WYBIERZ ZAWODNIKA", style="neon_cyan", font_key="anton", font_size=92, max_width=940)
        frame = composite_rgba(frame, hdr, W * 0.5, 240)
        frame = render_kinetic_text(frame, skin_names[idx], st, 1.88, W * 0.5, 1345,
                                    style="comic_yellow", font_key="barlow_black", font_size=70,
                                    enter="slide_left", exit_fx="slide_right")
        frame = draw_fighter_carousel(frame, photos, idx, skin_ids, t)

    elif t < 11.2:
        # 9.6-11.2s LOCKED IN -> "ROUND 1 • FIGHT!"
        lt = t - 9.6
        frame = render_camera_frame(photos[6].img, zoom=lerp(1.08, 1.44, ease_out_expo(lt / 0.8)) + 0.04 * bp,
                                    focus=photos[6].focus["eyes"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = draw_arcade_hud(frame, t, p1_hp=1.0, p2_hp=1.0, timer_val=99)
        frame = draw_shockwave_ring(frame, (W // 2, H // 2), clamp(lt / 0.5), (40, 215, 255))
        frame = render_kinetic_text(frame, "ROUND 1\nFIGHT!!", lt, 1.55, W * 0.5, 1180,
                                    style="flame", font_key="anton", font_size=155,
                                    enter="slam", exit_fx="zoom_out")

    elif t < 19.0:
        # 11.2-19.0s BOSS BATTLE COMBO RUSH — rival HP drains from 100% -> 0%!
        lt = t - 11.2
        p = clamp(lt / 7.8)
        seq = [(2, "fists"), (4, "chest"), (3, "hands"), (6, "eyes"), (2, "face"), (4, "tattoo")]
        si = min(len(seq) - 1, int(lt / 1.3))
        pid, fkey = seq[si]
        st = lt - si * 1.3
        zoom = lerp(1.55, 1.15, ease_out_expo(clamp(st / 0.45))) + 0.05 * bp
        frame = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus[fkey],
                                    angle_deg=ang + (-4.0 if si % 2 else 4.0), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.0)
        frame = apply_rgb_split(frame, int(14 * bp))
        combo_n = int(lerp(3, 99, p))
        p2_hp = max(0.0, 1.0 - p * 1.06)
        frame = draw_arcade_hud(frame, t, p1_hp=1.0, p2_hp=p2_hp, timer_val=max(80, 99 - int(lt * 2)), combo=combo_n)
        frame = render_kinetic_text(frame, "BIELON SPECIAL MOVE!", st, 1.25, W * 0.5, 1430,
                                    style="red_banner", font_key="barlow_italic", font_size=76,
                                    enter="slide_left", exit_fx="slide_right")

    else:
        # 19.0-23.0s K.O.! PERFECT VICTORY on IMG 1!
        lt = t - 19.0
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.55, 1.06, ease_out_expo(clamp(lt / 0.85))) + 0.03 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        frame = draw_confetti(frame, clamp(lt / 4.0))
        frame = draw_arcade_hud(frame, t, p1_hp=1.0, p2_hp=0.0, timer_val=83, combo=99)
        frame = render_kinetic_text(frame, "K.O.!!", lt, 3.8, W * 0.5, 1260,
                                    style="flame", font_key="anton", font_size=175,
                                    enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "PERFECT VICTORY • LUKAS BIELON", lt - 0.35, 3.5,
                                    W * 0.5, 1465, style="comic_yellow", font_key="barlow_black",
                                    font_size=58, enter="pop", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, hits, dur=0.12, peak=0.62))


# ==============================================================================
# EDIT 09 — BIELON 2099 • CYBER SCAN (Cyberpunk Biometric Hologram, 22s)
# ==============================================================================

def render_edit_09(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 130.0
    cuts = [0.0, 5.2, 10.6, 16.0]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=22.0)
    bp = _beat_pulse(t, bpm, 7.0)
    scan_y = 0.50 + 0.36 * math.sin(t * 2.1)

    if t < 5.2:
        p = clamp(t / 5.2)
        frame = render_camera_frame(photos[6].img, zoom=lerp(1.08, 1.38, p) + 0.03 * bp,
                                    focus=photos[6].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_cyber_scan(frame, t, scan_y)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 740), accent=(255, 220, 35), rec_label="SYSTEM 2099 • SKAN")
        frame = render_kinetic_text(frame, "SKANOWANIE\nZAWODNIKA…", t - 0.15, 4.9,
                                    W * 0.5, 1380, style="neon_cyan", font_key="barlow_black",
                                    font_size=104, enter="letters", exit_fx="zoom_out")

    elif t < 10.6:
        lt = t - 5.2
        p = clamp(lt / 5.4)
        frame = render_camera_frame(photos[7].img, zoom=lerp(1.42, 1.12, ease_out_cubic(p)) + 0.03 * bp,
                                    focus=photos[7].focus["neck"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_cyber_scan(frame, t, scan_y)
        if bp > 0.65:
            frame = apply_glitch(frame, intensity=0.35, seed=int(t * 30))
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 820), accent=(55, 45, 255), rec_label="WYKRYTO: LUKAS BIELON")
        frame = render_kinetic_text(frame, "ZAGROŻENIE:\nEKSTREMALNE", lt - 0.15, 5.1,
                                    W * 0.5, 1380, style="neon_red", font_key="anton",
                                    font_size=112, enter="slam", exit_fx="shatter")

    elif t < 16.0:
        lt = t - 10.6
        p = clamp(lt / 5.4)
        frame = render_camera_frame(photos[5].img, zoom=lerp(1.10, 1.32, p) + 0.03 * bp,
                                    focus=photos[5].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_cyber_scan(frame, t, scan_y)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 920), accent=(255, 220, 35), rec_label="ADRENALINA 9999%")
        frame = render_kinetic_text(frame, "POZIOM MOCY:\n9999%", lt - 0.15, 5.1,
                                    W * 0.5, 1390, style="neon_cyan", font_key="anton",
                                    font_size=116, enter="point_zoom", exit_fx="zoom_out")

    else:
        lt = t - 16.0
        p = clamp(lt / 6.0)
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.48, 1.08, ease_out_expo(clamp(lt / 1.1))) + 0.03 * bp,
                                    focus=photos[2].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_cyber_scan(frame, t, scan_y)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 740), accent=(255, 220, 35), rec_label="BIELON 2099 • READY")
        frame = render_kinetic_text(frame, "BIELON 2099", lt - 0.15, 5.6,
                                    W * 0.5, 1310, style="metallic3d", font_key="anton",
                                    font_size=136, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "PROJEKT: NIEZATRZYMANY", lt - 0.5, 5.2,
                                    W * 0.5, 1480, style="neon_cyan", font_key="barlow_black",
                                    font_size=62, enter="slide_left", exit_fx="slide_right")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.14, peak=0.62))


# ==============================================================================
# EDIT 10 — DROGA MISTRZA • GOLD EDITION (Luxury 24K Black & Gold Cinema, 23s)
# ==============================================================================

def render_edit_10(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [0.0, 5.8, 11.5, 17.2]
    if t < 5.8:
        p = clamp(t / 5.8)
        frame = render_camera_frame(photos[6].img, zoom=lerp(1.06, 1.24, ease_in_out_cubic(p)),
                                    focus=photos[6].focus["eyes"])
        frame = apply_gold_luxury(frame, t)
        frame = render_kinetic_text(frame, "WSZYSCY WIDZĄ\nZWYCIĘSTWO…", t - 0.35, 5.2,
                                    W * 0.5, 1410, style="neon_gold", font_key="barlow_black",
                                    font_size=92, enter="letters", exit_fx="zoom_out")
    elif t < 11.5:
        lt = t - 5.8
        p = clamp(lt / 5.7)
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.28, 1.08, ease_in_out_cubic(p)),
                                    focus=photos[4].focus["full"])
        frame = apply_gold_luxury(frame, t)
        frame = render_kinetic_text(frame, "MAŁO KTO\nWIDZI DROGĘ.", lt - 0.25, 5.2,
                                    W * 0.5, 1410, style="neon_gold", font_key="barlow_black",
                                    font_size=96, enter="slide_up", exit_fx="slide_down")
    elif t < 17.2:
        lt = t - 11.5
        p = clamp(lt / 5.7)
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.10, 1.30, ease_in_out_cubic(p)),
                                    focus=photos[2].focus["face"])
        frame = apply_gold_luxury(frame, t)
        frame = render_kinetic_text(frame, "ZERO WYMÓWEK.\n100% SERCA.", lt - 0.25, 5.2,
                                    W * 0.5, 1410, style="metallic3d", font_key="anton",
                                    font_size=106, enter="point_zoom", exit_fx="zoom_out")
    else:
        lt = t - 17.2
        p = clamp(lt / 5.8)
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.26, 1.05, ease_out_cubic(p)),
                                    focus=photos[1].focus["full"])
        frame = apply_gold_luxury(frame, t)
        frame = render_kinetic_text(frame, "LUKAS BIELON", lt - 0.2, 5.3,
                                    W * 0.5, 1310, style="neon_gold", font_key="anton",
                                    font_size=132, enter="slam", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "ZŁOTA ERA • GOLD EDITION", lt - 0.7, 4.8,
                                    W * 0.5, 1475, style="mma_poster", font_key="barlow_bold",
                                    font_size=56, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.22, peak=0.45))


# ==============================================================================
# EDIT 11 — EXTRA #1: ŻYWA OKŁADKA MAGAZYNU 3D (BIELON MAGAZINE, 22s)
# ==============================================================================

def render_edit_11(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    issues = [
        (6, True, "BIELON", "WYDANIE #01 • GRUDZIEŃ 2026", "OKŁADKA ROKU\nJak zdominować\nklatkę i TikToka?", "100%\nCHARYZMY", "KRÓL PRIME MMA"),
        (2, True, "FIGHTER", "WYDANIE #02 • SPECJALNE", "TRYB BESTII\nSpojrzenie przed\npierwszym gongiem", "LEVEL\nHARD", "NIE MA MIĘKKIEJ GRY"),
        (3, True, "SHOWMAN", "WYDANIE #03 • VIP EDITION", "CO ZA SHOW!\nKiedy cała hala\nbije brawo!", "1000%\nPEWNOŚCI", "MAIN CHARACTER"),
        (1, True, "CHAMPION", "WYDANIE #04 • KOLEKCJONERSKIE", "ZWYCIĘZCA\nHistoria, która\ndopiero się zaczyna", "LEGEND\nMODE", "LUKAS BIELON"),
    ]
    seg = 5.5
    idx = min(3, int(t / seg))
    lt = t - idx * seg
    pid, use_p, mast, tag, lb, rb, bot = issues[idx]
    frame = render_magazine_cover(photos[pid], lt, seg, mast, tag, lb, rb, bot, use_parallax=use_p)
    # Page-flip whoosh motion blur on transition
    if lt < 0.20:
        frame = apply_motion_blur(frame, 24.0, 0.0, (0.20 - lt) * 4.5)
    return apply_camera_flash(frame, _flash_from_cuts(t, [0.0, 5.5, 11.0, 16.5], dur=0.18, peak=0.65))


# ==============================================================================
# EDIT 12 — EXTRA #2: IPHONE POWIADOMIENIA + ROZBITY EKRAN POV (23s)
# ==============================================================================

def render_edit_12(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 126.0
    bp = _beat_pulse(t, bpm, 7.0)
    hits = [8.5, 11.4, 14.3, 17.2, 20.0]
    dx, dy, ang = _shake_from_hits(t, hits, amp=30.0)

    notifs = [
        (0.4, "Wiadomości", "RYWAL", "Ej Lukas, robimy spokojny sparing?", "teraz", False),
        (2.1, "Wiadomości", "LUKAS BIELON", "Jasne mordo, pełen luz...", "teraz", False),
        (3.9, "Instagram", "TRENER", "UWAGA! Bielon właśnie zdjął koszulkę!", "1s", False),
        (5.6, "Prime MMA", "SPONSOR", "Publiczność wstała z miejsc!", "teraz", False),
        (7.1, "ALARM", "SYSTEM KLATKI", "TRYB BESTII AKTYWOWANY! UCIEKAJ!", "PILNE", True),
    ]

    if t < 8.5:
        # 0.0-8.5s Blurred moody phone lockscreen with live popping push notifications!
        bg = render_camera_frame(photos[5].img, zoom=1.18, focus=photos[5].focus["full"])
        bg = cv2.GaussianBlur(bg, (35, 35), 0)
        bg = (bg.astype(np.float32) * 0.45).astype(np.uint8)
        frame = render_phone_notifications(bg, t, notifs)
        # Right at 8.15s: screen starts cracking before shattering!
        if t > 8.15:
            frame = draw_glass_crack(frame, (W // 2, H // 2), clamp((t - 8.15) / 0.30))
        return frame

    # 8.5-23.0s SCREEN SHATTERED INTO EXPLOSIVE BIELON MMA ACTION!
    lt = t - 8.5
    if lt < 2.9:
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.68, 1.15, ease_out_expo(clamp(lt / 0.6))) + 0.04 * bp,
                                    focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        if lt < 0.75:
            frame = draw_glass_crack(frame, (W // 2, H // 2), 1.0 - lt / 0.75)
        frame = render_kinetic_text(frame, "TYLKO SPARING?!", lt, 2.8, W * 0.5, 1380,
                                    style="flame", font_key="anton", font_size=122, enter="slam", exit_fx="zoom_out")
    elif lt < 5.8:
        st = lt - 2.9
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.52, 1.12, ease_out_expo(clamp(st / 0.5))) + 0.04 * bp,
                                    focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.35, 0.9)
        frame = render_kinetic_text(frame, "NIE MA TAKIEJ OPCJI!", st, 2.8, W * 0.5, 1390,
                                    style="red_banner", font_key="barlow_italic", font_size=92, enter="slide_left", exit_fx="slide_right")
    elif lt < 8.7:
        st = lt - 5.8
        frame = render_camera_frame(photos[3].img, zoom=lerp(1.48, 1.10, ease_out_expo(clamp(st / 0.5))) + 0.04 * bp,
                                    focus=photos[3].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.0)
        frame = render_comic_burst(frame, "BOOM!", st, 2.7, cx=810, cy=560, size=340, tilt=12.0)
        frame = render_kinetic_text(frame, "PLAN POSZEDŁ W PIACH!", st, 2.8, W * 0.5, 1390,
                                    style="comic_yellow", font_key="bangers", font_size=102, enter="pop", exit_fx="zoom_out")
    else:
        st = lt - 8.7
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.50, 1.06, ease_out_expo(clamp(st / 0.8))) + 0.03 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        frame = draw_confetti(frame, clamp(st / 5.8))
        frame = render_kinetic_text(frame, "LUKAS BIELON", st, 5.5, W * 0.5, 1300,
                                    style="metallic3d", font_key="anton", font_size=136, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "POWIADOMIENIE: MISTRZ WRÓCIŁ!", st - 0.35, 5.1,
                                    W * 0.5, 1480, style="red_banner", font_key="barlow_black", font_size=54,
                                    enter="slide_up", exit_fx="slide_down")

    return apply_camera_flash(frame, _flash_from_cuts(t, hits, dur=0.16, peak=0.80))


# ==============================================================================
# EDIT 13 — EXTRA #3: LIST GOŃCZY WANTED BOUNTY POSTER (22s)
# ==============================================================================

def render_edit_13(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [0.0, 4.6, 9.2, 13.8, 17.8]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=20.0)
    if t < 4.6:
        bounty = int(lerp(100_000, 1_000_000, ease_out_expo(t / 4.2)))
        frame = render_wanted_poster(photos[2], t, 4.6, bounty, "ZARZUT #1:\nZBYT GROŹNE SPOJRZENIE", "POSZUKIWANY")
    elif t < 9.2:
        lt = t - 4.6
        bounty = int(lerp(1_000_000, 10_000_000, ease_out_expo(lt / 4.2)))
        frame = render_wanted_poster(photos[3], lt, 4.6, bounty, "ZARZUT #2:\nKRADZIEŻ CAŁEGO SHOW NA GALI", "GROŹNY!")
    elif t < 13.8:
        lt = t - 9.2
        bounty = int(lerp(10_000_000, 50_000_000, ease_out_expo(lt / 4.2)))
        frame = render_wanted_poster(photos[7], lt, 4.6, bounty, "ZARZUT #3:\nPOZIOM PEWNOŚCI SIEBIE 1000%", "LEGEND")
    elif t < 17.8:
        lt = t - 13.8
        bounty = int(lerp(50_000_000, 99_999_999, ease_out_expo(lt / 3.6)))
        frame = render_wanted_poster(photos[6], lt, 4.0, bounty, "ZARZUT #4:\nBRAK HAMULCÓW W KLATCE!", "MAX BOUNTY!")
    else:
        # Burst out of the parchment into vibrant full-color victory!
        lt = t - 17.8
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.55, 1.06, ease_out_expo(clamp(lt / 0.85))),
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.35, 1.0)
        frame = render_kinetic_text(frame, "NIE DO ZŁAPANIA!", lt, 4.0, W * 0.5, 1300,
                                    style="flame", font_key="anton", font_size=122, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "LUKAS BIELON • 99 999 999 $", lt - 0.35, 3.6,
                                    W * 0.5, 1480, style="comic_yellow", font_key="barlow_black", font_size=62,
                                    enter="pop", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.15, peak=0.68))


# ==============================================================================
# EDIT 14 — EXTRA #4: PREMIERA PŁYTY • VINYL SPIN & SPOTIFY CANVAS (22s)
# ==============================================================================

def render_edit_14(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 134.0
    tracks = [
        (5, "01. BIELON MODE: ON", "LUKAS BIELON • DELUXE EDITION"),
        (6, "02. KING OF THE CAGE", "LUKAS BIELON • PRIME ANTHEM"),
        (3, "03. CO TU SIĘ DZIEJE?!", "LUKAS BIELON • LIVE IN ARENA"),
        (1, "04. LEGEND MODE (OUTRO)", "LUKAS BIELON • PLATINUM HIT"),
    ]
    seg = 5.5
    idx = min(3, int(t / seg))
    lt = t - idx * seg
    pid, track, artist = tracks[idx]
    square_art = render_camera_frame(photos[pid].img, zoom=1.18, focus=photos[pid].focus["face"], out_w=540, out_h=540)
    frame = render_vinyl_stage(photos[pid].img, square_art, t, bpm, track, artist, progress=t / 22.0)

    # Top "PREMIERA ALBUMU" pill
    top_sp = build_styled_text_sprite("NOW PLAYING • BIELON MMA", style="neon_cyan", font_key="barlow_black", font_size=52, max_width=880)
    frame = composite_rgba(frame, top_sp, W * 0.5, 225)
    return apply_camera_flash(frame, _flash_from_cuts(t, [0.0, 5.5, 11.0, 16.5], dur=0.14, peak=0.55))


# ==============================================================================
# EDIT 15 — EXTRA #5: BIELON-VERSE • MULTIWERSUM PORTALI (ALL 9 PHOTOS!, 23s)
# ==============================================================================

def render_edit_15(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 142.0
    bp = _beat_pulse(t, bpm, 7.5)
    universes = [
        (8, "ZIEMIA-08", "WAKACYJNY BOSS"),
        (5, "ZIEMIA-05", "KRÓL NEONÓW"),
        (9, "ZIEMIA-09", "KIEROWCA RAJDU"),
        (2, "ZIEMIA-02", "TRYB BESTII"),
        (3, "ZIEMIA-03", "MISTRZ SHOW"),
        (6, "ZIEMIA-06", "KING OF THE CAGE"),
    ]
    # 0.0-17.4s: 6 universes linked by SWIRLING FIERY DOCTOR STRANGE SPARK-PORTALS!
    seg = 2.9
    if t < 17.4:
        idx = min(5, int(t / seg))
        lt = t - idx * seg
        pid, code, title = universes[idx]
        cur_f = render_camera_frame(photos[pid].img, zoom=lerp(1.06, 1.28, lt / seg) + 0.03 * bp,
                                    focus=photos[pid].focus["face"])
        cur_f = apply_color_grade(cur_f, "cyber_neon" if idx % 2 else "mma_crimson", grain=0.0)
        # During first 0.95s of each universe (after the first), open the fiery spark portal from previous universe!
        if idx > 0 and lt < 0.95:
            prev_pid = universes[idx - 1][0]
            prev_f = render_camera_frame(photos[prev_pid].img, zoom=1.28, focus=photos[prev_pid].focus["face"])
            prev_f = apply_color_grade(prev_f, "cyber_neon" if (idx - 1) % 2 else "mma_crimson", grain=0.0)
            frame = render_portal_transition(prev_f, cur_f, lt / 0.95, t, center=(W // 2, H // 2 - 60))
        else:
            frame = cur_f

        if lt < 0.35 or bp > 0.72:
            frame = draw_lightning_arc(frame, (80, 320), (W - 80, 1480), seed=int(t * 30))
        frame = render_kinetic_text(frame, code, lt, seg - 0.1, W * 0.5, 300,
                                    style="red_banner", font_key="barlow_black", font_size=68,
                                    enter="slide_left", exit_fx="slide_right")
        frame = render_kinetic_text(frame, title, lt - 0.15, seg - 0.2, W * 0.5, 1410,
                                    style="flame" if idx % 2 else "neon_cyan", font_key="anton",
                                    font_size=112, enter="slam", exit_fx="zoom_out")
        return frame

    # 17.4-23.0s GRAND FINALE: 3x3 ALL-9-PHOTOS INFINITY WALL + LIGHTNING + PORTAL!
    lt = t - 17.4
    grid_f = render_multiverse_grid(photos, t, bp)
    if lt < 0.90:
        prev_f = render_camera_frame(photos[6].img, zoom=1.28, focus=photos[6].focus["face"])
        frame = render_portal_transition(prev_f, grid_f, lt / 0.90, t, center=(W // 2, H // 2))
    else:
        frame = grid_f
    if bp > 0.55:
        frame = draw_lightning_arc(frame, (0, 640), (W, 1280), seed=int(t * 30), color=(40, 215, 255))
    frame = apply_smoke_and_embers(frame, t, 0.25, 0.9)
    frame = render_kinetic_text(frame, "BIELON-VERSE", lt - 0.2, 5.2, W * 0.5, 900,
                                style="metallic3d", font_key="anton", font_size=156,
                                enter="slam", exit_fx="shatter")
    frame = render_kinetic_text(frame, "JEDEN BIELON • 9 WCIELEŃ • ZERO LIMITÓW", lt - 0.55, 4.8,
                                W * 0.5, 1085, style="red_banner", font_key="barlow_black",
                                font_size=48, enter="point_zoom", exit_fx="zoom_out")
    return apply_camera_flash(frame, _flash_from_cuts(t, [17.4], dur=0.18, peak=0.72))


# ==============================================================================
# PACK 2 REGISTRY (EDITS 06–15)
# ==============================================================================

def get_pack2_edits() -> list[EditSpec]:
    return [
        EditSpec(
            id="06_retro_vhs_90s",
            filename="06_RETRO_VHS_90S.mp4",
            title="BIELON 1998 • VHS",
            subtitle="Klimat kasety VHS z 1998 r., tracking, Boom-Bap & Old School (118 BPM)",
            style_code="Seria 2 — Retro 90s VHS Fight Tape",
            audio_style="vhs_boombap",
            bpm=118.0,
            duration=22.0,
            cover_time=5.4,
            sfx_events=[
                (0.02, "glitch-1", 0.72), (4.20, "glitch-2", 0.85), (4.25, "impact-bass-1", 0.88),
                (8.60, "glitch-3", 0.82), (13.00, "whoosh", 0.78), (17.40, "impact-bass-2", 0.95),
            ],
            shots_summary=[
                {"time": "0.0–4.2s", "photo": "BielonIMG/4.jpg", "fx": "Analogowy tracking VHS + data DEC 03 1998 + PLAY >", "text": "TAŚMA ZNALEZIONA NA STRYCHU"},
                {"time": "4.2–8.6s", "photo": "BielonIMG/2.jpg", "fx": "Cięcie z szumem taśmy + shake + czerwony baner", "text": "ROK 1998 • KLATKA BEZ ZASAD"},
                {"time": "8.6–13.0s", "photo": "BielonIMG/6.jpg", "fx": "Powolny zoom z analogowym RGB bleed", "text": "KLASYK, KTÓRY NIE STARZEJE SIĘ NIGDY"},
                {"time": "13.0–17.4s", "photo": "BielonIMG/5.jpg", "fx": "Oddalenie na neon w stylu 90s + złoty neon", "text": "STARA SZKOŁA • NOWA ENERGIA"},
                {"time": "17.4–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Finałowe zwycięstwo + metaliczny 3D + shatter", "text": "LUKAS BIELON • OLD SCHOOL"},
            ],
            render_fn=render_edit_06,
        ),
        EditSpec(
            id="07_comic_book_hero",
            filename="07_COMIC_BOOK_HERO.mp4",
            title="KAPITAN BIELON",
            subtitle="Komiks Spider-Verse: halftone, skośne kadry, speedlines & KAPOW! (132 BPM)",
            style_code="Seria 2 — Spider-Verse Pop-Art Comic",
            audio_style="comic_rock",
            bpm=132.0,
            duration=22.0,
            cover_time=10.2,
            sfx_events=[
                (0.05, "pop", 0.85), (4.20, "whoosh-cinematic", 0.88), (4.45, "impact-bass-1", 0.92),
                (8.80, "impact-bass-2", 0.95), (8.90, "pop", 0.90), (13.20, "whoosh-short", 0.85),
                (13.40, "impact-bass-1", 0.92), (17.60, "chime", 0.80), (17.70, "sparkle", 0.85),
            ],
            shots_summary=[
                {"time": "0.0–4.2s", "photo": "BielonIMG/8.jpg", "fx": "Shader komiksowy halftone + żółta ramka narratora + dymek", "text": "ROZDZIAŁ 1: SPOKÓJ PRZED BURZĄ…"},
                {"time": "4.2–8.8s", "photo": "BielonIMG/6 + 2", "fx": "Skośny dwukadrowy układ strony komiksu + BAM!", "text": "ALE GDY DZWONI PIERWSZY GONG…"},
                {"time": "8.8–13.2s", "photo": "BielonIMG/4.jpg", "fx": "Promieniste manga speedlines + KAPOW!", "text": "KAPITAN BIELON!"},
                {"time": "13.2–17.6s", "photo": "BielonIMG/3.jpg", "fx": "Komiksowy kadr z K.O.! i białymi liniami akcji", "text": "PUBLICZNOŚĆ SZALEJE!"},
                {"time": "17.6–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Okładka komiksu z konfetti i ramką", "text": "THE BIELON COMICS #1 • CIĄG DALSZY NASTĄPI"},
            ],
            render_fn=render_edit_07,
        ),
        EditSpec(
            id="08_game_fighter_select",
            filename="08_GAME_FIGHTER_SELECT.mp4",
            title="CHOOSE FIGHTER",
            subtitle="Gra Arcade MMA: wybór skina P1, paski HP, 99 HIT COMBO & K.O.! (140 BPM)",
            style_code="Seria 2 — Arcade Fighting Game UI",
            audio_style="arcade_synth",
            bpm=140.0,
            duration=23.0,
            cover_time=20.2,
            sfx_events=[
                (0.05, "ping", 0.85), (1.92, "click", 0.90), (3.84, "click", 0.90), (5.76, "click", 0.90),
                (7.68, "click", 0.90), (9.60, "impact-bass-1", 0.98), (11.20, "whoosh-short", 0.82),
                (12.50, "impact-bass-2", 0.85), (15.10, "impact-bass-2", 0.88), (19.00, "impact-bass-1", 1.00),
                (19.20, "chime", 0.90),
            ],
            shots_summary=[
                {"time": "0.0–9.6s", "photo": "BielonIMG/8,2,3,5,6", "fx": "Karuzela wyboru 5 skinów P1 z podświetleniem arcade", "text": "WYBIERZ ZAWODNIKA (5 skinów Bielona)"},
                {"time": "9.6–11.2s", "photo": "BielonIMG/6.jpg", "fx": "Paski HP + licznik czasu 99 + fala uderzeniowa", "text": "ROUND 1 • FIGHT!!"},
                {"time": "11.2–19.0s", "photo": "BielonIMG/2,4,3,6", "fx": "Spadający pasek HP rywala do 0% + licznik 99 HIT COMBO!", "text": "BIELON SPECIAL MOVE!"},
                {"time": "19.0–23.0s", "photo": "BielonIMG/1.jpg", "fx": "Konfetti + płomienny K.O.!! + Perfect Victory", "text": "K.O.!! • PERFECT VICTORY"},
            ],
            render_fn=render_edit_08,
        ),
        EditSpec(
            id="09_cyberpunk_hologram",
            filename="09_CYBERPUNK_HOLOGRAM.mp4",
            title="BIELON 2099",
            subtitle="Cyberpunk 2099: laserowy skaner biometryczny & deszcz Matrix (130 BPM)",
            style_code="Seria 2 — Cyberpunk 2099 Biometric Scan",
            audio_style="cyber_dark",
            bpm=130.0,
            duration=22.0,
            cover_time=17.4,
            sfx_events=[
                (0.05, "riser", 0.72), (5.20, "glitch-1", 0.92), (5.25, "impact-bass-1", 0.90),
                (10.60, "glitch-2", 0.88), (16.00, "impact-bass-2", 0.96), (16.20, "sparkle", 0.72),
            ],
            shots_summary=[
                {"time": "0.0–5.2s", "photo": "BielonIMG/6.jpg", "fx": "Laserowy skan biometryczny góra-dół + neonowy deszcz danych", "text": "SKANOWANIE ZAWODNIKA…"},
                {"time": "5.2–10.6s", "photo": "BielonIMG/7.jpg", "fx": "Zoom na tatuaż szyi + glitch RGB + celownik alarmowy", "text": "ZAGROŻENIE: EKSTREMALNE"},
                {"time": "10.6–16.0s", "photo": "BielonIMG/5.jpg", "fx": "Skan pod neonem Lukas Bielon + HUD 9999%", "text": "POZIOM MOCY: 9999%"},
                {"time": "16.0–22.0s", "photo": "BielonIMG/2.jpg", "fx": "Cyber-hologram finał + metaliczny 3D + shatter", "text": "BIELON 2099 • PROJEKT: NIEZATRZYMANY"},
            ],
            render_fn=render_edit_09,
        ),
        EditSpec(
            id="10_slowmo_epic_champion",
            filename="10_SLOWMO_EPIC_CHAMPION.mp4",
            title="DROGA MISTRZA",
            subtitle="Luksusowy kinowy klip Black & 24K Gold + złoty bokeh (96 BPM)",
            style_code="Seria 2 — Luxury 24K Black & Gold Cinema",
            audio_style="gold_orchestral",
            bpm=96.0,
            duration=23.0,
            cover_time=18.8,
            sfx_events=[
                (0.05, "whoosh-cinematic", 0.82), (5.80, "impact-bass-1", 0.85),
                (11.50, "whoosh-cinematic", 0.80), (17.20, "impact-bass-2", 0.92), (17.60, "sparkle", 0.75),
            ],
            shots_summary=[
                {"time": "0.0–5.8s", "photo": "BielonIMG/6.jpg", "fx": "Korekta Black & 24K Gold + unoszący się złoty bokeh", "text": "WSZYSCY WIDZĄ ZWYCIĘSTWO…"},
                {"time": "5.8–11.5s", "photo": "BielonIMG/4.jpg", "fx": "Powolny luksusowy odjazd kamery w złotej ramce", "text": "MAŁO KTO WIDZI DROGĘ."},
                {"time": "11.5–17.2s", "photo": "BielonIMG/2.jpg", "fx": "Kinowe zbliżenie na twarz i gardę + metaliczny 3D", "text": "ZERO WYMÓWEK. 100% SERCA."},
                {"time": "17.2–23.0s", "photo": "BielonIMG/1.jpg", "fx": "Finał zwycięstwa w 24K złocie i świetlistym bokeh", "text": "LUKAS BIELON • ZŁOTA ERA"},
            ],
            render_fn=render_edit_10,
        ),
        EditSpec(
            id="11_extra_magazine_3d_cover",
            filename="11_EXTRA_MAGAZINE_3D_COVER.mp4",
            title="EXTRA #1: MAGAZYN 3D",
            subtitle="Żywa okładka magazynu 3D — Łukasz przed winietą + blask papieru (122 BPM)",
            style_code="EXTRA #1 — Living 3D Magazine Cover",
            audio_style="fashion_house",
            bpm=122.0,
            duration=22.0,
            cover_time=1.8,
            sfx_events=[
                (0.02, "whoosh-cinematic", 0.85), (0.30, "click", 0.70), (5.50, "whoosh", 0.90),
                (5.75, "click", 0.75), (11.00, "whoosh", 0.90), (11.25, "click", 0.75),
                (16.50, "whoosh-cinematic", 0.92), (16.75, "sparkle", 0.75),
            ],
            shots_summary=[
                {"time": "0.0–5.5s", "photo": "BielonIMG/6.jpg", "fx": "Okładka BIELON #01 z głową Łukasza PRZED tytułem (2.5D) + kod kreskowy", "text": "KRÓL PRIME MMA • OKŁADKA ROKU"},
                {"time": "5.5–11.0s", "photo": "BielonIMG/2.jpg", "fx": "Przewrócenie na wydanie FIGHTER #02 + ruchomy połysk okładki", "text": "NIE MA MIĘKKIEJ GRY • LEVEL HARD"},
                {"time": "11.0–16.5s", "photo": "BielonIMG/3.jpg", "fx": "Wydanie VIP SHOWMAN #03 + naklejka 1000% PEWNOŚCI", "text": "MAIN CHARACTER"},
                {"time": "16.5–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Wydanie kolekcjonerskie CHAMPION #04", "text": "LUKAS BIELON • LEGEND MODE"},
            ],
            render_fn=render_edit_11,
        ),
        EditSpec(
            id="12_extra_tiktok_pov_chat",
            filename="12_EXTRA_TIKTOK_POV_CHAT.mp4",
            title="EXTRA #2: CZAT POV",
            subtitle="Ekran blokady iPhone + lawina powiadomień → rozbicie szkła i drop! (126 BPM)",
            style_code="EXTRA #2 — Viral iPhone Lockscreen POV",
            audio_style="pov_trap",
            bpm=126.0,
            duration=23.0,
            cover_time=7.6,
            sfx_events=[
                (0.40, "notification", 0.95), (2.10, "pop", 0.92), (3.90, "notification", 0.95),
                (5.60, "notification", 0.95), (7.10, "error", 0.95), (8.15, "glitch-1", 0.85),
                (8.50, "impact-bass-1", 1.00), (11.40, "whoosh", 0.85), (14.30, "pop", 0.88),
                (17.20, "impact-bass-2", 0.96), (17.50, "chime", 0.80),
            ],
            shots_summary=[
                {"time": "0.0–8.5s", "photo": "BielonIMG/5.jpg (tło)", "fx": "Ekran blokady 21:37 + 5 wyskakujących powiadomień → pękające szkło!", "text": "Spokojny sparing? → UWAGA! BIELON ZDJĄŁ KOSZULKĘ!"},
                {"time": "8.5–11.4s", "photo": "BielonIMG/2.jpg", "fx": "Rozbicie ekranu w potężny trap drop + shake + płomienie", "text": "TYLKO SPARING?!"},
                {"time": "11.4–14.3s", "photo": "BielonIMG/4.jpg", "fx": "Iskry i dym na ważeniu + czerwony baner", "text": "NIE MA TAKIEJ OPCJI!"},
                {"time": "14.3–17.2s", "photo": "BielonIMG/3.jpg", "fx": "Komiksowe BOOM! + neonowy twist", "text": "PLAN POSZEDŁ W PIACH!"},
                {"time": "17.2–23.0s", "photo": "BielonIMG/1.jpg", "fx": "Konfetti + metaliczny finał", "text": "LUKAS BIELON • POWIADOMIENIE: MISTRZ WRÓCIŁ!"},
            ],
            render_fn=render_edit_12,
        ),
        EditSpec(
            id="13_extra_wanted_bounty",
            filename="13_EXTRA_WANTED_BOUNTY.mp4",
            title="EXTRA #3: WANTED $",
            subtitle="List gończy Dziki Zachód / Anime Bounty — licznik do 99 999 999$! (114 BPM)",
            style_code="EXTRA #3 — Western / Anime Bounty Poster",
            audio_style="western_trap",
            bpm=114.0,
            duration=22.0,
            cover_time=15.4,
            sfx_events=[
                (0.05, "whoosh", 0.82), (0.45, "impact-bass-1", 0.92), (4.60, "whoosh-short", 0.85),
                (5.05, "impact-bass-2", 0.90), (9.20, "whoosh-short", 0.85), (9.65, "impact-bass-1", 0.92),
                (13.80, "whoosh-short", 0.85), (14.25, "impact-bass-2", 0.95), (17.80, "impact-bass-1", 1.00),
                (18.00, "sparkle", 0.80),
            ],
            shots_summary=[
                {"time": "0.0–4.6s", "photo": "BielonIMG/2.jpg", "fx": "Postarzany pergamin + licznik 100k→1M$ + pieczęć POSZUKIWANY", "text": "ZARZUT #1: ZBYT GROŹNE SPOJRZENIE"},
                {"time": "4.6–9.2s", "photo": "BielonIMG/3.jpg", "fx": "Licznik rośnie do 10 000 000$ + czerwona pieczęć GROŹNY!", "text": "ZARZUT #2: KRADZIEŻ CAŁEGO SHOW"},
                {"time": "9.2–13.8s", "photo": "BielonIMG/7.jpg", "fx": "Licznik do 50 000 000$ + pieczęć LEGEND", "text": "ZARZUT #3: PEWNOŚĆ SIEBIE 1000%"},
                {"time": "13.8–17.8s", "photo": "BielonIMG/6.jpg", "fx": "MAX BOUNTY 99 999 999$ na pergaminie", "text": "ZARZUT #4: BRAK HAMULCÓW W KLATCE!"},
                {"time": "17.8–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Przebicie z sepii w pełny kolor + iskry i ogień", "text": "NIE DO ZŁAPANIA! • LUKAS BIELON"},
            ],
            render_fn=render_edit_13,
        ),
        EditSpec(
            id="14_extra_spotify_vinyl",
            filename="14_EXTRA_SPOTIFY_VINYL.mp4",
            title="EXTRA #4: VINYL DROP",
            subtitle="Kręcący się winyl 3D + żywy wizualizer audio + Spotify Canvas (134 BPM)",
            style_code="EXTRA #4 — 3D Spinning Vinyl & Spotify Canvas",
            audio_style="vinyl_hiphop",
            bpm=134.0,
            duration=22.0,
            cover_time=7.0,
            sfx_events=[
                (0.05, "whoosh-cinematic", 0.85), (5.50, "whoosh-short", 0.85), (5.55, "impact-bass-1", 0.88),
                (11.00, "whoosh-short", 0.85), (11.05, "impact-bass-2", 0.88), (16.50, "impact-bass-1", 0.92),
                (16.70, "sparkle", 0.78),
            ],
            shots_summary=[
                {"time": "0.0–5.5s", "photo": "BielonIMG/5.jpg", "fx": "Kręcąca się płyta winylowa + okrągły spektrometr reagujący na bit", "text": "01. BIELON MODE: ON (Deluxe Edition)"},
                {"time": "5.5–11.0s", "photo": "BielonIMG/6.jpg", "fx": "Zmiana okładki winylu i etykiety środka na bicie 134 BPM", "text": "02. KING OF THE CAGE (Prime Anthem)"},
                {"time": "11.0–16.5s", "photo": "BielonIMG/3.jpg", "fx": "Szklana karta odtwarzacza Spotify z paskiem postępu", "text": "03. CO TU SIĘ DZIEJE?! (Live in Arena)"},
                {"time": "16.5–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Platynowy finał płyty + pulsujące widmo audio", "text": "04. LEGEND MODE (Platinum Hit)"},
            ],
            render_fn=render_edit_14,
        ),
        EditSpec(
            id="15_extra_multiverse_portal",
            filename="15_EXTRA_MULTIVERSE_PORTAL.mp4",
            title="EXTRA #5: BIELON-VERSE",
            subtitle="Multiwersum ognistych portali + ściana 3×3 wszystkich 9 zdjęć! (142 BPM)",
            style_code="EXTRA #5 — Multiverse Spark-Portals & 3×3 Wall",
            audio_style="multiverse_edm",
            bpm=142.0,
            duration=23.0,
            cover_time=19.2,
            sfx_events=[
                (0.02, "impact-bass-1", 0.92), (2.90, "whoosh-cinematic", 0.92), (5.80, "whoosh-cinematic", 0.92),
                (8.70, "impact-bass-2", 0.95), (11.60, "whoosh-cinematic", 0.92), (14.50, "impact-bass-1", 0.95),
                (17.10, "riser", 0.85), (17.40, "impact-bass-1", 1.00), (17.50, "sparkle", 0.90),
            ],
            shots_summary=[
                {"time": "0.0–5.8s", "photo": "BielonIMG/8 → 5", "fx": "Ognisty wirujący portal iskier otwierający przejście między światami", "text": "ZIEMIA-08 WAKACYJNY BOSS → ZIEMIA-05 KRÓL NEONÓW"},
                {"time": "5.8–11.6s", "photo": "BielonIMG/9 → 2", "fx": "Skoki przez portale z błyskawicami między wymiarami", "text": "ZIEMIA-09 KIEROWCA RAJDU → ZIEMIA-02 TRYB BESTII"},
                {"time": "11.6–17.4s", "photo": "BielonIMG/3 → 6", "fx": "Portale iskier + elektryczne łuki na bicie 142 BPM", "text": "ZIEMIA-03 MISTRZ SHOW → ZIEMIA-06 KING OF THE CAGE"},
                {"time": "17.4–23.0s", "photo": "WSZYSTKIE 9 (1–9)", "fx": "Otwarcie portalu na żywą ścianę 3×3 ze wszystkimi 9 zdjęciami Bielona!", "text": "BIELON-VERSE • JEDEN BIELON • 9 WCIELEN • ZERO LIMITÓW"},
            ],
            render_fn=render_edit_15,
        ),
    ]
