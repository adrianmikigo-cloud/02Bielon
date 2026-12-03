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

- 24 scenerie z miniaturem i opisami,
- 28 ruchów i póz z sekwencją do ośmiu beatów,
- 21 efektów oraz 12 ustawień kamery,
- 12 strojów i dodatków z aktywnym identity lock,
- 58 edytowalnych koncepcji z promptami i ulubionymi,
- 9 szablonów intro/promo,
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
