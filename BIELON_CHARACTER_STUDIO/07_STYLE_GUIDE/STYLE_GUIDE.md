# BIELON UNIVERSE — Character Style Guide

## 1. Kanon postaci

**Nazwa główna:** LUKAS BIELON  
**Nazwa alternatywna:** BIELON MMA  
**Hasło:** EKSKLUZYWNY PATUS

Źródłem tożsamości jest dziewięć fotografii:

- `multimedia bielon/zdjecia/BielonIMG/1.jpg`
- `multimedia bielon/zdjecia/BielonIMG/2.jpg`
- `multimedia bielon/zdjecia/BielonIMG/3.jpg`
- `multimedia bielon/zdjecia/BielonIMG/4.jpg`
- `multimedia bielon/zdjecia/BielonIMG/5.jpg`
- `multimedia bielon/zdjecia/BielonIMG/6.jpg`
- `multimedia bielon/zdjecia/BielonIMG/7.jpg`
- `multimedia bielon/zdjecia/BielonIMG/8.jpg`
- `multimedia bielon/zdjecia/BielonIMG/9.jpg`

Kanoniczny model:
`01_CHARACTER_SHEET/01_front_full_body_everyday.png`

Każde kolejne ujęcie musi używać modelu kanonicznego oraz fotografii jako
referencji. Nie wolno zastępować Łukasza genericznym mężczyzną, wyszczuplać go,
odmładzać ani zmieniać fryzury, zarostu, tatuaży lub proporcji.

## 2. Kierunek artystyczny

Oryginalny, profesjonalny serial animowany dla dorosłych:

- ekspresyjna mimika i czytelny język sylwetki znane z sitcomów animowanych,
- lekko futurystyczne akcenty graficzne i scenografia,
- ciepły, komediowy charakter bez kopiowania istniejących postaci,
- wyraźny kontur, kontrolowane деформаacje wyłącznie w mimice i kluczowych pozach,
- naturalna anatomia dłoni, stóp, stawów i uzębienia,
- bez realistycznego renderu skóry i bez efektu plástico/3D.

Nie kopiować bohaterów, kadrowania, strojów, scen ani znaków The Simpsons,
Futurama lub innych istniejących produkcji.

## 3. Paleta identyfikacyjna

| Rola | Kolor | HEX |
|---|---|---|
| Bielon Red | czerwień energii i akcentów | `#E5322D` |
| Midnight Ink | kontur i ciemne ubrania | `#17171C` |
| Warm White | światło i sneakersy | `#F5F0E8` |
| Future Cyan | technologia i TikTok Live | `#20C9D4` |
| Championship Gold | zwycięstwo i detale premium | `#F5B942` |
| Studio Gray | neutralne tło modeli | `#B9B5AE` |

Kolory skóry, włosów, zarostu i tatuaży pochodzą z referencji oraz modelu
kanonicznego. Nie stosować żółtej skóry ani zmieniać kolorystyki między ujęciami.

## 4. Ubiory

1. **Everyday:** czarny T-shirt z małym czerwono-białym LB, grafitowe joggery,
   biało-czerwone sneakersy, czarny wristband.
2. **MMA:** czerwono-czarne spodenki bojowe bez marek, rękawice, ochraniacz,
   stabilny wrestling/boxing footwork; bez krwi i kontuzji.
3. **Training:** ciemny bezrękawnik, legginsy lub szorty, bandaże, butelka wody.
4. **Party:** bordowa/czarna koszula, złoty łańcuch z LB, eleganckie spodnie.
5. **Future:** grafitowy kombinezon z cyanowymi liniami, czerwony akcent LB.
6. **Elegant:** dobrze skrojony czarny garnitur, ciemny T-shirt, czerwona poszetka.

## 5. Osobowość w ruchu

Pozytywny showman i człowiek od zadań specjalnych: spontaniczny, towarzyski,
energiczny, odważny i autoironiczny. Ruch jest szeroki, czytelny i rytmiczny.
Bohater nigdy nie jest przedstawiany jako agresywny przestępca ani przedmiot
wyśmiewania. W scenach sportowych jest zdyscyplinowany; w charytatywnych —
serdeczny, spokojny i uważny.

## 6. Zasady Google Flow

- Jedno ujęcie = jeden osobny plik.
- Nie doklejać podpisów, logo ani ramek do plików referencyjnych.
- Zachować twarz, fryzurę, zarost, tatuaże, proporcje i kostium.
- Mimika: ten sam kadr head-and-shoulders i neutralne tło.
- Pozy: cała sylwetka, bez ucinania stóp i dłoni.
- Storyboard: trzy osobne pliki — start, środek, koniec ruchu.
- Sceny charytatywne są fikcyjnymi projektami, nie dokumentacją prawdziwych
  wydarzeń ani deklaracją współpracy z realnymi organizacjami.
- Obrazy referencyjne nie zawierają tekstu; typografię dodaje się w postprodukcji.

## 7. Struktura

- `01_CHARACTER_SHEET` — widoki i sylwetka.
- `02_FACE_EXPRESSIONS` — 16 mimik.
- `03_BODY_POSES` — 20 poz.
- `04_ACTION_SEQUENCES` — fazy ruchu.
- `05_ENVIRONMENTS` — MMA, TikTok, luksus, przygoda, charytatywność.
- `06_GOOGLE_FLOW_REFERENCES` — 18 ujęć produkcyjnych.
- `07_STYLE_GUIDE` — kanon, paleta i plan assetów.
- `08_PREVIEW` — plansze zbiorcze i przeglądarka projektu.
- `08_PREVIEW/studio-assets/cutouts` — techniczne cutouty do lokalnego
  animatyku. Nie są osobnymi pozycjami portfolio ani zamiennikami plików Flow.
- `studio.html`, `studio-data.js` — interaktywne studio scen i promptów.

## 8. Studio kreatywne i identity lock

Kreator używa kanonicznego modelu i dziewięciu fotografii jako pakietu
referencyjnego. Zmiana sceny, ruchu, kamery lub ubioru nie może zmieniać
tożsamości. Lokalny renderer jest animatikiem kompozycyjnym — nie zastępuje
finalnego renderu AI i nie może tworzyć zastępczej, generycznej postaci.

Każdy prompt zawiera identity lock, opis sceny, sekwencję ruchu, zasady mimiki
i anatomii, garderobę, kamerę, światło, efekty, czas, format oraz negative prompt.
Sceny charytatywne są zawsze oznaczane jako fikcyjne.

## 9. Status produkcji

Limit generatora wynosi 10 obrazów AI na turę. Assety są dlatego produkowane
w partiach. Plik `generation_plan.json` zawiera pełną listę, prompty i statusy.
Nie należy traktować niewygenerowanych pozycji jako ukończonych.
