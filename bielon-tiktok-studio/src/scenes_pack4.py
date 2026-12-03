"""Series 4 & 5 — 10 New Creative Viral Formats (Edits 21–30).

  21. 21_TINDER_MATCH_MMA         — Swipe App UI -> SUPER LIKE -> IT'S A FIGHT!!
  22. 22_WINDOWS_XP_BSOD_CRASH    — BIELON.EXE Overload -> Blue Screen -> Beast Reboot!
  23. 23_PASSPORT_VIP_CONTROL     — Champion Passport Booklet + Slamming Customs Stamps
  24. 24_GTA_MISSION_PASSED       — GTA Poster Cel-Shade + 5 Stars + MISJA ZALICZONA!
  25. 25_POLAROID_PHOTO_DROP      — Falling & Developing 3D Instant Polaroid Photos
  26. 26_XRAY_THERMAL_PREDATOR    — FLIR Thermal Heat-Vision Scanner (999°C Overheat!)
  27. 27_TIKTOK_LIVE_GIFTS_STORM  — TikTok LIVE 99.9K Viewers + Fan Chat + Gift Storm!
  28. 28_WEATHER_STORM_ALERT      — TV Weather Alert Studio: HURAGAN BIELON Cat 5!
  29. 29_MATRIX_CODE_BULLET       — Matrix Green Digital Code Rain -> Red Pill Break-out!
  30. 30_HALL_OF_FAME_MUSEUM      — Luxury 3D Hall of Fame Museum Gold Frames Gallery!
"""

from __future__ import annotations

import numpy as np

from assets_prep import PhotoAsset
from scenes import EditSpec, _beat_pulse, _flash_from_cuts, _shake_from_hits
from vfx_engine import (
    W, H, clamp, lerp, ease_out_expo, ease_out_cubic, ease_in_out_cubic,
    render_camera_frame, apply_glitch, apply_rgb_split, apply_smoke_and_embers,
    apply_camera_flash, apply_color_grade, draw_shockwave_ring, draw_confetti,
)
from vfx_extra import draw_lightning_arc
from typography import render_kinetic_text, render_comic_burst
from vfx_pack4 import (
    render_swipe_card_stage, render_bsod_screen, render_passport_page,
    apply_gta_look, render_polaroid_desk, apply_thermal_predator,
    apply_tiktok_live_ui, apply_weather_storm_hud, apply_matrix_code,
    render_museum_frame,
)


# ==============================================================================
# EDIT 21 — APKA FIGHTMATCH: „IT'S A FIGHT!!” (22s)
# ==============================================================================

def render_edit_21(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [3.6, 7.2, 10.6, 14.5, 18.2]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=24.0)
    bp = _beat_pulse(t, 126.0, 7.0)

    if t < 3.6:
        frame = render_swipe_card_stage(photos[8], t, 3.6, "SPOKOJNY WIECZÓR", "Chill pod palmami • Zero stresu", "left")
    elif t < 7.2:
        frame = render_swipe_card_stage(photos[9], t - 3.6, 3.6, "LEKKI SPARING", "Obiecuję, bez mocnych ciosów…", "left")
    elif t < 10.6:
        frame = render_swipe_card_stage(photos[6], t - 7.2, 3.4, "LUKAS BIELON, 99", "KRÓL PRIME MMA • TRYB BESTII", "super")
    elif t < 14.5:
        lt = t - 10.6
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.52, 1.10, ease_out_expo(clamp(lt / 0.6))) + 0.04 * bp,
                                    focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = draw_shockwave_ring(frame, (W // 2, H // 2), clamp(lt / 0.5), (50, 210, 255))
        frame = render_kinetic_text(frame, "IT'S A FIGHT!!", lt, 3.7, W * 0.5, 1340,
                                    style="neon_cyan", font_key="anton", font_size=142, enter="slam", exit_fx="zoom_out")
    elif t < 18.2:
        lt = t - 14.5
        frame = render_camera_frame(photos[3].img, zoom=lerp(1.44, 1.12, ease_out_expo(clamp(lt / 0.5))) + 0.04 * bp,
                                    focus=photos[3].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.0)
        frame = render_kinetic_text(frame, "100% DOPASOWANIA\nDO KLATKI!", lt, 3.5, W * 0.5, 1370,
                                    style="comic_yellow", font_key="barlow_black", font_size=88, enter="pop", exit_fx="zoom_out")
    else:
        lt = t - 18.2
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        frame = draw_confetti(frame, clamp(lt / 3.8))
        frame = render_kinetic_text(frame, "LUKAS BIELON", lt, 3.6, W * 0.5, 1300,
                                    style="metallic3d", font_key="anton", font_size=132, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "SUPER LIKE • MAIN EVENT", lt - 0.3, 3.3, W * 0.5, 1480,
                                    style="red_banner", font_key="barlow_black", font_size=58, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.16, peak=0.72))


# ==============================================================================
# EDIT 22 — BLUE SCREEN SYSTEMU: BIELON.EXE CRASH (22s)
# ==============================================================================

def render_edit_22(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [2.6, 8.8, 13.0, 17.4]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=28.0)
    bp = _beat_pulse(t, 138.0, 7.5)

    if t < 2.6:
        # 0.0–2.6s System starts glitching on IMG 5 -> crashes!
        frame = render_camera_frame(photos[5].img, zoom=lerp(1.08, 1.38, t / 2.6), focus=photos[5].focus["face"])
        if t > 1.4:
            frame = apply_glitch(frame, clamp((t - 1.4) / 1.0), int(t * 40))
        frame = render_kinetic_text(frame, "PRZECIĄŻENIE SYSTEMU…", t, 2.5, W * 0.5, 1410,
                                    style="red_banner", font_key="anton", font_size=84, enter="slam", exit_fx="zoom_out")
    elif t < 8.8:
        # 2.6–8.8s Classic hilarious Blue Screen of Death!
        return render_bsod_screen(t, clamp((t - 2.6) / 6.0))
    elif t < 13.0:
        # 8.8–13.0s REBOOTED IN BEAST MODE!
        lt = t - 8.8
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.62, 1.12, ease_out_expo(clamp(lt / 0.55))) + 0.05 * bp,
                                    focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.0)
        frame = apply_rgb_split(frame, int(18 * bp))
        frame = render_kinetic_text(frame, "TRYB BESTII\nZAŁADOWANY!", lt, 4.0, W * 0.5, 1360,
                                    style="flame", font_key="anton", font_size=118, enter="slam", exit_fx="shatter")
    elif t < 17.4:
        lt = t - 13.0
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.48, 1.10, ease_out_expo(clamp(lt / 0.5))) + 0.04 * bp,
                                    focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.35, 0.95)
        frame = render_kinetic_text(frame, "BŁĄD 404:\nRYWAL NIE ZNALEZIONY", lt, 4.2, W * 0.5, 1370,
                                    style="neon_cyan", font_key="barlow_black", font_size=82, enter="slide_left", exit_fx="slide_right")
    else:
        lt = t - 17.4
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.50, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = draw_confetti(frame, clamp(lt / 4.6))
        frame = render_kinetic_text(frame, "BIELON.EXE", lt, 4.4, W * 0.5, 1300,
                                    style="metallic3d", font_key="anton", font_size=142, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "SYSTEM PRZEJĘTY W 100%", lt - 0.3, 4.0, W * 0.5, 1480,
                                    style="red_banner", font_key="barlow_black", font_size=58, enter="pop", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.16, peak=0.82))


