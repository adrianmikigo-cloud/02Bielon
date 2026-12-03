# Integracja zewnętrznego generatora AI

Studio działa lokalnie bez klucza API: buduje prompt, spina referencje,
renderuje animatic, zapisuje projekty oraz eksportuje PNG, WebM, JSON i TXT.
Finalne generowanie obrazu lub wideo AI wymaga osobnego modelu.

## Bezpieczeństwo

- Nie umieszczaj kluczy dostawców w `studio.js`, `studio-data.js` ani w repozytorium.
- W produkcji użyj własnego backendu, który przechowuje klucz po stronie serwera.
- Endpoint musi obsługiwać HTTPS i CORS dla domeny GitHub Pages.
- Klucz wpisany w panelu studia jest wysyłany jako `Authorization: Bearer …`
  tylko do wskazanego endpointu i jest pamiętany wyłącznie w `sessionStorage`.
- Endpoint jest zapisywany lokalnie; konfiguracja i eksport projektu nie zawierają klucza.

## Żądanie

Studio wysyła `POST` z `Content-Type: application/json`:

```json
{
  "prompt": "Pełny prompt produkcyjny z IDENTITY LOCK",
  "negative_prompt": "Ograniczenia deformacji i zmiany tożsamości",
  "references": [
    "https://adrianmikigo-cloud.github.io/02Bielon/BIELON_CHARACTER_STUDIO/01_CHARACTER_SHEET/01_front_full_body_everyday.png",
    "https://adrianmikigo-cloud.github.io/02Bielon/multimedia%20bielon/zdjecia/BielonIMG/1.jpg"
  ],
  "config": {
    "name": "Nowa scena Bielona",
    "sceneId": "mma-studio",
    "reference": "01_CHARACTER_SHEET/01_front_full_body_everyday.png",
    "model": "google-flow",
    "ratio": "16:9",
    "duration": 6,
    "custom": "Własny opis",
    "motions": ["talk-camera"],
    "effects": ["particles"],
    "camera": "medium",
    "outfit": "everyday",
    "conceptId": null
  }
}
```

Tablica `references` zawiera model kanoniczny oraz wszystkie dziewięć zdjęć.
Backend powinien pobrać te pliki i przekazać je do wybranego modelu jako
referencje postaci. Nie wolno zastępować ich samym opisem tekstowym.

## Odpowiedź

Zalecany format:

```json
{
  "id": "job-123",
  "status": "completed",
  "url": "https://cdn.example.com/result.mp4"
}
```

Studio rozpoznaje także:

- `{ "image": "https://…/result.png" }`,
- `{ "video": "https://…/result.mp4" }`,
- `{ "output": "https://…/result" }`,
- `{ "data": [{ "url": "https://…/result.png" }] }`.

Dla zadań asynchronicznych backend powinien odpytywać dostawcę po swojej
stronie i zwrócić gotowy URL dopiero po zakończeniu pracy. Nie należy zwracać
klucza API ani prywatnych danych w odpowiedzi.

## Minimalny przepływ backendu

1. Zweryfikuj origin, użytkownika, limit żądań i rozmiar żądania.
2. Pobierz prompt, negative prompt oraz listę referencji.
3. Pobierz referencje wyłącznie z dozwolonych hostów.
4. Wywołaj API wybranego dostawcy z kluczem zapisanym w sekrecie serwera.
5. Zwróć publiczny lub podpisany URL wyniku.
6. Dodaj moderację, logi błędów i politykę retencji zgodną z dostawcą.

Nazwy modeli w generatorze określają format i strukturę promptu. Nie oznaczają
automatycznie aktywnej integracji z danym dostawcą.