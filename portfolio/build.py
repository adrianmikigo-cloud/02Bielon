#!/usr/bin/env python3
"""Generator danych statycznego portfolio Bielon.

Skanuje widoczne katalogi repozytorium i tworzy:
- portfolio/data.js — indeks katalogów oraz kolejka wszystkich multimediów,
- multimedia bielon/media-data.js — dane galerii na podstawie manifest.json,
- BIELON_CHARACTER_STUDIO/media-data.js — dane galerii postaci.

Uruchomienie z katalogu głównego repozytorium:
    python3 portfolio/build.py
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEDIA_DIR_NAME = "multimedia bielon"
CHARACTER_DIR_NAME = "BIELON_CHARACTER_STUDIO"
TIKTOK_DIR_NAME = "bielon-tiktok-studio"
FREAK_DIR_NAME = "FREAK_FIGHT_POLSKA"
EXCLUDED_DIRS = {".git", ".agents", ".claude", ".venv", "assets", "portfolio", "node_modules", "__pycache__", "dist", "release"}
TEXT_EXTENSIONS = {".md", ".txt", ".json", ".srt", ".ass", ".csv"}
MAX_TEXT_PREVIEW = 120_000
MEDIA_TYPES = {
    ".jpg": "image",
    ".jpeg": "image",
    ".png": "image",
    ".webp": "image",
    ".gif": "image",
    ".svg": "image",
    ".mp4": "video",
    ".webm": "video",
    ".ogv": "video",
    ".mp3": "audio",
    ".wav": "audio",
    ".ogg": "audio",
    ".m4a": "audio",
    ".srt": "subtitle",
    ".ass": "subtitle",
}
CHARACTER_CATEGORY_LABELS = {
    "01_CHARACTER_SHEET": "Character sheet",
    "02_FACE_EXPRESSIONS": "Mimika",
    "03_BODY_POSES": "Pozy ciała",
    "04_ACTION_SEQUENCES": "Sekwencje ruchu",
    "05_ENVIRONMENTS": "Środowiska",
    "06_GOOGLE_FLOW_REFERENCES": "Google Flow",
    "07_STYLE_GUIDE": "Style guide",
    "08_PREVIEW": "Plansze podglądowe",
}

TITLES = {
    "multimedia bielon": "Multimedia Bielon",
    "BIELON_CHARACTER_STUDIO": "Bielon Character Studio",
    "FREAK_FIGHT_POLSKA": "Polish Freak Fight Legends",
    "FREAK_FIGHT_POLSKA/data": "Dane zawodników i źródła zdjęć",
    "FREAK_FIGHT_POLSKA/tools": "Skrypty generujące i kontrola jakości",
    "multimedia bielon/zdjecia": "Zdjęcia",
    "multimedia bielon/zdjecia/BielonIMG": "BielonIMG — zdjęcia źródłowe",
    "multimedia bielon/zdjecia/web": "Zdjęcia i grafiki z internetu",
    "multimedia bielon/zdjecia/plansze": "Plansze referencyjne",
    "multimedia bielon/wideo": "Wideo",
    "multimedia bielon/wideo/zrodlowe": "Materiały wideo źródłowe",
    "multimedia bielon/wideo/rolki": "Gotowe rolki",
    "multimedia bielon/wideo/animacje-zdjec": "Animacje zdjęć",
    "skills": "Skills i dodatki",
    "skills/strony-www": "Skill: strony WWW",
    "skills/web-deploy": "Skill: publikacja stron",
    "skills/web-quality": "Skill: jakość stron",
    "bielon-tiktok-studio": "BIELON MMA — TikTok Studio (40 montaży 9:16 + 30 EXTRA)",
    "bielon-tiktok-studio/exports": "Gotowe eksporty MP4 (1080×1920)",
    "bielon-tiktok-studio/projects": "Projekty montażowe JSON",
    "bielon-tiktok-studio/audio_mixes": "Ścieżki dźwiękowe MP3",
    "bielon-tiktok-studio/src": "Silnik VFX, animacji i audio (Python)",
    "Bielon": "Archiwum Instagram — @lukas.bielon",
    "Bielon/ZDJECIA": "Instagram — Zdjęcia (ZDJECIA)",
    "Bielon/FILMY": "Instagram — Filmy (FILMY)",
    "Bielon/REELS": "Instagram — Reels (REELS)",
    "Bielon/KARUZELE": "Instagram — Karuzele (KARUZELE)",
    "Bielon/MINIATURY": "Instagram — Miniatury (MINIATURY)",
    "Bielon/OPISY": "Instagram — Opisy publikacji (12)",
    "Bielon/RAPORT": "Instagram — Raport końcowy (REPORT.txt)",
    "tiktok-live-downloader": "TikTok LIVE Video Downloader (Windows 10/11 EXE)",
    "tiktok-live-downloader/build": "Ikony aplikacji Windows (.ico / .png)",
    "tiktok-live-downloader/resources": "Zasoby binarne (yt-dlp.exe)",
    "tiktok-live-downloader/scripts": "Skrypty budowania aplikacji",
    "tiktok-live-downloader/src": "Kod źródłowy Electron + TypeScript + FFmpeg",
    "tiktok-live-downloader/src/main": "Proces główny Electron & silnik FFmpeg/yt-dlp",
    "tiktok-live-downloader/src/preload": "Bezpieczny most IPC (contextBridge)",
    "tiktok-live-downloader/src/renderer": "Interfejs użytkownika Chromium (Dark UI)",
    "tiktok-live-downloader/tests": "Testy automatyczne E2E (MP4, HLS, FFmpeg)",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO": "Polish Freak Fight Legends — 5 Filmów TikTok / Reels / Shorts",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/exports": "Gotowe eksporty MP4 (TikTok / Reels / Shorts)",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/projects": "Projekty montażowe i scenopisy (5 wersji)",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/audio": "Ścieżki dźwiękowe 48 kHz stereo + SFX (MP3)",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/captions": "Napisy czasowe (SRT)",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/graphics": "Okładki i baner serii",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/reports": "Raport kontroli jakości (QUALITY_REPORT.md)",
}

MEDIA_TITLES = {
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/wallpapers/bielon-future-desktop.png": "Tapeta desktop — Future City",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/wallpapers/bielon-city-mobile.png": "Tapeta mobile — City Night",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/posters/bielon-sport-luxe.png": "Plakat — Sport Luxe",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/posters/bielon-neon-future.png": "Plakat — Neon Future",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/posters/bielon-ekskluzywny-patus.png": "Plakat — Ekskluzywny Patus",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/posters/bielon-smart-casual-poster.png": "Plakat — Smart Casual",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/lookbook/sport-luxe.png": "Lookbook — Sport Luxe",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/lookbook/elegancki-wieczor.png": "Lookbook — Elegancki wieczór",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/lookbook/techwear-future.png": "Lookbook — Techwear Future",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/lookbook/smart-casual.png": "Lookbook — Smart Casual",
}

DESCRIPTIONS = {
    "multimedia bielon": "Zdjęcia, filmy, gotowe rolki i napisy Łukasza „Lukasa” Bielona w prostej galerii.",
    "BIELON_CHARACTER_STUDIO": "Animowana biblioteka postaci, mimiki, poz i środowisk Bielon Universe.",
    "FREAK_FIGHT_POLSKA": "Encyklopedia 30 postaci freak fightów — karty, galerie, wyszukiwarka, filtry i losowanie.",
    "BIELON_CHARACTER_STUDIO/01_CHARACTER_SHEET": "Widoki postaci, proporcje i warianty ubioru.",
    "BIELON_CHARACTER_STUDIO/02_FACE_EXPRESSIONS": "Osobne plansze mimiki twarzy do animacji.",
    "BIELON_CHARACTER_STUDIO/03_BODY_POSES": "Pozy, gesty i ruch pełnej sylwetki.",
    "BIELON_CHARACTER_STUDIO/04_ACTION_SEQUENCES": "Kluczowe fazy ruchu: start, środek i zakończenie.",
    "BIELON_CHARACTER_STUDIO/05_ENVIRONMENTS": "Fikcyjne środowiska MMA, TikTok Live, przygody i akcje charytatywne.",
    "BIELON_CHARACTER_STUDIO/06_GOOGLE_FLOW_REFERENCES": "Osobne ujęcia referencyjne przygotowane dla Google Flow.",
    "BIELON_CHARACTER_STUDIO/07_STYLE_GUIDE": "Kanon postaci, paleta, ubrania i zasady spójności.",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW": "Zbiorcze plansze prezentujące bibliotekę postaci.",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo": "Plakaty, tapety i lookbook promocyjny postaci.",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/posters": "Plakaty 2:3 z ilustracją i osobnym blokiem typografii.",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/wallpapers": "Tapety desktop i mobile z miejscem na typografię.",
    "BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/lookbook": "Lookbook mody: Sport Luxe, Techwear, Gala i Smart Casual.",
    "multimedia bielon/zdjecia": "Fotografie, grafiki prasowe, plakaty i plansze referencyjne.",
    "multimedia bielon/zdjecia/BielonIMG": "Dziewięć fotografii z zestawu źródłowego BielonIMG.",
    "multimedia bielon/zdjecia/web": "Czternaście materiałów z publicznych artykułów i profili sportowych.",
    "multimedia bielon/zdjecia/plansze": "Plansza 4096×3200 złożona z oryginalnych zdjęć R01–R04.",
    "multimedia bielon/wideo": "Surowe nagrania, gotowe rolki pionowe i animacje zdjęć.",
    "multimedia bielon/wideo/zrodlowe": "Oryginalne pliki BielonS001 i BielonS002 wraz z transkrypcjami.",
    "multimedia bielon/wideo/rolki": "Dwie gotowe rolki 1080×1920 z napisami SRT/ASS i okładkami.",
    "multimedia bielon/wideo/animacje-zdjec": "Animacja 2,5D przygotowana wyłącznie z oryginalnych zdjęć R01–R04.",
    "skills": "Własne skille do budowy, publikacji i kontroli jakości stron internetowych.",
    "skills/strony-www": "Instrukcje budowy responsywnych stron i portfolio w HTML, CSS i JavaScript.",
    "skills/web-deploy": "Publikacja statycznych stron na GitHub Pages i Vercelu.",
    "skills/web-quality": "Audyt HTML, CSS, JavaScript, dostępności, SEO i responsywności.",
    "bielon-tiktok-studio": "40 gotowych montaży pionowych 1080×1920 — 7 serii (w tym 30 niespodzianek EXTRA: Magazyn 3D, iPhone POV, Wanted, Winyl, Multiwersum, Karta 99 OVR, Serial BIELON+, CCTV, Jackpot 777, Gazeta, FightMatch, Blue Screen, Paszport VIP, GTA Misja, Polaroidy, Termowizja, TikTok LIVE, Huragan, Matrix, Muzeum #30, Karta Holo EX, Face ID, Monopoly, Rakieta NASA, Manga/Anime, Klub DJ, Wehikuł 88 MPH, Kuchnia Mistrza, Mapa Skarbów i Gala Oscarów #40).",
    "bielon-tiktok-studio/exports": "Czterdzieści gotowych plików MP4 9:16 (H.264/AAC) i okładek JPG do publikacji na TikTok, Reels i Shorts.",
    "bielon-tiktok-studio/projects": "Pliki projektowe JSON z dokładną rozpiską ujęć, efektów, BPM i zdarzeń SFX dla 40 montaży.",
    "bielon-tiktok-studio/audio_mixes": "Zmasterowane ścieżki audio MP3 w 40 unikalnych gatunkach muzycznych.",
    "bielon-tiktok-studio/src": "Modularny silnik animacji 2.5D Parallax, typografii kinetycznej, efektów komiksowych i syntezy audio.",
    "Bielon": "Archiwum i downloader publicznego profilu Instagram @lukas.bielon — 12 przeanalizowanych publikacji, pełne opisy, raport REPORT.txt oraz gotowy skrypt download_bielon_ig.py.",
    "Bielon/ZDJECIA": "Katalog docelowy na pobrane zdjęcia pojedyncze w oryginalnej rozdzielczości.",
    "Bielon/FILMY": "Katalog docelowy na pobrane filmy MP4 w oryginalnej jakości.",
    "Bielon/REELS": "Katalog docelowy na pobrane Instagram Reels MP4.",
    "Bielon/KARUZELE": "Katalog docelowy na wszystkie slajdy z postów typu karuzela.",
    "Bielon/MINIATURY": "Katalog docelowy na miniatury filmów i Reels.",
    "Bielon/OPISY": "Dwanaście pełnych opisów, dat i statystyk publicznych postów z profilu @lukas.bielon.",
    "Bielon/RAPORT": "Raport końcowy REPORT.txt z analizą profilu, linkami i statusem pobierania.",
    "tiktok-live-downloader": "Kompletna aplikacja desktopowa Windows 10/11 (Electron, TypeScript, Chromium, FFmpeg, instalator NSIS EXE + Portable EXE) do pobierania nagrań TikTok LIVE jako MP4.",
    "tiktok-live-downloader/src": "Proces główny Electron, silnik pobierania FFmpeg/yt-dlp, preload oraz ciemny interfejs użytkownika.",
    "tiktok-live-downloader/tests": "Automatyczne testy E2E weryfikujące walidację linków, remuksowanie MP4/HLS, pasek postępu, anulowanie i historię.",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO": "5 dynamicznych, humorystycznych filmów pionowych 9:16 (1080×1920) w stylu BIELON MMA: DRAMA, MEME, LEGENDS, BOSS i CRAZY z własnym audio, SFX i odtwarzaczem.",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/exports": "15 gotowych plików MP4 1080×1920 (po 5 wersji dla TikTok, Instagram Reels i YouTube Shorts).",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/projects": "Kompletne manifesty project.json, scenopisy script.md i okładki dla 5 wersji montażowych.",
    "POLISH_FREAK_FIGHT_LEGENDS_VIDEO/reports": "Automatyczny raport QC potwierdzający brak czarnych klatek, rozdzielczość 1080×1920 i poprawność audio AAC.",
}


def posix(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def read_text_preview(path: Path) -> str | None:
    if path.suffix.lower() not in TEXT_EXTENSIONS or not path.is_file():
        return None
    if path.stat().st_size > MAX_TEXT_PREVIEW:
        return None
    try:
        return path.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def first_readme_description(path: Path) -> str | None:
    readme = path / "README.md"
    if not readme.is_file():
        return None
    try:
        lines = readme.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        return None
    for line in lines:
        clean = line.strip()
        if not clean or clean.startswith("#") or clean.startswith("```") or clean.startswith("|"):
            continue
        clean = re.sub(r"[*_`\[\]]", "", clean)
        return clean[:240]
    return None


def collect_directories() -> list[Path]:
    result: list[Path] = []
    for path in sorted(ROOT.rglob("*")):
        if not path.is_dir():
            continue
        rel = path.relative_to(ROOT)
        if any(part in EXCLUDED_DIRS or part.startswith(".") for part in rel.parts):
            continue
        result.append(path)
    return result


def file_info(path: Path) -> dict:
    info = {
        "name": path.name,
        "path": posix(path),
        "extension": path.suffix.lower().lstrip("."),
        "size": path.stat().st_size,
    }
    preview = read_text_preview(path)
    if preview is not None:
        info["text"] = preview
    return info


def humanize_filename(path: Path) -> str:
    stem = re.sub(r"^\d+[_\-\s]*", "", path.stem)
    text = re.sub(r"[_\-]+", " ", stem).strip()
    if not text:
        text = path.stem
    return text[:1].upper() + text[1:]


def build_media_feed(media_manifest: dict) -> list[dict]:
    """Buduje jedną, stabilną kolejność wszystkich multimediów portfolio."""
    manifest_by_path = {
        f"{MEDIA_DIR_NAME}/{item['plik']}": item
        for item in media_manifest.get("pozycje", [])
        if item.get("plik")
    }
    manifest_types = {"obraz": "image", "wideo": "video", "napisy": "subtitle"}
    feed: list[dict] = []

    collection_names = {
        MEDIA_DIR_NAME: "Multimedia Bielon",
        CHARACTER_DIR_NAME: "Bielon Character Studio",
        TIKTOK_DIR_NAME: "BIELON MMA — TikTok Studio",
        FREAK_DIR_NAME: "Polish Freak Fight Legends",
    }
    freak_map = {}
    freak_file = ROOT / FREAK_DIR_NAME / "data" / "fighters.json"
    if freak_file.is_file():
        try:
            for fighter in json.loads(freak_file.read_text(encoding="utf-8")).get("fighters", []):
                for item in fighter.get("gallery", []):
                    freak_map[item["file"]] = (fighter["nickname"], item["category"])
        except (json.JSONDecodeError, KeyError):
            freak_map = {}

    for root_name in (MEDIA_DIR_NAME, CHARACTER_DIR_NAME, TIKTOK_DIR_NAME, FREAK_DIR_NAME):
        root = ROOT / root_name
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*"), key=lambda item: item.as_posix().lower()):
            if not path.is_file() or path.name.startswith("."):
                continue
            # Robocze cutouty studia są zasobami renderera, nie osobnymi
            # pozycjami portfolio. Oryginalne ujęcia pozostają w feedzie.
            if "studio-assets" in path.parts:
                continue
            extension = path.suffix.lower()
            if extension not in MEDIA_TYPES:
                continue

            rel = posix(path)
            manifest_item = manifest_by_path.get(rel)
            media_type = MEDIA_TYPES[extension]
            title = MEDIA_TITLES.get(rel, humanize_filename(path))
            width = None
            height = None
            duration = None
            source = ""

            if manifest_item:
                media_type = manifest_types.get(manifest_item.get("typ"), media_type)
                title = manifest_item.get("tytul") or title
                width = manifest_item.get("szerokosc")
                height = manifest_item.get("wysokosc")
                duration = manifest_item.get("czas_trwania_s")
                source = manifest_item.get("strona_zrodlowa") or manifest_item.get("zrodlo_url") or ""
            elif rel == f"{MEDIA_DIR_NAME}/podglad-zdjec.jpg":
                title = "Stykówka zdjęć i grafik Bielon"

            if root_name == FREAK_DIR_NAME:
                rel_freak = path.relative_to(root).as_posix()
                if rel_freak in freak_map:
                    nickname, category = freak_map[rel_freak]
                    title = f"{nickname} — {category}"

            relative_to_root = path.relative_to(root)
            folder = relative_to_root.parent.as_posix()
            if folder == ".":
                folder = ""
            category = relative_to_root.parts[0] if len(relative_to_root.parts) > 1 else ""
            category_label = CHARACTER_CATEGORY_LABELS.get(category, "") if root_name == CHARACTER_DIR_NAME else ""
            if root_name == FREAK_DIR_NAME:
                category_label = "Freak Fight Legendy"
            if root_name == CHARACTER_DIR_NAME and folder.startswith("08_PREVIEW/promo"):
                category_label = "Plakaty i tapety"
            if root_name == CHARACTER_DIR_NAME:
                number = re.match(r"^\d+", path.stem)
                prefix = f"{category_label} {number.group(0)}" if category_label and number else category_label
                # Plakaty i tapety mają już opisowe tytuły — nie dublujemy prefiksu.
                if prefix and not folder.startswith("08_PREVIEW/promo"):
                    title = f"{prefix} — {title}"

            feed.append({
                "path": rel,
                "root": root_name,
                "collection": collection_names[root_name],
                "folder": folder,
                "category": category,
                "categoryLabel": category_label,
                "title": title,
                "type": media_type,
                "extension": extension.lstrip("."),
                "size": path.stat().st_size,
                "width": width,
                "height": height,
                "duration": duration,
                "source": source,
            })

    for position, item in enumerate(feed, 1):
        item["position"] = position
    return feed


def main() -> None:
    directories = collect_directories()
    entries: list[dict] = []

    for path in directories:
        rel = posix(path)
        direct_dirs = [
            child for child in sorted(path.iterdir(), key=lambda p: p.name.lower())
            if child.is_dir() and child.name not in EXCLUDED_DIRS and not child.name.startswith(".")
        ]
        direct_files = [
            child for child in sorted(path.iterdir(), key=lambda p: p.name.lower())
            if child.is_file() and not child.name.startswith(".")
        ]
        recursive_files = [p for p in path.rglob("*") if p.is_file()]
        has_index = (path / "index.html").is_file() and rel != "tiktok-live-downloader/src/renderer"
        is_media = rel == MEDIA_DIR_NAME or rel.startswith(MEDIA_DIR_NAME + "/")
        kind = "media" if is_media else "website" if has_index else "directory"
        title = TITLES.get(rel) or path.name
        description = DESCRIPTIONS.get(rel) or first_readme_description(path)
        if not description:
            description = f"Katalog {path.name}: {len(recursive_files)} plików i {len(direct_dirs)} podkatalogów."

        entries.append({
            "path": rel,
            "name": path.name,
            "title": title,
            "description": description,
            "kind": kind,
            "hasIndex": has_index,
            "parent": path.parent.relative_to(ROOT).as_posix() if path.parent != ROOT else "",
            "directories": [posix(child) for child in direct_dirs],
            "files": [file_info(child) for child in direct_files],
            "fileCount": len(recursive_files),
            "directFileCount": len(direct_files),
            "directoryCount": len(direct_dirs),
        })

    def sort_key(entry: dict) -> tuple:
        order = {MEDIA_DIR_NAME: 0, "skills": 1}
        return (order.get(entry["path"], 10), entry["path"].count("/"), entry["path"].lower())

    entries.sort(key=sort_key)
    media_manifest_path = ROOT / MEDIA_DIR_NAME / "manifest.json"
    media_manifest = json.loads(media_manifest_path.read_text(encoding="utf-8"))
    for media_item in media_manifest.get("pozycje", []):
        if media_item.get("typ") == "napisy":
            subtitle_path = ROOT / MEDIA_DIR_NAME / media_item["plik"]
            subtitle_text = read_text_preview(subtitle_path)
            if subtitle_text is not None:
                media_item["text"] = subtitle_text
    media_counts = {"image": 0, "video": 0, "subtitles": 0}
    for item in media_manifest.get("pozycje", []):
        if item.get("typ") == "obraz":
            media_counts["image"] += 1
        elif item.get("typ") == "wideo":
            media_counts["video"] += 1
        elif item.get("typ") == "napisy":
            media_counts["subtitles"] += 1

    media_feed = build_media_feed(media_manifest)
    feed_counts = {"image": 0, "video": 0, "audio": 0, "subtitle": 0}
    for item in media_feed:
        feed_counts[item["type"]] = feed_counts.get(item["type"], 0) + 1
    character_feed = [item for item in media_feed if item["root"] == CHARACTER_DIR_NAME]

    lock_path = ROOT / "skills-lock.json"
    skills_count = 0
    if lock_path.is_file():
        try:
            skills_count = len(json.loads(lock_path.read_text(encoding="utf-8")).get("skills", {}))
        except (json.JSONDecodeError, OSError):
            pass

    data = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "repository": "adrianmikigo-cloud/02Bielon",
        "stats": {
            "directories": len(entries),
            "mediaItems": len(media_manifest.get("pozycje", [])),
            "mediaImages": media_counts["image"],
            "mediaVideos": media_counts["video"],
            "mediaSubtitles": media_counts["subtitles"],
            "feedItems": len(media_feed),
            "feedImages": feed_counts["image"],
            "feedVideos": feed_counts["video"],
            "feedAudio": feed_counts["audio"],
            "feedSubtitles": feed_counts["subtitle"],
            "skills": skills_count,
        },
        "topLevel": [entry["path"] for entry in entries if entry["parent"] == ""],
        # Każda strona z index.html ma być dostępna w sekcji „Strony WWW”.
        # Galeria multimediów również jest samodzielną stroną, mimo rodzaju „media”.
        "websites": [entry["path"] for entry in entries if entry["hasIndex"]],
        "mediaFeed": media_feed,
        "directories": entries,
    }

    data_js = "window.PORTFOLIO_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "portfolio" / "data.js").write_text(data_js, encoding="utf-8")

    media_js = "window.BIELON_MEDIA = " + json.dumps(media_manifest, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / MEDIA_DIR_NAME / "media-data.js").write_text(media_js, encoding="utf-8")

    character_data = {
        "generatedAt": data["generatedAt"],
        "items": character_feed,
    }
    character_js = "window.BIELON_CHARACTER_MEDIA = " + json.dumps(character_data, ensure_ascii=False, indent=2) + ";\n"
    character_dir = ROOT / CHARACTER_DIR_NAME
    if character_dir.is_dir():
        (character_dir / "media-data.js").write_text(character_js, encoding="utf-8")

    print(f"Zapisano portfolio/data.js — {len(entries)} katalogów.")
    print(f"Zapisano {MEDIA_DIR_NAME}/media-data.js — {len(media_manifest.get('pozycje', []))} pozycji.")
    print(f"Wszystkie multimedia w portfolio: {len(media_feed)} (character studio: {len(character_feed)}).")
    print(f"Wykryte strony WWW: {', '.join(data['websites']) if data['websites'] else 'brak (poza portfolio)'}")


if __name__ == "__main__":
    main()
