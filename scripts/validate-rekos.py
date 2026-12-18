#!/usr/bin/env python3
"""Lekki audyt jednej statycznej strony Rekos bez zewnętrznych zależności."""
from __future__ import annotations

import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class AuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.ids: list[str] = []
        self.refs: list[str] = []
        self.images_without_alt: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if values.get("id"):
            self.ids.append(values["id"])
        if tag == "img" and values.get("alt") is None:
            self.images_without_alt.append(values.get("src", "<bez src>"))
        if tag in {"img", "script", "link"}:
            for key in ("src", "href"):
                value = values.get(key)
                if value and not value.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                    self.refs.append(value)
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()
        elif tag in self.stack:
            self.errors.append(f"Niepoprawne zamknięcie </{tag}>")
            while self.stack and self.stack.pop() != tag:
                pass
        else:
            self.errors.append(f"Zbędne </{tag}>")


def audit(directory: Path) -> list[str]:
    html_path = directory / "index.html"
    if not html_path.is_file():
        return [f"Brak {html_path}"]
    parser = AuditParser()
    parser.feed(html_path.read_text(encoding="utf-8"))
    errors = list(parser.errors)
    if parser.stack:
        errors.append(f"Niezamknięte tagi: {parser.stack}")
    duplicates = sorted({item for item in parser.ids if parser.ids.count(item) > 1})
    if duplicates:
        errors.append(f"Duplikaty ID: {duplicates}")
    if parser.images_without_alt:
        errors.append(f"Zdjęcia bez alt: {parser.images_without_alt}")
    for ref in parser.refs:
        if not (html_path.parent / ref).resolve().exists():
            errors.append(f"Nieistniejący lokalny zasób: {ref}")
    for css_path in (Path("rekos-assets/common.css"), directory / "styles.css"):
        if not css_path.is_file():
            errors.append(f"Brak {css_path}")
            continue
        css = re.sub(r"/\*.*?\*/", "", css_path.read_text(encoding="utf-8"), flags=re.S)
        if css.count("{") != css.count("}"):
            errors.append(f"Niezbalansowane nawiasy CSS: {css_path}")
    for js_path in (Path("rekos-assets/common.js"), directory / "app.js"):
        if not js_path.is_file():
            errors.append(f"Brak {js_path}")
            continue
        result = subprocess.run(["node", "--check", str(js_path)], capture_output=True, text=True)
        if result.returncode:
            errors.append(f"Błąd JS {js_path}: {result.stderr.strip()}")
    text = html_path.read_text(encoding="utf-8")
    required = {
        "GSAP": "../rekos-assets/gsap.min.js",
        "ScrollTrigger": "../rekos-assets/ScrollTrigger.min.js",
        "kontakt": 'href="tel:+48575152607"',
        "galeria": 'class="gallery-grid"',
        "konfigurator": "data-customizer-reset",
    }
    for label, needle in required.items():
        if needle not in text:
            errors.append(f"Brak elementu {label}: {needle}")
    for attribute, expected in (("data-layout-option", 3), ("data-style-option", 3), ("data-color-option", 10)):
        count = len(re.findall(rf"\b{attribute}=", text))
        if count != expected:
            errors.append(f"{attribute}: oczekiwano {expected}, jest {count}")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Użycie: python3 scripts/validate-rekos.py KATALOG_STRONY", file=sys.stderr)
        return 2
    directory = Path(sys.argv[1])
    errors = audit(directory)
    if errors:
        print(f"AUDYT NIEUDANY: {directory}")
        for error in errors:
            print(f"- {error}")
        return 1
    print(f"AUDYT OK: {directory} — HTML, CSS, JS, zasoby, alt, konfigurator (3 układy / 3 style / 10 kolorów).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
