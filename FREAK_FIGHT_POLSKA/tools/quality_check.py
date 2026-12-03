#!/usr/bin/env python3
"""Kontrola jakości portalu POLISH FREAK FIGHT LEGENDS.

Sprawdza bazę, galerie, pliki, duplikaty i źródła, a wynik zapisuje w
data/download_report.json. Kod wyjścia 1 oznacza wykryte błędy blokujące.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "Marcin Najman", "Amadeusz Roślik", "Kasjusz Życiński", "Michał Baron",
    "Adrian Polański", "Maksymilian Wiewiórka", "Natan Marcoń", "Denis Załęcki",
    "Dawid Załęcki", "Arkadiusz Tańcula", "Marta Linkiewicz", "Agata Fąk",
    "Lexy Chaplin", "Kamila Smogulecka", "Aniela Bogusz", "Piotr Witczak",
    "Paweł Mikołajuw", "Jacek Murański", "Daniel Zwierzyński", "Marcin Krasucki",
    "Marcin Majkut", "Patryk Bandurski", "Mateusz Trąbka", "Tomasz Działowy",
    "Mateusz Krzyżanowski", "Jakub Flas", "Mateusz Kubiszyn", "Michał Pasternak",
    "Dariusz Kaźmierczuk", "Alan Kwieciński",
]


def main() -> int:
    errors: list[str] = []
    fighters_doc = json.loads((ROOT / "data" / "fighters.json").read_text())
    sources_doc = json.loads((ROOT / "data" / "image_sources.json").read_text())
    fighters = fighters_doc["fighters"]

    if len(fighters) != 30:
        errors.append(f"Baza zawiera {len(fighters)} postaci zamiast 30.")
    names = [fighter["name"] for fighter in fighters]
    missing_names = [name for name in REQUIRED if name not in names]
    if missing_names:
        errors.append("Brakuje postaci: " + ", ".join(missing_names))
    duplicates_names = [name for name, count in Counter(names).items() if count > 1]
    if duplicates_names:
        errors.append("Zduplikowane nazwy: " + ", ".join(duplicates_names))

    missing_files: list[str] = []
    bad_gallery: list[str] = []
    slot_stats = Counter()
    for fighter in fighters:
        gallery = fighter.get("gallery", [])
        if len(gallery) != 5:
            bad_gallery.append(f"{fighter['id']} ({len(gallery)})")
        usable = 0
        for item in gallery:
            path = ROOT / item["file"]
            slot_stats[item["category"]] += 1
            if not path.is_file():
                missing_files.append(item["file"])
            if item["duplicate"]:
                slot_stats["duplikat"] += 1
            if item.get("available", True):
                usable += 1
            else:
                slot_stats["do uzupełnienia"] += 1
        if usable == 0:
            errors.append(f"{fighter['id']}: brak jakiegokolwiek dostępnego zdjęcia")

    if bad_gallery:
        errors.append("Galeria bez 5 slotów: " + ", ".join(bad_gallery))
    if missing_files:
        errors.append(f"Brak plików: {len(missing_files)}")

    image_records = sources_doc["images"]
    downloaded = sum(1 for item in image_records if item["downloaded"])
    verified = sum(1 for item in image_records if item["verified"])
    duplicates = sum(1 for item in image_records if item["duplicate"])
    unusable = sum(1 for item in image_records if not item.get("available", True))
    without_source = [item for item in image_records if not item.get("originalUrl")]
    if without_source:
        errors.append(f"Zdjęcia bez adresu źródłowego: {len(without_source)}")

    fighters_needing = [
        fighter["id"] for fighter in fighters
        if sum(1 for item in fighter["gallery"] if item.get("available", True)) < 5
    ]

    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "status": "ok" if not errors else "wymaga_poprawek",
        "fighters": len(fighters),
        "descriptions": sum(1 for fighter in fighters if fighter.get("description")),
        "gallerySlots": len(fighters) * 5,
        "downloaded": downloaded,
        "verified": verified,
        "unverified": downloaded - verified,
        "linkOnly": 0,
        "duplicates": duplicates,
        "unusableSlots": unusable,
        "missingFiles": len(missing_files),
        "fightersNeedingImages": fighters_needing,
        "categories": dict(slot_stats),
        "errors": errors,
        "notes": [
            "Wszystkie galerie mają po 5 slotów; slot bez dostępnego zdjęcia jest oznaczony jako do uzupełnienia.",
            "Sloty available=false to kadry zbiorowe, kolaże i osoby niepotwierdzone — celowo nie zostały zastąpione przypadkowym zdjęciem.",
            "Status verified=true dotyczy wyłącznie źródeł profilowych (FAME, FameLive, Tapology, Wikipedia/Commons).",
            "Pozostałe zdjęcia wymagają ręcznej weryfikacji tożsamości i praw przed publikacją komercyjną.",
        ],
    }
    (ROOT / "data" / "download_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")

    print(json.dumps({
        "status": report["status"],
        "fighters": report["fighters"],
        "downloaded": downloaded,
        "verified": verified,
        "duplicates": duplicates,
        "unusableSlots": unusable,
        "missingFiles": len(missing_files),
        "errors": errors,
    }, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
