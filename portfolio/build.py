#!/usr/bin/env python3
"""Generator danych statycznego portfolio Bielon.

Skanuje widoczne katalogi repozytorium i tworzy:
- portfolio/data.js — indeks wszystkich katalogów,
- multimedia bielon/media-data.js — dane galerii na podstawie manifest.json.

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
EXCLUDED_DIRS = {".git", ".agents", ".claude", "assets", "portfolio", "node_modules", "__pycache__"}
TEXT_EXTENSIONS = {".md", ".txt", ".json", ".srt", ".ass", ".csv"}
MAX_TEXT_PREVIEW = 120_000

TITLES = {
    "multimedia bielon": "Multimedia Bielon",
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
}

DESCRIPTIONS = {
    "multimedia bielon": "Zdjęcia, filmy, gotowe rolki i napisy Łukasza „Lukasa” Bielona w prostej galerii.",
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
        has_index = (path / "index.html").is_file()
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
            "skills": skills_count,
        },
        "topLevel": [entry["path"] for entry in entries if entry["parent"] == ""],
        # Każda strona z index.html ma być dostępna w sekcji „Strony WWW”.
        # Galeria multimediów również jest samodzielną stroną, mimo rodzaju „media”.
        "websites": [entry["path"] for entry in entries if entry["hasIndex"]],
        "directories": entries,
    }

    data_js = "window.PORTFOLIO_DATA = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "portfolio" / "data.js").write_text(data_js, encoding="utf-8")

    media_js = "window.BIELON_MEDIA = " + json.dumps(media_manifest, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / MEDIA_DIR_NAME / "media-data.js").write_text(media_js, encoding="utf-8")

    print(f"Zapisano portfolio/data.js — {len(entries)} katalogów.")
    print(f"Zapisano {MEDIA_DIR_NAME}/media-data.js — {len(media_manifest.get('pozycje', []))} pozycji.")
    print(f"Wykryte strony WWW: {', '.join(data['websites']) if data['websites'] else 'brak (poza portfolio)'}")


if __name__ == "__main__":
    main()