# ==============================================================================
# EDIT 23 — PASZPORT MISTRZA • ODPRAWA VIP (22s)
# ==============================================================================

def render_edit_23(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.5, 9.0, 13.5, 17.8]
    if t < 4.5:
        frame = render_passport_page(photos[6], t, "MAIN EVENT", "OKTAGON VIP", (210, 26, 42))
    elif t < 9.0:
        frame = render_passport_page(photos[2], t - 4.5, "TRYB BESTII", "STREFA WALKI", (28, 68, 185))
    elif t < 13.5:
        frame = render_passport_page(photos[3], t - 9.0, "KRÓL SHOW", "CAŁA HALA VIP", (20, 135, 72))
    elif t < 17.8:
        frame = render_passport_page(photos[1], t - 13.5, "ZATWIERDZONO!", "HALL OF FAME", (195, 32, 42))
    else:
        lt = t - 17.8
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))),
                                    focus=photos[1].focus["full"])
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        frame = draw_confetti(frame, clamp(lt / 4.2))
        frame = render_kinetic_text(frame, "WIZA DO ZWYCIĘSTWA", lt, 4.0, W * 0.5, 1310,
                                    style="neon_gold", font_key="anton", font_size=108, enter="slam", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "LUKAS BIELON • VIP PASS", lt - 0.3, 3.7, W * 0.5, 1480,
                                    style="red_banner", font_key="barlow_black", font_size=58, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.14, peak=0.65))


# ==============================================================================
# EDIT 24 — GTA: „MISJA ZALICZONA! +RESPECT” (22s)
# ==============================================================================

def render_edit_24(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.2, 8.4, 12.6, 16.8]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=20.0)

    if t < 4.2:
        p = clamp(t / 4.2)
        frame = render_camera_frame(photos[9].img, zoom=lerp(1.08, 1.28, p), focus=photos[9].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_gta_look(frame, stars_lit=1, cash=int(lerp(10000, 150000, p)))
        frame = render_kinetic_text(frame, "MISJA: PRZEJĄĆ GALĘ", t - 0.1, 3.9, W * 0.5, 1420,
                                    style="comic_yellow", font_key="barlow_black", font_size=82, enter="slide_left", exit_fx="slide_right")
    elif t < 8.4:
        lt = t - 4.2
        p = clamp(lt / 4.2)
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.30, 1.10, p), focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_gta_look(frame, stars_lit=3, cash=int(lerp(150000, 450000, p)))
        frame = render_kinetic_text(frame, "POZIOM POSZUKIWAŃ:\n3 GWIAZDKI", lt - 0.1, 3.9, W * 0.5, 1400,
                                    style="red_banner", font_key="anton", font_size=86, enter="slam", exit_fx="zoom_out")
    elif t < 12.6:
        lt = t - 8.4
        p = clamp(lt / 4.2)
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.12, 1.36, p), focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_gta_look(frame, stars_lit=5, cash=int(lerp(450000, 999999, p)))
        frame = render_kinetic_text(frame, "5 GWIAZDEK • MAX HYPE!", lt - 0.1, 3.9, W * 0.5, 1420,
                                    style="flame", font_key="anton", font_size=96, enter="point_zoom", exit_fx="zoom_out")
    elif t < 16.8:
        lt = t - 12.6
        p = clamp(lt / 4.2)
        frame = render_camera_frame(photos[3].img, zoom=lerp(1.32, 1.10, p), focus=photos[3].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_gta_look(frame, stars_lit=5, cash=999999)
        frame = render_kinetic_text(frame, "CAŁE MIASTO PATRZY!", lt - 0.1, 3.9, W * 0.5, 1420,
                                    style="comic_yellow", font_key="barlow_black", font_size=88, enter="pop", exit_fx="zoom_out")
    else:
        lt = t - 16.8
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.36, 1.06, ease_out_expo(clamp(lt / 0.8))),
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_gta_look(frame, stars_lit=5, cash=999999)
        frame = render_kinetic_text(frame, "MISJA ZALICZONA!", lt, 4.9, W * 0.5, 1260,
                                    style="neon_gold", font_key="anton", font_size=126, enter="slam", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "SZACUNEK +9999 • LUKAS BIELON", lt - 0.4, 4.5, W * 0.5, 1455,
                                    style="mma_poster", font_key="barlow_black", font_size=62, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.14, peak=0.62))


