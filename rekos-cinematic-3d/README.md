# REKOS Cinematic

Niezależna wersja strony REKOS: osiem kompozycji i palet, personalizacja zapisywana lokalnie, galeria, animacje GSAP i opcjonalna scena Three.js. Przy ograniczeniu ruchu obowiązują preferencje systemowe. Formularz otwiera program pocztowy, nie wysyła wiadomości przez serwer.

## Uruchomienie i testy

W katalogu `rekos-cinematic-3d`: `npm ci`, `npm test`, `npm run build`, `npm run dev`. Aplikacja wymaga Node.js 22. Do przeglądu lokalnego użyj ścieżki `/02Bielon/rekos-cinematic-3d/`. Testy Node sprawdzają strukturę, konfiguracje i dostępność lokalnych obrazów; interakcje warto również sprawdzić w przeglądarce, w tym przy wyłączonym ruchu i WebGL.

## Edycja

Dane kontaktowe, listy motywów, układów i usług: `src/content.ts`. Treść sekcji i interakcje: `src/main.ts`; wygląd: `src/style.css`; scena: `src/scene.ts`. Lokalne zdjęcia i logo znajdują się w `../rekos-assets/`, a źródła zdjęć w `../rekos-assets/CREDITS.md` i na stronie. Zewnętrzne zdjęcia Pexels mają lokalny fallback. Przed publikacją zweryfikuj aktualność danych, cen oraz uprawnienia do materiałów.

## Publikacja

Workflow `.github/workflows/pages.yml` instaluje zależności, uruchamia testy i buduje Vite, a następnie umieszcza wynik `dist` w `rekos-cinematic-3d/` artefaktu Pages, zachowując pozostałe strony. Base ustawiony w `vite.config.js` odpowiada adresowi projektu GitHub Pages; przy zmianie repozytorium lub hostingu trzeba go dostosować. Wdrożenie wymaga uprawnień GitHub Pages i zatwierdzenia zmian w gałęzi publikacyjnej.
