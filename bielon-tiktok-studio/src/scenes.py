"""Choreography & Frame Generators for all 5 Bielon MMA TikTok / Reels Edits.

Each edit has its own BPM, genre soundtrack, color grade, animation vocabulary,
kinetic typography suite, and exported JSON project metadata.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
import cv2
import numpy as np

from assets_prep import PhotoAsset
from vfx_engine import (
    W, H, FPS, clamp, lerp, ease_out_expo, ease_out_cubic, ease_in_out_cubic,
    ease_out_back, camera_shake_offset, render_camera_frame, render_parallax_frame,
    apply_motion_blur, apply_radial_zoom_blur, apply_rgb_split, apply_glitch,
    apply_arena_lighting, apply_smoke_and_embers, apply_camera_flash,
    apply_color_grade, draw_shockwave_ring, draw_confetti, draw_letterbox,
    draw_sports_hud, composite_rgba,
)
from typography import (
    build_styled_text_sprite, render_kinetic_text, render_comic_burst,
    render_speech_bubble, render_meme_card, draw_animated_arrow,
    draw_power_meter, render_lower_third, draw_news_ticker, draw_stat_bars,
)


@dataclass
class EditSpec:
    id: str
    filename: str
    title: str
    subtitle: str
    style_code: str
    audio_style: str
    bpm: float
    duration: float
    cover_time: float
    sfx_events: list[tuple[float, str, float]]
    shots_summary: list[dict]
    render_fn: object


def _beat_pulse(t: float, bpm: float, sharpness: float = 6.0) -> float:
    """Returns 1.0 on each quarter-note beat, decaying rapidly to 0."""
    beat_dur = 60.0 / bpm
    phase = (t % beat_dur) / beat_dur
    return math.exp(-sharpness * phase)


def _flash_from_cuts(t: float, cut_times: list[float], dur: float = 0.20, peak: float = 0.75) -> float:
    for ct in cut_times:
        dt = t - ct
        if 0.0 <= dt < dur:
            return peak * (1.0 - dt / dur) ** 2
    return 0.0


def _shake_from_hits(t: float, hit_times: list[float], amp: float = 26.0) -> tuple[float, float, float]:
    dx, dy, ang = 0.0, 0.0, 0.0
    for ht in hit_times:
        dt = t - ht
        if 0.0 <= dt < 0.5:
            sx, sy, sa = camera_shake_offset(dt, amp=amp)
            dx += sx
            dy += sy
            ang += sa
    return dx, dy, ang


# ==============================================================================
# EDIT 01 — BIELON MMA (Professional Cinematic Trailer + Fighter Intro, 26s)
# ==============================================================================

def render_edit_01(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 128.0
    hits = [0.05, 2.0, 5.5, 9.0, 12.5, 14.0, 16.0, 16.56, 17.12, 17.68, 18.24, 18.80, 19.36, 19.92, 20.5, 21.3]
    dx, dy, ang = _shake_from_hits(t, hits, amp=24.0)
    bp = _beat_pulse(t, bpm, 7.0)

    if t < 2.0:
        # 0.0-2.0s HOOK: Fast dramatic zoom into eyes on IMG 6 + letterbox slam open
        p = clamp(t / 2.0)
        zoom = lerp(1.06, 1.52, ease_out_expo(p)) + 0.03 * bp
        frame = render_camera_frame(photos[6].img, zoom=zoom, focus=photos[6].focus["eyes"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        if p < 0.25:
            frame = apply_radial_zoom_blur(frame, (0.25 - p) * 2.2)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.025)
        frame = apply_arena_lighting(frame, t, "crimson", 0.65)
        frame = draw_shockwave_ring(frame, (W // 2, H // 2 - 120), clamp(t / 0.65), (50, 55, 255))
        bar = int(lerp(240, 0, ease_out_expo(clamp((t - 0.12) / 0.55))))
        frame = draw_letterbox(frame, bar)
        frame = render_kinetic_text(frame, "SPOKOJNIE…\nTO DOPIERO POCZĄTEK", t - 0.15, 1.80,
                                    W * 0.5, 1380, style="mma_poster", font_key="barlow_black",
                                    font_size=92, enter="letters", exit_fx="zoom_out")

    elif t < 5.5:
        # 2.0-5.5s TRUE 3D PARALLAX: Huge "LUKAS BIELON" rises BEHIND Łukasz!
        lt = t - 2.0
        p = clamp(lt / 3.5)
        bg_zoom = lerp(1.10, 1.24, ease_in_out_cubic(p))
        fg_zoom = lerp(1.05, 1.30, ease_out_cubic(p)) + 0.025 * bp
        bg_shift = (lerp(-22, 22, p) + dx * 0.4, dy * 0.4)
        fg_shift = (lerp(18, -18, p) + dx, dy)

        def behind_text(bg_img: np.ndarray) -> np.ndarray:
            sp = build_styled_text_sprite("LUKAS\nBIELON", style="behind_outline", font_key="anton",
                                          font_size=260, max_width=1020)
            rise = lerp(220.0, 0.0, ease_out_expo(clamp(lt / 0.70)))
            return composite_rgba(bg_img, sp, W * 0.5, 310 + rise, scale=1.0 + 0.06 * p, opacity=0.96)

        frame = render_parallax_frame(photos[6], bg_zoom=bg_zoom, fg_zoom=fg_zoom,
                                      focus=photos[6].focus["full"], bg_shift=bg_shift,
                                      fg_shift=fg_shift, angle_deg=ang, mid_layer_fn=behind_text)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.025)
        frame = apply_arena_lighting(frame, t, "crimson", 0.72)
        frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.45, ember_intensity=0.85)
        frame = render_kinetic_text(frame, "MAIN EVENT • PRIME MMA", lt - 0.35, 3.0,
                                    W * 0.5, 1480, style="red_banner", font_key="barlow_black",
                                    font_size=62, enter="slide_left", exit_fx="slide_right")

    elif t < 9.0:
        # 5.5-9.0s SLOW CINEMATIC ZOOM onto eyes & guard on IMG 2 + Sports HUD reticle
        lt = t - 5.5
        p = clamp(lt / 3.5)
        fx = lerp(0.50, photos[2].focus["eyes"][0], p)
        fy = lerp(0.56, photos[2].focus["eyes"][1], p)
        zoom = lerp(1.08, 1.50, ease_in_out_cubic(p)) + 0.025 * bp
        frame = render_camera_frame(photos[2].img, zoom=zoom, focus=(fx, fy),
                                    angle_deg=ang + lerp(-1.5, 1.5, p), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.02)
        frame = apply_arena_lighting(frame, t, "crimson", 0.55)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 760), accent=(50, 50, 255), rec_label="FIGHTER CAM • LOCKED")
        frame = render_kinetic_text(frame, "NIE MA\nMIĘKKIEJ GRY", lt - 0.10, 3.30,
                                    W * 0.5, 1380, style="metallic3d", font_key="anton",
                                    font_size=126, enter="slam", exit_fx="zoom_out")

    elif t < 12.5:
        # 9.0-12.5s CAMERA TILT BOTTOM-TO-TOP on IMG 4 + FLAME TEXT "KING OF THE CAGE"
        lt = t - 9.0
        p = clamp(lt / 3.5)
        fy = lerp(0.76, 0.28, ease_in_out_cubic(p))
        zoom = lerp(1.42, 1.24, p) + 0.03 * bp
        frame = render_camera_frame(photos[4].img, zoom=zoom, focus=(0.48, fy),
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.025)
        frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.52, ember_intensity=1.0, smoke_color=(35, 65, 220))
        frame = render_kinetic_text(frame, "KING OF\nTHE CAGE", lt - 0.15, 3.25,
                                    W * 0.5, 1360, style="flame", font_key="anton",
                                    font_size=132, enter="point_zoom", exit_fx="shatter")

    elif t < 16.0:
        # 12.5-16.0s WHIP-PAN LEFT-TO-RIGHT with motion blur -> FREEZE FRAME on IMG 3
        lt = t - 12.5
        if lt < 1.5:
            p = clamp(lt / 1.5)
            fx = lerp(0.32, 0.62, ease_in_out_cubic(p))
            zoom = lerp(1.38, 1.22, p)
            frame = render_camera_frame(photos[3].img, zoom=zoom, focus=(fx, 0.42),
                                        angle_deg=ang, shift_x=dx, shift_y=dy)
            if p < 0.30:
                frame = apply_motion_blur(frame, 18.0, 0.0, (0.30 - p) * 3.5)
        else:
            # FREEZE FRAME snap with impact zoom & chromatic pop!
            ft = lt - 1.5
            zoom = 1.30 + 0.04 * math.exp(-ft * 6.0)
            frame = render_camera_frame(photos[3].img, zoom=zoom, focus=photos[3].focus["face"],
                                        angle_deg=ang - 2.0, shift_x=dx, shift_y=dy)
            if ft < 0.25:
                frame = apply_rgb_split(frame, int((0.25 - ft) * 65))
            frame = draw_shockwave_ring(frame, (W // 2, 760), clamp(ft / 0.55), (255, 255, 255))
        frame = apply_color_grade(frame, "mma_crimson", grain=0.02)
        frame = apply_arena_lighting(frame, t, "crimson", 0.65)
        frame = render_kinetic_text(frame, "KTO GO\nZATRZYMA?", lt - 0.15, 3.30,
                                    W * 0.5, 1390, style="red_banner", font_key="barlow_italic",
                                    font_size=112, enter="slide_left", exit_fx="slide_right")

    elif t < 20.5:
        # 16.0-20.5s RAPID BEAT-SYNCED CUT MONTAGE (every 0.5625s!)
        lt = t - 16.0
        step_dur = 0.5625
        idx = min(7, int(lt / step_dur))
        st = lt - idx * step_dur
        seq = [
            (1, "face", 1.38, 1.15, "BIELON"),
            (2, "fists", 1.48, 1.28, "BIELON"),
            (6, "eyes", 1.55, 1.32, "MODE:"),
            (5, "face", 1.35, 1.12, "MODE:"),
            (3, "hands", 1.45, 1.20, "ON"),
            (4, "tattoo", 1.58, 1.30, "ON"),
            (2, "eyes", 1.52, 1.26, "NO LIMIT"),
            (1, "full", 1.30, 1.08, "NO LIMIT"),
        ]
        pid, fkey, z0, z1, word = seq[idx]
        p = clamp(st / step_dur)
        zoom = lerp(z0, z1, ease_out_expo(p))
        frame = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus[fkey],
                                    angle_deg=ang + (-3.5 if idx % 2 else 3.5), shift_x=dx, shift_y=dy)
        if p < 0.25:
            frame = apply_motion_blur(frame, 16.0 if idx % 2 == 0 else -16.0, 4.0, (0.25 - p) * 3.0)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.03)
        frame = apply_rgb_split(frame, int(10 * bp))
        frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.25, ember_intensity=0.95)
        frame = render_kinetic_text(frame, word, st, step_dur + 0.05, W * 0.5, 1340,
                                    style="neon_red" if idx % 2 else "metallic3d",
                                    font_key="anton", font_size=164, enter="slam", exit_fx="zoom_out")

    else:
        # 20.5-26.0s FINALE: Fast pull-out on IMG 1 revealing victorious silhouette + 3D metallic logo + shatter!
        lt = t - 20.5
        p = clamp(lt / 5.5)
        zoom = lerp(1.62, 1.06, ease_out_expo(clamp(lt / 1.4))) + 0.02 * bp
        fy = lerp(photos[1].focus["face"][1], photos[1].focus["full"][1], ease_out_cubic(clamp(lt / 1.5)))
        frame = render_camera_frame(photos[1].img, zoom=zoom, focus=(0.52, fy),
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "mma_crimson", grain=0.02)
        frame = apply_arena_lighting(frame, t, "crimson", 0.85)
        frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.45, ember_intensity=1.0)
        frame = render_kinetic_text(frame, "BIELON MMA", lt - 0.15, 5.1,
                                    W * 0.5, 1300, style="metallic3d", font_key="anton",
                                    font_size=148, enter="slam", exit_fx="shatter")
        frame = render_kinetic_text(frame, "LEGEND MODE", lt - 0.65, 4.4,
                                    W * 0.5, 1480, style="red_banner", font_key="barlow_black",
                                    font_size=68, enter="slide_up", exit_fx="slide_down")

    # Photographic flashes on major beat cuts
    fl = _flash_from_cuts(t, [0.0, 2.0, 5.5, 9.0, 12.5, 14.0, 16.0, 17.12, 18.24, 19.36, 20.5], dur=0.18, peak=0.72)
    frame = apply_camera_flash(frame, fl)
    return frame


# ==============================================================================
# EDIT 02 — BIELON MEME (TikTok Comedy & MMA Memes, 25s)
# ==============================================================================

def render_edit_02(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 120.0
    hits = [3.2, 6.8, 10.5, 14.5, 18.5, 21.8]
    dx, dy, ang = _shake_from_hits(t, hits, amp=28.0)
    bp = _beat_pulse(t, bpm, 7.0)

    if t < 3.2:
        # 0.0-3.2s HOOK: Chill palms IMG 8 — "Kiedy mówisz, że idziesz tylko popatrzeć..."
        p = clamp(t / 3.2)
        zoom = lerp(1.06, 1.38, ease_in_out_cubic(p))
        frame = render_camera_frame(photos[8].img, zoom=zoom, focus=photos[8].focus["face"],
                                    angle_deg=lerp(-1.2, 1.2, p))
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.015)
        frame = render_meme_card(frame, "Kiedy mówisz, że idziesz\ntylko popatrzeć…", t, 3.15,
                                 cy=340, badge="POV: GALA MMA", font_size=48)
        if t > 0.85:
            frame = draw_animated_arrow(frame, (820, 1180), (590, 960), t, label="100% SPOKÓJ", color=(40, 230, 255))

    elif t < 6.8:
        # 3.2-6.8s RECORD SCRATCH + FREEZE TURN -> IMG 2 intense boxer!
        lt = t - 3.2
        p = clamp(lt / 3.6)
        zoom = lerp(1.52, 1.15, ease_out_expo(clamp(lt / 0.55))) + 0.03 * bp
        frame = render_camera_frame(photos[2].img, zoom=zoom, focus=photos[2].focus["face"],
                                    angle_deg=ang + (-3.0 if lt < 0.4 else 0.0), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.02)
        frame = apply_arena_lighting(frame, t, "crimson", 0.50)
        frame = draw_shockwave_ring(frame, (W // 2, 820), clamp(lt / 0.5), (45, 55, 255))
        frame = render_meme_card(frame, "…5 SEKUND PÓŹNIEJ", lt, 3.45, cy=320, badge="ALARM!", font_size=56)
        frame = render_comic_burst(frame, "BOOM!", lt - 0.10, 3.1, cx=810, cy=610,
                                   bg_color=(255, 222, 24), text_color=(225, 20, 32), size=360, tilt=12.0)
        frame = render_kinetic_text(frame, "TRYB BESTII\nAKTYWOWANY", lt - 0.25, 3.25,
                                    W * 0.5, 1420, style="comic_yellow", font_key="bangers",
                                    font_size=118, enter="pop", exit_fx="zoom_out")

    elif t < 10.5:
        # 6.8-10.5s IMG 9 car selfie — "Kiedy przeciwnik mówi: spokojnie, to tylko sparing"
        lt = t - 6.8
        p = clamp(lt / 3.7)
        # Dramatic comedic snap-zoom onto squinting eyes at lt=1.6s!
        if lt < 1.6:
            zoom = lerp(1.06, 1.18, lt / 1.6)
        else:
            zoom = lerp(1.18, 1.68, ease_out_expo(clamp((lt - 1.6) / 0.45)))
        frame = render_camera_frame(photos[9].img, zoom=zoom, focus=photos[9].focus["eyes"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.015)
        frame = render_meme_card(frame, "Kiedy przeciwnik mówi:\nspokojnie, to tylko sparing", lt, 3.6,
                                 cy=340, badge="TA JASNE…", font_size=45)
        frame = render_speech_bubble(frame, "TAA… NA PEWNO!\nTRZYMAJ MI KUBEK!", lt - 0.55, 3.0,
                                     cx=580, cy=1485, tail_side="left", font_size=40)

    elif t < 14.5:
        # 10.5-14.5s IMG 3 playful clap/laugh — "Plan był prosty… do pierwszego gongu"
        lt = t - 10.5
        p = clamp(lt / 4.0)
        zoom = lerp(1.40, 1.12, ease_out_expo(clamp(lt / 0.6))) + 0.035 * bp
        frame = render_camera_frame(photos[3].img, zoom=zoom, focus=photos[3].focus["full"],
                                    angle_deg=ang + 2.5 * math.sin(lt * 3.5), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.02)
        frame = render_meme_card(frame, "Plan był prosty…\ndo pierwszego gongu!", lt, 3.9,
                                 cy=340, badge="KLASYK MMA", font_size=48)
        frame = render_comic_burst(frame, "WHAT?!", lt - 0.15, 3.4, cx=240, cy=650,
                                   bg_color=(50, 235, 255), text_color=(16, 16, 22), size=340, tilt=-14.0)
        if lt > 0.7:
            frame = draw_animated_arrow(frame, (830, 1460), (470, 1210), t, label="BRAWO JA!", color=(30, 230, 255))

    elif t < 18.5:
        # 14.5-18.5s IMG 7 deadpan gaming chair — "Poziom pewności siebie: 1000%" + Power Meter!
        lt = t - 14.5
        zoom = lerp(1.06, 1.34, ease_in_out_cubic(clamp(lt / 4.0))) + 0.025 * bp
        frame = render_camera_frame(photos[7].img, zoom=zoom, focus=photos[7].focus["face"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.015)
        frame = render_meme_card(frame, "Poziom pewności siebie:\n1000%", lt, 3.9,
                                 cy=330, badge="BIELON STATS", font_size=50)
        frame = draw_power_meter(frame, clamp((lt - 0.25) / 2.2), cy=1490, label="PEWNOŚĆ SIEBIE")
        frame = render_comic_burst(frame, "WOW!", lt - 1.6, 2.2, cx=820, cy=700,
                                   bg_color=(255, 220, 20), text_color=(220, 20, 40), size=330, tilt=15.0)

    elif t < 21.8:
        # 18.5-21.8s IMG 5 couch neon + waving hand — "Mama mówiła, żeby nie zaczynać."
        lt = t - 18.5
        zoom = lerp(1.05, 1.28, ease_out_cubic(clamp(lt / 3.3))) + 0.03 * bp
        frame = render_camera_frame(photos[5].img, zoom=zoom, focus=photos[5].focus["face"],
                                    angle_deg=ang + 2.0 * math.sin(lt * 5.0), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.015)
        frame = render_meme_card(frame, "Mama mówiła,\nżeby nie zaczynać.", lt, 3.2,
                                 cy=330, badge="UPS…", font_size=52)
        frame = render_speech_bubble(frame, "SORRY MAMO!\nJUŻ WCHODZĘ DO KLATKI!", lt - 0.45, 2.7,
                                     cx=580, cy=1420, tail_side="right", font_size=38)

    else:
        # 21.8-25.0s FINALE: IMG 1 ecstatic WINNER — "Ja po jednym treningu MMA" + confetti + POP!
        lt = t - 21.8
        zoom = lerp(1.48, 1.08, ease_out_back(clamp(lt / 0.65), overshoot=1.2)) + 0.03 * bp
        frame = render_camera_frame(photos[1].img, zoom=zoom, focus=photos[1].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "meme_vibrant", grain=0.015)
        frame = draw_confetti(frame, clamp(lt / 3.2))
        frame = render_meme_card(frame, "Ja po jednym\ntreningu MMA:", lt, 3.1,
                                 cy=320, badge="MISTRZ ŚWIATA", font_size=54)
        frame = render_comic_burst(frame, "POP!", lt - 0.15, 2.8, cx=230, cy=660,
                                   bg_color=(255, 224, 30), text_color=(225, 20, 35), size=330, tilt=-12.0)
        frame = render_kinetic_text(frame, "BIELON\nUNLOCKED!", lt - 0.25, 2.85,
                                    W * 0.5, 1410, style="comic_yellow", font_key="bangers",
                                    font_size=128, enter="pop", exit_fx="zoom_out")

    fl = _flash_from_cuts(t, [3.2, 6.8, 10.5, 14.5, 18.5, 21.8], dur=0.14, peak=0.60)
    frame = apply_camera_flash(frame, fl)
    return frame


# ==============================================================================
# EDIT 03 — LUKAS BIELON (Glitch & Neon Viral Drift-Phonk TikTok, 24s)
# ==============================================================================

def render_edit_03(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 136.0
    hits = [0.05, 2.4, 5.6, 9.2, 12.8, 13.8, 14.8, 15.8, 16.8, 18.0, 20.4]
    dx, dy, ang = _shake_from_hits(t, hits, amp=26.0)
    bp = _beat_pulse(t, bpm, 7.5)

    if t < 2.4:
        # 0.0-2.4s HOOK: Start tight on REAL cyan "Lukas Bielon" neon sign -> whip down to Łukasz!
        p = clamp(t / 2.4)
        fy = lerp(photos[5].focus["neon"][1], photos[5].focus["face"][1], ease_out_expo(clamp((t - 0.35) / 1.1)))
        zoom = lerp(1.65, 1.12, ease_out_expo(clamp((t - 0.35) / 1.1))) + 0.04 * bp
        frame = render_camera_frame(photos[5].img, zoom=zoom, focus=(0.50, fy),
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        if 0.35 <= t <= 0.72:
            frame = apply_motion_blur(frame, 0.0, 22.0, 1.0)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.025)
        frame = apply_rgb_split(frame, int(4 + 14 * bp))
        frame = render_kinetic_text(frame, "BIELON\nMODE: ON", t - 0.15, 2.2,
                                    W * 0.5, 1390, style="neon_red", font_key="anton",
                                    font_size=132, enter="slam", exit_fx="zoom_out")

    elif t < 5.6:
        # 2.4-5.6s IMG 7 neon slats + neck tattoo — RGB glitch tears on beats + "MAIN CHARACTER"
        lt = t - 2.4
        p = clamp(lt / 3.2)
        fy = lerp(photos[7].focus["neck"][1], photos[7].focus["eyes"][1], ease_in_out_cubic(p))
        zoom = lerp(1.48, 1.16, p) + 0.04 * bp
        frame = render_camera_frame(photos[7].img, zoom=zoom, focus=(0.45, fy),
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.025)
        if bp > 0.55 or lt < 0.30:
            frame = apply_glitch(frame, intensity=0.55 if lt < 0.30 else 0.38 * bp, seed=int(t * 30))
        frame = apply_arena_lighting(frame, t, "neon", 0.55)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 740), accent=(255, 220, 30), rec_label="CYBER CAM • 136 BPM")
        frame = render_kinetic_text(frame, "MAIN\nCHARACTER", lt - 0.15, 3.0,
                                    W * 0.5, 1380, style="neon_cyan", font_key="barlow_italic",
                                    font_size=132, enter="slide_left", exit_fx="slide_right")

    elif t < 9.2:
        # 5.6-9.2s IMG 6 2.5D PARALLAX + massive "NO LIMIT" behind Łukasz + electric beams!
        lt = t - 5.6
        p = clamp(lt / 3.6)
        bg_z = lerp(1.10, 1.25, p)
        fg_z = lerp(1.06, 1.32, ease_out_cubic(p)) + 0.045 * bp

        def behind_nolimit(bg_img: np.ndarray) -> np.ndarray:
            sp = build_styled_text_sprite("NO LIMIT", style="neon_cyan", font_key="anton", font_size=250, max_width=1030)
            rise = lerp(220.0, 0.0, ease_out_expo(clamp(lt / 0.55)))
            return composite_rgba(bg_img, sp, W * 0.5, 295 + rise, scale=1.0 + 0.05 * bp)

        frame = render_parallax_frame(photos[6], bg_zoom=bg_z, fg_zoom=fg_z,
                                      focus=photos[6].focus["full"],
                                      bg_shift=(lerp(-25, 25, p) + dx * 0.3, dy * 0.3),
                                      fg_shift=(lerp(20, -20, p) + dx, dy),
                                      angle_deg=ang, mid_layer_fn=behind_nolimit)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.025)
        frame = apply_arena_lighting(frame, t, "neon", 0.72)
        frame = apply_rgb_split(frame, int(14 * bp))
        frame = render_kinetic_text(frame, "LUKAS BIELON", lt - 0.3, 3.2,
                                    W * 0.5, 1460, style="neon_red", font_key="barlow_black",
                                    font_size=108, enter="point_zoom", exit_fx="zoom_out")

    elif t < 12.8:
        # 9.2-12.8s IMG 3 punch zoom -> glitch freeze -> SHATTERING EXIT "CO TU SIĘ DZIEJE?!"
        lt = t - 9.2
        zoom = lerp(1.52, 1.14, ease_out_expo(clamp(lt / 0.6))) + 0.045 * bp
        frame = render_camera_frame(photos[3].img, zoom=zoom, focus=photos[3].focus["face"],
                                    angle_deg=ang + lerp(-4.0, 2.0, clamp(lt / 3.6)), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.025)
        if 1.4 <= lt <= 1.75 or lt < 0.25:
            frame = apply_glitch(frame, intensity=0.72, seed=int(t * 30))
        frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.35, ember_intensity=0.85, smoke_color=(210, 170, 30))
        frame = render_kinetic_text(frame, "CO TU SIĘ\nDZIEJE?!", lt - 0.15, 3.4,
                                    W * 0.5, 1360, style="neon_gold", font_key="anton",
                                    font_size=128, enter="slam", exit_fx="shatter")

    elif t < 16.8:
        # 12.8-16.8s ULTRA-FAST 136 BPM WHIP-CUT SEQUENCE (4 beats = 1.0s each)
        lt = t - 12.8
        idx = min(3, int(lt / 1.0))
        st = lt - idx * 1.0
        shots = [
            (2, "tattoo", 1.62, 1.24, "LEVEL HARD", "neon_red"),
            (4, "chest", 1.56, 1.18, "ZERO\nHAMULCÓW", "neon_cyan"),
            (1, "mouth", 1.66, 1.15, "BIELON\nENERGY", "neon_gold"),
            (6, "eyes", 1.58, 1.20, "LEGEND\nMODE", "neon_red"),
        ]
        pid, fkey, z0, z1, txt, sty = shots[idx]
        p = clamp(st / 1.0)
        zoom = lerp(z0, z1, ease_out_expo(p)) + 0.04 * bp
        frame = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus[fkey],
                                    angle_deg=ang + (-4.0 if idx % 2 else 4.0), shift_x=dx, shift_y=dy)
        if p < 0.22:
            frame = apply_motion_blur(frame, 22.0 if idx % 2 == 0 else -22.0, 0.0, (0.22 - p) * 4.5)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.03)
        frame = apply_rgb_split(frame, int(5 + 16 * bp))
        frame = render_kinetic_text(frame, txt, st, 0.96, W * 0.5, 1360,
                                    style=sty, font_key="anton", font_size=132,
                                    enter="slam", exit_fx="zoom_out")

    elif t < 20.4:
        # 16.8-20.4s VIRAL TWIST: 1.2s chill vacation IMG 8 -> HARD GLITCH DROP into IMG 1 WINNER!
        lt = t - 16.8
        if lt < 1.2:
            frame = render_camera_frame(photos[8].img, zoom=lerp(1.06, 1.18, lt / 1.2),
                                        focus=photos[8].focus["face"])
            frame = apply_color_grade(frame, "meme_vibrant", grain=0.015)
            frame = render_kinetic_text(frame, "CHWILA CHILLU…", lt, 1.15,
                                        W * 0.5, 1380, style="mma_poster", font_key="mont_black",
                                        font_size=76, enter="letters", exit_fx="zoom_out")
        else:
            ft = lt - 1.2
            zoom = lerp(1.56, 1.10, ease_out_expo(clamp(ft / 0.55))) + 0.04 * bp
            frame = render_camera_frame(photos[1].img, zoom=zoom, focus=photos[1].focus["full"],
                                        angle_deg=ang, shift_x=dx, shift_y=dy)
            frame = apply_color_grade(frame, "cyber_neon", grain=0.025)
            if ft < 0.35:
                frame = apply_glitch(frame, intensity=(0.35 - ft) * 2.5, seed=int(t * 30))
            frame = apply_arena_lighting(frame, t, "neon", 0.85)
            frame = draw_shockwave_ring(frame, (W // 2, 850), clamp(ft / 0.5), (255, 225, 30))
            frame = render_kinetic_text(frame, "ZA CHWILĘ\nBĘDZIE GRUBO!", ft, 2.3,
                                        W * 0.5, 1370, style="neon_red", font_key="anton",
                                        font_size=118, enter="slam", exit_fx="shatter")

    else:
        # 20.4-24.0s FINALE: IMG 5 full neon couch pull-back + cyber HUD + neon cyan title
        lt = t - 20.4
        zoom = lerp(1.42, 1.05, ease_out_expo(clamp(lt / 1.2))) + 0.03 * bp
        frame = render_camera_frame(photos[5].img, zoom=zoom, focus=photos[5].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "cyber_neon", grain=0.02)
        frame = apply_arena_lighting(frame, t, "neon", 0.65)
        frame = draw_sports_hud(frame, t, target_xy=None, accent=(255, 220, 30), rec_label="LUKAS BIELON • LIVE")
        if lt > 3.15:
            frame = apply_glitch(frame, intensity=0.65, seed=int(t * 30))
        frame = render_kinetic_text(frame, "LUKAS BIELON", lt - 0.15, 3.3,
                                    W * 0.5, 1340, style="neon_cyan", font_key="anton",
                                    font_size=136, enter="point_zoom", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "BIELON MMA • TIKTOK", lt - 0.55, 2.9,
                                    W * 0.5, 1500, style="red_banner", font_key="barlow_black",
                                    font_size=56, enter="slide_left", exit_fx="slide_right")

    fl = _flash_from_cuts(t, [0.0, 2.4, 5.6, 9.2, 12.8, 13.8, 14.8, 15.8, 18.0, 20.4], dur=0.14, peak=0.68)
    frame = apply_camera_flash(frame, fl)
    return frame


# ==============================================================================
# EDIT 04 — BIELON SHOW (Entertainment Talk-Show + Sport News TV, 26s)
# ==============================================================================

TICKER_TEXT = "   +++ LUKAS BIELON +++ PRIME MMA +++ THE BIELON SHOW +++ ZERO MIĘKKIEJ GRY +++ POZIOM PEWNOŚCI SIEBIE: 1000% +++ LEGEND MODE +++   "

def render_edit_04(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 124.0
    hits = [0.05, 3.0, 7.0, 11.2, 15.5, 17.6, 19.8]
    dx, dy, ang = _shake_from_hits(t, hits, amp=18.0)
    bp = _beat_pulse(t, bpm, 6.5)

    if t < 3.0:
        # 0.0-3.0s TV INTRO: IMG 5 host on couch under neon sign + "THE BIELON SHOW" masthead
        p = clamp(t / 3.0)
        zoom = lerp(1.26, 1.06, ease_out_cubic(p))
        frame = render_camera_frame(photos[5].img, zoom=zoom, focus=photos[5].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "broadcast_clean", grain=0.015)
        frame = apply_arena_lighting(frame, t, "broadcast", 0.50)
        frame = draw_sports_hud(frame, t, target_xy=None, accent=(45, 50, 240), rec_label="NA ŻYWO • STUDIO MMA")
        frame = render_kinetic_text(frame, "THE BIELON\nSHOW", t - 0.12, 2.8,
                                    W * 0.5, 1255, style="metallic3d", font_key="anton",
                                    font_size=122, enter="slide_left", exit_fx="slide_right")
        frame = render_lower_third(frame, "WYDANIE SPECJALNE", "LUKAS BIELON PRZEJMUJE ANTENĘ!", t - 0.35, 2.55, cy=1490)

    elif t < 7.0:
        # 3.0-7.0s FIGHTER TALE-OF-THE-TAPE: IMG 6 slow pan + ESPN stat bars
        lt = t - 3.0
        p = clamp(lt / 4.0)
        fx = lerp(0.42, 0.56, ease_in_out_cubic(p))
        frame = render_camera_frame(photos[6].img, zoom=1.22, focus=(fx, 0.36),
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "broadcast_clean", grain=0.015)
        frame = apply_arena_lighting(frame, t, "broadcast", 0.45)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 540), accent=(55, 195, 255), rec_label="KARTA ZAWODNIKA")
        frame = render_kinetic_text(frame, "LUKAS BIELON", lt, 3.85,
                                    W * 0.5, 330, style="red_banner", font_key="barlow_black",
                                    font_size=78, enter="slide_left", exit_fx="slide_right")
        stats = [
            ("CHARYZMA", 0.99, "99 / 100"),
            ("ENERGIA NA GALI", 1.00, "100 / 100"),
            ("PEWNOŚĆ SIEBIE", 1.00, "1000%"),
            ("POZIOM SHOW", 1.00, "MAX"),
        ]
        frame = draw_stat_bars(frame, clamp((lt - 0.25) / 1.8), stats, y_top=1130)

    elif t < 11.2:
        # 7.0-11.2s DYNAMIC SPLIT-SCREEN: TOP IMG 8 (POZA KLATKĄ) vs BOTTOM IMG 2 (W KLATCE)!
        lt = t - 7.0
        p = clamp(lt / 4.2)
        slide = ease_out_expo(clamp(lt / 0.55))
        top_img = render_camera_frame(photos[8].img, zoom=lerp(1.12, 1.28, p), focus=photos[8].focus["face"],
                                      out_w=W, out_h=H // 2)
        bot_img = render_camera_frame(photos[2].img, zoom=lerp(1.16, 1.38, p) + 0.03 * bp, focus=photos[2].focus["face"],
                                      out_w=W, out_h=H // 2)
        frame = np.zeros((H, W, 3), dtype=np.uint8)
        top_shift = int(lerp(-W, 0, slide))
        bot_shift = int(lerp(W, 0, slide))
        if top_shift == 0:
            frame[:H // 2] = top_img
        else:
            tx = max(0, W + top_shift)
            if tx > 0:
                frame[:H // 2, :tx] = top_img[:, W - tx:]
        if bot_shift == 0:
            frame[H // 2:] = bot_img
        else:
            bx = max(0, W - bot_shift)
            if bx > 0:
                frame[H // 2:, W - bx:] = bot_img[:, :bx]

        frame = apply_color_grade(frame, "broadcast_clean", grain=0.015)
        # Glowing broadcast split divider bar
        cv2.rectangle(frame, (0, H // 2 - 10), (W, H // 2 + 10), (15, 18, 28), -1)
        cv2.line(frame, (0, H // 2), (W, H // 2), (40, 210, 255), 6)
        frame = render_kinetic_text(frame, "POZA KLATKĄ", lt - 0.25, 3.85,
                                    W * 0.5, 195, style="comic_yellow", font_key="barlow_black",
                                    font_size=82, enter="slide_left", exit_fx="slide_right")
        frame = render_kinetic_text(frame, "VS", lt - 0.30, 3.8,
                                    W * 0.5, H // 2, style="red_banner", font_key="anton",
                                    font_size=74, enter="pop", exit_fx="zoom_out")
        frame = render_kinetic_text(frame, "W KLATCE", lt - 0.35, 3.75,
                                    W * 0.5, 1575, style="neon_red", font_key="anton",
                                    font_size=94, enter="slide_right", exit_fx="slide_left")

    elif t < 15.5:
        # 11.2-15.5s SPORT NEWS INTERVIEW: IMG 9 car interview + "NIE PYTAJ O PLAN"
        lt = t - 11.2
        p = clamp(lt / 4.3)
        zoom = lerp(1.06, 1.32, ease_in_out_cubic(p))
        frame = render_camera_frame(photos[9].img, zoom=zoom, focus=photos[9].focus["face"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "broadcast_clean", grain=0.015)
        frame = draw_sports_hud(frame, t, target_xy=None, accent=(40, 45, 240), rec_label="PILNE • WYWIAD")
        frame = render_lower_third(frame, "KULISY PRIME MMA", "NIE PYTAJ O PLAN. PLAN JEST W GŁOWIE.", lt - 0.15, 4.05, cy=1490)
        frame = render_speech_bubble(frame, "KTO NASTĘPNY?!", lt - 1.1, 3.0, cx=730, cy=580, tail_side="left", font_size=46)

    elif t < 19.8:
        # 15.5-19.8s INSTANT REPLAY: IMG 3 clapping -> IMG 4 flexed weigh-in
        lt = t - 15.5
        if lt < 2.1:
            p = clamp(lt / 2.1)
            frame = render_camera_frame(photos[3].img, zoom=lerp(1.42, 1.12, ease_out_cubic(p)),
                                        focus=photos[3].focus["hands"], angle_deg=ang, shift_x=dx, shift_y=dy)
        else:
            p = clamp((lt - 2.1) / 2.2)
            frame = render_camera_frame(photos[4].img, zoom=lerp(1.48, 1.14, ease_out_cubic(p)),
                                        focus=photos[4].focus["tattoo"], angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "broadcast_clean", grain=0.02)
        frame = apply_arena_lighting(frame, t, "broadcast", 0.55)
        frame = draw_sports_hud(frame, t, target_xy=(W // 2, 790), accent=(40, 210, 255), rec_label="INSTANT REPLAY")
        frame = render_kinetic_text(frame, "KIEDY WCHODZISZ NA GALĘ\nJAK MISTRZ ŚWIATA", lt - 0.15, 4.05,
                                    W * 0.5, 1390, style="mma_poster", font_key="barlow_black",
                                    font_size=76, enter="slide_up", exit_fx="slide_down")

    else:
        # 19.8-26.0s GRAND FINALE: IMG 1 ecstatic WINNER + stadium camera flashes + broadcast wrap!
        lt = t - 19.8
        zoom = lerp(1.42, 1.06, ease_out_expo(clamp(lt / 1.3))) + 0.02 * bp
        frame = render_camera_frame(photos[1].img, zoom=zoom, focus=photos[1].focus["full"],
                                    angle_deg=ang, shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "broadcast_clean", grain=0.015)
        frame = apply_arena_lighting(frame, t, "broadcast", 0.78)
        frame = draw_confetti(frame, clamp(lt / 4.0))
        frame = draw_sports_hud(frame, t, target_xy=None, accent=(40, 210, 255), rec_label="WINNER • LUKAS BIELON")
        frame = render_kinetic_text(frame, "THE BIELON\nSHOW", lt - 0.15, 5.8,
                                    W * 0.5, 1240, style="metallic3d", font_key="anton",
                                    font_size=126, enter="slam", exit_fx="zoom_out")
        frame = render_lower_third(frame, "BIELON MMA • LEGEND MODE", "SUBSKRYBUJ I OGLĄDAJ WIĘCEJ!", lt - 0.55, 5.4, cy=1490)

    # Continuous scrolling sports news ticker along the broadcast lower bar!
    frame = draw_news_ticker(frame, t, TICKER_TEXT)

    # Stadium photographer camera flashes during finale + transitions
    fl = _flash_from_cuts(t, [0.0, 3.0, 7.0, 11.2, 15.5, 17.6, 19.8, 21.0, 22.3, 23.8], dur=0.14, peak=0.58)
    frame = apply_camera_flash(frame, fl)
    return frame


# ==============================================================================
# EDIT 05 — CRAZY MMA EDIT (Hyper-Zoom + Max VFX Adrenaline Chaos, 25s)
# ==============================================================================

def render_edit_05(t: float, photos: dict[int, PhotoAsset]) -> np.ndarray:
    bpm = 145.0
    hits = [0.05, 0.45, 2.2, 5.2, 6.02, 6.84, 7.66, 9.35, 12.0, 13.8, 16.5, 18.6, 20.8, 21.2, 21.6, 22.0, 22.4]
    dx, dy, ang = _shake_from_hits(t, hits, amp=34.0)
    bp = _beat_pulse(t, bpm, 8.0)

    if t < 2.2:
        # 0.0-2.2s INSANE HYPER-ZOOM into IMG 2 eyes with radial zoom blur + BOOM!
        p = clamp(t / 2.2)
        if t < 0.48:
            zp = ease_out_expo(t / 0.48)
            zoom = lerp(1.05, 1.95, zp)
        else:
            zoom = lerp(1.95, 1.25, ease_out_back(clamp((t - 0.48) / 0.9), overshoot=1.1)) + 0.05 * bp
        frame = render_camera_frame(photos[2].img, zoom=zoom, focus=photos[2].focus["eyes"],
                                    angle_deg=ang + lerp(-8.0, 4.0, p), shift_x=dx, shift_y=dy)
        if t < 0.55:
            frame = apply_radial_zoom_blur(frame, (0.55 - t) * 1.4)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.03)
        frame = apply_rgb_split(frame, int(8 + 18 * bp))
        frame = draw_shockwave_ring(frame, (W // 2, 840), clamp((t - 0.42) / 0.55), (50, 60, 255))
        frame = render_comic_burst(frame, "BOOM!", t - 0.40, 1.7, cx=810, cy=520, size=340, tilt=14.0)
        frame = render_kinetic_text(frame, "ZA CHWILĘ\nBĘDZIE GRUBO!", t - 0.15, 2.0,
                                    W * 0.5, 1390, style="flame", font_key="anton",
                                    font_size=122, enter="slam", exit_fx="zoom_out")

    elif t < 5.2:
        # 2.2-5.2s EXTREME WHIP-OUT on IMG 1 with Dutch tilt + letter-by-letter "CO TU SIĘ DZIEJE?!"
        lt = t - 2.2
        p = clamp(lt / 3.0)
        zoom = lerp(2.05, 1.06, ease_out_expo(clamp(lt / 0.75))) + 0.05 * bp
        tilt = lerp(14.0, -4.0, ease_out_cubic(p))
        frame = render_camera_frame(photos[1].img, zoom=zoom, focus=photos[1].focus["mouth"],
                                    angle_deg=ang + tilt, shift_x=dx, shift_y=dy)
        if lt < 0.35:
            frame = apply_radial_zoom_blur(frame, (0.35 - lt) * 2.0)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.03)
        frame = apply_arena_lighting(frame, t, "crazy", 0.72)
        frame = render_kinetic_text(frame, "CO TU SIĘ\nDZIEJE?!", lt - 0.12, 2.8,
                                    W * 0.5, 1380, style="comic_yellow", font_key="bangers",
                                    font_size=138, enter="letters", exit_fx="shatter")

    elif t < 8.5:
        # 5.2-8.5s CRAZY DETAIL MICRO-ZOOMS (tattoos -> neck -> eyes -> blurred hand!) + FLAME "LEVEL HARD"
        lt = t - 5.2
        step = 0.825
        idx = min(3, int(lt / step))
        st = lt - idx * step
        details = [
            (4, "tattoo", 2.05, 1.35, -7.0, "TATUAŻE"),
            (7, "neck", 1.95, 1.30, 7.0, "CHARAKTER"),
            (6, "eyes", 2.10, 1.38, -6.0, "SPOJRZENIE"),
            (5, "hand", 1.90, 1.18, 6.0, "ENERGIA"),
        ]
        pid, fkey, z0, z1, tilt, tag = details[idx]
        p = clamp(st / step)
        zoom = lerp(z0, z1, ease_out_expo(p)) + 0.04 * bp
        frame = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus[fkey],
                                    angle_deg=ang + tilt * (1.0 - p), shift_x=dx, shift_y=dy)
        if p < 0.25:
            frame = apply_motion_blur(frame, 25.0 if idx % 2 == 0 else -25.0, 10.0, (0.25 - p) * 4.0)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.03)
        frame = apply_rgb_split(frame, int(6 + 16 * bp))
        frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.30, ember_intensity=1.0)
        frame = render_kinetic_text(frame, tag, st, step, W * 0.5, 420,
                                    style="red_banner", font_key="barlow_italic", font_size=82,
                                    enter="slide_left", exit_fx="slide_right")
        frame = render_kinetic_text(frame, "LEVEL HARD", lt, 3.25,
                                    W * 0.5, 1410, style="flame", font_key="anton",
                                    font_size=142, enter="slam", exit_fx="shatter")

    elif t < 12.0:
        # 8.5-12.0s 0.85s CHILL FAKEOUT (IMG 8) -> MASSIVE GLITCH SMASH into IMG 3 "ŻARTOWAŁEM!!"
        lt = t - 8.5
        if lt < 0.85:
            frame = render_camera_frame(photos[8].img, zoom=lerp(1.06, 1.14, lt / 0.85),
                                        focus=photos[8].focus["face"])
            frame = apply_color_grade(frame, "meme_vibrant", grain=0.01)
            frame = render_meme_card(frame, "Chwila przerwy na relaks…", lt, 0.82, cy=360, badge="SPOKÓJ", font_size=48)
        else:
            ft = lt - 0.85
            zoom = lerp(1.75, 1.12, ease_out_expo(clamp(ft / 0.5))) + 0.055 * bp
            frame = render_camera_frame(photos[3].img, zoom=zoom, focus=photos[3].focus["face"],
                                        angle_deg=ang + 6.0 * math.sin(ft * 10.0), shift_x=dx, shift_y=dy)
            frame = apply_color_grade(frame, "crazy_contrast", grain=0.03)
            if ft < 0.45 or bp > 0.65:
                frame = apply_glitch(frame, intensity=0.80 if ft < 0.45 else 0.40 * bp, seed=int(t * 30))
            frame = apply_arena_lighting(frame, t, "crazy", 0.90)
            frame = render_kinetic_text(frame, "ŻARTOWAŁEM!!", ft, 2.55,
                                        W * 0.5, 500, style="comic_yellow", font_key="bangers",
                                        font_size=132, enter="pop", exit_fx="zoom_out")
            frame = render_kinetic_text(frame, "BIELON\nUNLOCKED", ft - 0.25, 2.35,
                                        W * 0.5, 1400, style="neon_red", font_key="anton",
                                        font_size=128, enter="slam", exit_fx="shatter")

    elif t < 16.5:
        # 12.0-16.5s QUAD-GRID SNARE-ROLL FLASH (12.0-13.8s) -> 3D PARALLAX EXPLOSION (13.8-16.5s)
        lt = t - 12.0
        if lt < 1.8:
            # 2x2 pulsing live grid cycling brightness per beat!
            active = int(lt * 7.5) % 4
            grid_ids = [1, 2, 3, 6]
            frame = np.zeros((H, W, 3), dtype=np.uint8)
            hw, hh = W // 2, H // 2
            for gi, pid in enumerate(grid_ids):
                r, c = gi // 2, gi % 2
                tile = render_camera_frame(photos[pid].img, zoom=1.22 + (0.14 if gi == active else 0.0),
                                           focus=photos[pid].focus["face"], out_w=hw, out_h=hh)
                if gi != active:
                    tile = (tile.astype(np.float32) * 0.45).astype(np.uint8)
                else:
                    tile = apply_rgb_split(tile, 10)
                frame[r * hh:(r + 1) * hh, c * hw:(c + 1) * hw] = tile
            cv2.line(frame, (hw, 0), (hw, H), (45, 55, 255), 8)
            cv2.line(frame, (0, hh), (W, hh), (45, 55, 255), 8)
            frame = render_kinetic_text(frame, "GOTOWY?!", lt, 1.75,
                                        W * 0.5, H // 2, style="metallic3d", font_key="anton",
                                        font_size=148, enter="point_zoom", exit_fx="zoom_out")
        else:
            ft = lt - 1.8
            p = clamp(ft / 2.7)

            def behind_king(bg_img: np.ndarray) -> np.ndarray:
                sp = build_styled_text_sprite("KING OF\nTHE CAGE", style="flame", font_key="anton",
                                              font_size=220, max_width=1030)
                rise = lerp(220.0, 0.0, ease_out_expo(clamp(ft / 0.5)))
                return composite_rgba(bg_img, sp, W * 0.5, 305 + rise, scale=1.0 + 0.06 * bp)

            frame = render_parallax_frame(photos[6], bg_zoom=lerp(1.08, 1.28, p),
                                          fg_zoom=lerp(1.06, 1.42, ease_out_cubic(p)) + 0.05 * bp,
                                          focus=photos[6].focus["full"],
                                          bg_shift=(dx * 0.4, dy * 0.4), fg_shift=(dx, dy),
                                          angle_deg=ang, mid_layer_fn=behind_king)
            frame = apply_color_grade(frame, "crazy_contrast", grain=0.03)
            frame = apply_rgb_split(frame, int(16 * bp))
            frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.45, ember_intensity=1.0)
            frame = draw_shockwave_ring(frame, (W // 2, 850), clamp(ft / 0.55), (40, 210, 255))

    elif t < 20.8:
        # 16.5-20.8s CRAZY ELASTIC FACE BOUNCE + COMIC STICKER CHAOS on IMG 9 & IMG 7
        lt = t - 16.5
        if lt < 2.1:
            st = lt
            zoom = 1.24 + 0.34 * abs(math.sin(st * 5.5)) + 0.04 * bp
            frame = render_camera_frame(photos[9].img, zoom=zoom, focus=photos[9].focus["face"],
                                        angle_deg=ang + 7.0 * math.sin(st * 6.0), shift_x=dx, shift_y=dy)
        else:
            st = lt - 2.1
            zoom = 1.20 + 0.36 * abs(math.sin(st * 6.0)) + 0.04 * bp
            frame = render_camera_frame(photos[7].img, zoom=zoom, focus=photos[7].focus["face"],
                                        angle_deg=ang - 7.0 * math.sin(st * 6.0), shift_x=dx, shift_y=dy)
        frame = apply_color_grade(frame, "crazy_contrast", grain=0.025)
        frame = apply_arena_lighting(frame, t, "crazy", 0.55)
        frame = render_comic_burst(frame, "WHAT?!", lt - 0.10, 2.0, cx=220, cy=560,
                                   bg_color=(50, 235, 255), text_color=(16, 16, 22), size=320, tilt=-15.0)
        frame = render_comic_burst(frame, "1000%", lt - 2.15, 2.1, cx=840, cy=435,
                                   bg_color=(255, 220, 25), text_color=(225, 20, 35), size=340, tilt=14.0)
        frame = render_kinetic_text(frame, "KIEDY SŁYSZYSZ:\nOSTATNIA RUNDA!", lt - 0.12, 4.1,
                                    W * 0.5, 1400, style="comic_yellow", font_key="anton",
                                    font_size=96, enter="pop", exit_fx="zoom_out")

    else:
        # 20.8-25.0s TURBO FINALE MONTAGE (0.4s strobe cuts) -> IMG 1 VICTORY EXPLOSION!
        lt = t - 20.8
        if lt < 1.6:
            idx = min(3, int(lt / 0.4))
            pid = [3, 6, 2, 5][idx]
            st = lt - idx * 0.4
            zoom = lerp(1.65, 1.15, ease_out_expo(st / 0.4))
            frame = render_camera_frame(photos[pid].img, zoom=zoom, focus=photos[pid].focus["face"],
                                        angle_deg=ang + (-6.0 if idx % 2 else 6.0), shift_x=dx, shift_y=dy)
            frame = apply_color_grade(frame, "crazy_contrast", grain=0.03)
            frame = apply_glitch(frame, intensity=0.45, seed=int(t * 30))
        else:
            ft = lt - 1.6
            zoom = lerp(1.60, 1.06, ease_out_expo(clamp(ft / 0.85))) + 0.03 * bp
            frame = render_camera_frame(photos[1].img, zoom=zoom, focus=photos[1].focus["full"],
                                        angle_deg=ang, shift_x=dx, shift_y=dy)
            frame = apply_color_grade(frame, "crazy_contrast", grain=0.025)
            frame = apply_arena_lighting(frame, t, "crazy", 0.85)
            frame = apply_smoke_and_embers(frame, t, smoke_intensity=0.35, ember_intensity=1.0)
            frame = draw_confetti(frame, clamp(ft / 2.6))
            frame = draw_shockwave_ring(frame, (W // 2, 820), clamp(ft / 0.6), (40, 215, 255))
            frame = render_kinetic_text(frame, "BIELON MMA", ft, 2.55,
                                        W * 0.5, 1280, style="metallic3d", font_key="anton",
                                        font_size=148, enter="slam", exit_fx="shatter")
            frame = render_kinetic_text(frame, "LEGEND MODE • NO LIMIT", ft - 0.30, 2.25,
                                        W * 0.5, 1465, style="neon_red", font_key="barlow_black",
                                        font_size=68, enter="point_zoom", exit_fx="zoom_out")

    fl = _flash_from_cuts(t, [0.0, 0.45, 2.2, 5.2, 6.02, 6.84, 7.66, 9.35, 12.0, 13.8, 16.5, 18.6, 20.8, 21.2, 21.6, 22.0, 22.4], dur=0.14, peak=0.72)
    frame = apply_camera_flash(frame, fl)
    return frame


# ==============================================================================
# MASTER EDIT REGISTRY
# ==============================================================================

def get_all_edits() -> list[EditSpec]:
    return [
        EditSpec(
            id="01_bielon_mma_trailer",
            filename="01_BIELON_MMA_TRAILER.mp4",
            title="BIELON MMA",
            subtitle="Profesjonalny trailer kinowy & Fighter Intro (128 BPM)",
            style_code="A + D — MMA Cinematic & Fighter Intro",
            audio_style="mma_trailer",
            bpm=128.0,
            duration=26.0,
            cover_time=3.5,
            sfx_events=[
                (0.02, "impact-bass-1", 0.95),
                (1.65, "riser", 0.65),
                (2.00, "impact-bass-2", 0.92),
                (5.20, "whoosh-cinematic", 0.80),
                (5.50, "impact-bass-1", 0.88),
                (8.75, "whoosh-cinematic", 0.78),
                (9.00, "impact-bass-2", 0.90),
                (12.30, "whoosh", 0.85),
                (14.00, "impact-bass-1", 0.95),
                (15.60, "riser", 0.70),
                (16.00, "impact-bass-2", 0.95),
                (17.12, "whoosh-short", 0.70),
                (18.24, "whoosh-short", 0.70),
                (19.36, "whoosh-short", 0.70),
                (20.50, "impact-bass-1", 1.00),
                (21.10, "sparkle", 0.55),
            ],
            shots_summary=[
                {"time": "0.0–2.0s", "photo": "BielonIMG/6.jpg", "fx": "Punch zoom na oczy + letterbox slam + shockwave", "text": "SPOKOJNIE… TO DOPIERO POCZĄTEK (litera po literze)"},
                {"time": "2.0–5.5s", "photo": "BielonIMG/6.jpg", "fx": "3D Parallax + napis zza postaci + dym i iskry", "text": "LUKAS BIELON (zza postaci) + MAIN EVENT"},
                {"time": "5.5–9.0s", "photo": "BielonIMG/2.jpg", "fx": "Powolny cinematic zoom + sportowy HUD celownik", "text": "NIE MA MIĘKKIEJ GRY (metaliczny 3D z połyskiem)"},
                {"time": "9.0–12.5s", "photo": "BielonIMG/4.jpg", "fx": "Ruch kamery od dołu do góry + płomienie i iskry", "text": "KING OF THE CAGE (efekt płomieni + rozpad)"},
                {"time": "12.5–16.0s", "photo": "BielonIMG/3.jpg", "fx": "Whip-pan lewo→prawo (motion blur) + Freeze Frame", "text": "KTO GO ZATRZYMA? (baner sportowy z lewej)"},
                {"time": "16.0–20.5s", "photo": "BielonIMG/1,2,3,4,5,6", "fx": "Szybkie cięcia na bicie 128 BPM + błyski + RGB", "text": "BIELON / MODE: / ON / NO LIMIT"},
                {"time": "20.5–26.0s", "photo": "BielonIMG/1.jpg", "fx": "Dynamiczne oddalenie sylwetki + światła areny", "text": "BIELON MMA + LEGEND MODE (shatter exit)"},
            ],
            render_fn=render_edit_01,
        ),
        EditSpec(
            id="02_bielon_meme_humor",
            filename="02_BIELON_MEME_HUMOR.mp4",
            title="BIELON MEME",
            subtitle="Humor TikTok MMA, dymki komiksowe & zwroty akcji (120 BPM)",
            style_code="B — TikTok Meme & Comic Humor",
            audio_style="meme_hiphop",
            bpm=120.0,
            duration=25.0,
            cover_time=4.2,
            sfx_events=[
                (0.05, "pop", 0.80),
                (0.85, "ping", 0.65),
                (3.20, "impact-bass-1", 0.95),
                (3.30, "error", 0.65),
                (6.80, "whoosh-short", 0.80),
                (7.35, "pop", 0.85),
                (8.40, "ping", 0.72),
                (10.50, "impact-bass-2", 0.88),
                (10.65, "pop", 0.85),
                (14.50, "whoosh-short", 0.80),
                (16.10, "sparkle", 0.85),
                (18.50, "whoosh", 0.78),
                (18.95, "pop", 0.85),
                (21.80, "impact-bass-1", 0.92),
                (21.95, "chime", 0.78),
                (22.10, "sparkle", 0.75),
            ],
            shots_summary=[
                {"time": "0.0–3.2s", "photo": "BielonIMG/8.jpg", "fx": "Zoom na chill pod palmami + animowana strzałka", "text": "Kiedy mówisz, że idziesz tylko popatrzeć…"},
                {"time": "3.2–6.8s", "photo": "BielonIMG/2.jpg", "fx": "Record scratch + Freeze Frame + BOOM! + shake", "text": "…5 SEKUND PÓŹNIEJ / TRYB BESTII AKTYWOWANY"},
                {"time": "6.8–10.5s", "photo": "BielonIMG/9.jpg", "fx": "Dramatyczne zbliżenie na oczy + dymek komiksowy", "text": "Kiedy przeciwnik mówi: spokojnie, to tylko sparing"},
                {"time": "10.5–14.5s", "photo": "BielonIMG/3.jpg", "fx": "WHAT?! starburst + bouncing arrow na brawa", "text": "Plan był prosty… do pierwszego gongu!"},
                {"time": "14.5–18.5s", "photo": "BielonIMG/7.jpg", "fx": "Przeładowany pasek mocy 1000% + naklejka WOW!", "text": "Poziom pewności siebie: 1000%"},
                {"time": "18.5–21.8s", "photo": "BielonIMG/5.jpg", "fx": "Bounce zoom + dymek komiksowy pod neonem", "text": "Mama mówiła, żeby nie zaczynać. / SORRY MAMO!"},
                {"time": "21.8–25.0s", "photo": "BielonIMG/1.jpg", "fx": "Konfetti + komiksowe POP! + finałowy zoom", "text": "Ja po jednym treningu MMA / BIELON UNLOCKED!"},
            ],
            render_fn=render_edit_02,
        ),
        EditSpec(
            id="03_lukas_bielon_tiktok",
            filename="03_LUKAS_BIELON_TIKTOK.mp4",
            title="LUKAS BIELON",
            subtitle="Dynamiczny Viral TikTok — Drift Phonk, Glitch & Neon (136 BPM)",
            style_code="E + F — Glitch & Neon + Viral Edit",
            audio_style="drift_phonk",
            bpm=136.0,
            duration=24.0,
            cover_time=6.8,
            sfx_events=[
                (0.02, "impact-bass-2", 0.90),
                (0.35, "whoosh", 0.80),
                (2.40, "glitch-1", 0.92),
                (5.60, "impact-bass-1", 0.92),
                (9.20, "whoosh-cinematic", 0.82),
                (10.60, "glitch-2", 0.90),
                (12.80, "impact-bass-2", 0.95),
                (13.80, "whoosh-short", 0.80),
                (14.80, "glitch-3", 0.88),
                (15.80, "whoosh-short", 0.80),
                (17.75, "riser", 0.65),
                (18.00, "impact-bass-1", 1.00),
                (18.05, "glitch-1", 0.88),
                (20.40, "whoosh-cinematic", 0.82),
                (23.55, "glitch-2", 0.80),
            ],
            shots_summary=[
                {"time": "0.0–2.4s", "photo": "BielonIMG/5.jpg", "fx": "Whip-tilt z prawdziwego neonu Lukas Bielon na twarz", "text": "BIELON MODE: ON (czerwony neon)"},
                {"time": "2.4–5.6s", "photo": "BielonIMG/7.jpg", "fx": "Glitch RGB + scanline HUD + zoom szyja→oczy", "text": "MAIN CHARACTER (cyjanowy neon)"},
                {"time": "5.6–9.2s", "photo": "BielonIMG/6.jpg", "fx": "2.5D Parallax + neon NO LIMIT zza postaci", "text": "NO LIMIT (zza postaci) + LUKAS BIELON"},
                {"time": "9.2–12.8s", "photo": "BielonIMG/3.jpg", "fx": "Glitch freeze + iskry + rozpad napisu", "text": "CO TU SIĘ DZIEJE?! (złoty neon + shatter)"},
                {"time": "12.8–16.8s", "photo": "BielonIMG/2,4,1,6", "fx": "Szybkie cięcia 136 BPM z motion blur i RGB split", "text": "LEVEL HARD / ZERO HAMULCÓW / BIELON ENERGY"},
                {"time": "16.8–20.4s", "photo": "BielonIMG/8 → 1", "fx": "Viralowy twist: chill fakeout → potężny bass-drop", "text": "CHWILA CHILLU… → ZA CHWILĘ BĘDZIE GRUBO!"},
                {"time": "20.4–24.0s", "photo": "BielonIMG/5.jpg", "fx": "Oddalenie na pełny kadr z neonem + glitch sting", "text": "LUKAS BIELON / BIELON MMA • TIKTOK"},
            ],
            render_fn=render_edit_03,
        ),
        EditSpec(
            id="04_bielon_show_tv",
            filename="04_BIELON_SHOW_TV.mp4",
            title="BIELON SHOW",
            subtitle="Rozrywkowy program TV & Transmisja Sportowa LIVE (124 BPM)",
            style_code="C + H — Bielon Show & Sport News Broadcast",
            audio_style="sports_tv",
            bpm=124.0,
            duration=26.0,
            cover_time=8.5,
            sfx_events=[
                (0.02, "whoosh-cinematic", 0.85),
                (0.15, "impact-bass-1", 0.85),
                (3.00, "notification", 0.82),
                (3.25, "ping", 0.65),
                (7.00, "whoosh", 0.85),
                (7.35, "impact-bass-2", 0.88),
                (11.20, "notification", 0.85),
                (12.30, "pop", 0.80),
                (15.50, "whoosh-cinematic", 0.85),
                (17.60, "click", 0.80),
                (19.80, "impact-bass-1", 0.92),
                (20.10, "chime", 0.78),
                (21.00, "click", 0.65),
                (22.30, "click", 0.65),
            ],
            shots_summary=[
                {"time": "0.0–3.0s", "photo": "BielonIMG/5.jpg", "fx": "Studio LIVE HUD + belka informacyjna + pasek newsów", "text": "THE BIELON SHOW / LUKAS BIELON PRZEJMUJE ANTENĘ"},
                {"time": "3.0–7.0s", "photo": "BielonIMG/6.jpg", "fx": "Karta zawodnika Tale-of-the-Tape + animowane paski statystyk", "text": "CHARYZMA 99 / ENERGIA 100 / PEWNOŚĆ SIEBIE 1000%"},
                {"time": "7.0–11.2s", "photo": "BielonIMG/8 + 2", "fx": "Dynamiczny split-screen z dwóch stron z podziałem VS", "text": "POZA KLATKĄ vs W KLATCE"},
                {"time": "11.2–15.5s", "photo": "BielonIMG/9.jpg", "fx": "Pilny wywiad TV + belka lower-third + dymek", "text": "NIE PYTAJ O PLAN. PLAN JEST W GŁOWIE."},
                {"time": "15.5–19.8s", "photo": "BielonIMG/3 → 4", "fx": "INSTANT REPLAY HUD + zbliżenia na ręce i tatuaże", "text": "KIEDY WCHODZISZ NA GALĘ JAK MISTRZ ŚWIATA"},
                {"time": "19.8–26.0s", "photo": "BielonIMG/1.jpg", "fx": "Błyski fleszy + konfetti + stały pasek TV na dole", "text": "THE BIELON SHOW • LEGEND MODE"},
            ],
            render_fn=render_edit_04,
        ),
        EditSpec(
            id="05_crazy_mma_edit",
            filename="05_CRAZY_MMA_EDIT.mp4",
            title="CRAZY MMA EDIT",
            subtitle="Maksymalne szaleństwo: Hyper-Zoom, 2×2 Grid, Glitch & Płomienie (145 BPM)",
            style_code="G + Max VFX — Crazy Zoom & Adrenaline Chaos",
            audio_style="crazy_trap",
            bpm=145.0,
            duration=25.0,
            cover_time=14.8,
            sfx_events=[
                (0.02, "whoosh-short", 0.85),
                (0.45, "impact-bass-1", 1.00),
                (2.20, "whoosh-cinematic", 0.90),
                (2.35, "impact-bass-2", 0.90),
                (5.20, "whoosh-short", 0.82),
                (6.02, "whoosh-short", 0.82),
                (6.84, "whoosh-short", 0.82),
                (7.66, "whoosh-short", 0.82),
                (8.50, "ping", 0.65),
                (9.35, "impact-bass-1", 1.00),
                (9.38, "glitch-1", 0.95),
                (10.80, "riser", 0.82),
                (12.00, "impact-bass-2", 0.98),
                (13.80, "impact-bass-1", 1.00),
                (16.50, "pop", 0.85),
                (18.60, "pop", 0.85),
                (20.80, "glitch-2", 0.90),
                (21.20, "glitch-3", 0.85),
                (22.40, "impact-bass-1", 1.00),
                (22.55, "sparkle", 0.80),
            ],
            shots_summary=[
                {"time": "0.0–2.2s", "photo": "BielonIMG/2.jpg", "fx": "HYPER-ZOOM w oczy + radial zoom blur + shockwave + BOOM!", "text": "ZA CHWILĘ BĘDZIE GRUBO! (płomienie)"},
                {"time": "2.2–5.2s", "photo": "BielonIMG/1.jpg", "fx": "Ekstremalne oddalenie + Dutch-angle + shake", "text": "CO TU SIĘ DZIEJE?! (litera po literze + rozpad)"},
                {"time": "5.2–8.5s", "photo": "BielonIMG/4,7,6,5", "fx": "4× mikro-zoom na tatuaże, szyję, oczy i dłoń + whip blur", "text": "TATUAŻE / CHARAKTER / SPOJRZENIE / LEVEL HARD"},
                {"time": "8.5–12.0s", "photo": "BielonIMG/8 → 3", "fx": "0.85s fakeout relaksu → potężny GLITCH smash + strobo", "text": "ŻARTOWAŁEM!! / BIELON UNLOCKED"},
                {"time": "12.0–16.5s", "photo": "BielonIMG/1,2,3,6 → 6", "fx": "Pulsująca siatka 2×2 na werblu → eksplozja 3D Parallax", "text": "GOTOWY?! → KING OF THE CAGE (płomienie zza postaci)"},
                {"time": "16.5–20.8s", "photo": "BielonIMG/9 → 7", "fx": "Elastyczny bounce-zoom twarzy + naklejki WHAT?! / 1000%", "text": "KIEDY SŁYSZYSZ: OSTATNIA RUNDA!"},
                {"time": "20.8–25.0s", "photo": "BielonIMG/3,6,2,5 → 1", "fx": "Turbo montaż 0.4s + konfetti + shockwave + shatter", "text": "BIELON MMA • LEGEND MODE • NO LIMIT"},
            ],
            render_fn=render_edit_05,
        ),
    ]
