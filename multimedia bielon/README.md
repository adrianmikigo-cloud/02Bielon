# Multimedia — Łukasz „Lukas” Bielon

Katalog utworzony **3 grudnia 2026 r.** dla zapytania „Lukas Bielon”. Zawiera
**37 pozycji multimedialnych** (60,68 MiB): 26 obrazów, 5 plików wideo i 6 plików
napisów. Łącznie z galerią, indeksami i stykówką katalog zajmuje około 61,3 MiB.

**Szybki podgląd:** otwórz `index.html` w przeglądarce przez lokalny serwer HTTP.
Galeria ma filtry rodzaju i katalogu, lightbox zdjęć, odtwarzacze wideo oraz podgląd napisów.

## Struktura

```text
multimedia bielon/
├── index.html               — prosta galeria multimediów
├── README.md                 — ten opis
├── media-data.js             — dane galerii wygenerowane z manifestu
├── manifest.json             — pliki, rozmiary, SHA-256, źródła i metadane
├── zrodla.json               — hasła wyszukiwania i strony źródłowe
├── podglad-zdjec.jpg         — stykówka 23 zdjęć
├── zdjecia/
│   ├── BielonIMG/            — 9 zdjęć z zestawu źródłowego repozytorium 01
│   ├── web/                  — 14 zdjęć, grafik i plakatów z publicznych źródeł
│   └── plansze/              — plansza oryginalnych zdjęć R01–R04
└── wideo/
    ├── zrodlowe/             — BielonS001/S002: MP4 + transkrypcje SRT
    ├── rolki/                — 2 gotowe rolki 1080×1920 + napisy i okładki
    └── animacje-zdjec/       — animacja 2,5D oryginalnych zdjęć R01–R04
```

## Najważniejsze materiały

| Plik | Zawartość |
|---|---|
| `wideo/rolki/bielon-s001-rolka.mp4` | Rolka 1080×1920, 80,23 s, napisy, H.264 |
| `wideo/rolki/bielon-s002-rolka.mp4` | Rolka 1080×1920, 21,37 s, napisy, H.264 |
| `wideo/zrodlowe/bielon-s001.mp4` | Surowy materiał 720×1280, 81,76 s |
| `wideo/zrodlowe/bielon-s002.mp4` | Surowy materiał 720×1280, 22,29 s |
| `zdjecia/web/` | Zdjęcia i grafiki z Tapology, FightSport.pl, MMA.pl, Fansportu, SportoweFakty, ETOTO i ZawodTyper |
| `zdjecia/plansze/oryginalne-zdjecia-referencyjne.jpg` | Plansza R01–R04, 4096×3200 |
| `wideo/animacje-zdjec/oryginalne-zdjecia-animacja.mp4` | Animacja oryginalnych zdjęć, 2048×1600, 12 s |

Do rolek dołączono napisy `.srt` i stylowane `.ass`, a także okładki. Nazwy zostały
uporządkowane; pierwotne ścieżki i adresy stron znajdują się w `manifest.json`.

## Pochodzenie i ograniczenia

- Scraping objął publiczne wyniki wyszukiwania obrazów oraz materiały wcześniej
  zgromadzone w repozytorium `adrianmikigo-cloud/01`. Nie logowano się do serwisów
  społecznościowych i nie omijano zabezpieczeń.
- Zdjęcia z katalogu `web` są miniaturami lub grafikami z publicznych artykułów,
  a nie licencjonowanymi oryginałami w pełnej rozdzielczości. Przy każdym pliku
  w manifeście zapisano stronę źródłową.
- Pierwotne pochodzenie dziewięciu plików `BielonIMG` nie jest potwierdzone.
  Pliki zachowano jako zestaw źródłowy z repozytorium 01.
- Tożsamość osób na pojedynczych miniaturach, autorstwo i prawa do publikacji
  wymagają weryfikacji przed dalszym wykorzystaniem. Dotyczy to zwłaszcza
  materiałów prasowych i plansz referencyjnych.
- Świadomie **nie skopiowano** syntetycznych arkuszy postaci ani animacji AI
  z repozytorium 01. Animacja w `wideo/animacje-zdjec/` wykorzystuje wyłącznie
  oryginalne zdjęcia R01–R04.
- W materiałach wideo i napisach występuje dosłowny język źródłowych wypowiedzi.
