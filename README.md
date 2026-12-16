# Portfolio Bielon — 02Bielon

Proste, statyczne portfolio multimediów i katalogów Łukasza „Lukasa” Bielona.
Bez frameworka i bez kroku budowania po stronie przeglądarki.

## Wersja online — GitHub Pages

| Strona | Bezpośredni link |
|---|---|
| Portfolio | <https://adrianmikigo-cloud.github.io/02Bielon/> |
| Wszystkie multimedia | <https://adrianmikigo-cloud.github.io/02Bielon/#multimedia> |
| Galeria multimediów | <https://adrianmikigo-cloud.github.io/02Bielon/multimedia%20bielon/> |
| Bielon Character Studio | <https://adrianmikigo-cloud.github.io/02Bielon/BIELON_CHARACTER_STUDIO/> |
| Katalog plików | <https://adrianmikigo-cloud.github.io/02Bielon/portfolio/katalog.html> |
| Odtwarzacz audiobooków | <https://adrianmikigo-cloud.github.io/02Bielon/audiobooki/> |
| Audiobookshelf Demo (replika UI) | <https://adrianmikigo-cloud.github.io/02Bielon/audiobookshelf-demo/> |
| Repozytorium GitHub | <https://github.com/adrianmikigo-cloud/02Bielon> |

Nowe multimedia są dodawane do sekcji **Wszystkie multimedia** i ładowane
w kolejnych partiach. Po dodaniu plików należy uruchomić
`python3 portfolio/build.py`, zacommitować zmiany i wypchnąć je do `main`.
Workflow publikuje całą zapisaną zawartość projektu — strony, multimedia,
character studio, dokumenty i skille — a nie tylko wybrane katalogi.
Z publikacji wyłączone są jedynie techniczne katalogi Gita, CI i agentów.

Workflow `.github/workflows/pages.yml` publikuje stronę po każdej zmianie w `main`.
Przygotowuje statyczny artefakt i rozwiązuje symlinki skilli, dzięki czemu także
te pliki są dostępne bezpośrednio na GitHub Pages. Linki w portfolio są względne,
więc działają zarówno lokalnie, jak i pod adresem
`https://<użytkownik>.github.io/<repozytorium>/`.

## Najważniejsze strony

| Strona | Adres lokalny | Zawartość |
|---|---|---|
| Portfolio | `index.html` | Kolekcje, lista wszystkich katalogów i wykryte strony WWW |
| Multimedia | `multimedia bielon/index.html` | Galeria 26 obrazów, 5 filmów i 6 plików napisów z filtrami oraz lightboxem |
| Odtwarzacz audiobooków | `audiobooki/index.html` | Player 10 polskich klasyków: okładki, lektor, pasek odtwarzacza, zapis postępu; animacje okładek i napisy `.vtt` dodasz sam — patrz `audiobooki/README.md` |
| Podgląd katalogu | `portfolio/katalog.html?sciezka=…` | Podkatalogi, pliki, podgląd zdjęć/wideo i plików tekstowych |

Katalog z własnym `index.html` jest traktowany jako **strona internetowa** i otwiera się
bezpośrednio. Katalogi multimediów otwierają galerię z odpowiednim filtrem, a pozostałe
foldery mają własny podgląd w `portfolio/katalog.html`.

## Uruchomienie

```bash
python3 -m http.server 8080 --bind 0.0.0.0
```

Następnie otwórz:

- <http://localhost:8080/> — portfolio,
- <http://localhost:8080/multimedia%20bielon/> — galeria multimediów,
- <http://localhost:8080/portfolio/katalog.html?sciezka=skills> — przykład podglądu katalogu.

## Aktualizacja katalogu portfolio

Po dodaniu, usunięciu lub zmianie nazwy katalogów uruchom:

```bash
python3 portfolio/build.py
```

Generator korzysta wyłącznie ze standardowej biblioteki Pythona i aktualizuje:

- `portfolio/data.js` — indeks katalogów i plików,
- `multimedia bielon/media-data.js` — dane galerii na podstawie `manifest.json`.

Z indeksu portfolio wyłączone są katalogi techniczne `.git`, `.agents`, `.claude`,
`assets`, `portfolio` oraz `node_modules`. Ukryte pliki i katalogi również są pomijane.

## Struktura

```text
.
├── index.html                  # strona główna portfolio
├── assets/                     # wspólne CSS i JavaScript
├── multimedia bielon/          # multimedia + samodzielna galeria
├── BIELON_CHARACTER_STUDIO/    # biblioteka postaci + studio kreatywne
│   ├── studio.html             # scenerie, ruch, efekty, kamera, prompty
│   ├── studio-data.js          # 30 scenerii, 80 koncepcji, moda i presety
│   └── 07_STYLE_GUIDE/         # kanon postaci i integracja API
├── portfolio/
│   ├── build.py                # generator indeksu
│   ├── data.js                 # wygenerowane dane katalogów
│   └── katalog.html            # uniwersalny podgląd katalogu
├── skills/                     # skille i dodatki
└── skills-lock.json
```
