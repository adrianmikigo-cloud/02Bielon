#!/usr/bin/env python3
"""Master Renderer for Bielon MMA — 5 TikTok / Reels / Shorts MP4 Videos (1080x1920 @ 30fps).

Saves:
  - projects/*.json          — Structured edit project files / timelines
  - audio_mixes/*.mp3        — Mastered 48kHz stereo soundtracks
  - exports/*.mp4            — Ready-to-upload 9:16 H.264/AAC videos
  - exports/*_cover.jpg      — High-impact poster covers
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
import cv2
import imageio_ffmpeg
import numpy as np

SRC_DIR = Path(__file__).resolve().parent
STUDIO_DIR = SRC_DIR.parent
PROJECTS_DIR = STUDIO_DIR / "projects"
AUDIO_DIR = STUDIO_DIR / "audio_mixes"
EXPORTS_DIR = STUDIO_DIR / "exports"

sys.path.insert(0, str(SRC_DIR))

from assets_prep import load_all_photos
from audio_engine import build_soundtrack
from scenes import EditSpec, get_all_edits
from scenes_pack2 import get_pack2_edits
from scenes_pack3 import get_pack3_edits
from scenes_pack4 import get_pack4_edits
from scenes_pack5 import get_pack5_edits
from vfx_engine import W, H, FPS


def export_project_json(spec: EditSpec) -> Path:
    PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
    out = PROJECTS_DIR / f"{spec.id}.json"
    payload = {
        "id": spec.id,
        "title": spec.title,
        "subtitle": spec.subtitle,
        "style": spec.style_code,
        "format": {"width": W, "height": H, "fps": FPS, "aspect": "9:16", "codec": "H.264 / AAC"},
        "duration_s": spec.duration,
        "bpm": spec.bpm,
        "audio_style": spec.audio_style,
        "export_file": f"exports/{spec.filename}",
        "cover_file": f"exports/{Path(spec.filename).stem}_cover.jpg",
        "audio_file": f"audio_mixes/{spec.id}.mp3",
        "source_photos": [f"multimedia bielon/zdjecia/BielonIMG/{i}.jpg" for i in range(1, 10)],
        "sfx_credits": "Pixabay Content License (.agents/skills/media-use/audio/assets/sfx/)",
        "shots": spec.shots_summary,
        "sfx_events": [
            {"time_s": round(ts, 3), "sfx": name, "gain": gain}
            for ts, name, gain in spec.sfx_events
        ],
    }
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


def render_preview_sheets(edits: list[EditSpec], photos: dict) -> None:
    """Render 6 keyframe contact sheets per edit into /tmp for instant visual QA."""
    out_dir = Path("/tmp/bielon_qa")
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in edits:
        sample_times = np.linspace(0.6, spec.duration - 0.9, 6)
        tiles = []
        for ts in sample_times:
            f = spec.render_fn(float(ts), photos)
            small = cv2.resize(f, (360, 640), interpolation=cv2.INTER_AREA)
            cv2.putText(small, f"{ts:.1f}s", (14, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 5, cv2.LINE_AA)
            cv2.putText(small, f"{ts:.1f}s", (14, 42), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (40, 235, 255), 2, cv2.LINE_AA)
            tiles.append(small)
        row1 = np.hstack(tiles[:3])
        row2 = np.hstack(tiles[3:])
        sheet = np.vstack([row1, row2])
        p = out_dir / f"{spec.id}_qa.jpg"
        cv2.imwrite(str(p), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f"  [QA Sheet] {p}")


def render_one_edit(spec: EditSpec, photos: dict) -> dict:
    t0 = time.time()
    EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    export_project_json(spec)

    # 1. Synthesize mastered audio track (temp WAV -> archived MP3 + lossless mux into MP4)
    tmp_wav = Path(f"/tmp/{spec.id}.wav")
    build_soundtrack(spec.audio_style, spec.duration, spec.bpm, spec.sfx_events, tmp_wav)
    mp3_path = AUDIO_DIR / f"{spec.id}.mp3"
    subprocess.run(
        [ffmpeg, "-y", "-v", "error", "-i", str(tmp_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(mp3_path)],
        check=True,
    )

    # 2. Render cover poster frame
    cover_frame = spec.render_fn(spec.cover_time, photos)
    cover_path = EXPORTS_DIR / f"{Path(spec.filename).stem}_cover.jpg"
    cv2.imwrite(str(cover_path), cover_frame, [cv2.IMWRITE_JPEG_QUALITY, 92])

    # 3. Pipe 1080x1920 @ 30fps BGR24 frames straight into ffmpeg H.264 + AAC
    out_mp4 = EXPORTS_DIR / spec.filename
    n_frames = int(round(spec.duration * FPS))
    cmd = [
        ffmpeg, "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0",
        "-i", str(tmp_wav),
        "-c:v", "libx264", "-preset", "fast", "-crf", "24",
        "-maxrate", "2500k", "-bufsize", "5000k",
        "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
        "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for fi in range(n_frames):
            ts = fi / float(FPS)
            frame = spec.render_fn(ts, photos)
            proc.stdin.write(frame.tobytes())
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with code {ret} for {spec.filename}")

    tmp_wav.unlink(missing_ok=True)
    elapsed = time.time() - t0
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"  [DONE] {spec.filename} | {n_frames} frames ({spec.duration:.1f}s) | {size_mb:.2f} MB | {elapsed:.1f}s")
    return {"id": spec.id, "file": spec.filename, "size_mb": round(size_mb, 2), "duration_s": spec.duration}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--qa-only", action="store_true", help="Only render 6-frame QA contact sheets")
    parser.add_argument("--pack", choices=["1", "2", "3", "4", "5", "all"], default="all", help="Which pack to render")
    parser.add_argument("--only", nargs="*", help="Specific edit IDs to render")
    args = parser.parse_args()

    print("Loading & preparing BielonIMG 1–9 (upscaling + 2.5D parallax masks)...")
    photos = load_all_photos(verbose=True)
    if args.pack == "1":
        edits = get_all_edits()
    elif args.pack == "2":
        edits = get_pack2_edits()
    elif args.pack == "3":
        edits = get_pack3_edits()
    elif args.pack == "4":
        edits = get_pack4_edits()
    elif args.pack == "5":
        edits = get_pack5_edits()
    else:
        edits = get_all_edits() + get_pack2_edits() + get_pack3_edits() + get_pack4_edits() + get_pack5_edits()
    if args.only:
        edits = [e for e in edits if e.id in args.only]

    if args.qa_only:
        print("Rendering QA contact sheets for visual inspection...")
        render_preview_sheets(edits, photos)
        return

    print(f"Rendering {len(edits)} vertical 1080x1920 @ 30fps TikTok/Reels videos...")
    results = []
    for spec in edits:
        results.append(render_one_edit(spec, photos))
    print("ALL RENDERS COMPLETE:", json.dumps(results, ensure_ascii=False))


if __name__ == "__main__":
    main()
