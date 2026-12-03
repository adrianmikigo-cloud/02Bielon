#!/usr/bin/env python3
"""Buduje bazę i galerię portalu POLISH FREAK FIGHT LEGENDS.

- kopiuje pobrane zdjęcia do assets/zawodnicy/<slug>/,
- liczy SHA-256 i dHash (wykrywanie duplikatów),
- klasyfikuje kategorię zdjęcia i status weryfikacji,
- zapisuje fighters.json, image_sources.json i download_report.json.

Nie wymyśla adresów źródłowych: każdy URL pochodzi z rzeczywistego wyniku
wyszukiwania obrazów zapisanego podczas pracy nad projektem.
"""
from __future__ import annotations

import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]          # FREAK_FIGHT_POLSKA/
REPO = ROOT.parent
STAGING = REPO / "image-search"
FACES = STAGING / "faces"
FACES_SOURCES = json.loads((ROOT / "data" / "faces_sources.json").read_text()) if (ROOT / "data" / "faces_sources.json").exists() else {}
OUT_IMG = ROOT / "assets" / "zawodnicy"
DATA = ROOT / "data"

VERIFIED_DOMAINS = {
    "famemma.com", "famelive.pl", "www.tapology.com", "tapology.com",
    "pl.wikipedia.org", "commons.wikimedia.org",
}
PROFILE_HINTS = ("/zawodnicy/", "/fightcenter/fighters/", "wikipedia.org/wiki/", "commons.wikimedia.org")


def ascii_slug(value: str) -> str:
    table = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")
    return value.translate(table)


