# Biblioteka Audiobooków — dokumentacja dla redaktora

Player inspirowany [Audiobookshelf](https://github.com/advplyr/audiobookshelf) (statyczny, bez serwera).
Poniżej wyjaśniam, jak **samemu dokładać animacje okładek i napisy** — bez dotykania reszty kodu.

## Struktura

```text
audiobooki/
├── index.html      # strona (nagłówek, siatka, pasek odtwarzacza, przycisk CC)
├── style.css       # styl + gotowe animacje (sekcja na końcu pliku)
├── app.js          # dane książek + logika playera
├── covers/01..10.jpg   # okładki (wymagane: pole cover)
├── audio/01..10.mp3    # nagrania (wymagane: pole audio)
├── captions/01.vtt     # napisy (opcjonalne: pole captions)
└── README.md       # ten plik
```

## 1. Animacje okładek

W pliku **`app.js`**, w tablicy `BOOKS`, każdy wpis może dodać pole **`anim`**:

```js
{ id: "06", title: "Sklepy cynamonowe", ..., anim: "float" },
```

Dostępne animacje (zdefiniowane w `style.css`):

| Wartość | Efekt |
|---|---|
| `float` | okładka unosi się w delikatnym dryfie |
| `glow` | wokół okładki pulsuje fioletowa poświata |
| `kenburns` | powolne przybliżenie kadru (efekt „żywej" okładki) |
| `shine` | po okładce przesuwa się błysk światła |
| *brak pola / `""`* | statyczna okładka (domyślnie) |

Przykład — dwie animacje naraz nie są potrzebne, wystarczy jedna wartość.

### Własna animacja

1. W `style.css` dopisz regułę dla klasy `.anim-moja`:

```css
.anim-moja img { animation: moja 3s linear infinite; }
@keyframes moja {
  0%   { filter: hue-rotate(0deg); }
  100% { filter: hue-rotate(360deg); }
}
```

2. W `app.js` ustaw `anim: "moja"` przy wybranej książce.

## 2. Napisy (napisy do odtwarzacza)

Napisy to osobne pliki **WebVTT** (`captions/*.vtt`) wskazane w danych książki.

### Dodanie napisów do książki

1. Utwórz plik `audiobooki/captions/NN.vtt` (numer jak dla okładki/nagrania),
2. W `app.js` dopisz do wpisu książki pole **`captions`**:

```js
{ id: "02", title: "Quo Vadis", ..., captions: "captions/02.vtt" },
```

Gotowe — w pasku odtwarzacza pojawi się przycisk **CC** (skrót klawiszowy **C**),
a tekst będzie pod paskiem nad odtwarzaczem.

Przykład już jest w repo: **`captions/01.vtt`** (Pan Tadeusz) — otwórz go jako wzorzec.

### Szablon pliku VTT

```text
WEBVTT

00:00:00.500 --> 00:00:04.000
Pierwsza kwestia do czytania.

00:00:04.200 --> 00:00:08.000
Druga kwestia — pamiętaj o pustej linii między napisami.
```

Wskazówki:

- format czasu `gg:mm:ss.mss` (godzina opcjonalna, wystarczy `mm:ss.mss`),
- między kwestiami zawsze pusta linia,
- dopasuj czasy do nagrania (realne długości: `01` ≈ 29 s, `02` ≈ 24 s, `03` ≈ 23 s,
  `04` ≈ 23 s, `05` ≈ 21 s, `06` ≈ 25 s, `07` ≈ 22 s, `08` ≈ 21,5 s, `09` ≈ 21 s, `10` ≈ 22 s),
- serwer musi podawać `.vtt` jako `text/vtt` (GitHub Pages i `python3 -m http.server` robią to poprawnie).

## 3. Publikacja zmian

```bash
python3 portfolio/build.py   # odświeżenie indeksu portfolio
git add audiobooki
git commit -m "Audiobooki: nowe animacje/napisy"
git push origin main         # po merge — workflow Pages opublikuje zmiany
```

## Skróty klawiszowe playera

| Klawisz | Działanie |
|---|---|
| Spacja | odtwarzanie / pauza |
| ← / → | cofnij 10 s / do przodu 30 s |
| C | włącz/wyłącz napisy (jeśli książka ma plik `.vtt`) |
| M | wycisz |
