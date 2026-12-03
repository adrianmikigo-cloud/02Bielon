# BIELON CHARACTER STUDIO

Biblioteka produkcyjna oryginalnej animowanej postaci **Lukas Bielon —
Ekskluzywny Patus**, przygotowywana z dziewięciu fotografii `BielonIMG`.

## Publiczny adres

<https://adrianmikigo-cloud.github.io/02Bielon/BIELON_CHARACTER_STUDIO/>

Strona jest publikowana razem z portfolio przez workflow GitHub Pages.
Każde nowe ujęcie dodane do katalogów character studio jest również wpisywane
do sekcji **Wszystkie multimedia** na stronie głównej portfolio.

## Studio kreatywne

Adres: <https://adrianmikigo-cloud.github.io/02Bielon/BIELON_CHARACTER_STUDIO/studio.html>

Działające moduły:

- 30 scenerii z miniaturami, opisami i wyborem,
- 28 ruchów i póz z sekwencją do ośmiu beatów,
- 27 efektów oraz 15 ustawień kamery,
- 28 strojów i dodatków z aktywnym identity lock, w tym kolekcja mody Sport Luxe, Techwear, Smart Casual i Gala Tuxedo,
- 80 edytowalnych koncepcji z promptami i ulubionymi,
- 12 gotowych stylizacji i 10 materiałów promo: plakaty, tapety i lookbook,
- 15 szablonów intro/promo, w tym tapety i plakaty,
- generatory promptów dla Google Flow, Kling, Runway, Veo, Seedance,
  Leonardo AI, Krea AI i modelu uniwersalnego,
- własny CUSTOM SCENE GENERATOR, RANDOM SCENE i RANDOM PROMPT,
- lokalny animatic na kanonicznych cutoutach z odtwarzaniem,
- eksport klatki PNG i animatyku WebM,
- historia, zapisane projekty, ulubione, import/eksport JSON i prompt TXT,
- opcjonalny endpoint zewnętrznego AI opisany w `07_STYLE_GUIDE/API_INTEGRATION.md`.

Bez API przycisk **GENERUJ PROJEKT** tworzy prompt, konfigurację, animatic
i wpis historii. Nie udaje finalnego renderu AI. Finalny obraz lub wideo
wymaga skonfigurowanego backendu/modelu zewnętrznego.

## Moda i materiały promocyjne

Kolekcja ubrań liczy 28 pozycji: sportowe i athleisure (Sport Luxe,
Athleisure Premium, Velour Tracksuit, dres treningowy), eleganckie
(Smart Casual, Modern Heritage, Monochrome Suit, Gala Tuxedo, golf),
streetwear i nowoczesność (Techwear, Future, Denim Street, Satin Bomber)
oraz casual, resort i dodatki. Dwanaście gotowych stylizacji wczytuje
jednocześnie strój, scenerię, kamerę i efekty.

Materiały promo w `08_PREVIEW/promo/`:

- 2 tapety — desktop 1376×768 i mobile 768×1376,
- 4 plakaty 848×1372 z typografią w osobnym pasie pod ilustracją,
- 4 sesje lookbooka 928×1152.

Plakaty składane są skryptem `08_PREVIEW/promo/build_posters.py`. Miniaturki
interfejsu leżą w `08_PREVIEW/studio-assets/promo-thumbs/` i nie są osobnymi
pozycjami portfolio. Pełny opis: `07_STYLE_GUIDE/FASHION_AND_PROMO.md`.

Dane projektów są przechowywane lokalnie w przeglądarce. Klucz API nie jest
zapisywany w repozytorium ani eksporcie; pozostaje wyłącznie w sesji karty.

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
