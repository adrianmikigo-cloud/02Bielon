# REKOS Studio

Oddzielna statyczna strona z filmowymi przejściami tła i panelem „Układy”. Panel pozwala wybrać jedną z 10 kompozycji i 10 lokalnych czcionek oraz włączać i wyłączać każdą z sześciu sekcji; ustawienia są zapisywane tylko w localStorage przeglądarki. Przycisk przywraca ustawienia domyślne. Przejścia respektują systemowe ograniczenie ruchu.

`index.html` zawiera treść, `style.css` wygląd, `app.js` interakcje, `fonts.css` i `fonts/` lokalne fonty (licencje OFL w katalogu). Zdjęcia tła to ilustracyjne fotografie Pexels: Digital Buggu (368755, 368754), Diana (37341468) i Magda Ehlers (15066939), nie są to realizacje REKOS. Jeśli Pexels jest niedostępny, wyświetlane są lokalne miniatury zdjęć Diana i Digital Buggu; mają one niższą rozdzielczość. Linki do źródeł i materiały firmy wymieniono w stopce. Warunki: https://www.pexels.com/license/ . Potwierdź prawa do zdjęć firmy oraz aktualność danych przed komercyjną publikacją.

Pliki są statyczne i publikowane razem z resztą repozytorium przez istniejący workflow GitHub Pages. Do lokalnego uruchomienia z katalogu głównego: `python3 -m http.server 8000`, następnie `/rekos-studio/`.