# ==============================================================================
# EDIT 25 — SPADAJĄCE POLAROIDY 3D (22s)
# ==============================================================================

def render_edit_25(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    drops = [
        (0.2, 8, "Cisza przed burzą", 460, 760, -7.0),
        (3.6, 5, "Król neonów", 620, 930, 6.0),
        (7.0, 2, "Tryb Bestii ON", 470, 1060, -5.0),
        (10.4, 3, "Cała hala w górę!", 610, 1140, 7.0),
        (13.8, 1, "KRÓL KLATKI!", 540, 1020, -2.0),
    ]
    if t < 17.6:
        frame = render_polaroid_desk(photos, t, drops)
        frame = render_kinetic_text(frame, "HISTORIA BIELONA", 0.5, 17.0, W * 0.5, 185,
                                    style="neon_gold", font_key="anton", font_size=92, enter="slide_up", exit_fx="zoom_out")
        return apply_camera_flash(frame, _flash_from_cuts(t, [0.2, 3.6, 7.0, 10.4, 13.8], dur=0.12, peak=0.48))

    # 17.6–22.0s Final Polaroid springs to full-screen vivid color!
    lt = t - 17.6
    frame = render_camera_frame(photos[1].img, zoom=lerp(1.42, 1.06, ease_out_expo(clamp(lt / 0.8))),
                                focus=photos[1].focus["full"])
    frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
    frame = draw_confetti(frame, clamp(lt / 4.4))
    frame = render_kinetic_text(frame, "KAŻDY KADR\nTO HISTORIA", lt, 4.2, W * 0.5, 1320,
                                style="metallic3d", font_key="anton", font_size=118, enter="slam", exit_fx="zoom_out")
    return apply_camera_flash(frame, _flash_from_cuts(t, [17.6], dur=0.18, peak=0.72))


# ==============================================================================
# EDIT 26 — TERMOWIZJA PREDATORA (FLIR Heat-Cam 999°C, 22s)
# ==============================================================================

def render_edit_26(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.4, 8.8, 13.2, 17.4]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=22.0)
    bp = _beat_pulse(t, 134.0, 7.0)

    if t < 4.4:
        p = clamp(t / 4.4)
        raw = render_camera_frame(photos[6].img, zoom=lerp(1.08, 1.32, p) + 0.03 * bp, focus=photos[6].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_thermal_predator(raw, t, lerp(36.6, 185.0, p), "WYKRYTO: WYSOKA TEMPERATURA")
        frame = render_kinetic_text(frame, "SKAN TERMOWIZYJNY", t - 0.1, 4.1, W * 0.5, 1410,
                                    style="neon_gold", font_key="anton", font_size=98, enter="letters", exit_fx="zoom_out")
    elif t < 8.8:
        lt = t - 4.4
        p = clamp(lt / 4.4)
        raw = render_camera_frame(photos[4].img, zoom=lerp(1.36, 1.12, p) + 0.03 * bp, focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_thermal_predator(raw, t, lerp(185.0, 520.0, p), "ADRENALINA POZA SKALĄ!")
        frame = render_kinetic_text(frame, "OGIEŃ W ŻYŁACH!", lt - 0.1, 4.1, W * 0.5, 1410,
                                    style="flame", font_key="anton", font_size=118, enter="slam", exit_fx="zoom_out")
    elif t < 13.2:
        lt = t - 8.8
        p = clamp(lt / 4.4)
        raw = render_camera_frame(photos[2].img, zoom=lerp(1.12, 1.44, p) + 0.04 * bp, focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_thermal_predator(raw, t, lerp(520.0, 999.9, p), "ALARM: PRZEGRZANIE CZUJNIKA 999 C!")
        frame = render_kinetic_text(frame, "TRYB PREDATORA", lt - 0.1, 4.1, W * 0.5, 1410,
                                    style="red_banner", font_key="anton", font_size=104, enter="point_zoom", exit_fx="shatter")
    elif t < 17.4:
        lt = t - 13.2
        raw = render_camera_frame(photos[3].img, zoom=lerp(1.44, 1.10, ease_out_expo(clamp(lt / 0.6))) + 0.04 * bp,
                                  focus=photos[3].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(raw, "mma_crimson", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.35, 1.0)
        frame = render_kinetic_text(frame, "CZUJNIK SPALONY!!", lt, 4.0, W * 0.5, 1400,
                                    style="flame", font_key="anton", font_size=116, enter="slam", exit_fx="zoom_out")
    else:
        lt = t - 17.4
        raw = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp,
                                  focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(raw, "crazy_contrast", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.30, 1.0)
        frame = render_kinetic_text(frame, "999°C • BIELON", lt, 4.4, W * 0.5, 1340,
                                    style="flame", font_key="anton", font_size=136, enter="slam", exit_fx="shatter")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.15, peak=0.72))


# ==============================================================================
# EDIT 27 — BURZA PREZENTÓW TIKTOK LIVE (99.9K Widzów!, 22s)
# ==============================================================================

def render_edit_27(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.5, 9.0, 13.5, 17.6]
    bp = _beat_pulse(t, 132.0, 7.0)
    viewers = lerp(12.4, 99.9, clamp(t / 16.0))

    if t < 4.5:
        frame = render_camera_frame(photos[5].img, zoom=lerp(1.06, 1.24, t / 4.5) + 0.02 * bp, focus=photos[5].focus["face"])
        frame = apply_tiktok_live_ui(frame, t, viewers, ("team_bielon", "RÓŻA", "x99"),
                                     [("kuba_mma", "Lecimy z tym LIVE!!"), ("marta99", "Lukas dawaj na ring!"), ("prime_fan", "OGIEŃ NA CZACIE!")])
    elif t < 9.0:
        lt = t - 4.5
        frame = render_camera_frame(photos[7].img, zoom=lerp(1.24, 1.08, lt / 4.5) + 0.03 * bp, focus=photos[7].focus["face"])
        frame = apply_tiktok_live_ui(frame, t, viewers, ("król_gali", "ZŁOTY LEW", "x10"),
                                     [("piotrek", "CO ZA PREZENT!!"), ("dawid_k", "Cały TikTok tu siedzi!"), ("ola_vip", "BIELON KRÓL LIVE!")])
    elif t < 13.5:
        lt = t - 9.0
        frame = render_camera_frame(photos[3].img, zoom=lerp(1.10, 1.32, lt / 4.5) + 0.03 * bp, focus=photos[3].focus["face"])
        frame = apply_tiktok_live_ui(frame, t, viewers, ("prime_mma", "KORONA MISTRZA", "x50"),
                                     [("marek_90", "99 TYSIĘCY WIDZÓW!!"), ("kacper", "SZALEŃSTWO NA EKRANIE!"), ("team_lukas", "JEDZIEMY PO PAS!")])
    elif t < 17.6:
        lt = t - 13.5
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.42, 1.12, ease_out_expo(clamp(lt / 0.6))) + 0.04 * bp, focus=photos[2].focus["face"])
        frame = apply_tiktok_live_ui(frame, t, 99.9, ("wszyscy_fani", "GALAKTYKA", "x999"),
                                     [("fani_pl", "TRYB BESTII NA LIVE!"), ("vip_user", "REKORD POLSKI!"), ("lukas_fan", "LEGEND MODE ON!")])
    else:
        lt = t - 17.6
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp, focus=photos[1].focus["full"])
        frame = draw_confetti(frame, clamp(lt / 4.4))
        frame = apply_tiktok_live_ui(frame, t, 99.9, None, [])
        frame = render_kinetic_text(frame, "KRÓL TIKTOK LIVE!", lt, 4.2, W * 0.5, 1330,
                                    style="neon_gold", font_key="anton", font_size=118, enter="slam", exit_fx="shatter")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.14, peak=0.62))


