(function () {
  'use strict';

  const references = {
    canonical: '01_CHARACTER_SHEET/01_front_full_body_everyday.png',
    photos: Array.from({ length: 9 }, (_, i) => `../multimedia bielon/zdjecia/BielonIMG/${i + 1}.jpg`),
    views: [
      ['01_front_full_body_everyday.png', 'Front · cała sylwetka'],
      ['02_back_full_body.png', 'Tył · cała sylwetka'],
      ['03_left_profile.png', 'Lewy profil'],
      ['04_right_profile.png', 'Prawy profil'],
      ['05_three_quarter_view.png', 'Trzy czwarte'],
      ['06_high_angle_top_view.png', 'Widok z góry'],
      ['07_low_angle_bottom_view.png', 'Widok z dołu'],
      ['08_natural_stance.png', 'Naturalna postawa'],
      ['09_dynamic_silhouette.png', 'Dynamiczna sylwetka']
    ].map(([file, label]) => ({
      file: `01_CHARACTER_SHEET/${file}`,
      cutout: `08_PREVIEW/studio-assets/cutouts/${file}`,
      label
    }))
  };

  const scenes = [
    ['mma-studio', 'Studio MMA', 'Sport', 'Profesjonalne studio z workiem, ringiem i czerwonymi akcentami.', 'mma', '#e5322d', '#202128', 'training in a professional MMA studio, heavy bags and a ring in the background'],
    ['cage-arena', 'Arena walki z klatką', 'MMA', 'Oktagon, trybuny i światło wielkiej gali.', 'cage', '#d92d27', '#17171c', 'inside a packed MMA cage arena, octagon fence and bright event lights'],
    ['fan-hall', 'Wielka hala pełna kibiców', 'Event', 'Energia publiczności, transparenty i sceniczne reflektory.', 'crowd', '#f5b942', '#301b32', 'a huge indoor hall filled with an enthusiastic crowd, banners and stage spotlights'],
    ['stadium', 'Stadion sportowy', 'Sport', 'Otwarte trybuny, murawa i wielkoskalowa oprawa.', 'stadium', '#20c9d4', '#142b36', 'a monumental sports stadium with open stands, floodlights and an energetic atmosphere'],
    ['tv-studio', 'Studio telewizyjne', 'Media', 'Nowoczesny newsroom z ekranami i miejscem dla gościa.', 'screen', '#e5322d', '#172437', 'a polished television studio with LED panels, interview chairs and soft key lighting'],
    ['podcast', 'Studio podcastowe', 'Media', 'Kameralne mikrofony, akustyka i ciepłe światło.', 'mic', '#f5b942', '#30221c', 'an intimate professional podcast studio with microphones, acoustic panels and warm practical lights'],
    ['streamer', 'Stanowisko streamera', 'Streaming', 'RGB, monitoring czatu i profesjonalny setup LIVE.', 'stream', '#20c9d4', '#151a32', 'a professional streaming desk with chat monitors, camera, microphone and restrained RGB lighting'],
    ['gaming', 'Pokój gamingowy', 'Gaming', 'Stanowisko gamingowe, neon i wygodny fotel.', 'gaming', '#8b5cf6', '#171329', 'a stylish gaming room with a high-end PC, controller, neon accents and a comfortable chair'],
    ['night-street', 'Ulica nocą', 'Miasto', 'Miejskie neony, mokra nawierzchnia i filmowy klimat.', 'street', '#ec4899', '#11182c', 'a cinematic city street at night with neon signs, wet pavement reflections and light haze'],
    ['city-center', 'Centrum dużego miasta', 'Miasto', 'Nowoczesna architektura i ruchliwa promenada.', 'city', '#20c9d4', '#1c2a3c', 'a modern downtown plaza with glass architecture, pedestrian life and clear cinematic depth'],
    ['garage', 'Garaż i warsztat', 'Lifestyle', 'Narzędzia, industrialne światło i klimat projektu.', 'garage', '#f5b942', '#27241f', 'a clean professional garage workshop with organized tools, industrial lamps and subtle haze'],
    ['luxury-car', 'Luksusowy samochód', 'Lifestyle', 'Eleganckie auto, premium detailing i wieczorne światło.', 'car', '#f5b942', '#17171c', 'beside an unbranded luxury performance car at dusk, elegant reflections and premium cinematic lighting'],
    ['gym', 'Siłownia', 'Sport', 'Nowoczesna strefa cardio i wolne ciężary.', 'gym', '#e5322d', '#202228', 'a modern strength gym with free weights, cardio equipment and dramatic overhead lighting'],
    ['training-room', 'Sala treningowa', 'Sport', 'Maty, worki i miejsce na techniczne sekwencje.', 'training', '#20c9d4', '#17272b', 'a spacious martial arts training room with mats, heavy bags and clean technical lighting'],
    ['locker-room', 'Szatnia zawodników', 'MMA', 'Sportowe szafki i koncentracja przed wyjściem.', 'locker', '#f5b942', '#242429', 'a professional athlete locker room with dark lockers, benches and focused pre-event atmosphere'],
    ['mma-backstage', 'Zaplecze gali MMA', 'MMA', 'Korytarz, kurtyna i światło tuż przed wejściem.', 'backstage', '#e5322d', '#251820', 'backstage at a major MMA event, entrance curtain, flight cases and a corridor of light'],
    ['red-carpet', 'Czerwony dywan', 'Event', 'Ścianka medialna bez marek i błyski fleszy.', 'carpet', '#e5322d', '#321923', 'on an elegant red carpet with an unbranded media wall, photographers and camera flashes'],
    ['concert-stage', 'Scena koncertowa', 'Event', 'Duża scena, lasery i publiczność w tle.', 'concert', '#8b5cf6', '#1a1230', 'on a large concert stage with speaker stacks, laser beams and a cheering audience'],
    ['beach', 'Plaża', 'Natura', 'Słoneczny brzeg, lekki wiatr i swobodny klimat.', 'beach', '#20c9d4', '#e08752', 'on a beautiful beach with soft waves, warm sunlight and a relaxed holiday atmosphere'],
    ['forest', 'Las i natura', 'Natura', 'Leśna ścieżka, promienie słońca i naturalna głębia.', 'forest', '#45a049', '#173226', 'on a forest trail with tall trees, volumetric sun rays and fresh natural depth'],
    ['future-city', 'Futurystyczne miasto', 'Sci-Fi', 'Cyanowe holografia, wieże i latające światła.', 'future', '#20c9d4', '#171334', 'in an original futuristic city with elegant towers, cyan holograms and flying light trails'],
    ['industrial', 'Industrialne pomieszczenie', 'Sci-Fi', 'Stal, rury i kontrastowe snopy światła.', 'industrial', '#f5b942', '#25272a', 'inside a vast industrial chamber with steel structures, pipes and volumetric light beams'],
    ['photo-studio', 'Studio fotograficzne', 'Studio', 'Softboxy, bezszwowe tło i pełna kontrola światła.', 'photo', '#f5f0e8', '#52515a', 'in a professional photography studio with softboxes, seamless backdrop and controlled rim light'],
    ['custom', 'Własna sceneria', 'Własne', 'Dowolne miejsce opisane własnym promptem.', 'custom', '#e5322d', '#202128', 'a custom original environment described by the user']
  ].map(([id, name, category, description, art, color, dark, prompt]) => ({ id, name, category, description, art, color, dark, prompt }));

  const motions = [
    ['walk-toward', 'Chód do kamery', 'Pewny, naturalny chód w stronę obiektywu.', 'walking naturally toward the camera with balanced arm swing and grounded steps'],
    ['walk-away', 'Chód od kamery', 'Oddalanie się z czytelną sylwetką.', 'walking away from the camera with a natural gait and relaxed shoulders'],
    ['walk-side', 'Chód bokiem', 'Przejście przez kadr z boku.', 'walking sideways across the frame in a clean full-body profile'],
    ['run', 'Bieganie', 'Dynamiczny bieg bez utraty proporcji.', 'running with a strong readable silhouette, correct limb anatomy and grounded foot contacts'],
    ['jump', 'Skakanie', 'Energiczny wyskok i kontrolowane lądowanie.', 'jumping energetically with a clear takeoff, airborne apex and controlled landing'],
    ['wave', 'Machanie ręką', 'Przyjazne machanie do publiczności.', 'waving warmly with one hand, friendly showman energy and a relaxed smile'],
    ['point', 'Pokazywanie palcem', 'Czytelny gest wskazujący.', 'pointing clearly with one anatomically correct hand while looking toward the target'],
    ['point-logo', 'Wskazanie napisu lub logo', 'Prezenter kieruje uwagę na grafikę.', 'presenting and pointing toward a designated title or logo area with an open-handed gesture'],
    ['talk-camera', 'Rozmowa z kamerą', 'Naturalna mowa i mimika.', 'talking directly to camera with natural mouth shapes, expressive eyebrows and small hand gestures'],
    ['laugh', 'Śmiech', 'Szczery, pozytywny śmiech.', 'laughing sincerely with lifted cheeks, natural teeth and joyful body language'],
    ['surprise', 'Zaskoczenie', 'Komiczne, krótkie zaskoczenie.', 'reacting with playful surprise, raised eyebrows and a brief controlled upper-body recoil'],
    ['anger', 'Złość', 'Krótka sportowa frustracja bez agresji.', 'showing brief competitive frustration without violence, then regaining composed showman confidence'],
    ['joy', 'Zadowolenie', 'Uśmiech i swobodna aprobata.', 'expressing warm satisfaction with an easy smile and relaxed approving nod'],
    ['confidence', 'Pewność siebie', 'Otwarta, spokojna postawa.', 'standing confidently with open posture, relaxed shoulders and a self-assured half-smile'],
    ['photo-pose', 'Pozowanie do zdjęć', 'Atrakcyjna, stabilna poza.', 'holding a polished photo pose with a clear silhouette and natural hand placement'],
    ['arms-crossed', 'Skrzyżowane ręce', 'Pewna postawa z lekkim uśmiechem.', 'standing with arms naturally crossed, no hand clipping and a confident friendly expression'],
    ['victory', 'Gest zwycięstwa', 'Radość i uniesione pięści.', 'celebrating victory with both fists raised, joyful expression and balanced full-body posture'],
    ['fight-ready', 'Przygotowanie do walki', 'Sportowa guardia i koncentracja.', 'settling into a disciplined MMA guard with correct stance, wrapped hands and focused breathing'],
    ['mma-training', 'Trening MMA', 'Techniczna kombinacja na worku.', 'performing a controlled MMA bag combination with accurate guard, hip rotation and footwork'],
    ['cage-fight', 'Walka w klatce', 'Dynamiczna, sportowa akcja.', 'performing a clean sporting MMA exchange inside the cage with realistic defense and no injury'],
    ['strikes-dodges', 'Uderzenia i uniki', 'Ciosy i obrona w czytelnych fazach.', 'executing clearly staged strikes and defensive slips with correct anatomy and no gore'],
    ['sit-computer', 'Siedzenie przy komputerze', 'Swobodna praca przy setupie.', 'sitting naturally at the computer, interacting with keyboard and mouse with relaxed posture'],
    ['live-host', 'Prowadzenie transmisji LIVE', 'Kontakt z czatem i kamerą.', 'hosting a lively livestream, alternating attention between camera and chat with welcoming gestures'],
    ['podcast-talk', 'Rozmowa przy mikrofonie', 'Naturalna gestykulacja przy micu.', 'speaking into a podcast microphone with restrained gestures and natural conversational facial animation'],
    ['hold-phone', 'Trzymanie telefonu', 'Pionowy kadr i kontakt z widzem.', 'holding a smartphone naturally at chest or eye level, speaking to the front camera with correct finger anatomy'],
    ['hold-trophy', 'Trzymanie pucharu', 'Prezentacja trofeum bez realnych oznaczeń.', 'holding an unbranded championship trophy proudly with both hands and a joyful smile'],
    ['stage-entrance', 'Wyjście na scenę', 'Filmowe wejście showmana.', 'making a charismatic stage entrance, acknowledging the audience and hitting a strong final pose'],
    ['crowd-reaction', 'Reakcja na publiczność', 'Energia, kontakt i odpowiedź na aplauz.', 'reacting to audience applause with open arms, laughter and an appreciative gesture toward the crowd']
  ].map(([id, name, description, prompt]) => ({ id, name, description, prompt }));

  const effects = [
    ['fog', 'Dym i mgła', 'Niska mgła i głębia sceny.', 'low atmospheric fog with controlled depth'],
    ['sparks', 'Iskry', 'Krótkie, jasne iskry w tle.', 'brief cinematic sparks safely behind the character'],
    ['fire', 'Ogień', 'Stylizowane jęzory ognia w tle.', 'stylized background fire kept away from the face and body'],
    ['lightning', 'Błyskawice', 'Elektryczne rozświetlenie nieba.', 'graphic lightning accents and brief electric illumination'],
    ['stadium-lights', 'Światła stadionowe', 'Mocne lampy i poświata.', 'large stadium floodlights with soft atmospheric bloom'],
    ['spotlights', 'Reflektory', 'Ruchome snopy światła.', 'moving spotlight cones with readable rim lighting'],
    ['lasers', 'Laserowe wiązki', 'Geometryczne wiązki w tle.', 'clean geometric laser beams behind the subject'],
    ['neon', 'Neonowe obramowania', 'Kolorowe kontury sceny.', 'tasteful neon edge lighting with red and cyan accents'],
    ['energy', 'Efekty energii', 'Abstrakcyjna cyanowa energia.', 'original abstract cyan energy trails that never cover the face'],
    ['flares', 'Rozbłyski', 'Kontrolowane flary obiektywu.', 'subtle anamorphic lens flares away from the eyes'],
    ['particles', 'Pył i cząsteczki', 'Drobne cząstki w świetle.', 'fine floating dust particles caught by the light'],
    ['motion-blur', 'Motion blur', 'Kierunkowe smużenie ruchu.', 'directional motion blur on the background only, keeping the character readable'],
    ['impact', 'Efekt uderzenia', 'Krótki graficzny akcent akcji.', 'a brief graphic impact accent with no injury or gore'],
    ['camera-shake', 'Drgania kamery', 'Krótki kontrolowany wstrząs.', 'a short controlled camera shake at the action accent'],
    ['entrance', 'Efekt wejścia', 'Światło i reveal postaci.', 'a cinematic character entrance reveal with backlight and particles'],
    ['time-stop', 'Zatrzymanie czasu', 'Zamrożony ruch i detale.', 'a stylized frozen-time moment with suspended particles and a sharp character'],
    ['depth-3d', 'Efekty 3D', 'Warstwowa głębia i parallax.', 'layered parallax depth with foreground and background separation'],
    ['chrome-type', 'Chromowane napisy', 'Miejsce na chrome title.', 'a clean chrome typography area added in post-production, no generated lettering'],
    ['metal', 'Metaliczne elementy', 'Szczotkowany metal w scenie.', 'brushed metal scenic elements with realistic restrained reflections'],
    ['glitch', 'Efekty glitch', 'Krótkie cyfrowe przerywniki.', 'short controlled digital glitch transitions that never distort the face'],
    ['transitions', 'Dynamiczne przejścia', 'Whip-pan i graficzne cięcia.', 'dynamic whip-pan and graphic match transitions between action beats']
  ].map(([id, name, description, prompt]) => ({ id, name, description, prompt }));

  const cameras = [
    ['close-up', 'Close-up · twarz', 'Twarz i mimika.', 'close-up facial framing with stable identity and natural focus falloff'],
    ['medium', 'Medium shot', 'Górna część sylwetki.', 'medium waist-up shot with readable hands and facial expression'],
    ['full-body', 'Full body', 'Cała postać od stóp do głów.', 'locked full-body composition with feet and hands fully visible'],
    ['wide', 'Wide shot', 'Postać i cała sceneria.', 'wide cinematic shot showing the character and the complete environment'],
    ['low-angle', 'Ujęcie z dołu', 'Monumentalna perspektywa.', 'low-angle hero composition without changing body proportions'],
    ['high-angle', 'Ujęcie z góry', 'Czytelny układ sceny.', 'high-angle composition looking down naturally without face distortion'],
    ['front', 'Kamera z przodu', 'Frontalny kontakt.', 'front-facing camera with symmetrical stable framing'],
    ['side', 'Kamera z boku', 'Profil i ruch w kadrze.', 'side-on camera with a clean readable movement path'],
    ['tracking', 'Kamera podążająca', 'Płynne śledzenie ruchu.', 'smooth tracking camera following the action at a constant distance'],
    ['push-in', 'Dynamiczne zbliżenie', 'Push-in na akcencie.', 'a controlled cinematic push-in ending on the key expression or pose'],
    ['orbit', 'Obrót wokół postaci', 'Łuk 90–180°.', 'a smooth orbital camera move around the character with stable anatomy'],
    ['cinema', 'Kamera filmowa', 'Płynny, stabilizowany ruch.', 'smooth stabilized cinematic camera movement with gentle parallax and precise easing']
  ].map(([id, name, description, prompt]) => ({ id, name, description, prompt }));

  const outfits = [
    ['everyday', 'Codzienny LB', 'Czarny T-shirt, joggery i sneakersy.', 'canonical black LB T-shirt, charcoal tapered joggers, white-red sneakers and black wristband'],
    ['sport', 'Strój sportowy', 'Funkcjonalny, dopasowany zestaw.', 'fitted unbranded black and red athletic shirt with training shorts and sports shoes'],
    ['mma-gloves', 'Rękawice MMA', 'Sportowe rękawice i bandaże.', 'unbranded red-black MMA gloves and hand wraps with the canonical training outfit'],
    ['prime', 'Koszulka PRIME', 'Sportowa koszulka bez zmiany marki.', 'a red-black PRIME-inspired sports shirt used only as a user-directed outfit concept, with no sponsor claims'],
    ['hoodie', 'Bluza', 'Miejska bluza z kapturem.', 'a premium charcoal hoodie with small original LB accents and dark joggers'],
    ['jacket', 'Kurtka', 'Lekka kurtka lifestyle.', 'a tailored black bomber jacket over the canonical dark shirt and trousers'],
    ['tracksuit', 'Dres', 'Kompletny dres treningowy.', 'a coordinated graphite tracksuit with subtle red piping and clean sneakers'],
    ['suit', 'Garnitur', 'Elegancki czarny garnitur.', 'a perfectly fitted black suit, dark T-shirt and deep red pocket square'],
    ['glasses', 'Okulary', 'Dodatek bez zasłaniania rysów.', 'subtle dark-framed glasses that do not hide the eyes or alter facial structure'],
    ['cap', 'Czapka', 'Czapka z zachowaniem linii włosów.', 'a simple black cap while preserving the canonical hairline and facial features'],
    ['chain', 'Łańcuch LB', 'Dyskretny złoty akcent.', 'a subtle gold LB chain over the canonical dark outfit'],
    ['stage', 'Dodatki sceniczne', 'Mikrofon i sceniczny styling.', 'a stage-ready black and burgundy outfit with a wireless microphone and restrained gold LB detail']
  ].map(([id, name, description, prompt]) => ({ id, name, description, prompt }));

  const models = [
    { id: 'google-flow', name: 'Google Flow', type: 'video', note: 'Prompt ze strukturą Ingredients / Scene / Action / Camera / Audio.', duration: true },
    { id: 'kling', name: 'Kling', type: 'video', note: 'Czytelny subject reference, ruch i negative prompt.', duration: true },
    { id: 'runway', name: 'Runway', type: 'video', note: 'Zwięzły opis ujęcia, ruchu i referencji.', duration: true },
    { id: 'veo', name: 'Veo', type: 'video', note: 'Filmowy opis, naturalny ruch i opcjonalny dźwięk.', duration: true },
    { id: 'seedance', name: 'Seedance', type: 'video', note: 'Beaty akcji i rytm ruchu w czasie.', duration: true },
    { id: 'leonardo', name: 'Leonardo AI', type: 'image', note: 'Pojedynczy keyframe; bez parametrów ruchu wideo.', duration: false },
    { id: 'krea', name: 'Krea AI', type: 'image', note: 'Keyframe i enhancement; bez osi czasu.', duration: false },
    { id: 'universal', name: 'Inny model', type: 'video', note: 'Uniwersalny prompt produkcyjny.', duration: true }
  ];

  const promos = [
    ['fighter-entrance', 'Wejście zawodnika', 'MMA', 'cage-arena', ['stage-entrance', 'crowd-reaction'], ['entrance', 'spotlights', 'fog'], 'wide', 'mma-gloves', 8, '9:16'],
    ['fight-announcement', 'Zapowiedź walki', 'MMA', 'mma-backstage', ['confidence', 'point-logo'], ['chrome-type', 'neon', 'flares'], 'medium', 'sport', 6, '9:16'],
    ['cinema-intro', 'Filmowe intro', 'Intro', 'future-city', ['walk-toward', 'confidence'], ['entrance', 'depth-3d', 'particles'], 'cinema', 'jacket', 8, '16:9'],
    ['training-story', 'Scena treningowa', 'Trening', 'training-room', ['mma-training', 'fight-ready'], ['motion-blur', 'dust', 'impact'], 'tracking', 'sport', 8, '16:9'],
    ['comedy-bit', 'Scena humorystyczna', 'Komedia', 'podcast', ['surprise', 'laugh', 'talk-camera'], ['neon', 'particles'], 'medium', 'everyday', 6, '9:16'],
    ['interview-scene', 'Wywiad', 'Media', 'tv-studio', ['podcast-talk', 'joy'], ['spotlights', 'depth-3d'], 'medium', 'suit', 8, '16:9'],
    ['promo-film', 'Krótki film promocyjny', 'Promo', 'luxury-car', ['walk-toward', 'photo-pose'], ['flares', 'neon', 'transitions'], 'orbit', 'suit', 10, '16:9'],
    ['shorts-hook', 'TikTok / Shorts', 'Social', 'streamer', ['hold-phone', 'talk-camera', 'laugh'], ['neon', 'particles', 'glitch'], 'push-in', 'hoodie', 6, '9:16'],
    ['animated-poster', 'Animowany plakat', 'Plakat', 'concert-stage', ['victory'], ['chrome-type', 'metal', 'energy'], 'low-angle', 'stage', 5, '4:5']
  ].map(([id, name, category, scene, motion, effect, camera, outfit, duration, ratio]) => ({ id, name, category, scene, motion, effect, camera, outfit, duration, ratio }));

  const conceptRows = [
    ['Wejście do oktagonu', 'MMA', 'cage-arena', ['stage-entrance', 'fight-ready'], ['entrance', 'spotlights'], 'wide', 'mma-gloves', 'Bielon wchodzi do klatki i przyjmuje sportową postawę.'],
    ['Ostatnia runda na worku', 'MMA', 'mma-studio', ['mma-training'], ['impact', 'motion-blur'], 'tracking', 'sport', 'Dynamiczna kombinacja na ciężkim worku.'],
    ['Koncentracja przed galą', 'MMA', 'locker-room', ['fight-ready'], ['fog', 'particles'], 'close-up', 'mma-gloves', 'Cichy moment skupienia przed wyjściem.'],
    ['Korytarz wielkiej gali', 'MMA', 'mma-backstage', ['walk-toward'], ['entrance', 'spotlights'], 'tracking', 'sport', 'Pewny marsz w stronę światła areny.'],
    ['Techniczny sparring', 'MMA', 'training-room', ['strikes-dodges'], ['motion-blur'], 'side', 'mma-gloves', 'Czytelne ciosy, uniki i praca nóg.'],
    ['Puchar bez marek', 'MMA', 'fan-hall', ['hold-trophy', 'victory'], ['flares', 'particles'], 'low-angle', 'sport', 'Fikcyjny triumf z neutralnym trofeum.'],
    ['Poranny trening', 'MMA', 'gym', ['run', 'jump'], ['stadium-lights'], 'wide', 'tracksuit', 'Energiczny początek dnia na siłowni.'],
    ['Rozmowa po treningu', 'MMA', 'mma-studio', ['talk-camera'], ['particles'], 'medium', 'sport', 'Swobodna wypowiedź po wysiłku.'],
    ['Ważenie bez napięcia', 'MMA', 'photo-studio', ['photo-pose', 'confidence'], ['spotlights'], 'full-body', 'sport', 'Sportowa prezentacja sylwetki bez konfrontacji.'],
    ['Obrona i kontra', 'MMA', 'cage-arena', ['strikes-dodges'], ['impact', 'camera-shake'], 'side', 'mma-gloves', 'Krótka sekwencja defensywna w klatce.'],
    ['Pozdrowienie dla kibiców', 'MMA', 'stadium', ['wave', 'crowd-reaction'], ['stadium-lights'], 'wide', 'tracksuit', 'Bielon dziękuje publiczności na stadionie.'],
    ['Wyjście na arenę', 'MMA', 'fan-hall', ['stage-entrance'], ['lasers', 'fog'], 'cinema', 'stage', 'Showmańskie wejście przy pełnej hali.'],
    ['LIVE po wygranej', 'Streaming', 'streamer', ['live-host', 'laugh'], ['neon', 'particles'], 'medium', 'hoodie', 'Pozytywna transmisja i kontakt z czatem.'],
    ['Telefon w pionie', 'Streaming', 'city-center', ['hold-phone', 'talk-camera'], ['flares'], 'medium', 'jacket', 'Krótki pionowy vlog z centrum miasta.'],
    ['Podcast: wielka historia', 'Streaming', 'podcast', ['podcast-talk'], ['particles'], 'medium', 'everyday', 'Naturalna opowieść przy mikrofonie.'],
    ['Reakcja na highlight', 'Gaming', 'gaming', ['surprise', 'laugh'], ['neon', 'glitch'], 'close-up', 'hoodie', 'Komiczna reakcja na zaskakujący moment gry.'],
    ['Gamingowy setup', 'Gaming', 'gaming', ['sit-computer', 'confidence'], ['neon'], 'wide', 'everyday', 'Prezentacja stanowiska i swobodna poza.'],
    ['Q&A przy biurku', 'Streaming', 'streamer', ['talk-camera', 'point'], ['neon', 'depth-3d'], 'medium', 'everyday', 'Odpowiedzi na pytania widzów.'],
    ['Nocny LIVE', 'Streaming', 'night-street', ['hold-phone', 'walk-toward'], ['neon', 'fog'], 'tracking', 'jacket', 'Nocna transmisja z miejskimi odbiciami.'],
    ['Poranny podcast', 'Streaming', 'podcast', ['joy', 'podcast-talk'], ['flares'], 'close-up', 'suit', 'Ciepła rozmowa i spokojny humor.'],
    ['Jedno ujęcie, jeden żart', 'Komedia', 'photo-studio', ['surprise', 'laugh'], ['spotlights'], 'medium', 'everyday', 'Krótki, pozytywny gag bez wyśmiewania innych.'],
    ['Nieoczekiwany high-five', 'Komedia', 'mma-studio', ['surprise', 'joy'], ['impact'], 'medium', 'sport', 'Przyjacielski, dynamiczny komediowy akcent.'],
    ['Prezenter z telefonem', 'Komedia', 'tv-studio', ['hold-phone', 'surprise'], ['glitch'], 'medium', 'suit', 'Telefon przejmuje uwagę prowadzącego.'],
    ['Taniec po sygnale', 'Komedia', 'concert-stage', ['joy', 'crowd-reaction'], ['lasers', 'neon'], 'full-body', 'stage', 'Swobodny taniec i reakcja publiczności.'],
    ['Poważny wywiad, luźny żart', 'Komedia', 'tv-studio', ['talk-camera', 'laugh'], ['spotlights'], 'medium', 'suit', 'Elegancki wywiad z autoironicznym akcentem.'],
    ['Zatrzymany śmiech', 'Komedia', 'streamer', ['laugh'], ['time-stop', 'particles'], 'close-up', 'hoodie', 'Zamrożony komediowy moment.'],
    ['Luksusowy przyjazd', 'Lifestyle', 'luxury-car', ['walk-away', 'photo-pose'], ['flares', 'neon'], 'cinema', 'suit', 'Wieczorowe wejście przy eleganckim aucie.'],
    ['Wyjście z auta', 'Lifestyle', 'luxury-car', ['walk-toward', 'confidence'], ['flares'], 'low-angle', 'suit', 'Filmowe wyjście i spojrzenie do kamery.'],
    ['Warsztatowy projekt', 'Lifestyle', 'garage', ['point', 'talk-camera'], ['metal', 'particles'], 'medium', 'jacket', 'Prezentacja projektu w uporządkowanym garażu.'],
    ['Poranna przebieżka', 'Lifestyle', 'forest', ['run'], ['particles', 'motion-blur'], 'tracking', 'sport', 'Naturalny bieg leśną ścieżką.'],
    ['Plażowy reset', 'Lifestyle', 'beach', ['walk-side', 'joy'], ['flares'], 'wide', 'everyday', 'Spokojny spacer i słoneczny humor.'],
    ['Elegancki wieczór', 'Lifestyle', 'red-carpet', ['photo-pose'], ['flares', 'spotlights'], 'full-body', 'suit', 'Pozowanie na czerwonym dywanie bez marek.'],
    ['Nocny spacer', 'Lifestyle', 'night-street', ['walk-toward'], ['neon', 'fog'], 'tracking', 'jacket', 'Filmowy spacer z neonowymi odbiciami.'],
    ['Siłownia przed świtem', 'Lifestyle', 'gym', ['confidence'], ['stadium-lights', 'fog'], 'wide', 'tracksuit', 'Spokojna determinacja przed treningiem.'],
    ['Neonowy detektyw', 'Sci-Fi', 'future-city', ['walk-toward'], ['neon', 'hologram', 'fog'], 'cinema', 'jacket', 'Oryginalna futurystyczna historia miejska.'],
    ['Holograficzny trener', 'Sci-Fi', 'future-city', ['mma-training'], ['energy', 'depth-3d'], 'orbit', 'future', 'Trening z abstrakcyjnym hologramem.'],
    ['Industrialny test', 'Sci-Fi', 'industrial', ['fight-ready'], ['sparks', 'metal'], 'low-angle', 'future', 'Sportowy test w stalowej hali.'],
    ['Portal bez nazwy', 'Sci-Fi', 'industrial', ['surprise'], ['energy', 'time-stop'], 'push-in', 'future', 'Bielon zauważa oryginalną anomalię światła.'],
    ['Miasto z lotu', 'Sci-Fi', 'future-city', ['point-logo'], ['depth-3d', 'lasers'], 'wide', 'future', 'Prezentacja futurystycznej panoramy.'],
    ['Neonowa ucieczka', 'Sci-Fi', 'night-street', ['run'], ['glitch', 'motion-blur'], 'tracking', 'future', 'Dynamiczny bieg przez cyfrowe miasto.'],
    ['Wejście na koncert', 'Event', 'concert-stage', ['stage-entrance', 'crowd-reaction'], ['lasers', 'fog'], 'wide', 'stage', 'Energiczne wejście przed publiczność.'],
    ['Konferansjerka', 'Event', 'concert-stage', ['talk-camera', 'point'], ['spotlights', 'chrome-type'], 'medium', 'stage', 'Prowadzenie wydarzenia z charyzmą.'],
    ['Czerwony dywan LIVE', 'Event', 'red-carpet', ['live-host', 'hold-phone'], ['flares', 'neon'], 'medium', 'suit', 'Relacja z fikcyjnego wydarzenia.'],
    ['Stadionowy apel', 'Event', 'stadium', ['talk-camera', 'crowd-reaction'], ['stadium-lights'], 'wide', 'tracksuit', 'Pozytywne przemówienie do kibiców.'],
    ['Finał show', 'Event', 'fan-hall', ['victory', 'crowd-reaction'], ['lasers', 'particles', 'flares'], 'orbit', 'stage', 'Wielki finał z podziękowaniem dla publiczności.'],
    ['Zapowiedź odcinka', 'Promo', 'tv-studio', ['point-logo', 'talk-camera'], ['chrome-type', 'neon'], 'medium', 'suit', 'Dynamiczna zapowiedź z miejscem na tytuł.'],
    ['Animowany plakat', 'Promo', 'photo-studio', ['confidence'], ['chrome-type', 'metal', 'energy'], 'full-body', 'suit', 'Pionowy key art z zachowaniem sylwetki.'],
    ['TikTok: szybki tip', 'Promo', 'streamer', ['talk-camera', 'point'], ['neon', 'glitch'], 'push-in', 'hoodie', 'Krótka porada w pionowym formacie.'],
    ['Shorts: trzy fazy', 'Promo', 'training-room', ['walk-toward', 'mma-training', 'victory'], ['transitions', 'impact'], 'full-body', 'sport', 'Trzy czytelne beaty ruchu w jednym spocie.'],
    ['Fikcyjny projekt charytatywny', 'Charytatywność', 'photo-studio', ['joy', 'wave'], ['particles', 'flares'], 'medium', 'everyday', 'Fikcyjna, ciepła scena bez sugerowania realnego wydarzenia.'],
    ['Pakowanie podarunków', 'Charytatywność', 'industrial', ['point', 'joy'], ['particles'], 'medium', 'hoodie', 'Fikcyjny projekt pomocowy bez logo organizacji.'],
    ['Wspólny spacer', 'Charytatywność', 'forest', ['walk-side', 'talk-camera'], ['flares'], 'wide', 'everyday', 'Fikcyjna scena życzliwości i rozmowy.'],
    ['Podziękowanie', 'Charytatywność', 'tv-studio', ['talk-camera', 'joy'], ['spotlights'], 'medium', 'suit', 'Fikcyjne podziękowanie bez deklarowania współpracy.'],
    ['Rada w narożniku', 'MMA', 'cage-arena', ['podcast-talk', 'fight-ready'], ['spotlights', 'fog'], 'medium', 'sport', 'Trener poza kadrem, Bielon słucha i kiwa głową przed rundą.'],
    ['Meet and greet', 'Event', 'fan-hall', ['wave', 'photo-pose', 'joy'], ['flares', 'particles'], 'medium', 'everyday', 'Fikcyjne spotkanie z kibicami, przyjazne zdjęcia i autografy bez marek.'],
    ['Holograficzny telefon', 'Sci-Fi', 'future-city', ['hold-phone', 'surprise'], ['energy', 'neon'], 'close-up', 'future', 'Niebieski hologram dzwoni, Bielon reaguje z humorem.'],
    ['Key art: Ekskluzywny Patus', 'Promo', 'photo-studio', ['confidence', 'photo-pose'], ['chrome-type', 'metal', 'flares'], 'full-body', 'suit', 'Premium key art z zachowaniem sylwetki i miejscem na tytuł w postprodukcji.'],
    ['Wieczór planszówek', 'Komedia', 'gaming', ['sit-computer', 'laugh', 'surprise'], ['neon', 'particles'], 'medium', 'hoodie', 'Fikcyjny wieczór z przyjaciółmi i komiczną reakcją na ruch poza kadrem.']
  ];

  const concepts = conceptRows.map((row, index) => ({
    id: `concept-${String(index + 1).padStart(2, '0')}`,
    name: row[0], category: row[1], scene: row[2], motion: row[3],
    effects: row[4].map((id) => id === 'hologram' || id === 'dust' ? 'particles' : id),
    camera: row[5], outfit: row[6], description: row[7],
    duration: row[1] === 'Promo' ? 8 : 6,
    ratio: ['Streaming', 'Komedia'].includes(row[1]) ? '9:16' : '16:9'
  }));

  window.BIELON_STUDIO_DATA = Object.freeze({ references, scenes, motions, effects, cameras, outfits, models, promos, concepts });
})();