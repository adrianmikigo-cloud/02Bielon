"""Beat-Synchronized Stereo 48kHz Music Synthesizer + Licensed Pixabay SFX Mixer.

Produces 5 distinct, rights-safe soundtracks (MMA Trailer, Comedy Hip-Hop,
Viral Drift Phonk, Sports Broadcast Anthem, Hyper-Trap Festival Drop) and
layers frame-accurate SFX from the repository's `media-use` skill bundle
(Pixabay Content License).
"""

from __future__ import annotations

import math
import subprocess
from functools import lru_cache
from pathlib import Path
import imageio_ffmpeg
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

from assets_prep import SFX_DIR

SR = 48000


@lru_cache(maxsize=32)
def load_sfx(name: str) -> np.ndarray:
    """Decode a bundled Pixabay SFX mp3 into float32 stereo [-1..1] @ 48kHz."""
    path = SFX_DIR / f"{name}.mp3"
    if not path.is_file():
        return np.zeros((100, 2), dtype=np.float32)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-v", "error", "-i", str(path),
        "-f", "f32le", "-acodec", "pcm_f32le", "-ac", "2", "-ar", str(SR), "pipe:1"
    ]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    audio = np.frombuffer(proc.stdout, dtype=np.float32)
    if audio.size == 0:
        return np.zeros((100, 2), dtype=np.float32)
    return audio.reshape(-1, 2).copy()


def _lowpass(x: np.ndarray, cutoff_hz: float, order: int = 3) -> np.ndarray:
    b, a = butter(order, min(0.95, cutoff_hz / (SR * 0.5)), btype="low")
    return lfilter(b, a, x, axis=0).astype(np.float32)


def _bandpass(x: np.ndarray, lo_hz: float, hi_hz: float, order: int = 2) -> np.ndarray:
    b, a = butter(order, [max(0.002, lo_hz / (SR * 0.5)), min(0.95, hi_hz / (SR * 0.5))], btype="band")
    return lfilter(b, a, x, axis=0).astype(np.float32)


def _add_mono(buf: np.ndarray, seg: np.ndarray, start_s: float, gain: float = 1.0, pan: float = 0.0) -> None:
    i0 = int(round(start_s * SR))
    if i0 >= len(buf) or len(seg) == 0:
        return
    if i0 < 0:
        seg = seg[-i0:]
        i0 = 0
    n = min(len(seg), len(buf) - i0)
    if n <= 0:
        return
    l_g = gain * math.sqrt(0.5 * (1.0 - max(-1.0, min(1.0, pan))))
    r_g = gain * math.sqrt(0.5 * (1.0 + max(-1.0, min(1.0, pan))))
    buf[i0:i0 + n, 0] += seg[:n] * l_g
    buf[i0:i0 + n, 1] += seg[:n] * r_g


def _add_stereo(buf: np.ndarray, seg: np.ndarray, start_s: float, gain: float = 1.0) -> None:
    i0 = int(round(start_s * SR))
    if i0 >= len(buf) or len(seg) == 0:
        return
    if i0 < 0:
        seg = seg[-i0:]
        i0 = 0
    n = min(len(seg), len(buf) - i0)
    if n <= 0:
        return
    buf[i0:i0 + n] += seg[:n] * gain


# ---------- Synthesized Instruments ----------

def synth_kick(dur: float = 0.32, f_start: float = 155.0, f_end: float = 42.0, drive: float = 2.4) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    freq = f_end + (f_start - f_end) * np.exp(-t * 28.0)
    phase = 2.0 * np.pi * np.cumsum(freq) / SR
    body = np.sin(phase) * np.exp(-t * 9.5)
    click = np.sin(2.0 * np.pi * 1900.0 * t) * np.exp(-t * 140.0) * 0.35
    return np.tanh((body + click) * drive).astype(np.float32)


def synth_808(freq: float, dur: float = 0.45, glide_to: float | None = None, drive: float = 3.2) -> np.ndarray:
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    if glide_to is not None:
        f = freq + (glide_to - freq) * (1.0 - np.exp(-t * 14.0))
    else:
        f = np.full_like(t, freq)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * (2.6 / max(0.2, dur)))
    sig = np.sin(phase) + 0.25 * np.sin(2.0 * phase)
    return (np.tanh(sig * drive) * env).astype(np.float32)


def synth_snare(dur: float = 0.22, crisp: float = 1.0) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(101)
    noise = _bandpass(rng.uniform(-1, 1, n).astype(np.float32), 900, 9500)
    tone = np.sin(2.0 * np.pi * (195.0 - 55.0 * t / dur) * t) * np.exp(-t * 22.0)
    return np.tanh((noise * np.exp(-t * 18.0) * crisp + tone * 0.65) * 1.5).astype(np.float32)


