"""Series 3 — 5 New Surprise EXTRA Formats (Edits 16–20).

  16. 16_FIFA_ULTIMATE_CARD     — 99 OVR Holographic Pack Opening & Walkout Card
  17. 17_NETFLIX_DOCU_TRAILER   — BIELON+ Original Series UI -> Docu Trailer
  18. 18_CCTV_ARENA_BREACH      — 4-Channel Arena Security CCTV Breach Thriller
  19. 19_CASINO_JACKPOT_777     — Vegas 3-Reel Slot Machine -> 777 MEGA JACKPOT!
  20. 20_NEWSPAPER_FRONT_PAGE   — Spinning Breaking-News Newspaper Coming Alive!
"""

from __future__ import annotations

import cv2
import numpy as np

from assets_prep import PhotoAsset
from scenes import EditSpec, _beat_pulse, _flash_from_cuts, _shake_from_hits
from vfx_engine import (
    W, H, clamp, lerp, ease_out_expo, ease_out_cubic, ease_in_out_cubic,
    render_camera_frame, apply_glitch, apply_rgb_split, apply_smoke_and_embers,
    apply_camera_flash, apply_color_grade, draw_shockwave_ring, draw_confetti,
)
from typography import render_kinetic_text
from vfx_pack3 import (
    render_pack_opening_stage, render_ultimate_card_frame,
    render_streaming_ui_intro, apply_docu_trailer_chrome,
    render_cctv_quad, render_cctv_single,
    render_slot_machine, draw_gold_coin_rain,
    render_newspaper_page,
)


# ==============================================================================
# EDIT 16 — KARTA LEGENDY 99 OVR (FIFA / UFC Ultimate Walkout Pack, 22s)
# ==============================================================================

def render_edit_16(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.0, 9.0, 13.8, 18.2]
    if t < 4.0:
        # 0.0–4.0s Booster pack shaking & cracking open with light beams!
        frame = render_pack_opening_stage(t, clamp(t / 4.0))
        frame = render_kinetic_text(frame, "OTWIERAMY PACZKĘ\nLEGENDY…", t - 0.1, 3.6,
                                    W * 0.5, 1605, style="neon_gold", font_key="barlow_black",
                                    font_size=84, enter="pop", exit_fx="zoom_out")
    elif t < 9.0:
        # 4.0–9.0s GOLD RARE 94 OVR (IMG 2)
        lt = t - 4.0
        frame = render_ultimate_card_frame(
            photos[2], t, lt, ovr=94, tier_label="• GOLD RARE • PRIME MMA •",
            tier_theme="gold",
            stats=[("SIŁA", 95), ("SERCE", 96), ("CIOS", 94), ("CHARYZMA", 95), ("GARD", 93), ("HYPE", 96)],
            bottom_caption="WALKOUT: POLSKA • MMA!",
        )
    elif t < 13.8:
        # 9.0–13.8s TEAM OF THE YEAR DIAMOND 98 OVR (IMG 6)
        lt = t - 9.0
        frame = render_ultimate_card_frame(
            photos[6], t, lt, ovr=98, tier_label="// TOTY DIAMOND EDITION //",
            tier_theme="diamond",
            stats=[("SIŁA", 98), ("SERCE", 99), ("CIOS", 98), ("CHARYZMA", 99), ("SHOW", 98), ("HYPE", 99)],
            bottom_caption="EWOLUCJA: 98 DIAMOND!",
        )
    elif t < 18.2:
        # 13.8–18.2s PRIME ICON 99 OVR (IMG 1)
        lt = t - 13.8
        frame = render_ultimate_card_frame(
            photos[1], t, lt, ovr=99, tier_label="*** PRIME ICON • 1 OF 1 ***",
            tier_theme="icon",
            stats=[("SIŁA", 99), ("SERCE", 99), ("CIOS", 99), ("CHARYZMA", 99), ("SHOW", 99), ("HYPE", 99)],
            bottom_caption="KARTA LEGENDY: 99 OVR!!",
        )
        frame = draw_confetti(frame, clamp(lt / 4.4))
    else:
        # 18.2–22.0s Full-screen walkout celebration!
        lt = t - 18.2
        dx, dy, ang = _shake_from_hits(t, [18.2], amp=22.0)
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))),
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        frame = draw_confetti(frame, clamp(lt / 3.8))
        frame = render_kinetic_text(frame, "99 OVR • BIELON", lt, 3.6, W * 0.5, 1300,
                                    style="neon_gold", font_key="anton", font_size=132,
                                    enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "NAJRZADSZA KARTA W GRZE!", lt - 0.3, 3.3,
                                    W * 0.5, 1485, style="red_banner", font_key="barlow_black",
                                    font_size=58, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.20, peak=0.85))