# ==============================================================================
# EDIT 28 — PROGNOZA POGODY: „HURAGAN BIELON” (Cat 5 Storm, 22s)
# ==============================================================================

def render_edit_28(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.4, 8.8, 13.2, 17.4]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=26.0)
    bp = _beat_pulse(t, 140.0, 7.5)

    if t < 4.4:
        p = clamp(t / 4.4)
        frame = render_camera_frame(photos[6].img, zoom=lerp(1.08, 1.30, p), focus=photos[6].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_weather_storm_hud(frame, t, int(lerp(120, 210, p)), "UWAGA: NADCIĄGA HURAGAN BIELON!")
    elif t < 8.8:
        lt = t - 4.4
        p = clamp(lt / 4.4)
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.32, 1.12, p) + 0.03 * bp, focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_weather_storm_hud(frame, t, int(lerp(210, 310, p)), "SIŁA UDERZENIA: KATEGORIA 5!")
        if bp > 0.65:
            frame = draw_lightning_arc(frame, (120, 200), (W - 120, 1550), seed=int(t * 30))
    elif t < 13.2:
        lt = t - 8.8
        p = clamp(lt / 4.4)
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.12, 1.44, p) + 0.04 * bp, focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_weather_storm_hud(frame, t, int(lerp(310, 395, p)), "OKO CYKLONU: OKTAGON PRIME MMA!")
        frame = draw_lightning_arc(frame, (80, 350), (W - 80, 1450), seed=int(t * 30), color=(255, 225, 95))
    elif t < 17.4:
        lt = t - 13.2
        frame = render_camera_frame(photos[3].img, zoom=lerp(1.45, 1.10, ease_out_expo(clamp(lt / 0.6))) + 0.04 * bp,
                                    focus=photos[3].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_weather_storm_hud(frame, t, 420, "ZALECENIE: NIE WCHODŹ DO KLATKI!")
    else:
        lt = t - 17.4
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.50, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.0)
        frame = draw_lightning_arc(frame, (60, 220), (W - 60, 1500), seed=int(t * 30))
        frame = render_kinetic_text(frame, "HURAGAN BIELON", lt, 4.4, W * 0.5, 1300,
                                    style="neon_cyan", font_key="anton", font_size=126, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "ŻYWIOŁ NIE DO ZATRZYMANIA", lt - 0.3, 4.0, W * 0.5, 1480,
                                    style="red_banner", font_key="barlow_black", font_size=56, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.16, peak=0.78))


# ==============================================================================
# EDIT 29 — KOD MATRIXA: „WYBRANIEC” (Green Rain -> Red Pill, 22s)
# ==============================================================================