def synth_hihat(dur: float = 0.065, open_hat: bool = False) -> np.ndarray:
    n = int((0.18 if open_hat else dur) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(202)
    noise = _bandpass(rng.uniform(-1, 1, n).astype(np.float32), 6200, 15500)
    decay = 14.0 if open_hat else 68.0
    return (noise * np.exp(-t * decay)).astype(np.float32)


def synth_cowbell(freq: float, dur: float = 0.24) -> np.ndarray:
    """Iconic TikTok Drift Phonk TR-808 cowbell!"""
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    s1 = np.sign(np.sin(2.0 * np.pi * freq * t))
    s2 = np.sign(np.sin(2.0 * np.pi * (freq * 1.486) * t))
    raw = _bandpass((s1 + s2) * 0.5, freq * 0.7, freq * 3.8)
    env = np.minimum(1.0, t / 0.003) * np.exp(-t * 14.0)
    return np.tanh(raw * env * 2.4).astype(np.float32)


def synth_braaam(freq: float = 55.0, dur: float = 1.9) -> np.ndarray:
    """Epic cinematic MMA trailer low brass BRAAAM hit."""
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    sig = np.zeros_like(t)
    for detune in (-0.35, 0.0, 0.35, 0.7):
        f = freq + detune
        # Sawtooth-like rich brass harmonics
        for h in range(1, 9):
            sig += (1.0 / h) * np.sin(2.0 * np.pi * f * h * t)
    sig = _lowpass(sig, 680.0)
    env = np.minimum(1.0, t / 0.045) * np.exp(-t * 1.35)
    return np.tanh(sig * env * 0.65).astype(np.float32)


def synth_brass_stab(freqs: list[float], dur: float = 0.28) -> np.ndarray:
    """Punchy sports-TV / hip-hop brass chord stab."""
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    sig = np.zeros_like(t)
    for f in freqs:
        for h, w in [(1, 1.0), (2, 0.55), (3, 0.32), (4, 0.18), (5, 0.10)]:
            sig += w * np.sin(2.0 * np.pi * f * h * t)
    sig = _lowpass(sig, 3600.0)
    env = np.minimum(1.0, t / 0.012) * np.exp(-t * 7.5)
    return np.tanh(sig * env * 0.38).astype(np.float32)


def synth_record_scratch(dur: float = 0.32) -> np.ndarray:
    """Classic comic DJ record scratch / tape stop!"""
    t = np.arange(int(dur * SR), dtype=np.float32) / SR
    f = 950.0 * np.exp(-t * 7.0) + 120.0 * np.sin(2.0 * np.pi * 16.0 * t)
    phase = 2.0 * np.pi * np.cumsum(np.maximum(60.0, f)) / SR
    sig = np.sign(np.sin(phase)) * 0.4 + np.sin(phase) * 0.6
    sig = _bandpass(sig, 300, 4200)
    env = np.minimum(1.0, t / 0.01) * np.exp(-t * 5.0)
    return (sig * env).astype(np.float32)


def synth_arena_crowd(dur: float, seed: int = 99) -> np.ndarray:
    """Warm stereo stadium / MMA arena crowd roar bed."""
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    L = _bandpass(rng.uniform(-1, 1, n).astype(np.float32), 280, 2600)
    R = _bandpass(rng.uniform(-1, 1, n).astype(np.float32), 300, 2800)
    t = np.arange(n, dtype=np.float32) / SR
    swell = 0.65 + 0.35 * np.sin(2.0 * np.pi * 0.18 * t)
    stereo = np.column_stack([L * swell, R * swell])
    return stereo.astype(np.float32)


# ---------- 5 Bespoke Genre Soundtracks ----------

def build_soundtrack(style: str, duration: float, bpm: float,
                     sfx_events: list[tuple[float, str, float]],
                     out_wav: Path) -> Path:
    """Synthesize beat-synced music bed + place exact Pixabay SFX cues -> WAV."""
    n_samples = int(math.ceil(duration * SR))
    buf = np.zeros((n_samples, 2), dtype=np.float32)
    beat = 60.0 / bpm
    sixteenth = beat / 4.0

    kick = synth_kick(drive=2.6 if style != "sports_tv" else 1.8)
    snare = synth_snare()
    hat_c = synth_hihat(open_hat=False)
    hat_o = synth_hihat(open_hat=True)

    # Generate rhythmic music bed tailored to each edit's personality
    total_steps = int(duration / sixteenth)

    if style == "mma_trailer":
        # Dark stadium crowd bed
        crowd = synth_arena_crowd(duration, seed=11)
        _add_stereo(buf, crowd, 0.0, gain=0.14)
        # Epic BRAAAM drops at key cinematic moments
        for t_br, note in [(0.05, 55.0), (5.5, 49.0), (9.0, 55.0), (16.0, 46.25), (20.5, 55.0)]:
            if t_br < duration:
                _add_mono(buf, synth_braaam(note, 2.2), t_br, gain=0.58)
        # Driving cinematic war drums & pulsing sub bass
        bass_notes = [55.0, 55.0, 65.4, 49.0]
        for step in range(total_steps):
            ts = step * sixteenth
            s16 = step % 16
            bar = step // 16
            if ts < 1.8:
                if s16 in (0, 8):
                    _add_mono(buf, kick, ts, gain=0.72)
                continue
            if s16 in (0, 6, 8, 10, 14):
                _add_mono(buf, kick, ts, gain=0.82 if s16 in (0, 8) else 0.55)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.68, pan=0.05)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.22, pan=-0.18 if s16 % 4 == 0 else 0.18)
            if s16 in (0, 8):
                fn = bass_notes[bar % len(bass_notes)]
                _add_mono(buf, synth_808(fn, beat * 1.4, drive=2.6), ts, gain=0.55)

    elif style == "meme_hiphop":
        # Playful bouncy trap/hip-hop beat with brass stabs & comical pause around 3.0s
        bass_prog = [65.4, 73.4, 82.4, 61.7]
        stab_chords = [[261.6, 311.1, 392.0], [293.7, 349.2, 440.0], [329.6, 392.0, 493.9], [246.9, 293.7, 370.0]]
        for step in range(total_steps):
            ts = step * sixteenth
            # Brief comedy record-scratch gap at 3.05..3.35s!
            if 3.05 <= ts <= 3.35:
                continue
            s16 = step % 16
            bar = step // 16
            if s16 in (0, 7, 10):
                _add_mono(buf, kick, ts, gain=0.78)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.72)
            if s16 in (0, 2, 4, 6, 8, 10, 12, 14, 15):
                _add_mono(buf, hat_o if s16 == 14 else hat_c, ts, gain=0.26, pan=0.22 if s16 % 4 else -0.22)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(bass_prog[bar % 4], beat * 1.1, drive=2.0), ts, gain=0.58)
            if s16 in (0, 6) and bar % 2 == 0:
                _add_mono(buf, synth_brass_stab(stab_chords[bar % 4], 0.24), ts, gain=0.36, pan=-0.15)
        # Signature comedy record scratch right at the turn!
        _add_mono(buf, synth_record_scratch(0.32), 3.05, gain=0.88)

    elif style == "drift_phonk":
        # Iconic 136 BPM TikTok Drift Phonk: cowbell hook + distorted 808 + crispy hats!
        # Classic dark minor pentatonic cowbell riff (E minor / F# minor vibe)
        cow_pattern = [
            (0, 659.25), (2, 783.99), (4, 659.25), (6, 587.33),
            (8, 659.25), (10, 783.99), (12, 880.00), (14, 783.99),
        ]
        bass_notes = [41.2, 41.2, 49.0, 46.25]
        for step in range(total_steps):
            ts = step * sixteenth
            s16 = step % 16
            bar = step // 16
            if s16 in (0, 6, 10):
                _add_mono(buf, kick, ts, gain=0.86)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.74)
            _add_mono(buf, hat_c, ts, gain=0.24 if s16 % 2 == 0 else 0.14, pan=0.25 if s16 % 2 else -0.25)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(bass_notes[bar % 4], beat * 1.2, drive=3.8), ts, gain=0.64)
            for cs, cf in cow_pattern:
                if s16 == cs and ts >= 1.2:
                    f_use = cf * (0.9438 if bar % 4 == 3 else 1.0)
                    _add_mono(buf, synth_cowbell(f_use, 0.22), ts, gain=0.42, pan=-0.18 if cs % 4 == 0 else 0.18)

    elif style == "sports_tv":
        # Energetic Sports Broadcast / Talk-Show theme + arena crowd ambience
        crowd = synth_arena_crowd(duration, seed=44)
        _add_stereo(buf, crowd, 0.0, gain=0.12)
        fanfare = [
            (0, [261.6, 329.6, 392.0, 523.2]),
            (3, [293.7, 370.0, 440.0]),
            (6, [329.6, 392.0, 493.9]),
            (10, [349.2, 440.0, 523.2]),
            (12, [392.0, 493.9, 587.3]),
        ]
        bass_prog = [65.4, 73.4, 82.4, 98.0]
        for step in range(total_steps):
            ts = step * sixteenth
            s16 = step % 16
            bar = step // 16
            if s16 in (0, 6, 8, 14):
                _add_mono(buf, kick, ts, gain=0.72)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.68)
            if s16 % 2 == 0:
                _add_mono(buf, hat_o if s16 == 14 else hat_c, ts, gain=0.25, pan=0.15)
            if s16 in (0, 8):
                _add_mono(buf, synth_808(bass_prog[bar % 4], beat * 0.9, drive=1.5), ts, gain=0.46)
            for fs, fch in fanfare:
                if s16 == fs and bar % 2 == 0:
                    _add_mono(buf, synth_brass_stab(fch, 0.28), ts, gain=0.38, pan=-0.12 if fs < 8 else 0.12)

    elif style == "vhs_boombap":
        # 1998 90s dusty Boom-Bap hip-hop groove + subtle vinyl/tape crackle
        rng = np.random.default_rng(1998)
        hiss = _bandpass(rng.uniform(-1, 1, n_samples).astype(np.float32), 1200, 6500) * 0.025
        buf[:, 0] += hiss
        buf[:, 1] += hiss
        chords = [[220.0, 261.6, 329.6], [196.0, 246.9, 293.7], [174.6, 220.0, 261.6], [164.8, 196.0, 246.9]]
        bass = [55.0, 49.0, 43.65, 41.2]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 7, 10):
                _add_mono(buf, kick, ts, gain=0.80)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.74)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.22, pan=-0.18 if s16 % 4 else 0.18)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(bass[bar % 4], beat * 1.1, drive=1.9), ts, gain=0.55)
            if s16 in (0, 6):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], 0.34), ts, gain=0.34, pan=0.14)

    elif style == "comic_rock":
        # Energetic 132 BPM Superhero Funk-Rock action riff
        riff = [(0, 220.0), (3, 261.6), (6, 293.7), (8, 329.6), (11, 293.7), (14, 261.6)]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 6, 8, 14):
                _add_mono(buf, kick, ts, gain=0.82)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.76)
            _add_mono(buf, hat_o if s16 == 14 else hat_c, ts, gain=0.24, pan=0.20 if s16 % 2 else -0.20)
            for rs, rf in riff:
                if s16 == rs:
                    shift = 1.122 if bar % 4 == 3 else 1.0
                    _add_mono(buf, synth_brass_stab([rf * shift, rf * shift * 1.5], 0.20), ts, gain=0.40)
            if s16 in (0, 8):
                _add_mono(buf, synth_808(55.0 if bar % 2 == 0 else 65.4, beat * 0.9, drive=2.6), ts, gain=0.54)

    elif style == "arcade_synth":
        # 140 BPM Mortal Kombat / Tekken Arcade Chiptune Synthwave!
        arp = [329.6, 392.0, 493.9, 659.2, 493.9, 392.0, 587.3, 493.9]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.82)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.68)
            if s16 % 2 == 1:
                _add_mono(buf, hat_c, ts, gain=0.24, pan=0.25 if s16 % 4 == 1 else -0.25)
            # Crisp arcade square-wave arpeggio
            f = arp[s16 % len(arp)] * (1.0 if bar % 4 < 2 else (0.89 if bar % 4 == 2 else 1.122))
            t_n = np.arange(int(sixteenth * 0.85 * SR), dtype=np.float32) / SR
            sq = np.sign(np.sin(2.0 * np.pi * f * t_n)) * np.exp(-t_n * 18.0) * 0.22
            _add_mono(buf, sq, ts, gain=0.85, pan=-0.22 if s16 % 2 == 0 else 0.22)
            if s16 in (0, 6, 10):
                _add_mono(buf, synth_808(41.2 if bar % 2 == 0 else 49.0, beat * 0.8, drive=3.0), ts, gain=0.55)

    elif style == "cyber_dark":
        # 130 BPM Cyberpunk 2099 dark mid-tempo bassline + metallic synth pulses
        bass_seq = [41.2, 41.2, 43.65, 49.0]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 6, 10):
                _add_mono(buf, kick, ts, gain=0.86)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.72)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.20)
            if s16 in (0, 3, 6, 8, 11, 14):
                fn = bass_seq[bar % 4] * (2.0 if s16 in (3, 11) else 1.0)
                _add_mono(buf, synth_808(fn, sixteenth * 1.6, drive=4.2), ts, gain=0.48)
        for tb in (0.05, 8.0, 16.0):
            if tb < duration:
                _add_mono(buf, synth_braaam(41.2, 2.0), tb, gain=0.54)

    elif style == "gold_orchestral":
        # 96 BPM Luxury Black & Gold Half-time Orchestral Trap
        chords = [[130.8, 196.0, 261.6, 311.1], [116.5, 174.6, 233.1, 293.7], [103.8, 155.6, 207.7, 261.6], [98.0, 146.8, 196.0, 246.9]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 10):
                _add_mono(buf, kick, ts, gain=0.76)
            if s16 == 8:
                _add_mono(buf, snare, ts, gain=0.66)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.18, pan=0.22 if s16 % 4 else -0.22)
            if s16 == 0:
                _add_mono(buf, synth_brass_stab(chords[bar % 4], beat * 2.4), ts, gain=0.45)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.5, beat * 2.8, drive=1.6), ts, gain=0.52)

    elif style == "fashion_house":
        # 122 BPM Sleek Magazine / Runway House four-on-the-floor groove!
        chords = [[261.6, 311.1, 392.0, 466.2], [233.1, 293.7, 349.2, 440.0]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.78)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.60)
            if s16 in (2, 6, 10, 14):
                _add_mono(buf, hat_o, ts, gain=0.28, pan=0.15)
            if s16 in (0, 3, 6, 10, 14):
                _add_mono(buf, synth_808(65.4 if bar % 2 == 0 else 58.27, sixteenth * 1.4, drive=1.7), ts, gain=0.50)
            if s16 in (2, 8):
                _add_mono(buf, synth_brass_stab(chords[bar % 2], 0.22), ts, gain=0.34, pan=-0.18 if s16 == 2 else 0.18)

    elif style == "pov_trap":
        # Quiet tension during iPhone notifications (0..8.5s) -> MASSIVE TRAP DROP after glass shatter!
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if ts < 8.4:
                # Minimal suspense heartbeat sub during chat notifications
                if s16 == 0:
                    _add_mono(buf, synth_808(49.0, 0.35, drive=1.4), ts, gain=0.36)
                continue
            if s16 in (0, 6, 10):
                _add_mono(buf, kick, ts, gain=0.88)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.78)
            _add_mono(buf, hat_c, ts, gain=0.24, pan=-0.24 if s16 % 2 else 0.24)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(49.0 if bar % 2 == 0 else 43.65, beat * 1.3, drive=3.6), ts, gain=0.66)
        _add_mono(buf, synth_braaam(49.0, 2.0), 8.5, gain=0.66)

    elif style == "western_trap":
        # 114 BPM Wild West Bounty Trap (twangy minor western melody + heavy 808!)
        west_notes = [(0, 293.7), (3, 329.6), (6, 349.2), (8, 440.0), (12, 349.2), (14, 329.6)]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 7, 10):
                _add_mono(buf, kick, ts, gain=0.82)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.74)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.20)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(73.4 if bar % 2 == 0 else 58.27, beat * 1.2, drive=2.6), ts, gain=0.58)
            for ws, wf in west_notes:
                if s16 == ws:
                    t_g = np.arange(int(0.28 * SR), dtype=np.float32) / SR
                    # Twangy plucked western guitar harmonics
                    tw = (np.sin(2*np.pi*wf*t_g) + 0.5*np.sin(4*np.pi*wf*t_g) + 0.35*np.sin(6*np.pi*wf*t_g)) * np.exp(-t_g * 9.0)
                    _add_mono(buf, np.tanh(tw * 1.8).astype(np.float32), ts, gain=0.32, pan=0.2)

    elif style == "vinyl_hiphop":
        # 134 BPM Head-Nodding Deluxe Rap Album Drop Beat!
        lead = [(0, 523.2), (4, 622.2), (6, 587.3), (10, 466.2), (12, 523.2)]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 6, 9, 10):
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.76)
            _add_mono(buf, hat_o if s16 == 14 else hat_c, ts, gain=0.24, pan=0.2 if s16 % 2 else -0.2)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(65.4 if bar % 2 == 0 else 58.27, beat * 1.2, drive=3.0), ts, gain=0.62)
            for ls, lf in lead:
                if s16 == ls:
                    _add_mono(buf, synth_cowbell(lf, 0.18), ts, gain=0.34, pan=-0.16)

    elif style == "multiverse_edm":
        # 142 BPM Epic Multiverse Festival EDM + Arena Crowd + Huge Portal Bass Drops!
        crowd = synth_arena_crowd(duration, seed=999)
        _add_stereo(buf, crowd, 0.0, gain=0.14)
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.88)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.75)
            _add_mono(buf, hat_c, ts, gain=0.24, pan=0.28 if s16 % 2 else -0.28)
            if s16 in (0, 6, 10):
                fn = [49.0, 55.0, 65.4, 43.65][bar % 4]
                _add_mono(buf, synth_808(fn, beat * 0.9, glide_to=fn * 1.25 if s16 == 10 else None, drive=3.8), ts, gain=0.64)
            if s16 in (0, 8):
                _add_mono(buf, synth_brass_stab([293.7, 349.2, 440.0, 587.3], 0.24), ts, gain=0.34)
        for td in (0.05, 4.2, 8.4, 12.6, 17.5):
            if td < duration:
                _add_mono(buf, synth_braaam(49.0, 1.8), td, gain=0.58)

    elif style == "walkout_anthem":
        # 128 BPM FIFA/UFC Stadium Walkout Electronic Anthem (tension build -> HUGE pack drop at 4.0s!)
        crowd = synth_arena_crowd(duration, seed=99)
        _add_stereo(buf, crowd, 0.0, gain=0.16)
        chords = [[261.6, 329.6, 392.0], [293.7, 349.2, 440.0], [246.9, 293.7, 392.0], [220.0, 261.6, 329.6]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if ts < 3.9:
                # Rising snare roll build during booster pack cracking!
                if step % (4 if ts < 2.2 else (2 if ts < 3.2 else 1)) == 0:
                    _add_mono(buf, snare, ts, gain=0.30 + 0.45 * (ts / 3.9))
                continue
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.88)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.72)
            if s16 % 2 == 1:
                _add_mono(buf, hat_o if s16 == 15 else hat_c, ts, gain=0.25, pan=0.22 if s16 % 4 == 1 else -0.22)
            if s16 in (0, 6, 10):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], 0.28), ts, gain=0.42)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.25, beat * 0.85, drive=2.6), ts, gain=0.58)
        for tb in (4.0, 10.5, 16.5):
            if tb < duration:
                _add_mono(buf, synth_braaam(65.4, 1.9), tb, gain=0.62)

    elif style == "netflix_trailer":
        # 112 BPM Streaming Documentary Trailer (signature double-boom intro -> intense percussion & brass!)
        _add_mono(buf, synth_braaam(55.0, 1.6), 0.15, gain=0.72)
        _add_mono(buf, synth_braaam(49.0, 2.2), 0.70, gain=0.80)
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if ts < 4.6:
                if s16 == 0:
                    _add_mono(buf, kick, ts, gain=0.55)
                continue
            if s16 in (0, 3, 8, 11):
                _add_mono(buf, kick, ts, gain=0.85)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.78)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.20)
            if s16 == 0:
                _add_mono(buf, synth_808(43.65 if bar % 2 == 0 else 49.0, beat * 2.0, drive=2.2), ts, gain=0.55)
        for tb in (4.8, 9.6, 14.4, 18.8):
            if tb < duration:
                _add_mono(buf, synth_braaam(43.65, 1.8), tb, gain=0.60)

    elif style == "tactical_dnb":
        # 164 BPM High-Adrenaline Tactical Drum & Bass (Security Breach Chase!)
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 10):
                _add_mono(buf, kick, ts, gain=0.86)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.82)
            _add_mono(buf, hat_c, ts, gain=0.26 if s16 % 2 == 0 else 0.14, pan=-0.25 if s16 % 2 else 0.25)
            if s16 in (0, 6, 10, 14):
                fn = [41.2, 41.2, 43.65, 49.0][bar % 4]
                _add_mono(buf, synth_808(fn, sixteenth * 2.0, drive=3.8), ts, gain=0.58)
            # Subtle radar sonar ping every 2 bars
            if bar % 2 == 0 and s16 == 0:
                t_p = np.arange(int(0.25 * SR), dtype=np.float32) / SR
                ping = np.sin(2.0 * np.pi * 1480.0 * t_p) * np.exp(-t_p * 14.0) * 0.16
                _add_mono(buf, ping, ts, gain=0.85, pan=0.25)

    elif style == "vegas_electro":
        # 128 BPM Funky Vegas Casino Electro-Swing + Rising Jackpot Energy!
        arp = [523.2, 659.2, 784.0, 1046.5, 784.0, 659.2, 587.3, 659.2]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.82)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.72)
            if s16 in (2, 6, 10, 14):
                _add_mono(buf, hat_o, ts, gain=0.28)
            if s16 in (0, 3, 6, 10, 14):
                _add_mono(buf, synth_808(65.4 if bar % 2 == 0 else 73.4, sixteenth * 1.4, drive=2.0), ts, gain=0.52)
            if s16 % 2 == 0:
                f = arp[(s16 // 2) % len(arp)] * (1.0 if ts < 14.0 else 1.122)
                _add_mono(buf, synth_cowbell(f, 0.12), ts, gain=0.24, pan=0.24 if s16 % 4 == 0 else -0.24)
        if duration > 14.2:
            _add_mono(buf, synth_brass_stab([523.2, 659.2, 784.0, 1046.5], 0.9), 14.0, gain=0.65)

    elif style == "brass_funk":
        # 124 BPM Punchy Newsroom Big-Band Brass & Hip-Hop Groove!
        stabs = [
            [293.7, 349.2, 440.0, 587.3],
            [261.6, 329.6, 392.0, 523.2],
            [233.1, 293.7, 349.2, 466.2],
            [220.0, 277.2, 329.6, 440.0],
        ]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 7, 10):
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.76)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.24, pan=0.2 if s16 % 4 else -0.2)
            if s16 in (0, 6, 10):
                _add_mono(buf, synth_brass_stab(stabs[bar % 4], 0.24), ts, gain=0.46)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(stabs[bar % 4][0] * 0.25, beat * 0.95, drive=2.2), ts, gain=0.56)

    elif style == "match_pop":
        # 126 BPM Catchy Electro-Pop Swipe Groove -> Huge Match Drop at 10.5s!
        chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.72 if ts < 10.5 else 0.90)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.64)
            if s16 in (2, 6, 10, 14):
                _add_mono(buf, hat_o, ts, gain=0.25)
            if s16 in (0, 6, 10):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], 0.22), ts, gain=0.36)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.25, beat * 0.85, drive=2.4 if ts >= 10.5 else 1.5), ts, gain=0.52)

    elif style == "glitch_reboot":
        # Suspenseful error hum during BSOD (0..8.8s) -> BRUTAL HARD-TRAP REBOOT DROP!
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if ts < 8.6:
                if s16 == 0:
                    _add_mono(buf, synth_808(55.0, 0.30, drive=2.0), ts, gain=0.35)
                continue
            if s16 in (0, 3, 6, 10):
                _add_mono(buf, kick, ts, gain=0.90)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.82)
            _add_mono(buf, hat_c, ts, gain=0.24, pan=0.24 if s16 % 2 else -0.24)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(41.2 if bar % 2 == 0 else 49.0, beat * 1.1, drive=4.5), ts, gain=0.68)
        _add_mono(buf, synth_braaam(41.2, 2.0), 8.8, gain=0.70)

    elif style == "vip_lounge":
        # 118 BPM Smooth Luxury Passport VIP Afrobeats / Lounge Bounce!
        chords = [[220.0, 261.6, 329.6, 392.0], [196.0, 246.9, 293.7, 349.2]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 6, 10, 14):
                _add_mono(buf, kick, ts, gain=0.78)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.66)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.22, pan=0.18 if s16 % 4 else -0.18)
            if s16 in (0, 8):
                _add_mono(buf, synth_brass_stab(chords[bar % 2], 0.30), ts, gain=0.38)
                _add_mono(buf, synth_808(chords[bar % 2][0] * 0.25, beat * 1.2, drive=1.8), ts, gain=0.54)

    elif style == "gta_westcoast":
        # 96 BPM Iconic West-Coast G-Funk Groove (bouncy synth lead + deep sub!)
        gfunk = [(0, 659.2), (3, 784.0), (6, 880.0), (10, 784.0), (12, 659.2), (14, 587.3)]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 7, 10):
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.76)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.22)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(49.0 if bar % 2 == 0 else 43.65, beat * 1.3, drive=2.2), ts, gain=0.60)
            for gs, gf in gfunk:
                if s16 == gs:
                    t_s = np.arange(int(0.26 * SR), dtype=np.float32) / SR
                    whine = np.sin(2.0 * np.pi * gf * t_s) * np.exp(-t_s * 5.0) * 0.24
                    _add_mono(buf, whine.astype(np.float32), ts, gain=0.85, pan=0.18)

    elif style == "polaroid_lofi":
        # 108 BPM Warm Nostalgic Indie-Hop Polaroid Beat!
        chords = [[261.6, 311.1, 392.0], [233.1, 293.7, 349.2], [207.7, 261.6, 311.1], [196.0, 246.9, 293.7]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 10):
                _add_mono(buf, kick, ts, gain=0.76)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.66)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.18)
            if s16 == 0:
                _add_mono(buf, synth_brass_stab(chords[bar % 4], beat * 1.8), ts, gain=0.38)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.25, beat * 2.0, drive=1.5), ts, gain=0.50)

    elif style == "predator_bass":
        # 134 BPM Industrial Dark Predator Bass + Thermal Pulse!
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 6, 10):
                _add_mono(buf, kick, ts, gain=0.88)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.76)
            if s16 % 2 == 1:
                _add_mono(buf, hat_c, ts, gain=0.22)
            if s16 in (0, 3, 6, 10, 14):
                fn = 36.7 if bar % 2 == 0 else 41.2
                _add_mono(buf, synth_808(fn, sixteenth * 1.8, drive=4.8), ts, gain=0.56)
        for tb in (0.1, 9.0, 17.0):
            if tb < duration:
                _add_mono(buf, synth_braaam(36.7, 2.0), tb, gain=0.62)

    elif style == "live_hype":
        # 132 BPM Energetic TikTok LIVE Party Bounce + Cheering Crowd!
        crowd = synth_arena_crowd(duration, seed=77)
        _add_stereo(buf, crowd, 0.0, gain=0.18)
        lead = [(0, 523.2), (3, 659.2), (6, 784.0), (10, 659.2), (14, 587.3)]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.72)
            if s16 in (2, 6, 10, 14):
                _add_mono(buf, hat_o, ts, gain=0.26)
            if s16 in (0, 10):
                _add_mono(buf, synth_808(65.4 if bar % 2 == 0 else 58.27, beat * 0.9, drive=2.4), ts, gain=0.56)
            for ls, lf in lead:
                if s16 == ls:
                    _add_mono(buf, synth_cowbell(lf, 0.14), ts, gain=0.30)

    elif style == "storm_dubstep":
        # 140 BPM Heavy Hurricane Dubstep Halftime Drop!
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 10):
                _add_mono(buf, kick, ts, gain=0.90)
            if s16 == 8:
                _add_mono(buf, snare, ts, gain=0.88)
            _add_mono(buf, hat_c, ts, gain=0.22, pan=0.25 if s16 % 2 else -0.25)
            if s16 in (0, 4, 10, 12):
                fn = [41.2, 43.65, 49.0, 36.7][bar % 4]
                _add_mono(buf, synth_808(fn, beat * 0.9, glide_to=fn * 0.85, drive=5.0), ts, gain=0.64)
        for tb in (0.1, 8.8, 17.0):
            if tb < duration:
                _add_mono(buf, synth_braaam(41.2, 2.2), tb, gain=0.66)

    elif style == "matrix_psytrance":
        # 144 BPM Hypnotic Matrix Psytrance Rolling Bass!
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.86)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.65)
            if s16 % 4 != 0:
                fn = 55.0 if bar % 4 < 3 else 65.4
                _add_mono(buf, synth_808(fn, sixteenth * 0.85, drive=3.2), ts, gain=0.46)
            if s16 in (2, 6, 10, 14):
                _add_mono(buf, hat_o, ts, gain=0.22)

    elif style == "museum_symphony":
        # 92 BPM Grand Luxury Hall of Fame Orchestral Swell!
        chords = [[130.8, 196.0, 261.6, 329.6], [110.0, 164.8, 220.0, 261.6], [146.8, 220.0, 293.7, 349.2], [123.5, 196.0, 246.9, 293.7]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 == 0:
                _add_mono(buf, kick, ts, gain=0.72)
                _add_mono(buf, synth_brass_stab(chords[bar % 4], beat * 2.6), ts, gain=0.50)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.5, beat * 3.0, drive=1.4), ts, gain=0.48)
            if s16 == 8:
                _add_mono(buf, snare, ts, gain=0.58)
            if s16 % 4 == 2:
                _add_mono(buf, hat_c, ts, gain=0.16)

    elif style == "pokemon_chiptune":
        # 132 BPM Retro 8-Bit Holo Battle Chiptune + Heroic Arps!
        arp = [523.3, 659.3, 784.0, 1046.5, 784.0, 659.3, 587.3, 880.0]
        bass = [130.8, 130.8, 146.8, 164.8]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.78)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.68)
            if s16 % 2 == 0:
                _add_mono(buf, synth_cowbell(arp[(step // 2) % 8], 0.11), ts, gain=0.28, pan=0.25 if s16 % 4 == 0 else -0.25)
            if s16 in (0, 6, 8, 14):
                _add_mono(buf, synth_808(bass[bar % 4] * 0.5, beat * 0.7, drive=2.6), ts, gain=0.58)

    elif style == "apple_tech":
        # 122 BPM Sleek Minimalist Tech-House + Crisp Plucks!
        chords = [[196.0, 246.9, 293.7], [174.6, 220.0, 261.6], [164.8, 196.0, 246.9], [146.8, 196.0, 220.0]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 % 4 == 0:
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.52)
            if s16 % 4 == 2:
                _add_mono(buf, hat_o if s16 == 10 else hat_c, ts, gain=0.28)
            if s16 in (0, 6, 12):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], 0.22), ts, gain=0.32, pan=-0.18 if s16 == 6 else 0.18)
            if s16 in (2, 10):
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.25, beat * 0.7, drive=1.9), ts, gain=0.56)

    elif style == "monopoly_swing":
        # 124 BPM Upbeat Electro-Swing Brass & Walking Bass!
        walk = [65.4, 73.4, 82.4, 87.3, 98.0, 87.3, 82.4, 73.4]
        chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.76)
                _add_mono(buf, synth_808(walk[(step // 4) % 8], beat * 0.8, drive=1.8), ts, gain=0.54)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.62)
            if s16 in (0, 3, 6, 10, 14):
                _add_mono(buf, hat_c, ts, gain=0.22)
            if s16 in (0, 6, 11):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], 0.26), ts, gain=0.40)

    elif style == "space_synthwave":
        # 128 BPM Cosmic NASA Rocket Synthwave + Thrust Arpeggio!
        notes = [110.0, 164.8, 220.0, 261.6, 196.0, 146.8, 196.0, 246.9]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.82)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.72)
            if s16 % 2 == 0:
                f = notes[(step // 2) % 8] * (1.0 if bar % 2 == 0 else 1.122)
                _add_mono(buf, synth_808(f * 0.5, sixteenth * 1.9, drive=2.4), ts, gain=0.44)
            if s16 == 0:
                _add_mono(buf, synth_brass_stab([110.0, 164.8, 220.0, 329.6], beat * 2.2), ts, gain=0.38)
        _add_mono(buf, synth_braaam(46.0, 2.2), 5.0, gain=0.68)

    elif style == "anime_rock":
        # 148 BPM High-Speed Shonen Anime Power-Rock + Double Kick!
        riff = [82.4, 82.4, 98.0, 110.0, 73.4, 73.4, 82.4, 65.4]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 2, 6, 8, 10, 14):
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.82)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c if s16 != 8 else hat_o, ts, gain=0.28)
            if s16 in (0, 4, 8, 12):
                fn = riff[(bar * 2 + (s16 // 8)) % 8]
                _add_mono(buf, synth_808(fn, beat * 0.85, drive=4.2), ts, gain=0.64)
            if s16 in (0, 6, 10) and ts > 6.5:
                _add_mono(buf, synth_brass_stab([329.6, 440.0, 493.9], 0.24), ts, gain=0.36)

    elif style == "club_edm":
        # 130 BPM Big-Room VIP Club EDM Buildup & Massive Festival Drop!
        bass = [55.0, 55.0, 65.4, 49.0]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if 5.5 <= ts < 7.5:
                # Rising snare roll into drop!
                if s16 % (2 if ts < 6.5 else 1) == 0:
                    _add_mono(buf, snare, ts, gain=0.45 + 0.45 * ((ts - 5.5) / 2.0))
                continue
            if s16 % 4 == 0:
                _add_mono(buf, kick, ts, gain=0.90)
                _add_mono(buf, synth_808(bass[bar % 4], beat * 0.9, drive=3.4), ts, gain=0.66)
            if s16 % 4 == 2:
                _add_mono(buf, hat_o, ts, gain=0.30)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.62)
            if s16 in (0, 3, 6, 10, 14) and ts >= 7.5:
                _add_mono(buf, synth_cowbell(587.3 if s16 != 14 else 659.3, 0.14), ts, gain=0.30, pan=0.22 if s16 % 2 == 0 else -0.22)
        _add_mono(buf, synth_braaam(55.0, 1.8), 7.5, gain=0.70)

    elif style == "retrowave_88":
        # 126 BPM 1985 Outrun Synth + Gated Snare Time-Travel Energy!
        chords = [[130.8, 196.0, 261.6], [116.5, 174.6, 233.1], [103.8, 155.6, 207.7], [116.5, 174.6, 233.1]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 4, 8, 12):
                _add_mono(buf, kick, ts, gain=0.84)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.82)
            if s16 % 2 == 0:
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.5, sixteenth * 1.8, drive=2.6), ts, gain=0.50)
            if s16 in (0, 8):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], beat * 1.4), ts, gain=0.40)

    elif style == "cooking_funk":
        # 116 BPM Funky MasterChef Kitchen Groove + Syncopated Cowbell!
        bass = [73.4, 87.3, 98.0, 65.4]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 6, 8, 14):
                _add_mono(buf, kick, ts, gain=0.78)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.70)
            if s16 % 2 == 0:
                _add_mono(buf, hat_c, ts, gain=0.22, pan=-0.2 if s16 % 4 == 0 else 0.2)
            if s16 in (0, 3, 6, 10, 12):
                _add_mono(buf, synth_808(bass[bar % 4], beat * 0.65, drive=2.0), ts, gain=0.56)
            if s16 in (2, 7, 11, 15):
                _add_mono(buf, synth_cowbell(698.5 if s16 != 15 else 784.0, 0.12), ts, gain=0.26, pan=0.28)

    elif style == "pirate_epic":
        # 122 BPM Swashbuckler Adventure Brass & War Drums!
        chords = [[146.8, 220.0, 293.7], [116.5, 174.6, 233.1], [130.8, 196.0, 261.6], [146.8, 220.0, 293.7]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 in (0, 3, 6, 8, 12, 14):
                _add_mono(buf, kick, ts, gain=0.82 if s16 in (0, 8) else 0.58)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.68)
            if s16 in (0, 6, 12):
                _add_mono(buf, synth_brass_stab(chords[bar % 4], beat * 1.15), ts, gain=0.48)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.5, beat * 1.2, drive=1.9), ts, gain=0.52)

    elif style == "oscar_orchestra":
        # 94 BPM Academy Awards Grand Golden Gala Symphony!
        chords = [[130.8, 196.0, 261.6, 329.6], [146.8, 220.0, 293.7, 349.2], [196.0, 246.9, 293.7, 392.0], [130.8, 196.0, 261.6, 392.0]]
        for step in range(total_steps):
            ts = step * sixteenth
            s16, bar = step % 16, step // 16
            if s16 == 0:
                _add_mono(buf, kick, ts, gain=0.74)
                _add_mono(buf, synth_brass_stab(chords[bar % 4], beat * 3.0), ts, gain=0.54)
                _add_mono(buf, synth_808(chords[bar % 4][0] * 0.5, beat * 3.4, drive=1.3), ts, gain=0.46)
            if s16 == 8:
                _add_mono(buf, snare, ts, gain=0.54)
            if s16 in (4, 12):
                _add_mono(buf, hat_c, ts, gain=0.14)
        _add_mono(buf, synth_braaam(65.4, 2.5), 6.2, gain=0.58)

    else:  # "crazy_trap" — 145 BPM Hyper-Trap / Festival MMA Drop!
        crowd = synth_arena_crowd(duration, seed=55)
        _add_stereo(buf, crowd, 0.0, gain=0.14)
        bass_notes = [49.0, 49.0, 58.27, 43.65]
        for step in range(total_steps):
            ts = step * sixteenth
            # Brief comedic fakeout chill moment at 8.5..9.35s!
            if 8.50 <= ts <= 9.35:
                continue
            s16 = step % 16
            bar = step // 16
            # Snare-roll build-up right before 12.0s massive drop!
            if 10.7 <= ts < 12.0:
                _add_mono(buf, snare, ts, gain=0.45 + 0.45 * ((ts - 10.7) / 1.3))
                continue
            if s16 in (0, 3, 8, 11):
                _add_mono(buf, kick, ts, gain=0.88)
            if s16 in (4, 12):
                _add_mono(buf, snare, ts, gain=0.78)
            # Fast trap hi-hat rolls
            _add_mono(buf, hat_c, ts, gain=0.25, pan=-0.25 if s16 % 2 == 0 else 0.25)
            if s16 in (13, 14, 15):
                _add_mono(buf, hat_c, ts + sixteenth * 0.5, gain=0.22, pan=0.3)
            if s16 in (0, 8):
                fn = bass_notes[bar % 4]
                glide = fn * 1.5 if s16 == 8 and bar % 2 == 1 else None
                _add_mono(buf, synth_808(fn, beat * 1.15, glide_to=glide, drive=4.0), ts, gain=0.68)
            if s16 in (0, 6, 12) and ts >= 12.0:
                _add_mono(buf, synth_cowbell(784.0 if s16 != 12 else 932.3, 0.16), ts, gain=0.34, pan=0.2)
        # Huge sub-drop at 12.0s & 9.38s fakeout smash
        _add_mono(buf, synth_braaam(49.0, 1.8), 9.38, gain=0.62)
        _add_mono(buf, synth_braaam(43.65, 2.0), 12.0, gain=0.68)

    # Layer all frame-synced Pixabay SFX events!
    for ts, sfx_name, gain in sfx_events:
        if 0.0 <= ts < duration:
            _add_stereo(buf, load_sfx(sfx_name), ts, gain=gain)

    # Smooth fade-out at final 0.45s so video ends cleanly with zero click
    fade_n = min(int(0.45 * SR), n_samples // 4)
    fade = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
    buf[-fade_n:] *= fade

    # Soft-clip mastering + normalize to -1.0 dBFS (~0.89)
    buf = np.tanh(buf * 1.12).astype(np.float32)
    peak = float(np.max(np.abs(buf))) + 1e-6
    buf = (buf / peak) * 0.89

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pcm16 = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(str(out_wav), SR, pcm16)
    return out_wav