# ==============================================================================
# EDIT 17 — SERIAL NETFLIX: „BIELON: KRÓL KLATKI” (23s)
# ==============================================================================

def render_edit_17(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [4.8, 9.4, 14.0, 18.6]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=18.0)

    if t < 4.8:
        # 0.0–4.8s Authentic BIELON+ Streaming UI -> button clicks -> zooms into trailer!
        return render_streaming_ui_intro(photos[6], t, 4.8)

    elif t < 9.4:
        lt = t - 4.8
        p = clamp(lt / 4.6)
        frame = render_camera_frame(photos[4].img, zoom=lerp(1.12, 1.36, ease_in_out_cubic(p)),
                                    focus=photos[4].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_docu_trailer_chrome(frame, "ODCINEK 1: CISZA PRZED GONGIEM")
        frame = render_kinetic_text(frame, "JEDEN CZŁOWIEK.\nCAŁA HALA.", lt - 0.2, 4.2,
                                    W * 0.5, 1410, style="mma_poster", font_key="barlow_black",
                                    font_size=92, enter="letters", exit_fx="zoom_out")

    elif t < 14.0:
        lt = t - 9.4
        p = clamp(lt / 4.6)
        frame = render_camera_frame(photos[2].img, zoom=lerp(1.42, 1.12, ease_out_cubic(p)),
                                    focus=photos[2].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_smoke_and_embers(frame, t, 0.35, 0.85)
        frame = apply_docu_trailer_chrome(frame, "ODCINEK 2: ZERO HAMULCÓW")
        frame = render_kinetic_text(frame, "GDY GASNĄ ŚWIATŁA,\nZACZYNA SIĘ GRA.", lt - 0.15, 4.2,
                                    W * 0.5, 1410, style="red_banner", font_key="anton",
                                    font_size=76, enter="slam", exit_fx="slide_right")

    elif t < 18.6:
        lt = t - 14.0
        p = clamp(lt / 4.6)
        frame = render_camera_frame(photos[3].img, zoom=lerp(1.10, 1.34, p),
                                    focus=photos[3].focus["face"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_docu_trailer_chrome(frame, "ODCINEK 3: MISTRZ SHOW")
        frame = render_kinetic_text(frame, "HISTORIA PISANA\nNA ŻYWO.", lt - 0.15, 4.2,
                                    W * 0.5, 1410, style="metallic3d", font_key="anton",
                                    font_size=102, enter="point_zoom", exit_fx="zoom_out")

    else:
        lt = t - 18.6
        p = clamp(lt / 4.4)
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.36, 1.06, ease_out_expo(clamp(lt / 0.9))),
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_docu_trailer_chrome(frame, "FINAŁ SEZONU • 4K")
        frame = render_kinetic_text(frame, "BIELON", lt - 0.1, 4.2, W * 0.5, 1275,
                                    style="neon_red", font_key="anton", font_size=168,
                                    enter="slam", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "JUŻ WKRÓTCE • TYLKO W BIELON+", lt - 0.45, 3.8,
                                    W * 0.5, 1480, style="mma_poster", font_key="barlow_black",
                                    font_size=54, enter="slide_up", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.16, peak=0.65))


# ==============================================================================
# EDIT 18 — KAMERY OCHRONY HALI: CAM-04 BREACH (CCTV Thriller, 22s)
# ==============================================================================

def render_edit_18(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 164.0
    bp = _beat_pulse(t, bpm, 7.0)
    cuts = [4.4, 8.6, 12.8, 17.0]
    dx, dy, ang = _shake_from_hits(t, cuts, amp=24.0)

    if t < 4.4:
        # 0.0–4.4s 4-Channel Security Monitor Grid scanning all 4 rooms!
        active_cam = min(3, int(t / 1.1))
        frame = render_cctv_quad(photos, t, active_cam=active_cam)
        frame = render_kinetic_text(frame, "ALARM OCHRONY HALI", t - 0.1, 4.2,
                                    W * 0.5, 960, style="red_banner", font_key="anton",
                                    font_size=82, enter="slam", exit_fx="zoom_out")

    elif t < 8.6:
        lt = t - 4.4
        frame = render_cctv_single(photos[5], t, "CAM-01 • SZATNIA VIP",
                                   "ALARM: WYKRYTO RUCH — BIELON OPUSZCZA SZATNIĘ",
                                   zoom=lerp(1.12, 1.32, lt / 4.2))
        if lt < 0.35:
            frame = apply_glitch(frame, 0.55, int(t * 30))

    elif t < 12.8:
        lt = t - 8.6
        frame = render_cctv_single(photos[4], t, "CAM-02 • KORYTARZ WAŻENIA",
                                   "ALARM: CEL NAMIERZONY • POZIOM ADRENALINY MAX",
                                   zoom=lerp(1.34, 1.14, lt / 4.2))
        if lt < 0.35 or bp > 0.78:
            frame = apply_glitch(frame, 0.42, int(t * 30))

    elif t < 17.0:
        lt = t - 12.8
        frame = render_cctv_single(photos[2], t, "CAM-04 • WEJŚCIE DO OKTAGONU",
                                   "ALARM: UWAGA! ZBLIŻENIE DO OBIEKTYWU!",
                                   zoom=lerp(1.12, 1.56, ease_in_out_cubic(lt / 4.2)))
        # Last 0.6s: camera lens gets hit -> heavy glitch!
        if lt > 3.55:
            frame = apply_glitch(frame, 0.90, int(t * 60))
            frame = render_kinetic_text(frame, "BRAK SYGNAŁU!", lt - 3.55, 0.65,
                                        W * 0.5, 960, style="red_banner", font_key="anton",
                                        font_size=110, enter="slam", exit_fx="zoom_out")

    else:
        # 17.0–22.0s BOOM! Cuts to VIVID FULL-COLOR VICTORY inside the Octagon!
        lt = t - 17.0
        frame = render_camera_frame(photos[6].img if lt < 2.2 else photos[1].img,
                                    zoom=lerp(1.48, 1.06, ease_out_expo(clamp(lt / 0.8))) + 0.03 * bp,
                                    focus=photos[6].focus["face"] if lt < 2.2 else photos[1].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.0)
        frame = apply_smoke_and_embers(frame, t, 0.35, 1.0)
        frame = render_kinetic_text(frame, "OKTAGON PRZEJĘTY!", lt, 4.7,
                                    W * 0.5, 1300, style="flame", font_key="anton",
                                    font_size=118, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "LUKAS BIELON • MISSION COMPLETE", lt - 0.35, 4.4,
                                    W * 0.5, 1480, style="comic_yellow", font_key="barlow_black",
                                    font_size=56, enter="pop", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.15, peak=0.75))


# ==============================================================================
# EDIT 19 — JACKPOT 777 • KASYNO MISTRZÓW (Vegas Slot Machine, 22s)
# ==============================================================================

def render_edit_19(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    cuts = [5.2, 9.2, 13.8, 17.8]
    if t < 5.2:
        # All 3 reels spinning wild!
        frame = render_slot_machine(photos, t, (False, False, False), (2, 6, 1), False, "LOSUJEMY MISTRZA GALI…")
    elif t < 9.2:
        # Reel 1 LOCKS on IMG 2!
        frame = render_slot_machine(photos, t, (True, False, False), (2, 6, 1), False, "7 — TRYB BESTII WYLOSOWANY!")
    elif t < 13.8:
        # Reel 2 LOCKS on IMG 6!
        frame = render_slot_machine(photos, t, (True, True, False), (2, 6, 1), False, "77 — JESZCZE JEDEN BĘBEN!!")
    elif t < 17.8:
        # Reel 3 LOCKS ON IMG 1 -> 777 MEGA JACKPOT + GOLD COINS!
        frame = render_slot_machine(photos, t, (True, True, True), (2, 6, 1), True, "777 MEGA JACKPOT!!")
    else:
        # 17.8–22.0s Full-screen Vegas Gold Winner Celebration + Gold Coin Rain!
        lt = t - 17.8
        dx, dy, ang = _shake_from_hits(t, [17.8], amp=22.0)
        frame = render_camera_frame(photos[1].img, zoom=lerp(1.50, 1.06, ease_out_expo(clamp(lt / 0.8))),
                                    focus=photos[1].focus["full"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.0)
        frame = draw_gold_coin_rain(frame, t)
        frame = render_kinetic_text(frame, "BIELON ZAWSZE\nWYGRYWA!", lt, 4.0,
                                    W * 0.5, 1280, style="neon_gold", font_key="anton",
                                    font_size=122, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "777 • JACKPOT MISTRZA", lt - 0.3, 3.7,
                                    W * 0.5, 1510, style="red_banner", font_key="barlow_black",
                                    font_size=64, enter="pop", exit_fx="zoom_out")

    return apply_camera_flash(frame, _flash_from_cuts(t, cuts, dur=0.16, peak=0.75))


# ==============================================================================
# EDIT 20 — GAZETA DNIA: „PRZEGLĄD KLATKI” (Spinning Headlines, 22s)
# ==============================================================================

def render_edit_20(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    pages = [
        (2, "SZOK NA GALI!\nBIELON ROZBIŁ BANK!", "PIERWSZA STRONA • PRIME MMA", "NR 1 • 3 GRUDNIA 2026"),
        (3, "CAŁA HALA\nNA NOGACH!", "PUBLICZNOŚĆ OSZALAŁA PO SHOW", "NR 2 • WYDANIE WIECZORNE"),
        (6, "RYWAL PROSIŁ\nO SPARING… BŁĄD!", "EKSPERCI: „ZERO LITOŚCI W KLATCE”", "NR 3 • SENSACJA DNIA"),
        (1, "NOWY KRÓL\nKLATKI I TIKTOKA!", "LUKAS BIELON — LEGEND MODE", "NR 4 • EDYCJA ZŁOTA"),
    ]
    seg = 5.5
    idx = min(3, int(t / seg))
    lt = t - idx * seg
    pid, hl, sh, ed = pages[idx]
    frame = render_newspaper_page(photos[pid], lt, seg, hl, sh, ed)
    return apply_camera_flash(frame, _flash_from_cuts(t, [0.62, 6.12, 11.62, 17.12], dur=0.14, peak=0.58))


# ==============================================================================
# PACK 3 REGISTRY (EDITS 16–20)
# ==============================================================================

def get_pack3_edits() -> list[EditSpec]:
    return [
        EditSpec(
            id="16_fifa_ultimate_card",
            filename="16_FIFA_ULTIMATE_CARD.mp4",
            title="EXTRA #6: KARTA 99 OVR",
            subtitle="Otwieranie paczki FIFA/UFC Legend + holograficzna karta 99 OVR! (128 BPM)",
            style_code="Seria 3 EXTRA — 99 OVR Ultimate Walkout Card",
            audio_style="walkout_anthem",
            bpm=128.0,
            duration=22.0,
            cover_time=15.4,
            sfx_events=[
                (0.10, "riser", 0.85), (3.95, "impact-bass-1", 1.00), (4.10, "sparkle", 0.90),
                (9.00, "whoosh-cinematic", 0.90), (9.05, "impact-bass-2", 0.92),
                (13.80, "impact-bass-1", 1.00), (14.00, "chime", 0.92), (18.20, "impact-bass-2", 0.95),
            ],
            shots_summary=[
                {"time": "0.0–4.0s", "photo": "Booster Pack 3D", "fx": "Drżąca złota paczka Legend Pack pękająca od błyskawic światła", "text": "OTWIERAMY PACZKĘ LEGENDY…"},
                {"time": "4.0–9.0s", "photo": "BielonIMG/2.jpg", "fx": "Karta GOLD RARE 94 OVR z flagą Polski i przesuwającym się hologramem", "text": "WALKOUT: POLSKA • MMA!"},
                {"time": "9.0–13.8s", "photo": "BielonIMG/6.jpg", "fx": "Ewolucja w diamentową kartę TOTY DIAMOND 98 OVR", "text": "EWOLUCJA: 98 DIAMOND!"},
                {"time": "13.8–18.2s", "photo": "BielonIMG/1.jpg", "fx": "Karta PRIME ICON 99 OVR + wszystkie statystyki 99 + konfetti", "text": "KARTA LEGENDY: 99 OVR!!"},
                {"time": "18.2–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Pełnoekranowa celebracja zwycięstwa", "text": "99 OVR • BIELON • NAJRZADSZA KARTA W GRZE!"},
            ],
            render_fn=render_edit_16,
        ),
        EditSpec(
            id="17_netflix_docu_trailer",
            filename="17_NETFLIX_DOCU_TRAILER.mp4",
            title="EXTRA #7: SERIAL BIELON+",
            subtitle="Interfejs serialu dokumentalnego BIELON+ → kinowy zwiastun 4K (112 BPM)",
            style_code="Seria 3 EXTRA — Streaming Original Docu Trailer",
            audio_style="netflix_trailer",
            bpm=112.0,
            duration=23.0,
            cover_time=2.4,
            sfx_events=[
                (0.15, "impact-bass-1", 0.90), (3.15, "click", 0.95), (4.80, "whoosh-cinematic", 0.95),
                (4.85, "impact-bass-2", 0.92), (9.40, "impact-bass-1", 0.95), (14.00, "whoosh-cinematic", 0.90),
                (18.60, "impact-bass-1", 1.00),
            ],
            shots_summary=[
                {"time": "0.0–4.8s", "photo": "BielonIMG/6.jpg", "fx": "Ekran platformy BIELON+ (99% trafności • 4K) → kliknięcie ▶ Odtwórz zwiastun!", "text": "BIELON: KRÓL KLATKI • SERIAL ORYGINALNY"},
                {"time": "4.8–9.4s", "photo": "BielonIMG/4.jpg", "fx": "Kinowe pasy letterbox + dokumentalna belka odcinka", "text": "ODCINEK 1: JEDEN CZŁOWIEK. CAŁA HALA."},
                {"time": "9.4–14.0s", "photo": "BielonIMG/2.jpg", "fx": "Dym i iskry w klatce + dramatyczne cięcie", "text": "ODCINEK 2: GDY GASNĄ ŚWIATŁA, ZACZYNA SIĘ GRA."},
                {"time": "14.0–18.6s", "photo": "BielonIMG/3.jpg", "fx": "Metaliczny 3D tytuł + zbliżenie na show na gali", "text": "ODCINEK 3: HISTORIA PISANA NA ŻYWO."},
                {"time": "18.6–23.0s", "photo": "BielonIMG/1.jpg", "fx": "Plansza finałowa serialu z neonowym logo", "text": "BIELON • JUŻ WKRÓTCE TYLKO W BIELON+"},
            ],
            render_fn=render_edit_17,
        ),
        EditSpec(
            id="18_cctv_arena_breach",
            filename="18_CCTV_ARENA_BREACH.mp4",
            title="EXTRA #8: KAMERY CCTV",
            subtitle="4 kamery ochrony hali + noktowizja + zbicie obiektywu i D&B drop! (164 BPM)",
            style_code="Seria 3 EXTRA — Arena Security CCTV Breach",
            audio_style="tactical_dnb",
            bpm=164.0,
            duration=22.0,
            cover_time=2.6,
            sfx_events=[
                (0.05, "error", 0.85), (1.10, "ping", 0.80), (2.20, "ping", 0.80), (3.30, "error", 0.88),
                (4.40, "glitch-1", 0.92), (8.60, "glitch-2", 0.92), (12.80, "glitch-3", 0.92),
                (16.35, "error", 0.95), (17.00, "impact-bass-1", 1.00), (17.10, "sparkle", 0.82),
            ],
            shots_summary=[
                {"time": "0.0–4.4s", "photo": "BielonIMG/5,4,6,2", "fx": "4-kanałowy podgląd kamer ochrony hali (CAM-01..04) z migającym alarmem", "text": "ALARM OCHRONY HALI"},
                {"time": "4.4–8.6s", "photo": "BielonIMG/5.jpg", "fx": "Pełny ekran CAM-01 noktowizja + zielona ramka śledzenia celu", "text": "⚠ WYKRYTO RUCH — BIELON OPUSZCZA SZATNIĘ"},
                {"time": "8.6–12.8s", "photo": "BielonIMG/4.jpg", "fx": "CAM-02 Korytarz ważenia + glitch na bicie 164 BPM D&B", "text": "⚠ CEL NAMIERZONY • POZIOM ADRENALINY MAX"},
                {"time": "12.8–17.0s", "photo": "BielonIMG/2.jpg", "fx": "CAM-04 Oktagon → zbliżenie w obiektyw + utrata sygnału!", "text": "⚠ ZBLIŻENIE DO OBIEKTYWU → BRAK SYGNAŁU!"},
                {"time": "17.0–22.0s", "photo": "BielonIMG/6 → 1", "fx": "Przebicie z noktowizji w pełny kolor, iskry i płomienie", "text": "OKTAGON PRZEJĘTY! • MISSION COMPLETE"},
            ],
            render_fn=render_edit_18,
        ),
        EditSpec(
            id="19_casino_jackpot_777",
            filename="19_CASINO_JACKPOT_777.mp4",
            title="EXTRA #9: JACKPOT 777",
            subtitle="Jednoręki bandyta Vegas: 3 wirujące bębny ze zdjęciami → deszcz monet! (128 BPM)",
            style_code="Seria 3 EXTRA — Vegas 3-Reel Casino Slot Machine",
            audio_style="vegas_electro",
            bpm=128.0,
            duration=22.0,
            cover_time=15.4,
            sfx_events=[
                (0.10, "whoosh", 0.82), (5.20, "click", 0.98), (5.22, "ping", 0.90),
                (9.20, "click", 0.98), (9.22, "ping", 0.92), (13.80, "impact-bass-1", 1.00),
                (13.85, "chime", 0.98), (14.20, "sparkle", 0.95), (17.80, "impact-bass-2", 0.95),
            ],
            shots_summary=[
                {"time": "0.0–5.2s", "photo": "BielonIMG/1–9 (bębny)", "fx": "3 bębny automatu Vegas wirują z rozmyciem ruchu + lampki kasyna", "text": "777 BIELON CASINO • LOSUJEMY MISTRZA GALI…"},
                {"time": "5.2–9.2s", "photo": "BielonIMG/2 (Bęben 1)", "fx": "Zablokowanie 1. bębna ze złotą ramką", "text": "7 — TRYB BESTII WYLOSOWANY!"},
                {"time": "9.2–13.8s", "photo": "BielonIMG/6 (Bęben 2)", "fx": "Zablokowanie 2. bębna — rośnie napięcie!", "text": "77 — JESZCZE JEDEN BĘBEN!!"},
                {"time": "13.8–17.8s", "photo": "BielonIMG/2 + 6 + 1", "fx": "TRZY SIÓDEMKI! Eksplozja deszczu złotych monet 3D!", "text": "777 MEGA JACKPOT!!"},
                {"time": "17.8–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Zwycięzca w deszczu złotych monet Vegas", "text": "BIELON ZAWSZE WYGRYWA! • 777 JACKPOT"},
            ],
            render_fn=render_edit_19,
        ),
        EditSpec(
            id="20_newspaper_front_page",
            filename="20_NEWSPAPER_FRONT_PAGE.mp4",
            title="EXTRA #10: GAZETA DNIA",
            subtitle="Wirujące pierwsze strony „PRZEGLĄDU KLATKI” ożywające w pełny kolor! (124 BPM)",
            style_code="Seria 3 EXTRA — Spinning Breaking-News Newspaper",
            audio_style="brass_funk",
            bpm=124.0,
            duration=22.0,
            cover_time=2.0,
            sfx_events=[
                (0.05, "whoosh-cinematic", 0.92), (0.62, "impact-bass-1", 0.95),
                (5.55, "whoosh-cinematic", 0.92), (6.12, "impact-bass-2", 0.95),
                (11.05, "whoosh-cinematic", 0.92), (11.62, "impact-bass-1", 0.95),
                (16.55, "whoosh-cinematic", 0.92), (17.12, "impact-bass-2", 0.98),
                (17.40, "sparkle", 0.82),
            ],
            shots_summary=[
                {"time": "0.0–5.5s", "photo": "BielonIMG/2.jpg", "fx": "Wirujący wlot pierwszej strony gazety → zdjęcie ożywa z czerni-bieli w kolor i wyskakuje!", "text": "PRZEGLĄD KLATKI: SZOK NA GALI! BIELON ROZBIŁ BANK!"},
                {"time": "5.5–11.0s", "photo": "BielonIMG/3.jpg", "fx": "Wydanie wieczorne z ożywającą fotografią show na gali", "text": "CAŁA HALA NA NOGACH!"},
                {"time": "11.0–16.5s", "photo": "BielonIMG/6.jpg", "fx": "Sensacja dnia + płynny zoom ze szpalty w pełnoekranowy kadr", "text": "RYWAL PROSIŁ O SPARING… BŁĄD!"},
                {"time": "16.5–22.0s", "photo": "BielonIMG/1.jpg", "fx": "Edycja złota + finałowe wyskoczenie mistrza z pierwszej strony", "text": "NOWY KRÓL KLATKI I TIKTOKA!"},
            ],
            render_fn=render_edit_20,
        ),
    ]
