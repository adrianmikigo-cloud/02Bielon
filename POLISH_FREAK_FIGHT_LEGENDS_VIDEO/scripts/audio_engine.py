#!/usr/bin/env python3
"""Procedural 48kHz Stereo MMA/Trap/Phonk/Comedy Audio & SFX Engine for Polish Freak Fight Legends."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Sequence

import imageio_ffmpeg
import numpy as np
from scipy.signal import butter, lfilter

SR = 48000


def _lowpass(sig: np.ndarray, cutoff: float, order: int = 4) -> np.ndarray:
    b, a = butter(order, min(0.95, cutoff / (SR * 0.5)), btype="low")
    return lfilter(b, a, sig)


def _bandpass(sig: np.ndarray, low: float, high: float, order: int = 3) -> np.ndarray:
    b, a = butter(order, [max(0.002, low / (SR * 0.5)), min(0.95, high / (SR * 0.5))], btype="band")
    return lfilter(b, a, sig)


def _add(buf: np.ndarray, sig: np.ndarray, t_sec: float, gain: float = 1.0, pan: float = 0.0) -> None:
    idx = int(t_sec * SR)
    if idx >= len(buf) or len(sig) == 0:
        return
    end = min(len(buf), idx + len(sig))
    seg = sig[: end - idx] * gain
    left = np.sqrt(0.5 * (1.0 - pan))
    right = np.sqrt(0.5 * (1.0 + pan))
    if seg.ndim == 1:
        buf[idx:end, 0] += seg * left
        buf[idx:end, 1] += seg * right
    else:
        buf[idx:end] += seg


def synth_808_kick(dur: float = 0.42, f_start: float = 145.0, f_end: float = 42.0) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    freq = f_end + (f_start - f_end) * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    env = np.exp(-t * 6.5) * np.minimum(1.0, t / 0.004)
    click = np.exp(-t * 140.0) * np.sin(2.0 * np.pi * 1600.0 * t) * 0.35
    return np.tanh((np.sin(phase) * 1.45 + click) * env)


def synth_snare(dur: float = 0.22, tight: bool = True) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(1337)
    noise = _bandpass(rng.standard_normal(len(t)), 900, 7500)
    tone = np.sin(2.0 * np.pi * (195.0 - 55.0 * t / dur) * t) * np.exp(-t * 24.0)
    env = np.exp(-t * (20.0 if tight else 12.0))
    return np.tanh((noise * 0.9 + tone * 0.65) * env)


def synth_hat(dur: float = 0.06, open_hat: bool = False) -> np.ndarray:
    d = 0.19 if open_hat else dur
    t = np.linspace(0, d, int(SR * d), endpoint=False)
    rng = np.random.default_rng(42)
    n = _bandpass(rng.standard_normal(len(t)), 6500, 14500)
    return n * np.exp(-t * (14.0 if open_hat else 65.0)) * 0.45


def synth_cowbell(freq: float = 560.0, dur: float = 0.18) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    s = np.sign(np.sin(2 * np.pi * freq * t)) * 0.5 + np.sign(np.sin(2 * np.pi * freq * 1.503 * t)) * 0.4
    s = _bandpass(s, 450, 3200)
    return s * np.exp(-t * 18.0) * 0.55


def synth_bass_note(freq: float, dur: float, grit: float = 1.6) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    saw = 2.0 * ((t * freq) % 1.0) - 1.0
    sub = np.sin(2.0 * np.pi * freq * t)
    sig = _lowpass(saw * 0.55 + sub * 0.85, 320.0)
    env = np.minimum(1.0, t / 0.015) * np.minimum(1.0, (dur - t) / 0.03)
    return np.tanh(sig * grit) * env


def synth_pad_chord(freqs: Sequence[float], dur: float, cutoff: float = 900.0) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    for f in freqs:
        sig += np.sin(2 * np.pi * f * t) * 0.45
        sig += np.sin(2 * np.pi * (f * 1.004) * t) * 0.35
        sig += np.sin(2 * np.pi * (f * 2.0) * t) * 0.15
    sig = _lowpass(sig / max(1, len(freqs)), cutoff)
    env = np.minimum(1.0, t / 0.25) * np.minimum(1.0, (dur - t) / 0.25)
    return sig * env


def sfx_whoosh(dur: float = 0.35) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(77)
    n = rng.standard_normal(len(t))
    env = np.sin(np.pi * t / dur) ** 1.6
    low = _lowpass(n, 2400)
    sweep = np.sin(2 * np.pi * (180 + 950 * (t / dur) ** 2) * t) * 0.25
    return (low * 0.7 + sweep) * env


def sfx_impact(dur: float = 0.75) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(99)
    boom = np.sin(2 * np.pi * (92.0 * np.exp(-t * 4.5) + 32.0) * t) * np.exp(-t * 4.2)
    crack = _lowpass(rng.standard_normal(len(t)), 2800) * np.exp(-t * 20.0)
    return np.tanh((boom * 1.6 + crack * 0.9))


def sfx_gong(dur: float = 1.6) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    ratios = [1.0, 1.52, 2.13, 2.87, 3.62, 4.91]
    sig = np.zeros_like(t)
    base = 178.0
    for i, r in enumerate(ratios):
        sig += np.sin(2 * np.pi * base * r * t) * np.exp(-t * (1.8 + i * 0.9)) * (0.55 / (i + 1))
    return np.tanh(sig * 1.5)


def sfx_boxing_bell(rings: int = 2) -> np.ndarray:
    dur = 0.45 * rings + 0.65
    buf = np.zeros(int(SR * dur))
    for k in range(rings):
        t = np.linspace(0, 0.75, int(SR * 0.75), endpoint=False)
        bell = (
            np.sin(2 * np.pi * 1046 * t) * 0.6
            + np.sin(2 * np.pi * 2112 * t) * 0.45
            + np.sin(2 * np.pi * 3190 * t) * 0.3
            + np.sin(2 * np.pi * 4280 * t) * 0.18
        ) * np.exp(-t * 4.8)
        start = int(k * 0.28 * SR)
        buf[start : start + len(bell)] += bell
    return np.tanh(buf * 1.2)


def sfx_record_scratch(dur: float = 0.36) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 950.0 + 750.0 * np.sin(2 * np.pi * 7.5 * t) * np.exp(-t * 2.5)
    phase = 2 * np.pi * np.cumsum(f) / SR
    rng = np.random.default_rng(12)
    grit = _bandpass(rng.standard_normal(len(t)), 1400, 6200) * 0.3
    env = np.sin(np.pi * t / dur) ** 0.7
    return np.tanh((np.sign(np.sin(phase)) * 0.55 + grit) * env)


def sfx_comic_pop(dur: float = 0.16) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 240.0 + 980.0 * (t / dur) ** 1.4
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase) * np.exp(-t * 22.0) * 0.9


def sfx_glitch(dur: float = 0.22) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(321)
    stutter = (np.sin(2 * np.pi * 42 * t) > 0).astype(float)
    tone = np.sign(np.sin(2 * np.pi * (420 + 1800 * ((t * 19) % 1.0)) * t))
    noise = _bandpass(rng.standard_normal(len(t)), 1800, 9000)
    return (tone * 0.5 + noise * 0.45) * stutter * np.exp(-t * 6.0)


def sfx_airhorn(dur: float = 0.85) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    for f in (466.16, 587.33, 698.46, 932.33):
        saw = 2.0 * ((t * f) % 1.0) - 1.0
        sig += saw * 0.25
    sig = _bandpass(sig, 400, 4600)
    env = np.minimum(1.0, t / 0.02) * np.exp(-np.maximum(0.0, t - 0.35) * 4.5)
    return np.tanh(sig * 1.5) * env


def sfx_crowd_roar(dur: float = 2.5) -> np.ndarray:
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    rng = np.random.default_rng(555)
    raw = rng.standard_normal(len(t))
    crowd = _bandpass(raw, 260, 2600)
    env = np.sin(np.pi * t / dur) ** 0.9
    return crowd * env * 0.32


def build_track(
    style: str,
    duration: float,
    hit_times: Sequence[float],
    sfx_events: Sequence[tuple[float, str]],
    out_mp3: Path,
) -> Path:
    """Synthesizes a complete custom legal 48kHz stereo soundtrack + synced SFX and encodes MP3."""
    n = int(SR * duration)
    buf = np.zeros((n, 2), dtype=np.float64)

    bpm_map = {
        "drama": 126.0,
        "meme": 118.0,
        "legends": 132.0,
        "boss": 128.0,
        "crazy": 144.0,
    }
    bpm = bpm_map.get(style, 128.0)
    beat = 60.0 / bpm
    step = beat / 4.0  # 16th note

    # Silence pauses for comedy / drama freeze frames
    pause_ranges = []
    for t_ev, kind in sfx_events:
        if kind in ("scratch", "freeze"):
            pause_ranges.append((t_ev - 0.05, t_ev + 0.55))

    def in_pause(t_now: float) -> bool:
        return any(a <= t_now <= b for a, b in pause_ranges)

    # 1. Harmonic bed / dark arena pads
    chords_by_style = {
        "drama": [(110.0, 130.81, 164.81), (87.31, 130.81, 174.61), (98.0, 123.47, 146.83), (82.41, 123.47, 164.81)],
        "meme": [(130.81, 164.81, 196.0), (146.83, 174.61, 220.0), (110.0, 130.81, 164.81), (123.47, 146.83, 196.0)],
        "legends": [(73.42, 110.0, 146.83), (87.31, 110.0, 174.61), (82.41, 123.47, 164.81), (73.42, 110.0, 146.83)],
        "boss": [(82.41, 123.47, 164.81), (98.0, 123.47, 146.83), (110.0, 130.81, 164.81), (73.42, 110.0, 146.83)],
        "crazy": [(92.5, 138.59, 185.0), (82.41, 123.47, 164.81), (110.0, 146.83, 185.0), (73.42, 110.0, 146.83)],
    }
    chords = chords_by_style.get(style, chords_by_style["drama"])
    bar = beat * 4.0
    t_cur = 0.0
    b_idx = 0
    while t_cur < duration:
        if not in_pause(t_cur):
            c = chords[b_idx % len(chords)]
            pad = synth_pad_chord(c, min(bar, duration - t_cur), cutoff=1100 if style != "meme" else 1400)
            _add(buf, pad, t_cur, gain=0.22 if style != "legends" else 0.30)
            bass = synth_bass_note(c[0] * 0.5, min(bar * 0.9, duration - t_cur), grit=1.9 if style == "crazy" else 1.5)
            _add(buf, bass, t_cur, gain=0.38)
        t_cur += bar
        b_idx += 1

    # 2. Drum groove (kicks, snares, hats, phonk cowbell)
    kick = synth_808_kick(f_start=160 if style == "crazy" else 140, f_end=40)
    snare = synth_snare(tight=(style != "legends"))
    hat = synth_hat()
    ohat = synth_hat(open_hat=True)
    cow_scale = [523.25, 587.33, 622.25, 698.46, 783.99, 622.25, 587.33, 523.25]

    total_steps = int(duration / step)
    for s in range(total_steps):
        t_s = s * step
        if in_pause(t_s):
            continue
        pos = s % 16
        # Drop energy rises after first 1.5s
        energy = 0.65 if t_s < 1.5 else 1.0

        # Kick pattern
        if style == "crazy":
            kick_steps = (0, 3, 6, 8, 10, 14)
        elif style == "legends":
            kick_steps = (0, 4, 8, 10, 12, 14)
        elif style == "meme":
            kick_steps = (0, 6, 10)
        else:
            kick_steps = (0, 3, 8, 11)

        if pos in kick_steps:
            _add(buf, kick, t_s, gain=0.68 * energy)

        # Snare / clap on 4 and 12
        if pos in (4, 12):
            _add(buf, snare, t_s, gain=0.52 * energy, pan=0.08 if pos == 4 else -0.08)

        # Hi-hats (trap rolls!)
        if pos % 2 == 0 or (style in ("crazy", "boss", "drama") and pos in (13, 15)):
            _add(buf, ohat if pos == 14 else hat, t_s, gain=0.34 * energy, pan=-0.22 if pos % 4 == 0 else 0.22)

        # Phonk cowbell melody for CRAZY & BOSS
        if style == "crazy" and pos in (0, 2, 4, 6, 8, 11, 14):
            cb = synth_cowbell(cow_scale[(s // 2) % len(cow_scale)], dur=0.14)
            _add(buf, cb, t_s, gain=0.40, pan=0.25 if pos % 4 == 0 else -0.25)
        elif style == "boss" and pos in (0, 3, 6, 12):
            cb = synth_cowbell(cow_scale[(s // 4) % len(cow_scale)] * 0.75, dur=0.16)
            _add(buf, cb, t_s, gain=0.26, pan=-0.18)

    # 3. Cut-synced hits & whooshes
    whoosh = sfx_whoosh(0.28)
    impact = sfx_impact(0.55)
    for i, t_hit in enumerate(hit_times):
        if 0.15 < t_hit < duration - 0.3:
            _add(buf, whoosh, max(0.0, t_hit - 0.18), gain=0.40, pan=0.3 if i % 2 == 0 else -0.3)
            _add(buf, impact, t_hit, gain=0.44)

    # 4. Explicit narrative SFX events (gong, bell, scratch, pop, glitch, airhorn, crowd)
    for t_ev, kind in sfx_events:
        if kind == "gong":
            _add(buf, sfx_gong(), t_ev, gain=0.72)
        elif kind == "bell":
            _add(buf, sfx_boxing_bell(2), t_ev, gain=0.68)
        elif kind in ("scratch", "freeze"):
            _add(buf, sfx_record_scratch(), t_ev, gain=0.75)
        elif kind == "pop":
            _add(buf, sfx_comic_pop(), t_ev, gain=0.78)
        elif kind == "glitch":
            _add(buf, sfx_glitch(), t_ev, gain=0.65)
        elif kind == "airhorn":
            _add(buf, sfx_airhorn(), t_ev, gain=0.58)
        elif kind == "crowd":
            _add(buf, sfx_crowd_roar(2.8), t_ev, gain=0.62)
        elif kind == "boom":
            _add(buf, sfx_impact(0.85), t_ev, gain=0.88)

    # Gentle fade-out on final 0.7s + soft limiter normalization (-1 dBFS)
    fade_len = int(0.7 * SR)
    if fade_len < n:
        buf[-fade_len:] *= np.linspace(1.0, 0.0, fade_len)[:, None]

    peak = np.max(np.abs(buf)) + 1e-9
    buf = np.tanh((buf / peak) * 1.15) * 0.90
    pcm = (np.clip(buf, -1.0, 1.0) * 32767.0).astype(np.int16)

    out_mp3.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y",
        "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "pipe:0",
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(out_mp3),
    ]
    proc = subprocess.run(cmd, input=pcm.tobytes(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    return out_mp3
