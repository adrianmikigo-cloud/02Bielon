# BIELON CHARACTER STUDIO

Biblioteka produkcyjna oryginalnej animowanej postaci **Lukas Bielon —
Ekskluzywny Patus**, przygotowywana z dziewięciu fotografii `BielonIMG`.

## Publiczny adres

<https://adrianmikigo-cloud.github.io/02Bielon/BIELON_CHARACTER_STUDIO/>

Strona jest publikowana razem z portfolio przez workflow GitHub Pages.
Każde nowe ujęcie dodane do katalogów character studio jest również wpisywane
do sekcji **Wszystkie multimedia** na stronie głównej portfolio.

## Gotowe w pierwszych partiach

- 9 widoków postaci w `01_CHARACTER_SHEET`,
- 11 mimik w `02_FACE_EXPRESSIONS`,
- publiczna galeria `index.html`,
- style guide: `07_STYLE_GUIDE/STYLE_GUIDE.md`,
- plan wszystkich assetów: `07_STYLE_GUIDE/generation_plan.json`,
- dane galerii: `media-data.js`.

## Aktualizacja po nowej partii

1. Zapisz nowe obrazy w odpowiednim katalogu.
2. Oznacz asset jako `done` w `07_STYLE_GUIDE/generation_plan.json`.
3. Uruchom z katalogu głównego:

   ```bash
   python3 portfolio/build.py
   ```

4. Zacommituj obrazy, `media-data.js` oraz `portfolio/data.js`.
5. Wypchnij zmianę do `main` — GitHub Actions od razu opublikuje nową wersję.

Nie zastępować brakujących assetów jednym zbiorczym obrazem. Plansze zbiorcze
należą wyłącznie do `08_PREVIEW`; pliki robocze dla Google Flow pozostają
osobnymi ujęciami.

## Ważne

Sceny z kategorii charytatywnej, luksusowej i futurystycznej są fikcyjnymi
projektami animowanymi. Nie dokumentują prawdziwych wydarzeń, sponsorów,
organizacji ani osiągnięć Łukasza Bielona.
