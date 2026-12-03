# TikTok LIVE Video Downloader — Windows 10/11 (Electron + TypeScript + FFmpeg)

Kompletna aplikacja desktopowa dla **Windows 10/11** służąca do legalnego pobierania i zapisywania publicznie dostępnych transmisji **TikTok LIVE** oraz nagrań wideo w oryginalnym formacie **MP4** (obraz + dźwięk bez utraty jakości).

## Najważniejsze funkcje
- **WKLEJAM LINK → DOWNLOAD → GOTOWY PLIK MP4** — prosta obsługa w nowoczesnym ciemnym interfejsie.
- **Automatyczne rozpoznawanie linków** — TikTok LIVE (`/@user/live`), nagrania VOD (`/@user/video/...`), krótkie linki (`vm.tiktok.com`, `vt.tiktok.com`) oraz bezpośrednie strumienie MP4/HLS (`.m3u8`).
- **Wybór jakości** — automatyczne wykrywanie dostępnych rozdzielczości (`Najlepsza / Oryginał MP4`, `1080p`, `720p`, `480p`).
- **FFmpeg + yt-dlp wbudowane w instalator EXE** — remuksowanie strumieni bez utraty jakości (`-c copy -movflags +faststart`), zero ręcznej konfiguracji.
- **Obsługa wielu pobrań równolegle** — kolejka do 3 aktywnych pobrań naraz, pasek postępu (`0–100%`), prędkość (`MB/s`), pozostały czas (`ETA`) i przycisk **Anuluj** (z automatycznym sprzątaniem plików tymczasowych).
- **Automatyczne zapisywanie** — wybór własnego katalogu, nazwy z nazwą użytkownika i datą (`tiktok_<user>_live_YYYY-MM-DD_HH-mm-ss.mp4`), ochrona przed nadpisywaniem (`_2.mp4`, `_3.mp4`), trwała historia pobierania oraz przycisk **OPEN FOLDER**.
- **Zgodność z prawem** — aplikacja korzysta wyłącznie z oficjalnie dostępnych publicznych zasobów; nie obchodzi logowania ani zabezpieczeń TikToka.

## Pobieranie gotowego instalatora Windows (.EXE)
Gotowy instalator **NSIS `.exe`** oraz wersja **Portable `.exe`** (budowane natywnie na `windows-latest` z wbudowanym `ffmpeg` i `yt-dlp.exe`) dostępne są w sekcji **GitHub Releases**:
- https://github.com/adrianmikigo-cloud/02Bielon/releases/tag/tiktok-live-downloader-v1.0.0

## Uruchomienie i budowanie ze źródeł (Windows 10/11)
```bash
cd tiktok-live-downloader
npm install
npm test          # kompilacja TypeScript + pełne testy E2E (MP4, HLS, FFmpeg, kolejka, anulowanie)
npm start         # uruchomienie aplikacji Electron
npm run dist:win  # zbudowanie instalatora NSIS EXE oraz wersji Portable EXE w folderze release/
```