def render_edit_29(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.5, 9.0, 13.5, 17.6]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=22.0)
    bp = _beat_pulse(t, 144.0, 7.5)

    if t < 4.5:
        frame = render_camera_frame(photos[6].img, zoom=lerp(1.08, 1.32, t / 4.5) + 0.03 * bp, focus=photos[6].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_matrix_code(frame, t, mix_color=0.0)
        frame = render_kinetic_text(frame, "OBUDŹ SIĘ…\nTO JEST MATRIX.", t - 0.1, 4.2, W * 0.5, 1380,
                                    style="mma_poster", font_key="barlow_black", font_size=90, enter="letters", exit_fx="zoom_out")
    elif t < 9.0:
        lt = t - 4.5
        frame = render_camera_frame(photos[7].img, zoom=lerp(1.34, 1.12, lt / 4.5) + 0.03 * bp, focus=photos[7].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_matrix_code(frame, t, mix_color=0.0)
        frame = render_kinetic_text(frame, "WYBIERZ CZERWONĄ\nPIGUŁKĘ: KLATKA", lt - 0.1, 4.2, W * 0.5, 1380,
                                    style="red_banner", font_key="anton", font_size=86, enter="slam", exit_fx="zoom_out")
    elif t < 13.5:
        lt = t - 9.0
        # Breaking OUT of the Matrix into vivid full color!
        mix = ease_out_expo(clamp(lt / 1.4))
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.54, 1.12, ease_out_expo(clamp(lt / 0.6))) + 0.04 * bp,
                                    focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_matrix_code(frame, t, mix_color=mix)
        frame = draw_shockwave_ring(frame, (W // 2, H // 2), clamp(lt / 0.55), (45, 255, 90))
        frame = render_kinetic_text(frame, "ZŁAMAŁ KOD!", lt, 4.2, W * 0.5, 1390,
                                    style="flame", font_key="anton", font_size=126, enter="slam", exit_fx="shatter")
    elif t < 17.6:
        lt = t - 13.5
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.42, 1.10, ease_out_expo(clamp(lt / 0.5))) + 0.04 * bp,
                                    focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.0)
        frame = apply_rgb_split(frame, int(14 * bp))
        frame = render_kinetic_text(frame, "POZA SYSTEMEM!", lt, 3.9, W * 0.5, 1390,
                                    style="neon_cyan", font_key="anton", font_size=118, enter="point_zoom", exit_fx="zoom_out")
    else:
        lt = t - 17.6
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp,
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.30, 0.9)
        frame = render_kinetic_text(frame, "WYBRANIEC", lt, 4.2, W * 0.5, 1300,
                                    style="metallic3d", font_key="anton", font_size=148, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "LUKAS BIELON • MATRIX UNLOCKED", lt - 0.3, 3.9, W * 0.5, 1480,
                                    style="red_banner", font_key="barlow_black", font_size=54, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.15, peak=0.72))


# ==============================================================================
# EDIT 30 — GALERIA SŁAW 3D: „MUZEUM LEGENDY” (Grand Finale #30!, 23s)
# ==============================================================================

def render_edit_30(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.6, 9.2, 13.8, 18.2]
    if t < 4.6:
        frame = render_museum_frame(photos[6], t, t, 4.6, "DZIEŁO #1: SPOJRZENIE", "LUKAS BIELON • KOLEKCJA PRIME")
    elif t < 9.2:
        frame = render_museum_frame(photos[2], t, t - 4.6, 4.6, "DZIEŁO #2: TRYB BESTII", "OLEJ NA PŁÓTNIE • OKTAGON 2026")
    elif t < 13.8:
        frame = render_museum_frame(photos[3], t, t - 9.2, 4.6, "DZIEŁO #3: KRÓL SHOW", "CAŁA HALA NA STOJĄCO")
    elif t < 18.2:
        frame = render_museum_frame(photos[1], t, t - 13.8, 4.4, "DZIEŁO #4: ZWYCIĘZCA", "BEZCENNY EKSPONAT • 1 OF 1")
    else:
        lt = t - 18.2
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.42, 1.05, ease_out_expo(clamp(lt / 0.9))),
                                    focus=photos[1].focus["full"])
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = draw_confetti(frame, clamp(lt / 4.8))
        frame = render_kinetic_text(frame, "HALL OF FAME", lt, 4.6, W * 0.5, 1290,
                                    style="neon_gold", font_key="anton", font_size=142, enter="slam", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "LUKAS BIELON • EDYCJA #30", lt - 0.35, 4.2, W * 0.5, 1475,
                                    style="mma_poster", font_key="barlow_black", font_size=60, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.18, peak=0.58))


# ==============================================================================
# PACK 4 REGISTRY (EDITS 21–30)
# ==============================================================================