FIGHTERS = [
    {
        "id": "najman", "name": "Marcin Najman", "nickname": "Cesarz / El Testosteron",
        "title": "Cesarz freak fightowej konferencji",
        "description": "Zanim wybrzmi pierwszy dzwonek, Marcin zdąży ogłosić koniec kariery, powrót i jeszcze jedną walkę. Mikrofon traktuje jak pas mistrzowski, a konferencje prasowe jak własny program telewizyjny. W klatce bywa różnie, ale w show nie ma sobie równych.",
        "federations": ["FAME MMA", "Clout MMA"], "popularity": 98, "prefix": "marcin-najman",
        "sources": [
            "https://pl.wikipedia.org/wiki/Marcin_Najman",
            "https://zawodtyper.pl/kim-jest-marcin-najman/",
            "https://www.tapology.com/fightcenter/fighters/7636-marcin-najman-el-testosteron",
        ],
    },
    {
        "id": "ferrari", "name": "Amadeusz Roślik", "nickname": "Ferrari",
        "title": "Włoski silnik polskiego freak fightu",
        "description": "Ferrari wjeżdża na konferencję z miną człowieka, który właśnie wygrał wyścig o uwagę. Gestykulacja, złote dodatki i pewność siebie są tu równie ważne jak prawy prosty. Gdy silnik pracuje, klatka zamienia się w teatr jednego aktora.",
        "federations": ["FAME MMA", "High League"], "popularity": 92, "prefix": "amadeusz-ferrari",
        "sources": [
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
            "https://famemma.com/walka/amadeusz-roslik-ferrari-vs-kamil-laszczyk-szczurek-2/",
        ],
    },
    {
        "id": "don-kasjo", "name": "Kasjusz Życiński", "nickname": "Don Kasjo",
        "title": "Król medialnego zamieszania",
        "description": "Don Kasjo nie wchodzi na galę — on ją przejmuje. Stylizacje, okulary i konferencyjne monologi tworzą serial, w którym walka jest tylko jednym z odcinków. Nawet gdy przegrywa, wychodzi z klatki jak współproducent wydarzenia.",
        "federations": ["FAME MMA", "High League", "Prime Show MMA"], "popularity": 90, "prefix": "kasjusz-don-kasjo",
        "sources": [
            "https://pl.wikipedia.org/wiki/Kasjusz_%C5%BByci%C5%84ski",
            "https://www.tapology.com/fightcenter/fighters/217701-kasjusz-zycinski-don-kasjo",
            "https://www.sport.pl/inne/7,102005,27954360,don-kasjo-rusza-z-nowa-federacja-hitowe-freak-fighty-na-pierwszej.html",
        ],
    },
    {
        "id": "boxdel", "name": "Michał Baron", "nickname": "Boxdel",
        "title": "Włodarz, który wszedł do klatki",
        "description": "Boxdel potrafi jednego dnia ogłaszać kartę walk, a następnego samemu w niej stanąć. Jego największy pojedynek toczy się między biznesem a mikrofonem. Kiedy zakłada rękawice, cała federacja udaje, że nie patrzy nerwowo.",
        "federations": ["FAME MMA"], "popularity": 85, "prefix": "micha-boxdel",
        "sources": [
            "https://pl.wikipedia.org/wiki/Fame_MMA",
            "https://przegladsportowy.onet.pl/ofsajd/boxdel-wraca-do-fame-mma-nie-ma-mowy-o-sprzedazy-udzialow/xl3yj2j",
        ],
    },
    {
        "id": "polak", "name": "Adrian Polański", "nickname": "Polak",
        "title": "Człowiek wielkich zapowiedzi",
        "description": "Adrian mówi krótko, ale każdy jego komunikat brzmi jak odezwa z wiecu. Konferencyjne wymiany zdań wychodzą mu zwykle lepiej niż niektóre rundy. Za granicą jest Polakiem, w Polsce — instytucją konferencyjną.",
        "federations": ["FAME MMA", "Prime Show MMA"], "popularity": 80, "prefix": "adrian-polak",
        "sources": [
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
            "https://fighters.pl/artysta/adrian-polanski/188",
        ],
    },
    {
        "id": "wiewior", "name": "Maksymilian Wiewiórka", "nickname": "Wiewiór",
        "title": "Specjalista od wejść z przytupem",
        "description": "Wiewiór wchodzi do klatki jakby właśnie wygrał turniej — zresztą czasem naprawdę właśnie go wygrał. Skoczny, zaczepny i zawsze gotowy na dodatkową rundę show. Jego energia wystarczyłaby na zasilenie całej areny.",
        "federations": ["FAME MMA", "Prime Show MMA"], "popularity": 78, "prefix": "maksymilian-wiewi",
        "sources": [
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
            "https://famelive.pl/zawodnicy/maksymilian-wiewiorka",
        ],
    },
    {
        "id": "natan", "name": "Natan Marcoń", "nickname": "Bóg Estetyki",
        "title": "Bóg estetyki z twarzą do kamery",
        "description": "Natan podchodzi do walki jak do sesji zdjęciowej z konsekwencjami. Dba o kadr, światło i kąt, a przy okazji potrafi zaskoczyć w klatce. Jeśli istnieje nagroda za najlepiej oprawione wejście, on już ma ją w głowie.",
        "federations": ["FAME MMA", "Clout MMA"], "popularity": 84, "prefix": "natan-marco",
        "sources": [
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
            "https://sport.interia.pl/mma/news-zamieszanie-wokol-fame-mma-30-prezydent-miasta-nie-chce-tego,nId,22601967",
        ],
    },
    {
        "id": "denis-zalecki", "name": "Denis Załęcki", "nickname": "Bad Boy",
        "title": "Bad boy z sąsiedztwa",
        "description": "Denis to chodzący zapalnik konferencji — wystarczy jedno pytanie, by zrobiło się gorąco. Jego kariera to seria mocnych wejść i jeszcze mocniejszych reakcji. Klatka jest dla niego sceną, na której można wszystko powiedzieć bez mikrofonu.",
        "federations": ["FAME MMA", "Wotore"], "popularity": 88, "prefix": "denis-bad-boy",
        "sources": [
            "https://www.tapology.com/fightcenter/fighters/261983-denis-zalecki",
            "https://pl.wikipedia.org/wiki/Fame_MMA",
        ],
    },
    {
        "id": "dawid-zalecki", "name": "Dawid Załęcki", "nickname": "Crazy",
        "title": "Tata, który przyszedł po swoje",
        "description": "Dawid dołączył do freak fightów później niż większość rywali i zrobił to z miną człowieka, który nie ma nic do stracenia. Pierwszy nokaut w 28 sekund ustawił całą narrację. Rodzinne porachunki smakują podobno najlepiej na galach.",
        "federations": ["FAME MMA", "High League", "Clout MMA"], "popularity": 65, "prefix": "dawid-crazy",
        "sources": [
            "https://zawodtyper.pl/ojciec-denisa-zaleckiego-kim-jest-wiek-walka/",
            "https://famemma.com/walka/dawid-zalecki-crazy-vs-bartosz-szachta-szachta",
        ],
    },
    {
        "id": "aroy", "name": "Arkadiusz Tańcula", "nickname": "Aroy",
        "title": "Aktor, który gra fightera na serio",
        "description": "Aroy potrafi jednego dnia kręcić serial, a następnego wchodzić do klatki bez dublera. W konferencjach gra rolę człowieka spokojnego, dopóki ktoś nie wspomni o rewanżu. Publiczność czeka na jego kolejne sceny — zarówno w serialu, jak i w oktagonie.",
        "federations": ["FAME MMA", "Prime Show MMA"], "popularity": 70, "prefix": "arkadiusz-aroy",
        "sources": [
            "https://strefamma.pl/arkadiusz-tancula/",
            "https://famemma.com/zawodnicy/arkadiusz-tancula/",
        ],
    },
    {
        "id": "linkimaster", "name": "Marta Linkiewicz", "nickname": "Linkimaster",
        "title": "Królowa freak fightów",
        "description": "Marta weszła do świata walk z mikrofonem w ręku i szybko pokazała, że nie jest tu tylko ozdobą. Konferencje wygrywa wzrokiem, a walki — konsekwencją. Nawet gdy rywalki zmieniają się jak trendy, ona zostaje w tej samej lidze.",
        "federations": ["FAME MMA", "Clout MMA"], "popularity": 87, "prefix": "marta-linkimaster",
        "sources": [
            "https://zawodtyper.pl/marta-linkiewicz-fame-mma/",
            "https://mma.pl/kategoria/marta-linkiewicz/",
        ],
    },
    {
        "id": "fagata", "name": "Agata Fąk", "nickname": "Fagata",
        "title": "Księżniczka ringowego dramatu",
        "description": "Fagata potrafi zrobić wydarzenie z jednego spojrzenia w kamerę. Jej konferencyjne wymiany zdań mają własną publiczność, a wejścia — własny montaż. W klatce bywa różnie, ale w budowaniu napięcia jest mistrzynią.",
        "federations": ["High League"], "popularity": 72, "prefix": "agata-fagata",
        "sources": [
            "https://fightsport.pl/newsy/agata-fagata-fak-kolejna-gwiazda-high-league-debiut-juz-w-lutym",
            "https://silesion.pl/agata-fagata-fak-zawalczy-na-high-league-5-bilety-w-sprzedazy/",
        ],
    },
    {
        "id": "lexy", "name": "Lexy Chaplin", "nickname": "Lexy",
        "title": "Współwłaścicielka, która woli być w klatce",
        "description": "Lexy współtworzyła federację, a potem stwierdziła, że jednak lepiej czuje się po stronie rękawic. Jej kariera to podróż przez wszystkie najważniejsze organizacje freak fightowe. W konferencjach łączy uśmiech influencerki z chłodem bizneswoman.",
        "federations": ["High League", "Clout MMA", "FAME MMA"], "popularity": 82, "prefix": "lexy-chaplin",
        "sources": [
            "https://mma.info.pl/lexy-chaplin-wiek-wzrost-waga-kim-jest-fame-mma",
            "https://zawodtyper.pl/lexy-chaplin-wiek-walka-pochodzenie-instagram/",
        ],
    },
    {
        "id": "zusje", "name": "Kamila Smogulecka", "nickname": "Zusje",
        "title": "Holenderska zagadka z polskim akcentem",
        "description": "Zusje brzmi jak pseudonim z Amsterdamu, a bije jak zawodniczka z Polski. Jej walki i konferencje mają charakterystyczny, lekko ironiczny ton. Publiczność do dziś nie wie, czy bardziej lubi jej ciosy, czy komentarze.",
        "federations": ["FAME MMA", "High League", "Prime Show MMA"], "popularity": 74, "prefix": "kamila-zusje",
        "sources": [
            "https://www.tapology.com/fightcenter/fighters/258664-kamila-smogulecka-zusje",
            "https://4influ.pl/kim-jest-zusje-kamila-smogulecka-kontrowersyjna-influencerka-i-zawodniczka-mma-w-fame-mma-high-league-i-prime-show-mma/",
        ],
    },
    {
        "id": "lil-masti", "name": "Aniela Bogusz", "nickname": "Lil Masti",
        "title": "Pierwsza mistrzyni FAME MMA",
        "description": "Lil Masti zapisała się w historii federacji, zanim ktokolwiek zdążył wymyślić nazwę dla żeńskiej dywizji. W klatce jest szybka, w konferencjach — jeszcze szybsza. Kiedy mówi, że coś jest osobiste, lepiej wierzyć.",
        "federations": ["FAME MMA"], "popularity": 79, "prefix": "aniela-lil-masti",
        "sources": [
            "https://mma.pl/fame-mma-4-aniela-lil-masti-bogusz-szybko-pokonuje-marte-linkiewicz-i-zdobywa-msitrzowski-pas/",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "bonus", "name": "Piotr Witczak", "nickname": "Bonus BGC",
        "title": "Człowiek, który nie potrzebuje mikrofonu",
        "description": "Bonus ma głos, który przebija się przez halę bez nagłośnienia. Zaczynał, gdy freak fighty raczkowały, i do dziś opowiada o nich jak weteran. Jego największy wróg to nie rywal, a własny timing.",
        "federations": ["FAME MMA", "High League", "MMA-VIP"], "popularity": 83, "prefix": "piotr-bonus",
        "sources": [
            "https://www.sherdog.com/fighter/Piotr-Witczak-165457",
            "https://zawodtyper.pl/bonus-bgc-fame-mma/",
        ],
    },
    {
        "id": "popek", "name": "Paweł Mikołajuw", "nickname": "Popek Monster",
        "title": "Raper, który zamienił scenę na klatkę",
        "description": "Popek przyniósł do freak fightów ciężar prawdziwego sportu i jeszcze cięższy bas. W KSW i FAME walczył z ludźmi, których nazwiska brzmią jak lista płac. Dziś jest bardziej legendą opowieści niż zawodnikiem, ale legendą głośną.",
        "federations": ["FAME MMA", "KSW"], "popularity": 86, "prefix": "pawe-popek",
        "sources": [
            "https://www.tapology.com/fightcenter/fighters/15411-popek-rak",
            "https://mma.pl/oficjalnie-popek-w-fame-mma/",
        ],
    },
    {
        "id": "muran", "name": "Jacek Murański", "nickname": "Muran",
        "title": "Król face-to-face",
        "description": "Muran potrafi zrobić konferencję z samego stania naprzeciwko rywala. Jego miny mają więcej fanów niż niektóre walki na kartach gal. Kiedyś powiedział, że nie boi się nikogo — i do dziś nikt tego nie podważył publicznie.",
        "federations": ["FAME MMA", "High League", "Clout MMA"], "popularity": 81, "prefix": "jacek-muran",
        "sources": [
            "https://mma.pl/pierwsze-takie-face-to-face-na-konferencji-fame-jacek-muranski-chcial-poddymic/",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "magical", "name": "Daniel Zwierzyński", "nickname": "Magical",
        "title": "Magik konferencyjnych mikrofonów",
        "description": "Magical zadebiutował w FAME, gdy internetowi twórcy dopiero uczyli się chodzić po klatce. Jego walka z Rafonixem przeszła do historii jako lekcja anatomii i przestroga dla piszczeli. Dziś opowiada o tamtych czasach z miną weterana.",
        "federations": ["FAME MMA"], "popularity": 76, "prefix": "daniel-magical",
        "sources": [
            "https://natemat.pl/251905,fame-mma-daniel-magical-i-inni-w-klatce-a-wszystko-online",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "rafonix", "name": "Marcin Krasucki", "nickname": "Rafonix",
        "title": "Król memów z oktagonu",
        "description": "Rafonix jest dowodem na to, że jedna runda może wygenerować dziesięć lat memów. W klatce bywał skuteczny, ale w internecie — nieśmiertelny. Na konferencjach zachowuje spokój człowieka, który wie, że i tak zostanie wyśmiany.",
        "federations": ["FAME MMA", "Prime Show MMA"], "popularity": 73, "prefix": "marcin-rafonix",
        "sources": [
            "https://mma.pl/fame-17-pan-rafonix-marcin-krasucki-zdominowal-i-udusil-mixera/",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "xayoo", "name": "Marcin Majkut", "nickname": "Xayoo",
        "title": "Kolekcjoner rozgrywek i konferencji",
        "description": "Xayoo przeniósł do klatki całą energię streama i wszystkie swoje inside-joke. Jego walki są równie nieprzewidywalne jak czat, który je komentuje. Największym rywalem bywa dla niego własny pomysł na wejście.",
        "federations": ["FAME MMA", "High League", "Prime Show MMA"], "popularity": 75, "prefix": "marcin-xayoo",
        "sources": [
            "https://famemma.com/walka/marcin-majkut-xayoo-vs-franciszek-rusiecki-franio/",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "bandura", "name": "Patryk Bandurski", "nickname": "Bandura",
        "title": "Człowiek z bakiem pomysłów",
        "description": "Bandura potrafi zrobić wydarzenie z jednego zdania wypowiedzianego w stronę kamery. Po walce z Adamkiem jego nazwisko brzmi poważniej, choć on sam wciąż traktuje to jak dobrą zabawę. W klatce szuka nokautu, w mediach — nagłówka.",
        "federations": ["FAME MMA"], "popularity": 68, "prefix": "patryk-bandura",
        "sources": [
            "https://mma.pl/bandura-zabiera-glos-po-ogloszeniu-walki-z-adamkiem-i-zapowiada-idziemy-po-kolejne-zwyciestwo/",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "tromba", "name": "Mateusz Trąbka", "nickname": "Tromba",
        "title": "Trąbka, która nie milknie",
        "description": "Tromba wyszedł z internetu i wszedł do klatki z miną człowieka, który właśnie wygrał los na loterii. Każda jego walka to mieszanka treningu, przypadku i dobrej miny. Kiedy mówi, że jest gotowy, brzmi to jak zapowiedź nowego sezonu.",
        "federations": ["FAME MMA"], "popularity": 66, "prefix": "mateusz-tromba",
        "sources": [
            "https://natemat.pl/413056,fame-mma-14-wyniki-wszystkich-walk-tromba-wygral-z-gimperem",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "gimper", "name": "Tomasz Działowy", "nickname": "Gimper",
        "title": "Profesor od Google i mocnych ciosów",
        "description": "Gimper przez lata uczył internet, jak szukać informacji, a potem sam sprawdził, jak to jest szukać rywala w klatce. Jego walki są tak samo chaotyczne jak najlepsze odcinki jego kanału. Po gali zawsze ma materiał na kolejny film.",
        "federations": ["FAME MMA"], "popularity": 77, "prefix": "tomasz-gimper",
        "sources": [
            "https://www.tapology.com/fightcenter/events/88154-fame-mma-14",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "mini-majk", "name": "Mateusz Krzyżanowski", "nickname": "Mini Majk",
        "title": "Mały wielki show",
        "description": "Mini Majk udowadnia, że rozmiar nie ma znaczenia, gdy ma się odpowiednio dużo odwagi i jeszcze więcej energii. Jego wejścia są krótkie, ale zapadają w pamięć. Publiczność kocha go za to, że nigdy nie udaje kogoś, kim nie jest.",
        "federations": ["FAME MMA", "High League"], "popularity": 69, "prefix": "mateusz-mini-majk",
        "sources": [
            "https://www.tapology.com/fightcenter/fighters/240477-mateusz-krzyzanowski-mini-majk",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "kubanczyk", "name": "Jakub Flas", "nickname": "Kubańczyk",
        "title": "Raper z pasem mistrzowskim",
        "description": "Kubańczyk przyszedł do FAME jako raper, a wyszedł jako mistrz wagi średniej. Jego kariera to dowód, że mikrofon i rękawice mogą pasować do jednej osoby. Konferencje traktuje jak teledysk — z odpowiednim refrenem.",
        "federations": ["FAME MMA", "High League"], "popularity": 84, "prefix": "jakub-kuba",
        "sources": [
            "https://pl.wikipedia.org/wiki/Jakub_Flas",
            "https://pl.wikipedia.org/wiki/Fame_MMA",
        ],
    },
    {
        "id": "don-diego", "name": "Mateusz Kubiszyn", "nickname": "Don Diego",
        "title": "Strażak, który w klatce rozpala",
        "description": "Don Diego na co dzień gasi pożary, a na galach robi wszystko, by było gorąco. GROMDA i FAME nauczyły go, że siła bez planu to tylko hałas. W konferencjach gra spokojnego profesjonalistę, dopóki ktoś nie wspomni o rewanżu.",
        "federations": ["FAME MMA", "GROMDA", "FEN MMA"], "popularity": 71, "prefix": "mateusz-don-diego",
        "sources": [
            "https://www.tapology.com/fightcenter/fighters/199222-mateusz-kubiszyn",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "wampir", "name": "Michał Pasternak", "nickname": "Wampir",
        "title": "Nocny marek freak fightów",
        "description": "Wampir wyspecjalizował się w walkach, które trwają dłużej w komentarzach niż w klatce. Jego pseudonim zobowiązuje do mrocznej miny i odpowiedniej oprawy. Najlepiej czuje się tam, gdzie światło jest przygaszone, a publiczność czujna.",
        "federations": ["FAME MMA"], "popularity": 67, "prefix": "micha-wampir",
        "sources": [
            "https://famemma.com/walka/mateusz-kubiszyn-don-diego-vs-michal-pasternak-wampir",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "daro-lew", "name": "Dariusz Kaźmierczuk", "nickname": "Daro Lew",
        "title": "Siła, która przyszła z siłowni",
        "description": "Daro Lew przeniósł do freak fightów metody z najcięższych siłowni Europy. Jego wejścia mają więcej watów niż niektóre oświetlenie aren. Kiedy podnosi ręce, publiczność nie wie, czy szykuje cios, czy kolejny rekord.",
        "federations": ["FAME MMA", "Prime Show MMA", "MMA-VIP"], "popularity": 62, "prefix": "dariusz-daro-lew",
        "sources": [
            "https://www.ebilet.pl/artysta/dariusz-kazmierczuk",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
    {
        "id": "alanik", "name": "Alan Kwieciński", "nickname": "Alanik",
        "title": "Serce do walki i mina do zdjęć",
        "description": "Alanik zaczął od roli w mediach i został jednym z najbardziej rozpoznawalnych uczestników freak fightów. W klatce idzie do przodu, w konferencjach — jeszcze szybciej. Jego pseudonim brzmi jak nazwa zespołu, a walki jak trasa koncertowa.",
        "federations": ["FAME MMA", "High League", "Prime Show MMA"], "popularity": 64, "prefix": "alan-alanik",
        "sources": [
            "https://famemma.com/zawodnicy/alan-kwiecinski/",
            "https://pl.wikipedia.org/wiki/Lista_i_wyniki_gal_Fame_MMA",
        ],
    },
]

# Rzeczywiste adresy stron, z których pochodzą pobrane zdjęcia (kolejność = 1..5).
IMAGE_SOURCES = {
    "najman": [
        "https://strefamma.pl/marcin-najman/",
        "https://www.meczyki.pl/newsy/sporty-walki/najman-wygral-walke-trzech-freak-fighterow-absurdalny-koniec/275136",
        "https://www.tapology.com/fightcenter/fighters/7636-marcin-najman-el-testosteron",
        "https://commons.wikimedia.org/wiki/Category:Marcin_Najman",
        "https://kanalsportowy.pl/freak-fight/marcin-najman-przegral-z-bracmi-neffati/",
    ],
    "ferrari": ["https://famemma.com/walka/amadeusz-roslik-ferrari-vs-kamil-laszczyk-szczurek-2/"] * 5,
    "don-kasjo": [
        "https://www.tapology.com/fightcenter/fighters/217701-kasjusz-zycinski-don-kasjo",
        "https://sportowefakty.wp.pl/sporty-walki/1068667/brutalna-lekcja-pokory-dla-don-kasjo-powracajacy-mistrz-rozbil-influencera",
        "https://pl.wikipedia.org/wiki/Kasjusz_%C5%BByci%C5%84ski",
        "https://przegladsportowy.onet.pl/kasjusz-don-kasjo-zycinski",
        "https://www.sport.pl/inne/7,102005,27954360,don-kasjo-rusza-z-nowa-federacja-hitowe-freak-fighty-na-pierwszej.html",
    ],
    "boxdel": [
        "https://plejada.pl/newsy/boxdel-zostal-wyrzucony-z-fame-mma-zabral-glos-w-sprawie-afery-i-pokazal-swiadka/2ph3dhy",
        "https://www.sport.pl/inne/7,102005,30264571,boxdel-kontra-wardega-opublikowal-nowe-nagranie-obrzydliwe.html",
        "https://plotkopedia.com/en/freak-fight/fame-mma/who-is-michal-boxdel-baron-mma-fame-age-and-private-life/",
        "https://www.pudelek.pl/boxdel-oficjalnie-poza-fame-mma-nie-widzimy-mozliwosci-dalszej-wspolpracy-wiadomo-co-z-jego-udzialami-7073119468563392a",
        "https://przegladsportowy.onet.pl/ofsajd/boxdel-wraca-do-fame-mma-nie-ma-mowy-o-sprzedazy-udzialow/xl3yj2j",
    ],
    "polak": [
        "https://fighters.pl/artysta/adrian-polanski/188",
        "https://mma.pl/adrian-polak-wraca-do-nielegalnego-kopniecia-ferrariego-wciaz-ma-zal-do-fame/",
        "https://przegladsportowy.onet.pl/ofsajd/fame-mma-ukarala-adriana-polaka-polanskiego-za-pomowienia-na-konferencji/gyt38bw",
        "https://sportowefakty.wp.pl/sporty-walki/1055074/adrian-polak-ukarany-za-nieodpowiedzialne-zachowanie-przez-federacje-fame-mma",
        "https://przegladsportowy.onet.pl/ofsajd/fame-mma-wezwalo-adriana-polaka-polanskiego-do-zaplaty-sporych-pieniedzy/z6qrvq6",
    ],
    "wiewior": [
        "https://famemma.com/walka/maksymilian-wiewiorka-wiewior-vs-amadeusz-roslik-ferrari-2",
        "https://famemma.com/walka/maksymilian-wiewiorka-wiewior-vs-amadeusz-roslik-ferrari-2",
        "https://famelive.pl/zawodnicy/maksymilian-wiewiorka",
        "https://www.mmarocks.pl/fame-20/maksymilian-wiewiorka-wielkim-zwyciezca-osmioosobowego-turnieju-wygrywa-1-500-000-zlotych",
        "https://famemma.com/walka/maksymilian-wiewiorka-wiewior-vs-amadeusz-roslik-ferrari-2",
    ],
    "natan": [
        "https://sport.interia.pl/mma/news-zamieszanie-wokol-fame-mma-30-prezydent-miasta-nie-chce-tego,nId,22601967",
        "https://mma.pl/natan-marcon-widziany-na-lotnisku-w-czechach-nie-zawalczy-na-fame-28-zdjecie/",
        "https://supersport.se.pl/sporty-walki/mma/fame-mma-z-tajemnicza-wiadomoscia-kraken-uwolniony-natan-marcon-stoczy-kolejny-pojedynek-aa-Pw8T-pa5C-QJRb.html",
        "https://sport.interia.pl/boks/news-polak-zrobil-furore-w-czechach-niebywale-sceny-padly-kontrow,nId,22424653",
        "https://www.meczyki.pl/newsy/sporty-walki/marcon-wraca-do-fame-mma-poznal-rywala/284680",
    ],
    "denis-zalecki": [
        "https://www.tapology.com/fightcenter/fighters/261983-denis-zalecki",
        "https://supersport.se.pl/sporty-walki/mma/denis-bad-boy-zalecki-ma-nowego-rywala-na-fame-26-bedzie-wielki-rewanz-ostatnio-byly-kontrowersje-aa-sFmq-hGgf-YZ93.html",
        "https://famemma.com/walka/denis-zalecki-bad-boy-vs-bartosz-szachta-szachta/",
        "https://famemma.com/walka/denis-zalecki-bad-boy-vs-bartosz-szachta-szachta/",
        "https://www.mmarocks.pl/fame-30/denis-bad-boy-zalecki-bez-zadnych-problemow-wygrywa-z-bartoszem-szachta",
    ],
    "dawid-zalecki": ["https://famemma.com/walka/dawid-zalecki-crazy-vs-bartosz-szachta-szachta"] * 5,
    "aroy": [
        "https://www.o2.pl/sport/fame-mma-10-gwiazda-paradokumentow-o-wielu-talentach-kim-jest-arkadiusz-aroy-tancula-6638536459922144a",
        "https://famemma.com/zawodnicy/arkadiusz-tancula/",
        "https://godzinnik.pl/biznes/ludzie-biznesu/arkadiusz-tancula",
        "https://www.se.pl/wiadomosci/po-godzinach/widok-ciala-arkadiusza-tanculi-wywoluje-ciarki-niewiarygodne-co-stalo-sie-z-gwiazdorem-fame-mma-aa-7wv4-UAUE-tA6i.html",
        "https://sportowefakty.wp.pl/sportowybar/938759/fame-mma-10-arkadiusz-aroy-tancula-mateusz-muranski-zapowiedz-walki-wideo",
    ],
    "linkimaster": [
        "https://sport.fakt.pl/sporty-walki/linkimaster-freak-fighty-wyrwaly-ja-z-patologii-nie-ma-juz-wody-koksu/5hy0kc0",
        "https://mma.pl/marta-linkiewicz-wicemistrzynia-polski-wielki-sukces-freak-fighterki/",
        "https://sport.fakt.pl/sporty-walki/linkimaster-freak-fighty-wyrwaly-ja-z-patologii-nie-ma-juz-wody-koksu/5hy0kc0",
        "https://sport.fakt.pl/sporty-walki/linkimaster-freak-fighty-wyrwaly-ja-z-patologii-nie-ma-juz-wody-koksu/5hy0kc0",
        "https://mma.pl/kategoria/marta-linkiewicz/",
    ],
    "fagata": [
        "https://supersport.se.pl/sporty-walki/mma/high-league-odpalilo-prawdziwa-bombe-agata-fagata-fak-kolejna-gwiazda-federacji-aa-Uz8N-tvin-1AKt.html",
        "https://fightsport.pl/newsy/agata-fagata-fak-kolejna-gwiazda-high-league-debiut-juz-w-lutym",
        "https://silesion.pl/agata-fagata-fak-zawalczy-na-high-league-5-bilety-w-sprzedazy/",
        "https://glamrap.pl/fagata-wraca-do-klatki-na-high-league-5/",
        "https://silesion.pl/natalia-natsu-karczmarczyk-vs-agata-fagata-fak-na-high-league-5/",
    ],
    "lexy": [
        "https://mma.info.pl/lexy-chaplin-wiek-wzrost-waga-kim-jest-fame-mma",
        "https://fansportu.pl/2025/09/06/fame-27-lexy-chaplin-przegrala-z-sheeya-niepokonana-freak-fighterka-kontynuuje-serie-zwyciestw",
        "https://www.plotek.pl/plotek/7,154063,30779653,clout-mma-lexy-chaplin-vs-marta-linkiewicz-ten-pojedynek-widzowie.html",
        "https://vibez.pl/myimpact/fame-mma-oglosilo-kolejna-walke-poznajcie-rywalke-lexy-7089832479800064a",
        "https://www.pudelek.pl/lexy-chaplin-pokazala-zmasakrowana-twarz-po-walce-z-marta-linkiewicz-na-clout-mma-foto-7004438531398368a",
    ],
    "zusje": [
        "https://www.tapology.com/fightcenter/fighters/258664-kamila-smogulecka-zusje",
        "https://www.dailystar.co.uk/sport/other-sports/mma-freakshow-fighter-zusje-exclusive-30976467",
        "https://www.dailystar.co.uk/sport/other-sports/mma-freakshow-fighter-zusje-exclusive-30976467",
        "https://sportowefakty.wp.pl/sportowybar/kamila-smogulecka",
        "https://4influ.pl/kim-jest-zusje-kamila-smogulecka-kontrowersyjna-influencerka-i-zawodniczka-mma-w-fame-mma-high-league-i-prime-show-mma/",
    ],
    "lil-masti": [
        "https://przegladsportowy.onet.pl/ofsajd/fame-mma-15-linkimaster-lil-masti-krolowa-jest-jedna/yb3pvm6",
        "https://mma.pl/lil-masti-wycofuje-pozew-przeciwko-boxdelowi-bogusz-zadowolona-z-postawy-fame-mma/",
        "https://mmatown.com/fighters/aniela-bogusz-19799",
        "https://mma.pl/fame-mma-4-aniela-lil-masti-bogusz-szybko-pokonuje-marte-linkiewicz-i-zdobywa-msitrzowski-pas/",
        "https://strefamma.pl/lil-masti-pozegnala-sie-z-fame-mma-zawodniczka-wycofala-pozew-niezaleznie-co-moja-przeciwniczka-bedzie-mowila/",
    ],
    "bonus": [
        "https://4influ.pl/bonus-bgc-piotr-witczak-kontrowersyjny-zawodnik-freak-fightow-w-fame-mma-high-league-prime-i-clout/",
        "https://mma.pl/bonus-bgc-oglosil-swoj-powrot-zwrocil-sie-do-fanow-z-nietypowa-propozycja/",
        "https://supersport.se.pl/sporty-walki/mma/szok-bonus-bgc-wraca-do-oktagonu-debiut-w-nowej-organizacji-znamy-przeciwnika-aa-XgmV-GJtj-NWrf.html",
        "https://silesion.pl/piotr-bonus-bgc-witczak-konczy-kariere-we-freak-fightach/",
        "https://przegladsportowy.onet.pl/bonus-bgc",
    ],
    "popek": [
        "https://mma.pl/oficjalnie-popek-w-fame-mma/",
        "https://www.tapology.com/fightcenter/fighters/15411-popek-rak",
        "https://sportowefakty.wp.pl/mma/781345/ksw-45-erko-jun-pogromca-polskich-gwiazd-pawel-popek-mikolajuw-znokautowany",
        "https://sportowefakty.wp.pl/mma/714154/walka-pawel-popek-monster-mikolajuw-vs-tomasz-strachu-oswiecinski-potwierdzona",
        "https://sportowefakty.wp.pl/sporty-walki/1032911/popek-lezal-na-deskach-i-mial-dosc-ostatni-raz-tak-go-zbil-pudzianowski",
    ],
    "muran": [
        "https://sport.interia.pl/mma/news-jacek-muranski-zawalczy-na-fame-mma-31-wielki-powrot-po-lata,nId,23472648",
        "https://przegladsportowy.onet.pl/esportmania/influencerzy/jacek-muranski-mial-wrocic-do-fame-i-nagle-zwrot-ujawniamy-wiesci/feytjvd",
        "https://www.o2.pl/sport/jacek-muranski-na-fame-mma-12-pokazal-niesamowita-ambicje-ale-skonczyl-jak-marcin-najman-6707019878230816a",
        "https://mma.pl/pierwsze-takie-face-to-face-na-konferencji-fame-jacek-muranski-chcial-poddymic/",
        "https://przegladsportowy.onet.pl/ofsajd/muranski-wylecial-z-fame-znamy-powody-glosnego-rozstania/h7j6d6r",
    ],
    "magical": [
        "https://mma.pl/daniel-magical-wyszedl-z-wiezienia-i-ponownie-zobaczymy-go-na-fame-mma/",
        "https://wykop.pl/link/4590443/daniel-magical-opublikowal-zdjecie-ze-szpitala",
        "https://natemat.pl/251905,fame-mma-daniel-magical-i-inni-w-klatce-a-wszystko-online",
        "https://natemat.pl/251849,daniel-magical-zlamal-noge-film-z-walki-fame-mma-z-rafonixem",
        "https://www.sport.pl/inne/7,102005,24040634,fame-mma-wyniki-gali-i-koszmarna-kontuzja-wideo.html",
    ],
    "rafonix": [
        "https://www.sport.pl/inne/7,102005,31199965,co-za-koniec-walki-na-prime-mma-9-rafonix-nie-wiedzial-co.html",
        "https://zagranie.com/typy/kaczor-brs-rafonix-typy/",
        "https://mma.pl/fame-17-pan-rafonix-marcin-krasucki-zdominowal-i-udusil-mixera/",
        "https://przegladsportowy.onet.pl/ofsajd/fame-mma-6-wojciech-gola-marcin-rafonix-krasucki-transmisja-online-stream-ppv/7br1m3b",
        "https://faktykaliskie.info/artykul/55338,pomimo-apelu-wladz-kontrowersyjna-gala-freak-fight-odbedzie-sie-obok-kalisza",
    ],
    "xayoo": ["https://famemma.com/walka/marcin-majkut-xayoo-vs-franciszek-rusiecki-franio/"] * 5,
    "bandura": [
        "https://supersport.se.pl/sporty-walki/mma/kim-jest-bandura-fame-mma-16-patryk-bandurski-nowa-gwiazda-fame-mma-16-kim-jest-bandura-fame-mma-16-aa-KwwE-gMDW-xukx.html",
        "https://sportowefakty.wp.pl/sporty-walki/1021950/fame-mma-odkrywa-nastepna-karte-bedzie-kolejny-debiut-we-freak-fightach",
        "https://mma.pl/bandura-zabiera-glos-po-ogloszeniu-walki-z-adamkiem-i-zapowiada-idziemy-po-kolejne-zwyciestwo/",
        "https://sport.interia.pl/boks/news-bandurski-nie-kryl-tego-po-walce-z-adamkiem-taka-sila-legend,nId,7522029",
        "https://www.sport.pl/patryk-bandura-bandurski",
    ],
    "tromba": [
        "https://natemat.pl/413056,fame-mma-14-wyniki-wszystkich-walk-tromba-wygral-z-gimperem",
        "https://przegladsportowy.onet.pl/mma/fame-mma-16-tromba-zdradzil-ile-kosztowaly-treningi-kwota-zwala-z-nog/klfe5h2",
        "https://sportowefakty.wp.pl/sporty-walki/1000214/niesamowity-pokaz-umiejetnosci-w-walce-wieczoru-fame-mma-14-czlonek-ekipy-friza-",
        "https://gazetakrakowska.pl/fame-mma-16-karta-walk-wyniki-ppv-kto-walczy-poznaj-uczestnikow-gali-freak-fight-w-gliwicach-transmisja-stream-online-na-zywo/gh/c2-17015481",
        "https://www.tapology.com/fightcenter/bouts/705152-fame-mma-16-marcin-dubiel-vs-mateusz-trabka",
    ],
    "gimper": [
        "https://www.tapology.com/fightcenter/events/88154-fame-mma-14",
        "https://sportowefakty.wp.pl/sporty-walki/997457/gimper-powiedzial-o-pieniadzach-w-fame-mma-wlasnie-to-go-przekonalo-do-walki",
        "https://www.o2.pl/sport/znamy-kolejne-szczegoly-fame-mma-17-trzy-debiuty-i-wielki-powrot-6850283567704896a",
        "https://supersport.se.pl/sporty-walki/mma/gwiazda-fame-mma-wyladowala-w-szpitalu-gimper-ma-powazne-problemy-ze-zdrowiem-po-walce-aa-psay-3yXt-XVcr.html",
        "https://supersport.se.pl/sporty-walki/mma/szok-co-gimper-zrobil-ze-swoim-cialem-byly-gwiazdor-fame-potwornie-sie-zmienil-aa-FQFg-znVo-1Cwj.html",
    ],
    "mini-majk": [
        "https://www.tapology.com/fightcenter/fighters/240477-mateusz-krzyzanowski-mini-majk",
        "https://mma.pl/fame-mma-5-wyniki-mini-majk-skradl-serce-fanow-ale-to-lord-kruszwil-wygral-przez-tko/",
        "https://mma.pl/mini-majk-ostro-trenuje-szykuje-sie-nastepna-walka-wideo",
        "https://www.sport.pl/inne/7,102005,27932699,to-sie-dzieje-mini-majk-znow-wchodzi-do-oktagonu-absolutny.html",
        "https://sportowefakty.wp.pl/sportowybar/850806/fame-mma-5-mateusz-mini-majk-krzyzanowski-marek-lord-kruszwil-kruszel-zapowiedz-",
    ],
    "kubanczyk": [
        "https://zagranie.com/typy/fame-mma-30jakub-kubanczyk-flas-akop-szostak-typykursy-i-zapowiedz-kto-wygra/",
        "https://mma.pl/kubanczyk-po-brudnej-walce-pokonal-akopa-szostaka-na-fame-30/",
        "https://www.o2.pl/sport/nie-ma-ulgi-dla-gwiazd-kubanczyk-wpadl-w-konflikt-z-prawem-6615955222407712a",
        "https://sportowefakty.wp.pl/sportowybar/927535/fame-mma-9-marcin-malczynski-jakub-kubanczyk-flas-deklasacja-w-walce-o-pas",
        "https://sport.interia.pl/boks/news-wojna-na-wyniszczenie-ale-wygral-tylko-jeden-szostak-i-kuban,nId,23188662",
    ],
    "don-diego": [
        "https://famemma.com/walka/mateusz-kubiszyn-don-diego-vs-michal-pasternak-wampir",
        "https://www.tapology.com/fightcenter/fighters/199222-mateusz-kubiszyn",
        "https://famemma.com/walka/mateusz-kubiszyn-don-diego-vs-michal-pasternak-wampir",
        "https://supersport.se.pl/sporty-walki/boks/mateusz-kubiszyn-z-mocnym-apelem-ws-powodz-w-polsce-gwiazdor-freak-fightow-i-gromdy-jest-strazakiem-aa-NhSR-Ez3m-2kpo.html",
        "https://famemma.com/walka/mateusz-kubiszyn-don-diego-vs-michal-pasternak-wampir",
    ],
    "wampir": ["https://famemma.com/walka/mateusz-kubiszyn-don-diego-vs-michal-pasternak-wampir"] * 5,
    "daro-lew": [
        "https://famemma.com/walka/jakub-szymanski-guzik-vs-dariusz-kazmierczuk-daro-lew/",
        "https://o2.pl/sport/daro-lew-nie-poddaje-sie-zaatakowal-burneike-w-sieci-6869674939787904a",
        "https://famemma.com/walka/jakub-szymanski-guzik-vs-dariusz-kazmierczuk-daro-lew/",
        "https://www.ebilet.pl/artysta/dariusz-kazmierczuk",
        "https://sportowytemat.pl/zawodnik/daro-lew/",
    ],
    "alanik": [
        "https://famemma.com/zawodnicy/alan-kwiecinski/",
        "https://famemma.com/walka/amadeusz-roslik-dariusz-roslik-vs-alan-kwiecinski-alanik/",
        "https://famemma.com/walka/amadeusz-roslik-dariusz-roslik-vs-alan-kwiecinski-alanik/",
        "https://mma.pl/efektowna-walka-na-fame-31-alan-kwiecinski-pokonal-wroga/",
        "https://famemma.com/walka/amadeusz-roslik-dariusz-roslik-vs-alan-kwiecinski-alanik/",
    ],
}


def dhash(image: Image.Image, size: int = 8) -> int:
    small = image.convert("L").resize((size + 1, size), Image.LANCZOS)
    pixels = list(small.getdata())
    bits = 0
    for row in range(size):
        for col in range(size):
            left = pixels[row * (size + 1) + col]
            right = pixels[row * (size + 1) + col + 1]
            bits = (bits << 1) | (1 if left > right else 0)
    return bits


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def category_for(url: str) -> str:
    u = url.lower()
    if "konferencj" in u:
        return "konferencja"
    if "/walka/" in u or "/fightcenter/bouts/" in u or "walka-" in u:
        return "walka"
    if any(h in u for h in PROFILE_HINTS) or "ebilet.pl/artysta" in u or "/zawodnicy/" in u:
        return "portret"
    return "media"


# Ręczna korekta po przeglądzie arkuszy kontrolnych (slot liczony od 1).
# Kadry zbiorowe, kolaże, grafiki z podpisami oraz osoby, których nie udało się
# potwierdzić, zostają oznaczone jako niedostępne — bez sztucznego uzupełniania.
EXCLUDED: dict[str, dict[int, str]] = {
    "alanik": {5: "kadr zbiorowy na scenie"},
    "bandura": {1: "promo z trzema osobami", 5: "kolaż dwóch zdjęć"},
    "bonus": {2: "kadr z drugą osobą", 4: "grafika z podpisami", 5: "kadr z drugą osobą"},
    "denis-zalecki": {1: "kadr zbiorowy po walce", 5: "kolaż dwóch ujęć"},
    "don-diego": {1: "dwóch zawodników i sędzia"},
    "fagata": {3: "osoba niepotwierdzona", 5: "dwie osoby w kadrze"},
    "gimper": {4: "osoba niepotwierdzona", 5: "osoba niepotwierdzona"},
    "kubanczyk": {3: "kadr zbiorowy z pasem", 5: "kadr zbiorowy"},
    "lexy": {1: "dwie osoby w kadrze", 3: "dwie osoby w kadrze", 4: "dwie osoby w kadrze"},
    "lil-masti": {1: "kadr zbiorowy w ringu"},
    "linkimaster": {5: "kolaż trzech zdjęć"},
    "magical": {4: "grafika z zaznaczeniami", 5: "grafika z zaznaczeniami"},
    "mini-majk": {3: "kolaż dwóch selfie", 5: "powtórzenie tego samego ujęcia"},
    "muran": {4: "kolaż dwóch zdjęć"},
    "natan": {4: "kolaż dwóch ujęć"},
    "rafonix": {1: "kolaż dwóch zdjęć"},
    "tromba": {4: "dwóch zawodników w kadrze"},
    "wampir": {1: "kadr zbiorowy w ringu"},
    "wiewior": {2: "kadr zbiorowy po walce", 4: "kadr zbiorowy"},
}


# Kolejna korekta: dodatkowe kadry "mimika" (sloty 6-10) po przeglądzie arkuszy.
EXCLUDED_EXTRA: dict[str, dict[int, str]] = {
    "alanik": {7: "trening z drugą osobą"},
    "bandura": {7: "promo z kilkoma twarzami", 8: "kolaż dwóch ujęć", 9: "promo z kilkoma twarzami", 10: "kolaż dwóch ujęć"},
    "bonus": {8: "osoba niepotwierdzona", 9: "kadr z drugą osobą"},
    "boxdel": {10: "kadr z drugą osobą"},
    "daro-lew": {6: "grafika z napisem", 8: "grafika z napisem", 9: "dwie osoby na scenie"},
    "denis-zalecki": {6: "kadr zbiorowy", 7: "kadr z trenerem", 9: "kadr zbiorowy", 10: "kadr z drugą osobą"},
    "don-diego": {6: "kolaż dwóch ujęć", 7: "kadr z drugą osobą", 9: "kolaż dwóch ujęć"},
    "don-kasjo": {7: "kadr z drugą osobą", 8: "powtórzenie ujęcia", 9: "kadr z drugą osobą", 10: "powtórzenie ujęcia"},
    "fagata": {7: "osoba niepotwierdzona", 8: "osoba niepotwierdzona", 10: "osoba niepotwierdzona"},
    "ferrari": {10: "grafika promocyjna z napisami"},
    "kubanczyk": {6: "kadr zbiorowy", 7: "kadr z drugą osobą", 8: "kolaż dwóch zdjęć", 10: "kadr walki z drugim zawodnikiem"},
    "lexy": {6: "dwie osoby w kadrze", 7: "kadr walki z rywalką", 9: "kadr z drugą osobą", 10: "kadr walki z rywalką"},
    "lil-masti": {6: "kadr zbiorowy", 8: "kadr walki z rywalką"},
    "linkimaster": {7: "kadr z drugą osobą", 8: "kadr walki", 9: "screenshot z relacji", 10: "kolaż zdjęć"},
    "magical": {6: "grafika z zakładami", 7: "kadr zbiorowy", 8: "grafika z zaznaczeniem", 10: "kadr walki z rywalem"},
    "mini-majk": {8: "kadr zbiorowy po walce"},
    "muran": {10: "kadr z drugą osobą"},
    "najman": {7: "powtórzenie ujęcia", 8: "kolaż z grafiką", 9: "kadr z drugą osobą", 10: "kadr zbiorowy"},
    "natan": {6: "kolaż dwóch ujęć", 7: "kadr z drugą osobą", 9: "kolaż dwóch ujęć", 10: "grafika z napisem"},
    "polak": {6: "kadr zbiorowy", 10: "powtórzenie ujęcia"},
    "popek": {8: "kolaż zbliżeń twarzy"},
    "rafonix": {6: "kolaż dwóch ujęć", 9: "grafika z napisem", 10: "kadr z drugą osobą"},
    "tromba": {7: "kadr z drugą osobą", 9: "kolaż zbliżeń twarzy"},
    "wampir": {6: "kolaż ujęć", 7: "kolaż ujęć", 8: "kolaż ujęć", 10: "kadr z drugą osobą"},
    "wiewior": {7: "kolaż dwóch ujęć"},
    "xayoo": {7: "kadr walki z rywalem", 8: "kadr walki z rywalem", 9: "kadr walki z rywalami"},
    "zusje": {8: "kadr walki z rywalką"},
}


def verified_for(url: str) -> bool:
    domain = url.split("/")[2].lower()
    if domain not in VERIFIED_DOMAINS:
        return False
    return any(h in url for h in PROFILE_HINTS) or "ebilet.pl" in url


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    if OUT_IMG.exists():
        shutil.rmtree(OUT_IMG)
    OUT_IMG.mkdir(parents=True)

    staging_files = sorted(p for p in STAGING.iterdir() if p.is_file())
    records: list[dict] = []
    fighters_out: list[dict] = []
    seen_hashes: dict[str, dict] = {}
    seen_phs: list[tuple[int, dict]] = []

    for fighter in FIGHTERS:
        folder = OUT_IMG / fighter["id"]
        folder.mkdir(parents=True)
        matches = sorted(p for p in staging_files if p.name.startswith(fighter["prefix"]))
        if len(matches) != 5:
            raise SystemExit(f"{fighter['id']}: oczekiwano 5 plików, jest {len(matches)}")

        sources_plan = [
            (path, IMAGE_SOURCES[fighter["id"]][i - 1], category_for(IMAGE_SOURCES[fighter["id"]][i - 1]), EXCLUDED.get(fighter["id"], {}).get(i))
            for i, path in enumerate(matches, start=1)
        ]
        face_files = sorted(FACES.glob(f"{fighter['id']}-*")) if FACES.exists() else []
        face_urls = FACES_SOURCES.get(fighter["id"], [])
        for offset, face_path in enumerate(face_files):
            slot = 6 + offset
            url = face_urls[offset] if offset < len(face_urls) else ""
            sources_plan.append((face_path, url, "mimika", EXCLUDED.get(fighter["id"], {}).get(slot) or EXCLUDED_EXTRA.get(fighter["id"], {}).get(slot)))

        gallery = []
        for index, (src_path, url, category, exclusion) in enumerate(sources_plan, start=1):
            image = Image.open(src_path)
            image.load()
            width, height = image.size
            sha = hashlib.sha256(src_path.read_bytes()).hexdigest()
            phash = dhash(image)

            duplicate_of = None
            if sha in seen_hashes and seen_hashes[sha]["fighterId"] != fighter["id"]:
                duplicate_of = seen_hashes[sha]["filename"]
            else:
                for other_ph, other in seen_phs:
                    if hamming(phash, other_ph) <= 3:
                        duplicate_of = other["filename"]
                        break

            target = folder / f"{index:02d}_{category}.jpg"
            rgb = image.convert("RGB")
            if rgb.width > 900:
                ratio = 900 / rgb.width
                rgb = rgb.resize((900, round(rgb.height * ratio)), Image.LANCZOS)
            rgb.save(target, "JPEG", quality=86, optimize=True)

            record = {
                "fighterId": fighter["id"],
                "filename": f"assets/zawodnicy/{fighter['id']}/{target.name}",
                "originalUrl": url,
                "sourceName": url.split("/")[2].replace("www.", "") if url else "brak adresu",
                "sourceType": "profil zawodnika" if category == "portret" else "materiał prasowy",
                "category": category,
                "downloaded": True,
                "verified": verified_for(url),
                "duplicate": bool(duplicate_of),
                "duplicateOf": duplicate_of,
                "available": exclusion is None and duplicate_of is None,
                "exclusionReason": exclusion,
                "width": target and Image.open(target).width,
                "height": Image.open(target).height,
                "sha256": sha,
                "dhash": f"{phash:016x}",
                "usageNotes": (
                    "Materiał poglądowy z publicznego wyszukiwania obrazów. Prawa należą do "
                    f"wydawcy {(url.split('/')[2] if url else 'nieznany')}. Wymagana zgoda na ponowne użycie; portal "
                    "podaje link do źródła i nie twierdzi, że zdjęcie jest własnością projektu."
                ),
            }
            records.append(record)
            seen_hashes.setdefault(sha, record)
            seen_phs.append((phash, record))

            gallery.append({
                "file": record["filename"],
                "category": category,
                "source": url,
                "sourceName": record["sourceName"],
                "verified": record["verified"],
                "duplicate": record["duplicate"],
                "available": record["available"],
                "exclusionReason": record["exclusionReason"],
                "width": record["width"],
                "height": record["height"],
            })

        distinct = [item for item in gallery if item["available"]]
        main_image = distinct[0]["file"] if distinct else None
        fighters_out.append({
            "id": fighter["id"],
            "name": fighter["name"],
            "nickname": fighter["nickname"],
            "title": fighter["title"],
            "description": fighter["description"],
            "federations": fighter["federations"],
            "popularity": fighter["popularity"],
            "mainImage": main_image,
            "gallery": distinct,
            "galleryTotal": len(gallery),
            "omittedSlots": len(gallery) - len(distinct),
            "distinctImages": len(distinct),
            "galleryComplete": len(distinct) == 5,
            "sources": fighter["sources"],
        })

    fighters_out.sort(key=lambda item: -item["popularity"])
    payload = {
        "generatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "project": "POLISH FREAK FIGHT LEGENDS",
        "count": len(fighters_out),
        "gallerySlots": 5,
        "maxGallerySlots": max(len(f["gallery"]) for f in fighters_out),
        "disclaimer": (
            "Sceny, opisy i tytuły są materiałem rozrywkowym. Zdjęcia pochodzą z publicznych "
            "wyników wyszukiwania i mają charakter poglądowy — prawa autorskie należą do "
            "wydawców wskazanych w image_sources.json."
        ),
        "fighters": fighters_out,
    }
    (DATA / "fighters.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    (DATA / "image_sources.json").write_text(json.dumps({
        "generatedAt": payload["generatedAt"],
        "total": len(records),
        "verified": sum(1 for r in records if r["verified"]),
        "duplicates": sum(1 for r in records if r["duplicate"]),
        "images": records,
    }, ensure_ascii=False, indent=2) + "\n")

    downloaded = sum(1 for r in records if r["downloaded"])
    verified = sum(1 for r in records if r["verified"])
    duplicates = sum(1 for r in records if r["duplicate"])
    unavailable = sum(1 for r in records if not r["available"])
    missing = [f["id"] for f in fighters_out if f["distinctImages"] < 5]
    report = {
        "generatedAt": payload["generatedAt"],
        "fighters": len(fighters_out),
        "descriptions": sum(1 for f in fighters_out if f["description"]),
        "gallerySlots": len(fighters_out) * 5,
        "downloaded": downloaded,
        "verified": verified,
        "unverified": downloaded - verified,
        "linkOnly": 0,
        "duplicates": duplicates,
        "unusableSlots": unavailable,
        "totalSlots": sum(len(f["gallery"]) for f in fighters_out),
        "missingDistinctSlots": sum(len(f["gallery"]) for f in fighters_out) - sum(f["distinctImages"] for f in fighters_out),
        "fightersNeedingImages": missing,
        "notes": [
            "Zdjęcia pobrano jako podglądy z publicznych wyników wyszukiwania (maks. ok. 500 px).",
            "Status verified=true oznacza, że źródłem jest profil zawodnika (FAME, FameLive, Tapology, Wikipedia/Commons).",
            "Pozostałe zdjęcia mają status verified=false i wymagają ręcznego potwierdzenia tożsamości oraz praw.",
            "Duplikaty wykryto przez SHA-256 oraz dHash (odległość Hamminga ≤ 3).",
            "Sloty oznaczone available=false to kadry zbiorowe, kolaże lub osoby niepotwierdzone — celowo pozostawione do uzupełnienia.",
        ],
    }
    (DATA / "download_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("fighters", "downloaded", "verified", "duplicates", "unusableSlots", "missingDistinctSlots")}, ensure_ascii=False))
    print("fighters needing images:", ", ".join(missing))


if __name__ == "__main__":
    main()
