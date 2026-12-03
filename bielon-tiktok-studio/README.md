# BIELON MMA — TikTok Entertainment Studio

Pakiet **5 gotowych montaży pionowych 9:16 (1080 × 1920, 30 fps, H.264 + stereo AAC 48 kHz)** poświęconych Łukaszowi „Lukasowi” Bielonowi, przygotowanych wyłącznie na oryginalnych zdjęciach `multimedia bielon/zdjecia/BielonIMG/1.jpg` – `9.jpg` (bez duplikowania plików źródłowych i bez ingerencji w rysy twarzy ani dodawania fikcyjnych tatuaży).

## 5 gotowych wersji montażowych (`exports/`)

| Nr | Plik wideo | Styl | Czas | Tempo | Rozmiar |
|---|---|---|---|---|---|
| 01 | `exports/01_BIELON_MMA_TRAILER.mp4` | **MMA Cinematic & Fighter Intro** (trailer PPV, 3D Parallax, płomienie, iskry, HUD) | 26,0 s | 128 BPM | 14,3 MB |
| 02 | `exports/02_BIELON_MEME_HUMOR.mp4` | **TikTok Meme & Comic Humor** (dymki, strzałki, record scratch, pasek 1000%, POP!/BOOM!/WHAT?!) | 25,0 s | 120 BPM | 9,0 MB |
| 03 | `exports/03_LUKAS_BIELON_TIKTOK.mp4` | **Glitch & Neon Viral Drift-Phonk** (cyjan/czerwień neon, glitch RGB, NO LIMIT zza postaci, twist) | 24,0 s | 136 BPM | 13,9 MB |
| 04 | `exports/04_BIELON_SHOW_TV.mp4` | **Bielon Show & Sport News TV** (belki LIVE, karta zawodnika, split-screen VS, pasek newsów) | 26,0 s | 124 BPM | 11,0 MB |
| 05 | `exports/05_CRAZY_MMA_EDIT.mp4` | **Crazy Zoom & Max VFX Chaos** (hyper-zoom, radial blur, siatka 2×2, 3D parallax, turbo montaż) | 25,0 s | 145 BPM | 14,5 MB |

## Struktura katalogu

```text
bielon-tiktok-studio/
├── index.html             # Interaktywny odtwarzacz 9:16 + rozpiska ujęć + pobieranie MP4/MP3/JSON
├── README.md              # Dokumentacja produkcji
├── assets/fonts/          # Polskie czcionki display (Anton, Bangers, Barlow Condensed, Montserrat)
├── projects/              # Pliki projektowe JSON (timelines, BPM, VFX, cue SFX) dla 5 wersji
├── src/                   # Kod źródłowy silnika VFX, 2.5D parallax, typografii kinetycznej i audio
│   ├── assets_prep.py     # Upscaling Lanczos + segmentacja GrabCut 2.5D bez kopiowania oryginałów
│   ├── vfx_engine.py      # 15+ animacji i efektów (parallax, motion blur, glitch, dym, iskry, HUD, światła)
│   ├── typography.py      # 12 stylów napisów (metaliczny 3D, neon, płomienie, shatter, komiks, belki TV)
│   ├── audio_engine.py    # Syntezator 5 podkładów muzycznych (48 kHz stereo) + mikser SFX
│   ├── scenes.py          # Choreografia i rozpiski wszystkich 5 wersji
│   └── render_all.py      # Renderer MP4 (FFmpeg H.264 High + AAC) i okładek JPG
├── audio_mixes/           # Zmasterowane ścieżki MP3 dla każdej z 5 wersji
└── exports/               # Gotowe wideo MP4 (1080×1920) oraz okładki *_cover.jpg
```

## Wykorzystane skille i zasoby projektu

- **`media-use`** (`.agents/skills/media-use/audio/assets/sfx/`) — licencjonowane efekty dźwiękowe Pixabay Content License (`impact-bass-1/2`, `whoosh-cinematic`, `whoosh-short`, `riser`, `glitch-1/2/3`, `pop`, `sparkle`, `error`, `notification`, `chime`, `ping`, `click`).
- **`choreograph` & `animation-vocabulary`** (`.agents/skills/`) — asymetryczne krzywe przyspieszeń (`ease-out-expo`, `ease-out-back`, sprężyste odbicia, niejednorodny stagger liter i hierarchia ruchu Lead/Support).
- **Oryginalne zdjęcia** — bezpośredni odczyt `multimedia bielon/zdjecia/BielonIMG/1.jpg`–`9.jpg`.

## Ponowne renderowanie

```bash
.venv/bin/python bielon-tiktok-studio/src/render_all.py
```