def get_pack4_edits() -> list[EditSpec]:
    return [
        EditSpec(
            id="21_tinder_match_mma", filename="21_TINDER_MATCH_MMA.mp4",
            title="EXTRA #11: FIGHTMATCH", subtitle="Apka swipe: odrzucenie chillu → SUPER LIKE → IT'S A FIGHT!! (126 BPM)",
            style_code="Seria 4 EXTRA — Swipe App Match UI", audio_style="match_pop", bpm=126.0, duration=22.0, cover_time=9.5,
            sfx_events=[(2.1, "whoosh-short", 0.90), (5.7, "whoosh-short", 0.90), (9.3, "sparkle", 0.95), (10.6, "impact-bass-1", 1.00), (14.5, "pop", 0.90), (18.2, "impact-bass-2", 0.95), (18.4, "chime", 0.85)],
            shots_summary=[
                {"time": "0.0–3.6s", "photo": "BielonIMG/8.jpg", "fx": "Przesunięcie w lewo (NIE DZIŚ!) na spokojnym wieczorze", "text": "FIGHTMATCH: SPOKOJNY WIECZÓR → NIE DZIŚ!"},
                {"time": "3.6–7.2s", "photo": "BielonIMG/9.jpg", "fx": "Przesunięcie w lewo na lekkim sparingu", "text": "LEKKI SPARING → NIE DZIŚ!"},
                {"time": "7.2–10.6s", "photo": "BielonIMG/6.jpg", "fx": "Niebieski SUPER LIKE! na karcie Lukas Bielon", "text": "LUKAS BIELON, 99 → SUPER LIKE!"},
                {"time": "10.6–18.2s", "photo": "BielonIMG/2 → 3", "fx": "Fala uderzeniowa + 100% dopasowania do klatki", "text": "IT'S A FIGHT!! • 100% DOPASOWANIA"},
                {"time": "18.2–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Konfetti + finał Main Event", "text": "LUKAS BIELON • SUPER LIKE MAIN EVENT"},
            ],
            render_fn=render_edit_21,
        ),
        EditSpec(
            id="22_windows_xp_bsod_crash", filename="22_WINDOWS_XP_BSOD_CRASH.mp4",
            title="EXTRA #12: BLUE SCREEN", subtitle="Przeciążenie BIELON.EXE → Blue Screen 0–100% → Restart Trybu Bestii! (138 BPM)",
            style_code="Seria 4 EXTRA — BSOD Crash & Beast Reboot", audio_style="glitch_reboot", bpm=138.0, duration=22.0, cover_time=6.4,
            sfx_events=[(1.4, "glitch-1", 0.92), (2.6, "error", 1.00), (8.4, "glitch-2", 0.95), (8.8, "impact-bass-1", 1.00), (13.0, "glitch-3", 0.90), (17.4, "impact-bass-2", 0.96)],
            shots_summary=[
                {"time": "0.0–2.6s", "photo": "BielonIMG/5.jpg", "fx": "Narastający glitch pod neonem → awaria systemu!", "text": "PRZECIĄŻENIE SYSTEMU…"},
                {"time": "2.6–8.8s", "photo": "Blue Screen :( UI", "fx": "Klasyczny Blue Screen z kodem QR i paskiem restartu 0–100%", "text": "BIELON_TOO_STRONG_ERROR • RYWAL_NOT_FOUND_404"},
                {"time": "8.8–13.0s", "photo": "BielonIMG/2.jpg", "fx": "Brutalny hard-trap reboot drop + RGB split + płomienie", "text": "TRYB BESTII ZAŁADOWANY!"},
                {"time": "13.0–17.4s", "photo": "BielonIMG/4.jpg", "fx": "Dym i iskry + cyber neon", "text": "BŁĄD 404: RYWAL NIE ZNALEZIONY"},
                {"time": "17.4–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Konfetti + metaliczny finał", "text": "BIELON.EXE • SYSTEM PRZEJĘTY W 100%"},
            ],
            render_fn=render_edit_22,
        ),
        EditSpec(
            id="23_passport_vip_control", filename="23_PASSPORT_VIP_CONTROL.mp4",
            title="EXTRA #13: PASZPORT VIP", subtitle="Paszport Mistrza z giloszem + przybijane pieczęcie celne VIP! (118 BPM)",
            style_code="Seria 4 EXTRA — VIP Champion Passport", audio_style="vip_lounge", bpm=118.0, duration=22.0, cover_time=15.4,
            sfx_events=[(0.35, "impact-bass-1", 0.95), (4.5, "whoosh", 0.80), (4.85, "impact-bass-2", 0.95), (9.0, "whoosh", 0.80), (9.35, "impact-bass-1", 0.95), (13.5, "whoosh", 0.80), (13.85, "impact-bass-2", 0.98), (17.8, "chime", 0.90)],
            shots_summary=[
                {"time": "0.0–4.5s", "photo": "BielonIMG/6.jpg", "fx": "Strona paszportu z kodem MRZ + czerwona pieczęć MAIN EVENT", "text": "PASZPORT MISTRZA • STREFA: OKTAGON VIP"},
                {"time": "4.5–9.0s", "photo": "BielonIMG/2.jpg", "fx": "Granatowa pieczęć TRYB BESTII wbita w wizę", "text": "STREFA WALKI • TRYB BESTII"},
                {"time": "9.0–13.5s", "photo": "BielonIMG/3.jpg", "fx": "Zielona pieczęć KRÓL SHOW", "text": "CAŁA HALA VIP • KRÓL SHOW"},
                {"time": "13.5–17.8s", "photo": "BielonIMG/1.jpg", "fx": "Pieczęć ZATWIERDZONO! na wizie Hall of Fame", "text": "HALL OF FAME • ZATWIERDZONO!"},
                {"time": "17.8–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Pełnoekranowa celebracja + konfetti", "text": "WIZA DO ZWYCIĘSTWA • LUKAS BIELON"},
            ],
            render_fn=render_edit_23,
        ),
        EditSpec(
            id="24_gta_mission_passed", filename="24_GTA_MISSION_PASSED.mp4",
            title="EXTRA #14: GTA MISJA", subtitle="Styl plakatu GTA: 5 gwiazdek, licznik $999 999 & MISJA ZALICZONA! (96 BPM)",
            style_code="Seria 4 EXTRA — GTA 5-Star Respect Edit", audio_style="gta_westcoast", bpm=96.0, duration=22.0, cover_time=18.8,
            sfx_events=[(0.05, "ping", 0.85), (4.2, "impact-bass-1", 0.90), (8.4, "impact-bass-2", 0.95), (12.6, "whoosh", 0.85), (16.8, "chime", 0.98), (16.9, "sparkle", 0.90)],
            shots_summary=[
                {"time": "0.0–4.2s", "photo": "BielonIMG/9.jpg", "fx": "Malarski filtr GTA + 1 gwiazdka + licznik gotówki", "text": "MISJA: PRZEJĄĆ GALĘ"},
                {"time": "4.2–8.4s", "photo": "BielonIMG/4.jpg", "fx": "3 gwiazdki poszukiwań + $450 000", "text": "POZIOM POSZUKIWAŃ: 3 GWIAZDKI"},
                {"time": "8.4–12.6s", "photo": "BielonIMG/2.jpg", "fx": "Pełne 5 ZŁOTYCH GWIAZDEK + $999 999", "text": "5 GWIAZDEK • MAX HYPE!"},
                {"time": "12.6–16.8s", "photo": "BielonIMG/3.jpg", "fx": "Kadr plakatu GTA na gali", "text": "CAŁE MIASTO PATRZY!"},
                {"time": "16.8–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Kultowe złote zakończenie misji!", "text": "MISJA ZALICZONA! • SZACUNEK +9999"},
            ],
            render_fn=render_edit_24,
        ),
        EditSpec(
            id="25_polaroid_photo_drop", filename="25_POLAROID_PHOTO_DROP.mp4",
            title="EXTRA #15: POLAROIDY 3D", subtitle="Spadające na stół Polaroidy wywołujące się z czerni w żywy kolor! (108 BPM)",
            style_code="Seria 4 EXTRA — 3D Developing Polaroids", audio_style="polaroid_lofi", bpm=108.0, duration=22.0, cover_time=15.6,
            sfx_events=[(0.2, "click", 0.92), (3.6, "click", 0.92), (7.0, "click", 0.92), (10.4, "click", 0.92), (13.8, "click", 0.95), (17.6, "whoosh-cinematic", 0.92), (17.7, "sparkle", 0.85)],
            shots_summary=[
                {"time": "0.2–7.0s", "photo": "BielonIMG/8 → 5", "fx": "Pierwsze 2 Polaroidy spadają z cieniem i wywołują się chemicznie", "text": "Cisza przed burzą • Król neonów"},
                {"time": "7.0–13.8s", "photo": "BielonIMG/2 → 3", "fx": "Kolejne odbitki lądują na stosie pod kątem", "text": "Tryb Bestii ON • Cała hala w górę!"},
                {"time": "13.8–17.6s", "photo": "BielonIMG/1.jpg", "fx": "Złoty Polaroid finałowy ląduje na szczycie stosu", "text": "KRÓL KLATKI!"},
                {"time": "17.6–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Wyskoczenie zdjęcia w pełen ekran + konfetti", "text": "KAŻDY KADR TO HISTORIA"},
            ],
            render_fn=render_edit_25,
        ),
        EditSpec(
            id="26_xray_thermal_predator", filename="26_XRAY_THERMAL_PREDATOR.mp4",
            title="EXTRA #16: TERMOWIZJA", subtitle="Kamera termowizyjna FLIR Predatora: temperatura rośnie do 999°C! (134 BPM)",
            style_code="Seria 5 EXTRA — FLIR Thermal Predator Cam", audio_style="predator_bass", bpm=134.0, duration=22.0, cover_time=11.0,
            sfx_events=[(0.05, "ping", 0.85), (4.4, "impact-bass-1", 0.92), (8.8, "error", 0.92), (13.2, "impact-bass-2", 1.00), (17.4, "impact-bass-1", 0.98)],
            shots_summary=[
                {"time": "0.0–4.4s", "photo": "BielonIMG/6.jpg", "fx": "Paleta termiczna FLIR Inferno + celownik + skala temperatur", "text": "SKAN TERMOWIZYJNY • 36.6→185°C"},
                {"time": "4.4–8.8s", "photo": "BielonIMG/4.jpg", "fx": "Skok temperatury do 520°C na ważeniu", "text": "OGIEŃ W ŻYŁACH!"},
                {"time": "8.8–13.2s", "photo": "BielonIMG/2.jpg", "fx": "Przegrzanie czujnika 999.9°C w trybie Predatora", "text": "TRYB PREDATORA • ALARM 999°C!"},
                {"time": "13.2–22.0s", "photo": "BielonIMG/3 → 1", "fx": "Czujnik spalony → pełnokolorowe iskry i płomienie", "text": "CZUJNIK SPALONY!! • 999°C BIELON"},
            ],
            render_fn=render_edit_26,
        ),
        EditSpec(
            id="27_tiktok_live_gifts_storm", filename="27_TIKTOK_LIVE_GIFTS_STORM.mp4",
            title="EXTRA #17: TIKTOK LIVE", subtitle="99.9K widzów na LIVE, czat fanów, latające serduszka & Złote Lwy! (132 BPM)",
            style_code="Seria 5 EXTRA — TikTok LIVE Gifts Storm", audio_style="live_hype", bpm=132.0, duration=22.0, cover_time=10.8,
            sfx_events=[(0.10, "notification", 0.85), (4.5, "pop", 0.90), (9.0, "sparkle", 0.95), (13.5, "chime", 0.95), (17.6, "impact-bass-1", 0.96)],
            shots_summary=[
                {"time": "0.0–4.5s", "photo": "BielonIMG/5.jpg", "fx": "Ekran LIVE lukas.bielon + baner prezentu RÓŻA x99 + serduszka", "text": "LIVE 12K→35K • OGIEŃ NA CZACIE!"},
                {"time": "4.5–9.0s", "photo": "BielonIMG/7.jpg", "fx": "Wpada ZŁOTY LEW x10 + szybki czat fanów", "text": "CO ZA PREZENT!! BIELON KRÓL LIVE!"},
                {"time": "9.0–13.5s", "photo": "BielonIMG/3.jpg", "fx": "KORONA MISTRZA x50 + licznik dobija do 99.9K", "text": "99 TYSIĘCY WIDZÓW!!"},
                {"time": "13.5–22.0s", "photo": "BielonIMG/2 → 1", "fx": "GALAKTYKA x999 + eksplozja konfetti", "text": "KRÓL TIKTOK LIVE!"},
            ],
            render_fn=render_edit_27,
        ),
        EditSpec(
            id="28_weather_storm_alert", filename="28_WEATHER_STORM_ALERT.mp4",
            title="EXTRA #18: HURAGAN", subtitle="Alert pogodowy RCB z radarem burzowym: HURAGAN BIELON 420 KM/H! (140 BPM)",
            style_code="Seria 5 EXTRA — TV Storm Radar Alert", audio_style="storm_dubstep", bpm=140.0, duration=22.0, cover_time=10.5,
            sfx_events=[(0.05, "error", 0.88), (4.4, "impact-bass-1", 0.95), (8.8, "impact-bass-2", 0.98), (13.2, "whoosh-cinematic", 0.90), (17.4, "impact-bass-1", 1.00)],
            shots_summary=[
                {"time": "0.0–4.4s", "photo": "BielonIMG/6.jpg", "fx": "Studio alertu pogodowego + wirujący radar + deszcz", "text": "ALERT RCB: NADCIĄGA HURAGAN BIELON!"},
                {"time": "4.4–8.8s", "photo": "BielonIMG/4.jpg", "fx": "Wiatr 310 KM/H + elektryczne błyskawice", "text": "SIŁA UDERZENIA: KATEGORIA 5!"},
                {"time": "8.8–13.2s", "photo": "BielonIMG/2.jpg", "fx": "395 KM/H + złote pioruny w oktagonie", "text": "OKO CYKLONU: OKTAGON PRIME MMA!"},
                {"time": "13.2–22.0s", "photo": "BielonIMG/3 → 1", "fx": "420 KM/H → neonowe błyskawice finałowe", "text": "HURAGAN BIELON • ŻYWIOŁ NIE DO ZATRZYMANIA"},
            ],
            render_fn=render_edit_28,
        ),
        EditSpec(
            id="29_matrix_code_bullet", filename="29_MATRIX_CODE_BULLET.mp4",
            title="EXTRA #19: MATRIX", subtitle="Zielony deszcz kodu Matrixa → Czerwona Pigułka → Złamanie Kodu! (144 BPM)",
            style_code="Seria 5 EXTRA — Matrix Digital Code Rain", audio_style="matrix_psytrance", bpm=144.0, duration=22.0, cover_time=2.5,
            sfx_events=[(0.05, "riser", 0.80), (4.5, "glitch-1", 0.90), (9.0, "impact-bass-1", 1.00), (13.5, "glitch-2", 0.92), (17.6, "impact-bass-2", 0.98)],
            shots_summary=[
                {"time": "0.0–4.5s", "photo": "BielonIMG/6.jpg", "fx": "Zielony deszcz kodu Matrixa tworzący sylwetkę Bielona", "text": "OBUDŹ SIĘ… TO JEST MATRIX."},
                {"time": "4.5–9.0s", "photo": "BielonIMG/7.jpg", "fx": "Czerwony baner wyboru pigułki w świecie kodu", "text": "WYBIERZ CZERWONĄ PIGUŁKĘ: KLATKA"},
                {"time": "9.0–13.5s", "photo": "BielonIMG/2.jpg", "fx": "Zielona fala uderzeniowa rozrywa kod w żywy pełny kolor!", "text": "ZŁAMAŁ KOD!"},
                {"time": "13.5–22.0s", "photo": "BielonIMG/4 → 1", "fx": "RGB split + iskry + metaliczny tytuł WYBRANIEC", "text": "POZA SYSTEMEM • WYBRANIEC"},
            ],
            render_fn=render_edit_29,
        ),
        EditSpec(
            id="30_hall_of_fame_museum", filename="30_HALL_OF_FAME_MUSEUM.mp4",
            title="EXTRA #20: MUZEUM #30", subtitle="Finał #30: Luksusowa Galeria Sław ze złotymi ramami i tabliczkami! (92 BPM)",
            style_code="Seria 5 EXTRA — Hall of Fame Museum Finale", audio_style="museum_symphony", bpm=92.0, duration=23.0, cover_time=15.4,
            sfx_events=[(0.05, "whoosh-cinematic", 0.82), (4.6, "whoosh", 0.80), (9.2, "whoosh", 0.80), (13.8, "sparkle", 0.88), (18.2, "impact-bass-1", 0.96), (18.5, "chime", 0.92)],
            shots_summary=[
                {"time": "0.0–4.6s", "photo": "BielonIMG/6.jpg", "fx": "Złota rzeźbiona rama muzealna + reflektor + mosiężna tabliczka", "text": "DZIEŁO #1: SPOJRZENIE • KOLEKCJA PRIME"},
                {"time": "4.6–9.2s", "photo": "BielonIMG/2.jpg", "fx": "Obraz #2 w świetle galerii sztuki", "text": "DZIEŁO #2: TRYB BESTII • OKTAGON 2026"},
                {"time": "9.2–13.8s", "photo": "BielonIMG/3.jpg", "fx": "Obraz #3 w złotej oprawie", "text": "DZIEŁO #3: KRÓL SHOW"},
                {"time": "13.8–18.2s", "photo": "BielonIMG/1.jpg", "fx": "Bezcenny eksponat 1 of 1 w złotej ramie", "text": "DZIEŁO #4: ZWYCIĘZCA • 1 OF 1"},
                {"time": "18.2–23.0s", "photo": "BielonIMG/1.jpg", "fx": "Wejście w obraz + deszcz konfetti + złoty finał #30", "text": "HALL OF FAME • LUKAS BIELON EDYCJA #30"},
            ],
            render_fn=render_edit_30,
        ),
    ]
