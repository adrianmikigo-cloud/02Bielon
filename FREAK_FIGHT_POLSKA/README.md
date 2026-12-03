# POLISH FREAK FIGHT LEGENDS

Portal encyklopedyczno-rozrywkowy poświęcony **30 postaciom polskiego świata freak fightów**:
pseudonimy, autorskie humorystyczne opisy, federacje, wyszukiwarka, filtry, losowanie
zawodnika i galerie zdjęć z zapisanymi źródłami.

Adres publiczny: <https://adrianmikigo-cloud.github.io/02Bielon/FREAK_FIGHT_POLSKA/>

## Funkcje

- baza dokładnie **30 postaci** z podanej listy,
- wyszukiwanie po nazwisku, pseudonimie i tytule (bez wrażliwości na polskie znaki),
- filtr po federacji, sortowanie po popularności, nazwisku i pseudonimie,
- losowanie zawodnika, licznik wyników, komunikat o braku wyników,
- karta z głównym zdjęciem, pseudonimem, tytułem, opisem i federacjami,
- do 10 kadrów na osobę, w tym osobna partia zbliżeń twarzy i mimiki,
- podgląd galerii: duże zdjęcie, miniatury, strzałki, klawiatura, ESC, swipe na telefonie,
- obsługa brakujących i zduplikowanych zdjęć (czytelny placeholder, bez udawania pliku),
- lazy loading, responsywna siatka, ciemny motyw z czerwono-pomarańczowymi akcentami.

## Struktura

```
FREAK_FIGHT_POLSKA/
├── index.html
├── README.md
├── assets/
│   ├── css/style.css
│   ├── js/app.js
│   └── zawodnicy/<id>/01_media.jpg … 05_*.jpg
├── data/
│   ├── fighters.json
│   ├── image_sources.json
│   ├── faces_sources.json
│   └── download_report.json
└── tools/
    ├── build_data.py
    └── quality_check.py
```

Nazwy katalogów odpowiadają identyfikatorom: `najman`, `ferrari`, `don-kasjo`, `boxdel`,
`polak`, `wiewior`, `natan`, `denis-zalecki`, `dawid-zalecki`, `aroy`, `linkimaster`,
`fagata`, `lexy`, `zusje`, `lil-masti`, `bonus`, `popek`, `muran`, `magical`, `rafonix`,
`xayoo`, `bandura`, `tromba`, `gimper`, `mini-majk`, `kubanczyk`, `don-diego`, `wampir`,
`daro-lew`, `alanik`.

## Zdjęcia — metodologia i ograniczenia

Zdjęcia pozyskano z **publicznych wyników wyszukiwania obrazów** w dwóch turach:
portret/gala (5 plików) oraz zbliżenia twarzy i mimiki (5 plików). Każdy plik ma zapisany
adres strony źródłowej w `data/image_sources.json`; adresy dodatkowej tury znajdują się
w `data/faces_sources.json`.

- `downloaded: true` — plik faktycznie znajduje się w repozytorium (300),
- `available: false` — kadr zbiorowy, kolaż, grafika z podpisami lub osoba
  niepotwierdzona; slot pozostaje **do uzupełnienia** (119 z 300),
- `verified: true` — źródłem jest profil zawodnika (FAME, FameLive, Tapology, Wikipedia/Commons),
- `verified: false` — materiał poglądowy z artykułu lub galerii gali; tożsamość i prawa
  wymagają ręcznego potwierdzenia,
- duplikaty wykrywane są przez SHA-256 oraz perceptual hash (dHash, Hamming ≤ 3),
- brak weryfikacji nie jest ukrywany — karta i podgląd pokazują odpowiedni status,
- galeria w portalu pokazuje wyłącznie użyteczne kadry (181 zdjęć), a liczbę
  pominiętych slotów podaje w podglądzie i w raporcie,
- 8 postaci ma mniej niż 5 użytecznych kadrów; pełna lista w
  `data/download_report.json` (`fightersNeedingImages`).

**Prawa autorskie:** pliki nie są własnością projektu. Portal używa ich poglądowo i podaje
link do źródła. Przed publikacją komercyjną wymagana jest zgoda wydawcy lub zamiana na
materiał objęty wolną licencją. Zgłoszenia korekt i usunięć: zgłoszenie (issue) w repozytorium.

## Odtworzenie bazy

```bash
python3 FREAK_FIGHT_POLSKA/tools/build_data.py     # wymaga Pillow i katalogu image-search/
python3 FREAK_FIGHT_POLSKA/tools/quality_check.py  # raport i kod wyjścia
```

`build_data.py` nie pobiera zdjęć z sieci — przetwarza pliki wcześniej zapisane przez
wyszukiwarkę obrazów i przypisuje im rzeczywiste adresy źródłowe z mapy w skrypcie.

## Zastrzeżenia

- Projekt fanowski, nieoficjalny; nie reprezentuje żadnej federacji ani zawodnika.
- Opisy są autorską satyrą publicznego wizerunku (konferencje, wejścia, show), bez
  twierdzeń o zdarzeniach prywatnych i bez niepotwierdzonych zarzutów.
- Sceny i wydarzenia opisane w tekstach nie dokumentują rzeczywistych osiągnięć.
