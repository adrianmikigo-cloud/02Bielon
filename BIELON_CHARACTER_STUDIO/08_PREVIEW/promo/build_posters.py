#!/usr/bin/env python3
"""Składa plakaty promocyjne: czysta ilustracja + osobny blok typografii.

Nie nakładamy napisów na twarz postaci — tytuł zawsze znajduje się w
dedykowanym pasie pod ilustracją. Uruchamiać z katalogu głównego repo:

    python3 BIELON_CHARACTER_STUDIO/08_PREVIEW/promo/build_posters.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
PROMO = ROOT / "BIELON_CHARACTER_STUDIO" / "08_PREVIEW" / "promo"
FONTS = ROOT / "bielon-tiktok-studio" / "assets" / "fonts"

W, ART_H, BAR_H = 848, 1012, 372
BG = (12, 13, 18)
CREAM = (245, 240, 232)
RED = (229, 50, 45)
GOLD = (245, 185, 66)
CYAN = (32, 201, 212)
MUTED = (150, 148, 158)

POSTERS = [
    {
        "source": "lookbook/elegancki-wieczor.png",
        "target": "posters/bielon-ekskluzywny-patus.png",
        "eyebrow": "LUKAS BIELON",
        "lines": [("EKSKLUZYWNY", CREAM), ("PATUS", RED)],
        "footer": "CHARACTER STUDIO · ANIMATED COLLECTION",
        "note": "FIKCYJNY PROJEKT ANIMOWANY",
    },
    {
        "source": "lookbook/sport-luxe.png",
        "target": "posters/bielon-sport-luxe.png",
        "eyebrow": "LUKAS BIELON",
        "lines": [("SPORT", CREAM), ("LUXE", CYAN)],
        "footer": "ATHLEISURE · TAILORED · PREMIUM",
        "note": "FIKCYJNA SESJA MODOWA",
    },
    {
        "source": "lookbook/techwear-future.png",
        "target": "posters/bielon-neon-future.png",
        "eyebrow": "LUKAS BIELON",
        "lines": [("NEON", CYAN), ("FUTURE", CREAM)],
        "footer": "TECHWEAR · SCIFI EDITORIAL",
        "note": "FIKCYJNY ŚWIAT ANIMOWANY",
    },
    {
        "source": "lookbook/smart-casual.png",
        "target": "posters/bielon-smart-casual-poster.png",
        "eyebrow": "LUKAS BIELON",
        "lines": [("SMART", CREAM), ("CASUAL", GOLD)],
        "footer": "ELEGANCJA NA CO DZIEŃ",
        "note": "FIKCYJNA SESJA MODOWA",
    },
]


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def tracked(draw: ImageDraw.ImageDraw, xy, text, face, fill, spacing=3) -> None:
    x, y = xy
    for char in text:
        draw.text((x, y), char, font=face, fill=fill)
        x += draw.textlength(char, font=face) + spacing


def build(spec: dict) -> Path:
    art = Image.open(PROMO / spec["source"]).convert("RGB")
    scale = min(W / art.width, ART_H / art.height)
    art = art.resize((round(art.width * scale), round(art.height * scale)), Image.LANCZOS)

    canvas = Image.new("RGB", (W, ART_H + BAR_H), BG)
    canvas.paste(art, ((W - art.width) // 2, (ART_H - art.height) // 2))
    draw = ImageDraw.Draw(canvas)

    # Delikatna winieta i linia oddzielająca ilustrację od typografii.
    draw.rectangle([0, ART_H, W, ART_H + 2], fill=RED)

    tracked(draw, (64, ART_H + 32), spec["eyebrow"], font("Montserrat-Bold.ttf", 17), CYAN, 5)

    y = ART_H + 64
    for text, color in spec["lines"]:
        face = font("Anton-Regular.ttf", 84)
        draw.text((60, y), text, font=face, fill=color)
        y += 92

    footer_face = font("Montserrat-Bold.ttf", 14)
    draw.text((64, ART_H + 300), spec["footer"], font=footer_face, fill=CREAM)
    draw.text((64, ART_H + 330), spec["note"], font=font("Montserrat-Bold.ttf", 10), fill=MUTED)

    target = PROMO / spec["target"]
    canvas.save(target, optimize=True)
    return target


def main() -> None:
    for spec in POSTERS:
        print(build(spec).relative_to(ROOT))


if __name__ == "__main__":
    main()
