#!/usr/bin/env python3
"""Instagram Downloader — Lukas Bielon (@lukas.bielon).

Pobiera wszystkie publicznie dostępne materiały z profilu Instagram bez
kompresji, bez zmiany rozdzielczości i bez omijania zabezpieczeń Instagrama:
  - ZDJECIA/   -> bielon_photo_001_YYYY-MM-DD.jpg
  - FILMY/     -> bielon_video_001_YYYY-MM-DD.mp4
  - REELS/     -> bielon_reel_001_YYYY-MM-DD.mp4
  - KARUZELE/  -> bielon_carousel_001_01_YYYY-MM-DD.{jpg,mp4} (WSZYSTKIE slajdy)
  - MINIATURY/ -> bielon_reel_001_YYYY-MM-DD_thumb.jpg / bielon_video_..._thumb.jpg
  - OPISY/     -> pełne opisy + metadane publikacji
  - RAPORT/    -> REPORT.txt

Użycie (na komputerze z pełnym dostępem do instagram.com):
  pip install instaloader requests
  python3 Bielon/download_bielon_ig.py
  # Opcjonalnie z własną oficjalną sesją Instagrama (gdy profil wymaga logowania do starszych postów):
  python3 Bielon/download_bielon_ig.py --login TWOJ_LOGIN
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Set

PROFILE_USERNAME = "lukas.bielon"
PROFILE_URL = f"https://www.instagram.com/{PROFILE_USERNAME}/"
BASE_DIR = Path(__file__).resolve().parent
DIRS = {
    "photos": BASE_DIR / "ZDJECIA",
    "videos": BASE_DIR / "FILMY",
    "reels": BASE_DIR / "REELS",
    "carousels": BASE_DIR / "KARUZELE",
    "thumbs": BASE_DIR / "MINIATURY",
    "captions": BASE_DIR / "OPISY",
    "report": BASE_DIR / "RAPORT",
}
STATE_FILE = DIRS["report"] / "downloaded_index.json"


def ensure_dirs() -> None:
    for d in DIRS.values():
        d.mkdir(parents=True, exist_ok=True)


def load_state() -> Dict:
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {
        "shortcodes": [],
        "sha256": [],
        "counters": {"photo": 0, "video": 0, "reel": 0, "carousel": 0},
    }


def save_state(state: Dict) -> None:
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def download_original_binary(session, url: str, dest: Path,
                             seen_hashes: Set[str]) -> str:
    """Download raw original file bytes (no re-encoding, no resizing).

    Returns: 'saved' | 'duplicate' | 'failed:<reason>'
    """
    try:
        resp = session.get(url, timeout=30, stream=True)
        resp.raise_for_status()
        data = resp.content
        if not data:
            return "failed:empty_response"
        digest = hashlib.sha256(data).hexdigest()
        if digest in seen_hashes:
            return "duplicate"
        dest.write_bytes(data)
        seen_hashes.add(digest)
        return "saved"
    except Exception as exc:
        return f"failed:{exc}"


def write_caption_file(path: Path, post_url: str, date_str: str, media_type: str,
                       caption: str, extra: str = "") -> None:
    body = [
        f"URL: {post_url}",
        f"DATA_PUBLIKACJI: {date_str}",
        f"TYP: {media_type}",
    ]
    if extra:
        body.append(extra)
    body.extend(["", "--- OPIS ---", caption or "(brak opisu)"])
    path.write_text("\n".join(body) + "\n", encoding="utf-8")


def run_download(login_user: str | None = None, max_posts: int | None = None) -> int:
    ensure_dirs()
    try:
        import instaloader
        import requests
    except ImportError:
        print("BŁĄD: Brak biblioteki 'instaloader' lub 'requests'. Zainstaluj: pip install instaloader requests", file=sys.stderr)
        return 2

    L = instaloader.Instaloader(
        download_pictures=False,
        download_videos=False,
        download_video_thumbnails=False,
        save_metadata=False,
        compress_json=False,
        quiet=False,
    )

    if login_user:
        try:
            L.load_session_from_file(login_user)
            print(f"[INFO] Załadowano oficjalną sesję Instagram dla: {login_user}")
        except FileNotFoundError:
            L.interactive_login(login_user)
            L.save_session_to_file()

    state = load_state()
    seen_shortcodes: Set[str] = set(state.get("shortcodes", []))
    seen_hashes: Set[str] = set(state.get("sha256", []))
    counters = state.get("counters", {"photo": 0, "video": 0, "reel": 0, "carousel": 0})

    stats = {
        "posts_found": 0,
        "photos_saved": 0,
        "videos_saved": 0,
        "reels_saved": 0,
        "carousels_saved": 0,
        "carousel_items_saved": 0,
        "thumbs_saved": 0,
        "duplicates_skipped": 0,
    }
    unavailable: List[str] = []
    post_links: List[str] = []

    http = requests.Session()
    http.headers.update({"User-Agent": "Mozilla/5.0 (compatible; BielonArchiver/1.0)"})

    try:
        profile = instaloader.Profile.from_username(L.context, PROFILE_USERNAME)
    except Exception as exc:
        print(f"[BŁĄD DOSTĘPU] Nie udało się połączyć z profilem {PROFILE_URL}: {exc}", file=sys.stderr)
        return 1

    for idx, post in enumerate(profile.get_posts(), start=1):
        if max_posts and idx > max_posts:
            break
        stats["posts_found"] += 1
        sc = post.shortcode
        date_str = post.date_utc.strftime("%Y-%m-%d")
        is_reel = getattr(post, "product_type", "") == "clips"
        post_url = f"https://www.instagram.com/{'reel' if is_reel else 'p'}/{sc}/"
        post_links.append(f"{date_str} | {post.typename} | {post_url}")

        if sc in seen_shortcodes:
            stats["duplicates_skipped"] += 1
            continue

        # 1. CAROUSEL (GraphSidecar) -> download EVERY slide individually!
        if post.typename == "GraphSidecar":
            counters["carousel"] += 1
            c_idx = counters["carousel"]
            saved_any = False
            for s_idx, node in enumerate(post.get_sidecar_nodes(), start=1):
                ext = "mp4" if node.is_video else "jpg"
                media_url = node.video_url if node.is_video else node.display_url
                dest = DIRS["carousels"] / f"bielon_carousel_{c_idx:03d}_{s_idx:02d}_{date_str}.{ext}"
                res = download_original_binary(http, media_url, dest, seen_hashes)
                if res == "saved":
                    stats["carousel_items_saved"] += 1
                    saved_any = True
                elif res == "duplicate":
                    stats["duplicates_skipped"] += 1
                else:
                    unavailable.append(f"{post_url} (slajd {s_idx:02d}) -> {res}")
                if node.is_video and node.display_url:
                    t_dest = DIRS["thumbs"] / f"bielon_carousel_{c_idx:03d}_{s_idx:02d}_{date_str}_thumb.jpg"
                    if download_original_binary(http, node.display_url, t_dest, seen_hashes) == "saved":
                        stats["thumbs_saved"] += 1
            if saved_any:
                stats["carousels_saved"] += 1
            write_caption_file(
                DIRS["captions"] / f"bielon_carousel_{c_idx:03d}_{date_str}.txt",
                post_url, date_str, "KARUZELA", post.caption or ""
            )

        # 2. REEL or VIDEO (GraphVideo)
        elif post.is_video:
            if is_reel:
                counters["reel"] += 1
                r_idx = counters["reel"]
                base = f"bielon_reel_{r_idx:03d}_{date_str}"
                dest = DIRS["reels"] / f"{base}.mp4"
                key = "reels_saved"
                mtype = "REEL"
            else:
                counters["video"] += 1
                v_idx = counters["video"]
                base = f"bielon_video_{v_idx:03d}_{date_str}"
                dest = DIRS["videos"] / f"{base}.mp4"
                key = "videos_saved"
                mtype = "FILM"

            if post.video_url:
                res = download_original_binary(http, post.video_url, dest, seen_hashes)
                if res == "saved":
                    stats[key] += 1
                elif res == "duplicate":
                    stats["duplicates_skipped"] += 1
                else:
                    unavailable.append(f"{post_url} ({mtype}) -> {res}")
            else:
                unavailable.append(f"{post_url} ({mtype}) -> brak publicznego URL wideo")

            if post.url:
                t_dest = DIRS["thumbs"] / f"{base}_thumb.jpg"
                if download_original_binary(http, post.url, t_dest, seen_hashes) == "saved":
                    stats["thumbs_saved"] += 1
            write_caption_file(
                DIRS["captions"] / f"{base}.txt",
                post_url, date_str, mtype, post.caption or ""
            )

        # 3. SINGLE PHOTO (GraphImage)
        else:
            counters["photo"] += 1
            p_idx = counters["photo"]
            base = f"bielon_photo_{p_idx:03d}_{date_str}"
            dest = DIRS["photos"] / f"{base}.jpg"
            res = download_original_binary(http, post.url, dest, seen_hashes)
            if res == "saved":
                stats["photos_saved"] += 1
            elif res == "duplicate":
                stats["duplicates_skipped"] += 1
            else:
                unavailable.append(f"{post_url} (ZDJĘCIE) -> {res}")
            write_caption_file(
                DIRS["captions"] / f"{base}.txt",
                post_url, date_str, "ZDJĘCIE", post.caption or ""
            )

        seen_shortcodes.add(sc)
        state["shortcodes"] = sorted(seen_shortcodes)
        state["sha256"] = sorted(seen_hashes)
        state["counters"] = counters
        save_state(state)

    # Write final REPORT.txt
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "========================================================================",
        "RAPORT POBIERANIA INSTAGRAM — LUKAS BIELON (@lukas.bielon)",
        "========================================================================",
        f"Data wygenerowania:            {now}",
        f"Profil źródłowy:               {PROFILE_URL}",
        f"Katalog docelowy:              {BASE_DIR}",
        "",
        "--- PODSUMOWANIE LICZBOWE ---",
        f"Znalezione publikacje:         {stats['posts_found']}",
        f"Pobrane zdjęcia (ZDJECIA):     {stats['photos_saved']}",
        f"Pobrane filmy (FILMY):         {stats['videos_saved']}",
        f"Pobrane Reels (REELS):         {stats['reels_saved']}",
        f"Pobrane karuzele (KARUZELE):   {stats['carousels_saved']} ({stats['carousel_items_saved']} elementów)",
        f"Pobrane miniatury (MINIATURY): {stats['thumbs_saved']}",
        f"Pominięte duplikaty:           {stats['duplicates_skipped']}",
        f"Niedostępne materiały:         {len(unavailable)}",
        "",
        "--- LINKI DO ORYGINALNYCH PUBLIKACJI ---",
        *(post_links or ["(brak)"]),
        "",
        "--- LISTA NIEDOSTĘPNYCH MATERIAŁÓW ---",
        *(unavailable or ["(brak — wszystkie elementy pobrane pomyślnie)"]),
        "",
    ]
    (DIRS["report"] / "REPORT.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"[GOTOWE] Zapisano raport: {DIRS['report'] / 'REPORT.txt'}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Pobierz publiczne materiały z Instagrama @lukas.bielon")
    parser.add_argument("--login", help="Opcjonalny login własnego konta Instagram (oficjalna sesja)")
    parser.add_argument("--max-posts", type=int, help="Opcjonalny limit publikacji")
    args = parser.parse_args()
    return run_download(login_user=args.login, max_posts=args.max_posts)


if __name__ == "__main__":
    raise SystemExit(main())
