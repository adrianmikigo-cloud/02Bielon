(function () {
  'use strict';

  const data = window.BIELON_STUDIO_DATA;
  if (!data) return;

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const byId = (list, id) => list.find((item) => item.id === id);
  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' 
  })[char]);
  const encodePath = (path) => path.split('/').map(encodeURIComponent).join('/');
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
  const uid = () => `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
  const storage = {
    get(key, fallback) {
      try {
        const value = localStorage.getItem(key);
        return value ? JSON.parse(value) : fallback;
      } catch (_) { return fallback; }
    },
    set(key, value) {
      try { localStorage.setItem(key, JSON.stringify(value)); return true; }
      catch (_) { return false; }
    },
    remove(key) { try { localStorage.removeItem(key); } catch (_) {} }
  };

  const KEYS = {
    current: 'bielonStudio.current.v2',
    saved: 'bielonStudio.saved.v2',
    history: 'bielonStudio.history.v2',
    favorites: 'bielonStudio.favorites.v2',
    api: 'bielonStudio.api.v1'
  };
  const defaultConfig = {
    name: 'Nowa scena Bielona', sceneId: 'mma-studio', reference: data.references.views[0].file,
    model: 'google-flow', ratio: '16:9', duration: 6, custom: '',
    motions: ['talk-camera'], effects: ['particles'], camera: 'medium', outfit: 'everyday', conceptId: null
  };
  const stored = storage.get(KEYS.current, null);
  const state = {
    config: normalizeConfig(stored?.config || defaultConfig),
    prompt: typeof stored?.prompt === 'string' ? stored.prompt : '',
    promptDirty: false,
    saved: storage.get(KEYS.saved, []),
    history: storage.get(KEYS.history, []),
    favorites: new Set(storage.get(KEYS.favorites, [])),
    ui: { sceneFilter: 'Wszystkie', conceptFilter: 'Wszystkie', artworkFilter: 'Wszystkie', favoritesOnly: false, sceneSearch: '', motionSearch: '', conceptSearch: '' },
    playing: false, recording: false, playOffset: 0, playStarted: 0, currentView: 'builder', dirty: true
  };
  if (!state.prompt) state.prompt = buildPrompt(state.config);

  const canvas = $('#sceneCanvas');
  const ctx = canvas.getContext('2d');
  const imageCache = new Map();
  let toastTimer;

  function normalizeConfig(input) {
    const config = { ...defaultConfig, ...(input || {}) };
    if (!byId(data.scenes, config.sceneId)) config.sceneId = defaultConfig.sceneId;
    if (!data.references.views.some((item) => item.file === config.reference)) config.reference = defaultConfig.reference;
    if (!byId(data.models, config.model)) config.model = defaultConfig.model;
    if (!['16:9', '9:16', '1:1', '4:5', '2:3'].includes(config.ratio)) config.ratio = '16:9';
    config.duration = clamp(Number(config.duration) || 6, 2, 20);
    config.name = String(config.name || defaultConfig.name).slice(0, 80);
    config.custom = String(config.custom || '').slice(0, 4000);
    config.motions = (Array.isArray(config.motions) ? config.motions : []).filter((id) => byId(data.motions, id)).slice(0, 8);
    config.effects = (Array.isArray(config.effects) ? config.effects : []).filter((id) => byId(data.effects, id)).slice(0, 10);
    if (!byId(data.cameras, config.camera)) config.camera = 'medium';
    if (!byId(data.outfits, config.outfit)) config.outfit = 'everyday';
    return config;
  }

  function toast(message) {
    const element = $('#studioToast');
    element.textContent = message;
    element.classList.add('is-visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => element.classList.remove('is-visible'), 2800);
  }

  function saveCurrent() {
    storage.set(KEYS.current, { config: state.config, prompt: state.prompt });
  }

  function modelFor(config) { return byId(data.models, config.model) || data.models[0]; }
  function sceneFor(config) { return byId(data.scenes, config.sceneId) || data.scenes[0]; }
  function cameraFor(config) { return byId(data.cameras, config.camera) || data.cameras[1]; }
  function outfitFor(config) { return byId(data.outfits, config.outfit) || data.outfits[0]; }
  function motionList(config) { return config.motions.map((id) => byId(data.motions, id)).filter(Boolean); }
  function effectList(config) { return config.effects.map((id) => byId(data.effects, id)).filter(Boolean); }

  function buildPrompt(config) {
    const model = modelFor(config);
    const scene = sceneFor(config);
    const camera = cameraFor(config);
    const outfit = outfitFor(config);
    const motions = motionList(config);
    const effects = effectList(config);
    const custom = config.custom.trim();
    const sceneDescription = config.sceneId === 'custom' && custom ? custom : `${scene.prompt}${custom ? `. Additional direction: ${custom}` : ''}`;
    const action = motions.length
      ? motions.map((motion, index) => `${index + 1}. ${motion.prompt}`).join('\n')
      : 'Hold a relaxed, confident canonical pose with subtle natural breathing.';
    const effectText = effects.length ? effects.map((effect) => effect.prompt).join('; ') : 'no additional visual effects';
    const referencePaths = [data.references.canonical, ...data.references.photos].join(', ');
    const lines = [
      `[${model.name.toUpperCase()} · ${model.type === 'video' ? 'IMAGE / REFERENCE TO VIDEO' : 'REFERENCE TO IMAGE'}]`,
      `PROJECT: ${config.name}`,
      '',
      'IDENTITY LOCK — attach and use all supplied references: the canonical full-body model and nine BielonIMG source photographs. LUKAS BIELON is the only identity source. Preserve the exact facial structure, eyes, nose, mouth, hairstyle, facial hair, body proportions, skin tone, tattoos and their placement, distinguishing marks and approved rendering style. Never substitute a generic man, slim him down, age him or beautify him into a different person.',
      `REFERENCES: ${referencePaths}.`,
      `SCENE: ${sceneDescription}.`,
      `ACTION / PERFORMANCE:\n${action}`,
      `FACE AND BODY: Keep the face recognizable in every frame. Natural eye focus, eyelids, eyebrows, cheeks, jaw and lips; clear speech shapes when talking. Correct hands with five digits, natural joints, stable feet and consistent tattoo placement. Positive energetic comedian and showman, never an aggressive stereotype.`,
      `WARDROBE: ${outfit.prompt}. Wardrobe must not alter the face, hair, facial hair, body proportions or tattoos.`,
      `CAMERA: ${camera.prompt}.`,
      `LIGHT AND EFFECTS: ${effectText}. Keep effects away from the eyes and silhouette; preserve clean line work and facial readability.`,
      model.type === 'video'
        ? `TIMING: ${config.duration} seconds, ${config.ratio}. Stage the action in clear start / middle / end phases with natural ease-in-out, stable foot contacts and no identity drift.`
        : `OUTPUT: one high-resolution ${config.ratio} keyframe at the strongest story beat. Do not create a collage, contact sheet or multiple character versions.`,
      'STYLE: original expressive adult animation with clean contours and cinematic staging. Do not copy existing animated characters, scenes, costumes or logos. No watermark, no generated captions and no brand claims.'
    ];
    if (config.conceptId && byId(data.concepts, config.conceptId)?.category === 'Charytatywność') {
      lines.push('FICTIONAL SCENE: This is an animation concept only. Do not imply a real charity event, partnership, donation, achievement or organization.');
    }
    if (model.id === 'google-flow') lines.push('FLOW DIRECTION: Use the canonical model as the character ingredient and the nine photographs as identity references. Maintain the same ingredient identity across all shots.');
    if (model.id === 'kling') lines.push('KLING DIRECTION: Prioritize subject-reference consistency, one clear action per shot and restrained camera movement.');
    if (model.id === 'runway') lines.push('RUNWAY DIRECTION: Keep the visual description concise, preserve the reference subject and use one controlled camera move.');
    if (model.id === 'veo') lines.push('VEO DIRECTION: Natural synchronized ambience and subtle cloth/footstep sounds. No dialogue unless explicitly requested in the custom direction.');
    if (model.id === 'seedance') lines.push('SEEDANCE DIRECTION: Map each action beat to the timeline and preserve strong pose-to-pose transitions.');
    if (model.id === 'leonardo') lines.push('LEONARDO DIRECTION: Prioritize a clean production keyframe, controlled composition and high-frequency facial detail.');
    if (model.id === 'krea') lines.push('KREA DIRECTION: Use the references for identity and enhance only line quality, lighting and detail, not facial geometry.');
    return lines.join('\n');
  }

  function negativePrompt() {
    return [
      'different person, generic face, altered facial structure, changed hairstyle, changed beard, missing tattoos, moved tattoos, extra tattoos',
      'body proportion changes, weight change, de-aging, yellow skin, plastic skin, photorealistic face, face morphing, identity drift',
      'extra fingers, missing fingers, fused fingers, broken wrists, extra limbs, duplicate person, warped feet, sliding feet, twisted joints',
      'asymmetrical eyes, crossed eyes, deformed teeth, waxy skin, low-resolution face, motion blur over face, flicker, frame jitter',
      'copied cartoon character, existing show costume, existing scene composition, sponsor logo, watermark, subtitles, random text, misspelled text',
      'blood, gore, injury, hateful stereotype, criminal framing, aggressive grimace, humiliation, real charity claim'
    ].join(', ');
  }

  function conceptConfig(concept) {
    return normalizeConfig({
      ...defaultConfig,
      name: concept.name,
      sceneId: concept.scene,
      motions: concept.motion,
      effects: concept.effects,
      camera: concept.camera,
      outfit: concept.outfit,
      model: state.config.model,
      ratio: concept.ratio,
      duration: concept.duration,
      custom: concept.description,
      conceptId: concept.id
    });
  }

  function refreshPrompt() {
    state.prompt = buildPrompt(state.config);
    state.promptDirty = false;
    const output = $('#promptOutput');
    if (output) output.value = state.prompt;
    saveCurrent();
  }

  function updateConfig(patch, options = {}) {
    state.config = normalizeConfig({ ...state.config, ...patch });
    if (options.prompt !== false) refreshPrompt();
    render();
    saveCurrent();
  }

  function toastAndGo(message) {
    switchView('builder');
    toast(message);
  }

  function switchView(view) {
    if (!$(`[data-view-panel="${view}"]`)) return;
    state.currentView = view;
    $$('[data-view-panel]').forEach((panel) => { panel.hidden = panel.dataset.viewPanel !== view; });
    $$('#studioNav [data-view]').forEach((button) => button.setAttribute('aria-pressed', String(button.dataset.view === view)));
    const copy = {
      builder: ['MODUŁ 01 · KREATOR', 'Zbuduj scenę', 'Połącz scenerię, ruch, kamerę i efekty. Podgląd jest lokalnym animatikiem, nie losową wersją postaci.'],
      scenes: ['MODUŁ 02 · SCENERIE', 'Sceny i scenerie', '24 miejsca — od studia MMA po futurystyczne miasto i własną scenerię z promptu.'],
      motion: ['MODUŁ 03 · CHOREOGRAFIA', 'Ruch i pozy', 'Łącz do ośmiu ruchów w jedną sekwencję. Kolejność steruje beatami i promptem.'],
      effects: ['MODUŁ 04 · OBRAZ', 'Efekty i kamera', 'Włączaj efekty, sprawdzaj je w podglądzie i wybierz filmowy sposób kadrowania.'],
      outfits: ['MODUŁ 05 · GARDEROBA', 'Ubrania i dodatki', 'Zmieniaj strój bez naruszania kanonu twarzy, sylwetki i tatuaży.'],
      concepts: ['MODUŁ 06 · BIBLIOTEKA', '80 gotowych koncepcji', 'Filtruj, edytuj, kopiuj i zapisuj ulubione sceny. Każda ma własny prompt i konfigurację.'],
      promos: ['MODUŁ 07 · FORMATY', 'Intro i sceny promocyjne', 'Piętnaście edytowalnych formatów: wejścia, intro, treningi, humor, wywiady, tapety, plakaty i lookbook.'],
      artworks: ['MODUŁ 08 · KOLEKCJA PROMO', 'Plakaty, tapety i lookbook', 'Dziesięć gotowych materiałów high-res. Pobieraj osobne pliki albo wczytaj ich konfigurację do kreatora.'],
      projects: ['MODUŁ 09 · PROJEKTY', 'Historia i eksport', 'Zapisuj konfiguracje, przywracaj projekty, eksportuj JSON i prompt. Dane pozostają w tej przeglądarce.']
    }[view];
    $('#viewKicker').textContent = copy[0];
    $('#viewTitle').textContent = copy[1];
    $('#viewDescription').textContent = copy[2];
    if (window.innerWidth < 801) $('#studioMain').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }

  function sceneThumb(scene, reference = data.references.views[0].cutout) {
    const symbols = { mma: 'MMA', cage: '8', crowd: 'LIVE', stadium: 'STADION', screen: 'TV', mic: 'PODCAST', stream: 'LIVE', gaming: 'PLAY', street: '24H', city: 'CITY', garage: 'GARAGE', car: 'GT', gym: 'GYM', training: 'TRAIN', locker: 'PRO', backstage: 'BACKSTAGE', carpet: 'PREMIERE', concert: 'STAGE', beach: 'SUMMER', forest: 'NATURE', future: '2099', industrial: 'IND', photo: 'STUDIO', custom: 'CUSTOM' };
    return `<div class="asset-thumb" style="--scene-color:${scene.color};--scene-dark:${scene.dark}">
      <span class="asset-thumb__icon" aria-hidden="true">${escapeHtml(symbols[scene.art] || 'B')}</span>
      <img src="${encodePath(reference)}" alt="" loading="lazy" width="180" height="260">
      <span class="asset-thumb__label">${escapeHtml(scene.category)} · ${escapeHtml(scene.name)}</span>
    </div>`;
  }

  function renderScenes() {
    const categories = ['Wszystkie', ...new Set(data.scenes.map((scene) => scene.category))];
    $('#sceneFilters').innerHTML = categories.map((category) => `<button class="filter-chip" type="button" data-scene-filter="${escapeHtml(category)}" aria-pressed="${state.ui.sceneFilter === category}">${escapeHtml(category)}</button>`).join('');
    const query = state.ui.sceneSearch.toLowerCase();
    const scenes = data.scenes.filter((scene) => (state.ui.sceneFilter === 'Wszystkie' || scene.category === state.ui.sceneFilter) && `${scene.name} ${scene.description}`.toLowerCase().includes(query));
    $('#sceneGrid').innerHTML = scenes.map((scene) => `<article class="asset-card" aria-selected="${state.config.sceneId === scene.id}">
      ${sceneThumb(scene)}
      <div class="asset-card__body"><p class="asset-card__eyebrow">${escapeHtml(scene.category)}</p><h3>${escapeHtml(scene.name)}</h3><p>${escapeHtml(scene.description)}</p>
      <div class="asset-card__actions"><button class="studio-button ${state.config.sceneId === scene.id ? 'studio-button--primary' : ''}" type="button" data-action="select-scene" data-id="${scene.id}">${state.config.sceneId === scene.id ? 'Wybrano' : 'Użyj scenerii'}</button></div></div>
    </article>`).join('') || '<div class="empty-state">Brak scenerii dla tego wyszukiwania.</div>';
  }

  function renderMotions() {
    const query = state.ui.motionSearch.toLowerCase();
    const motions = data.motions.filter((motion) => `${motion.name} ${motion.description}`.toLowerCase().includes(query));
    $('#motionGrid').innerHTML = motions.map((motion, index) => `<article class="asset-card motion-card">
      <div class="motion-card__top"><h3>${escapeHtml(motion.name)}</h3><span class="motion-card__number">${String(data.motions.indexOf(motion) + 1).padStart(2, '0')}</span></div>
      <p>${escapeHtml(motion.description)}</p><button class="studio-button" type="button" data-action="add-motion" data-id="${motion.id}">+ Dodaj do sekwencji</button>
    </article>`).join('') || '<div class="empty-state">Brak ruchu dla tego wyszukiwania.</div>';
    renderSequences();
  }

  function sequenceMarkup() {
    if (!state.config.motions.length) return '<li class="sequence-list__empty">Dodaj ruch z biblioteki. Możesz też wygenerować scenę ze statyczną, pewną pozą.</li>';
    return state.config.motions.map((id, index) => {
      const motion = byId(data.motions, id);
      return `<li><span title="${escapeHtml(motion.name)}">${escapeHtml(motion.name)}</span>
        <button type="button" data-action="move-motion" data-index="${index}" data-direction="-1" aria-label="Przesuń wyżej" ${index === 0 ? 'disabled' : ''}>↑</button>
        <button type="button" data-action="move-motion" data-index="${index}" data-direction="1" aria-label="Przesuń niżej" ${index === state.config.motions.length - 1 ? 'disabled' : ''}>↓</button>
        <button type="button" data-action="remove-motion" data-index="${index}" aria-label="Usuń">×</button></li>`;
    }).join('');
  }

  function renderSequences() {
    $('#sequenceList').innerHTML = sequenceMarkup();
    $('#sequenceListMotion').innerHTML = sequenceMarkup();
    $('#timelineBeats').innerHTML = (state.config.motions.length ? state.config.motions : ['static-pose']).map((id) => {
      const motion = byId(data.motions, id);
      return `<span>${escapeHtml(motion ? motion.name : 'Statyczna poza')}</span>`;
    }).join('');
  }

  function renderEffects() {
    $('#effectGrid').innerHTML = data.effects.map((effect) => {
      const active = state.config.effects.includes(effect.id);
      return `<article class="asset-card effect-card" aria-selected="${active}"><button class="effect-toggle" type="button" data-action="toggle-effect" data-id="${effect.id}" aria-pressed="${active}"><span><h3>${escapeHtml(effect.name)}</h3></span><i></i></button><p>${escapeHtml(effect.description)}</p></article>`;
    }).join('');
    $('#effectCount').textContent = `${state.config.effects.length} aktywnych`;
  }

  function renderCameras() {
    const icons = ['◉', '◐', '▯', '▱', '△', '▽', 'FRONT', 'SIDE', 'TRACK', 'ZOOM', '360°', 'CINEMA', 'DRONE', 'OTS', 'MACRO'];
    $('#cameraGrid').innerHTML = data.cameras.map((camera, index) => `<article class="asset-card camera-card" aria-selected="${state.config.camera === camera.id}">
      <div class="camera-card__frame" aria-hidden="true">${icons[index]}</div><h3>${escapeHtml(camera.name)}</h3><p>${escapeHtml(camera.description)}</p>
      <div class="asset-card__actions"><button class="studio-button ${state.config.camera === camera.id ? 'studio-button--primary' : ''}" type="button" data-action="select-camera" data-id="${camera.id}">${state.config.camera === camera.id ? 'Aktywna kamera' : 'Wybierz ujęcie'}</button></div>
    </article>`).join('');
  }

  function renderOutfits() {
    $('#outfitGrid').innerHTML = data.outfits.map((outfit) => `<article class="asset-card outfit-card" aria-selected="${state.config.outfit === outfit.id}">
      <div class="outfit-card__swatch" aria-hidden="true"></div><div><h3>${escapeHtml(outfit.name)}</h3><p>${escapeHtml(outfit.description)}</p>
      <div class="asset-card__actions"><button class="studio-button ${state.config.outfit === outfit.id ? 'studio-button--primary' : ''}" type="button" data-action="select-outfit" data-id="${outfit.id}">${state.config.outfit === outfit.id ? 'Wybrany' : 'Wybierz'}</button></div></div>
    </article>`).join('');
  }

  function renderLooks() {
    $('#lookGrid').innerHTML = data.looks.map((look) => {
      const outfit = byId(data.outfits, look.outfit);
      return `<article class="asset-card look-card"><div class="asset-card__body"><p class="asset-card__eyebrow">${escapeHtml(look.category)} · ${escapeHtml(outfit.name)}</p><h3>${escapeHtml(look.name)}</h3><p>${escapeHtml(look.description)}</p>
        <div class="asset-card__actions"><button class="studio-button" type="button" data-action="use-look" data-id="${look.id}">Wczytaj look</button></div></div></article>`;
    }).join('');
  }

  function renderConcepts() {
    const categories = ['Wszystkie', ...new Set(data.concepts.map((concept) => concept.category))];
    $('#conceptFilters').innerHTML = categories.map((category) => `<button class="filter-chip" type="button" data-concept-filter="${escapeHtml(category)}" aria-pressed="${state.ui.conceptFilter === category}">${escapeHtml(category)}</button>`).join('');
    const query = state.ui.conceptSearch.toLowerCase();
    const concepts = data.concepts.filter((concept) => (state.ui.conceptFilter === 'Wszystkie' || concept.category === state.ui.conceptFilter)
      && (!state.ui.favoritesOnly || state.favorites.has(concept.id))
      && `${concept.name} ${concept.description} ${concept.category}`.toLowerCase().includes(query));
    $('#conceptStatus').textContent = `${concepts.length} z ${data.concepts.length} koncepcji · prompty dopasowane do: ${modelFor(state.config).name}`;
    $('#conceptGrid').innerHTML = concepts.map((concept) => {
      const scene = byId(data.scenes, concept.scene);
      const favorite = state.favorites.has(concept.id);
      const prompt = buildPrompt(conceptConfig(concept));
      return `<article class="asset-card concept-card">${sceneThumb(scene)}
        <div class="asset-card__body"><p class="asset-card__eyebrow">${escapeHtml(concept.category)} · ${escapeHtml(scene.name)}</p><h3>${escapeHtml(concept.name)}</h3><p>${escapeHtml(concept.description)}</p>
        <div class="asset-card__actions"><button class="studio-button studio-button--primary" type="button" data-action="use-concept" data-id="${concept.id}">Edytuj</button>
          <button class="studio-button" type="button" data-action="copy-concept" data-id="${concept.id}">Kopiuj prompt</button>
          <button class="studio-button favorite-button" type="button" data-action="favorite-concept" data-id="${concept.id}" aria-pressed="${favorite}">${favorite ? '★' : '☆'}</button></div></div>
        <details class="concept-card__prompt"><summary>Pokaż prompt</summary><p>${escapeHtml(prompt)}</p></details>
      </article>`;
    }).join('') || '<div class="empty-state">Brak koncepcji. Zmień filtr lub dodaj ulubione.</div>';
  }

  function renderPromos() {
    $('#promoGrid').innerHTML = data.promos.map((promo) => {
      const scene = byId(data.scenes, promo.scene);
      return `<article class="asset-card">${sceneThumb(scene)}<div class="asset-card__body"><p class="asset-card__eyebrow">${escapeHtml(promo.category)} · ${promo.duration}s · ${promo.ratio}</p><h3>${escapeHtml(promo.name)}</h3><p>${promo.motion.length} beaty ruchu · ${promo.effect.length} efekty · ${escapeHtml(cameraFor({ camera: promo.camera }).name)}</p>
        <div class="asset-card__actions"><button class="studio-button studio-button--primary" type="button" data-action="use-promo" data-id="${promo.id}">Użyj szablonu</button></div></div></article>`;
    }).join('');
  }

  function renderArtworks() {
    const categories = ['Wszystkie', ...new Set(data.artworks.map((artwork) => artwork.category))];
    $('#artworkFilters').innerHTML = categories.map((category) => `<button class="filter-chip" type="button" data-artwork-filter="${escapeHtml(category)}" aria-pressed="${state.ui.artworkFilter === category}">${escapeHtml(category)}</button>`).join('');
    const artworks = data.artworks.filter((artwork) => state.ui.artworkFilter === 'Wszystkie' || artwork.category === state.ui.artworkFilter);
    $('#artworkStatus').textContent = `${artworks.length} materiałów · osobne pliki high-res`;
    $('#artworkGrid').innerHTML = artworks.map((artwork) => `<article class="asset-card artwork-card">
      <a class="artwork-card__image" href="${encodePath(artwork.file)}" target="_blank" rel="noopener" aria-label="Otwórz: ${escapeHtml(artwork.name)}"><img src="${encodePath(artwork.thumb)}" alt="${escapeHtml(artwork.name)}" loading="lazy"></a>
      <div class="asset-card__body"><p class="asset-card__eyebrow">${escapeHtml(artwork.category)} · ${escapeHtml(artwork.ratio)}</p><h3>${escapeHtml(artwork.name)}</h3><p>${escapeHtml(artwork.description)}</p>
      <div class="asset-card__actions"><a class="studio-button studio-button--primary" href="${encodePath(artwork.file)}" download>Pobierz</a><button class="studio-button" type="button" data-action="use-artwork" data-id="${artwork.id}">Do kreatora</button><button class="studio-button" type="button" data-action="copy-artwork" data-id="${artwork.id}">Prompt</button></div></div>
    </article>`).join('');
  }

  function projectItem(item, source) {
    const date = new Date(item.updatedAt || item.createdAt || Date.now()).toLocaleString('pl-PL', { dateStyle: 'short', timeStyle: 'short' });
    return `<article class="project-item"><div class="project-item__main"><strong>${escapeHtml(item.config?.name || item.name || 'Projekt')}</strong><small>${escapeHtml(date)} · ${escapeHtml(modelFor(item.config || defaultConfig).name)}</small></div>
      <button class="studio-button" type="button" data-action="load-${source}" data-id="${item.id}">Wczytaj</button>
      ${source === 'saved' ? `<button class="studio-button" type="button" data-action="delete-saved" data-id="${item.id}" aria-label="Usuń">×</button>` : ''}</article>`;
  }

  function renderProjects() {
    $('#savedCount').textContent = state.saved.length;
    $('#favoriteCount').textContent = state.favorites.size;
    $('#savedProjects').innerHTML = state.saved.length ? state.saved.map((item) => projectItem(item, 'saved')).join('') : '<div class="empty-state">Brak zapisanych projektów. Kliknij „Zapisz projekt”, aby zachować konfigurację.</div>';
    $('#historyProjects').innerHTML = state.history.length ? state.history.map((item) => projectItem(item, 'history')).join('') : '<div class="empty-state">Historia jest pusta. GENERUJ PROJEKT zapisze tutaj automatyczną migawkę.</div>';
    const favorites = data.concepts.filter((concept) => state.favorites.has(concept.id));
    $('#favoriteProjects').innerHTML = favorites.length ? favorites.map((concept) => `<article class="project-item"><div class="project-item__main"><strong>${escapeHtml(concept.name)}</strong><small>${escapeHtml(concept.category)}</small></div><button class="studio-button" type="button" data-action="use-concept" data-id="${concept.id}">Otwórz</button></article>`).join('') : '<div class="empty-state">Kliknij gwiazdkę przy koncepcji, aby dodać ją do ulubionych.</div>';
  }

  function renderInspector() {
    const scene = sceneFor(state.config);
    const model = modelFor(state.config);
    $('#projectName').value = state.config.name;
    $('#modelSelect').value = state.config.model;
    $('#ratioSelect').value = state.config.ratio;
    $('#durationInput').value = state.config.duration;
    $('#durationInput').disabled = !model.duration;
    $('#modelNote').textContent = model.note;
    $('#customPrompt').value = state.config.custom;
    $('#sceneSelect').value = state.config.sceneId;
    $('#referenceSelect').value = state.config.reference;
    $('#previewScene').textContent = scene.name;
    $('#previewRatio').textContent = state.config.ratio;
    $('#quickSummary').innerHTML = [
      scene.name, cameraFor(state.config).name, outfitFor(state.config).name,
      `${state.config.motions.length} ruchy`, `${state.config.effects.length} efekty`
    ].map((item) => `<span>${escapeHtml(item)}</span>`).join('');
    $('#inspectorSelection').innerHTML = [
      ['Sceneria', scene.name], ['Kamera', cameraFor(state.config).name], ['Strój', outfitFor(state.config).name],
      ['Sekwencja', `${state.config.motions.length} / 8`], ['Efekty', `${state.config.effects.length} / 10`]
    ].map(([label, value]) => `<div><span>${label}</span><strong>${escapeHtml(value)}</strong></div>`).join('');
    if (document.activeElement !== $('#promptOutput')) $('#promptOutput').value = state.prompt;
    $('#negativeOutput').value = negativePrompt();
    $('#previewFrame').style.aspectRatio = state.config.ratio.replace(':', ' / ');
    resizeCanvas();
  }

  function render() {
    renderScenes();
    renderMotions();
    renderEffects();
    renderCameras();
    renderOutfits();
    renderLooks();
    renderConcepts();
    renderPromos();
    renderArtworks();
    renderProjects();
    renderSequences();
    renderInspector();
    drawScene(state.playOffset);
  }

  function addMotion(id) {
    if (state.config.motions.length >= 8) return toast('Sekwencja może mieć maksymalnie 8 ruchów.');
    updateConfig({ motions: [...state.config.motions, id], conceptId: null });
  }

  function saveProject() {
    const item = { id: uid(), config: { ...state.config }, prompt: state.prompt, updatedAt: new Date().toISOString() };
    state.saved = [item, ...state.saved.filter((project) => project.config.name !== state.config.name)].slice(0, 40);
    storage.set(KEYS.saved, state.saved);
    renderProjects();
    toast('Projekt zapisany w tej przeglądarce.');
  }

  function addHistory() {
    const item = { id: uid(), config: { ...state.config }, prompt: state.prompt, createdAt: new Date().toISOString() };
    state.history = [item, ...state.history].slice(0, 30);
    storage.set(KEYS.history, state.history);
    renderProjects();
  }

  function loadProject(item) {
    if (!item?.config) return;
    state.config = normalizeConfig(item.config);
    state.prompt = typeof item.prompt === 'string' ? item.prompt : buildPrompt(state.config);
    refreshPrompt();
    switchView('builder');
    toast('Wczytano projekt.');
  }

  function randomize(all = true) {
    const pick = (list) => list[Math.floor(Math.random() * list.length)];
    const motionCount = 1 + Math.floor(Math.random() * 3);
    const effectCount = Math.floor(Math.random() * 4);
    const motions = Array.from({ length: motionCount }, () => pick(data.motions).id);
    const effects = Array.from({ length: effectCount }, () => pick(data.effects).id).filter((id, index, list) => list.indexOf(id) === index);
    const scene = pick(data.scenes);
    updateConfig({
      sceneId: all ? scene.id : state.config.sceneId,
      reference: all ? pick(data.references.views).file : state.config.reference,
      camera: all ? pick(data.cameras).id : state.config.camera,
      outfit: all ? pick(data.outfits).id : state.config.outfit,
      motions, effects, conceptId: null,
      name: all ? `Random: ${scene.name}` : state.config.name
    });
    switchView('builder');
    toast('Wylosowano spójną kombinację.');
  }

  async function copyText(text, message = 'Prompt skopiowany.') {
    try {
      await navigator.clipboard.writeText(text);
      toast(message);
    } catch (_) {
      const area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      const ok = document.execCommand('copy');
      area.remove();
      toast(ok ? message : 'Nie udało się skopiować. Zaznacz prompt ręcznie.');
    }
  }

  function downloadBlob(blob, filename) {
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  }

  function fileSlug() {
    return state.config.name.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'bielon-scene';
  }

  function exportSettings() {
    const payload = { format: 'bielon-character-studio', version: 2, exportedAt: new Date().toISOString(), config: state.config, prompt: state.prompt, references: [data.references.canonical, ...data.references.photos] };
    downloadBlob(new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' }), `${fileSlug()}.json`);
    toast('Wyeksportowano ustawienia JSON.');
  }

  function importSettings(file) {
    const reader = new FileReader();
    reader.addEventListener('load', () => {
      try {
        const payload = JSON.parse(String(reader.result));
        if (payload.format !== 'bielon-character-studio' || !payload.config) throw new Error('format');
        state.config = normalizeConfig(payload.config);
        state.prompt = typeof payload.prompt === 'string' ? payload.prompt : buildPrompt(state.config);
        refreshPrompt();
        switchView('builder');
        toast('Zaimportowano konfigurację.');
      } catch (_) { toast('Nieprawidłowy plik konfiguracji Bielon Studio.'); }
    });
    reader.readAsText(file);
  }

  /* Renderer animatyku: zawsze używa kanonicznych cutoutów, nigdy zastępczej sylwetki. */
  function getImage(path) {
    if (imageCache.has(path)) return imageCache.get(path);
    const image = new Image();
    image.addEventListener('load', () => { state.dirty = true; });
    image.src = encodePath(path);
    imageCache.set(path, image);
    return image;
  }

  function resizeCanvas() {
    const sizes = { '16:9': [960, 540], '9:16': [540, 960], '1:1': [720, 720], '4:5': [720, 900], '2:3': [720, 1080] };
    const [width, height] = sizes[state.config.ratio];
    if (canvas.width !== width || canvas.height !== height) { canvas.width = width; canvas.height = height; }
  }

  function rgba(hex, alpha) {
    const value = hex.replace('#', '');
    const number = parseInt(value.length === 3 ? value.split('').map((c) => c + c).join('') : value, 16);
    return `rgba(${(number >> 16) & 255},${(number >> 8) & 255},${number & 255},${alpha})`;
  }

  function seeded(index) {
    const value = Math.sin(index * 127.1 + 311.7) * 43758.5453;
    return value - Math.floor(value);
  }

  function drawEnvironment(context, scene, w, h, t) {
    const gradient = context.createLinearGradient(0, 0, w, h);
    gradient.addColorStop(0, scene.dark);
    gradient.addColorStop(.55, rgba(scene.color, .24));
    gradient.addColorStop(1, '#09090d');
    context.fillStyle = gradient;
    context.fillRect(0, 0, w, h);

    const glow = context.createRadialGradient(w * .72, h * .22, 0, w * .72, h * .22, w * .55);
    glow.addColorStop(0, rgba(scene.color, .34));
    glow.addColorStop(1, rgba(scene.color, 0));
    context.fillStyle = glow;
    context.fillRect(0, 0, w, h);

    context.save();
    context.globalAlpha = .26;
    context.strokeStyle = rgba(scene.color, .6);
    context.lineWidth = Math.max(1, w / 700);
    const horizon = h * .59;
    for (let i = 0; i < 11; i++) {
      const x = (i / 10) * w;
      context.beginPath(); context.moveTo(w / 2, horizon); context.lineTo(x, h); context.stroke();
    }
    for (let i = 0; i < 8; i++) {
      const y = horizon + Math.pow(i / 7, 1.7) * (h - horizon);
      context.beginPath(); context.moveTo(0, y); context.lineTo(w, y); context.stroke();
    }
    context.restore();

    const art = scene.art;
    if (['city', 'street', 'future', 'industrial'].includes(art)) {
      for (let i = 0; i < 16; i++) {
        const bw = w * (.035 + seeded(i) * .055);
        const bh = h * (.12 + seeded(i + 30) * .37);
        const x = i * w / 15 - bw / 2;
        context.fillStyle = `rgba(8,10,17,${.48 + seeded(i + 5) * .35})`;
        context.fillRect(x, horizon - bh, bw, bh);
        context.fillStyle = rgba(i % 3 ? scene.color : '#f5b942', .45);
        for (let wy = horizon - bh + 12; wy < horizon - 9; wy += 17) context.fillRect(x + 6, wy, Math.max(2, bw - 12), 2);
      }
    }
    if (['crowd', 'stadium', 'concert', 'cage', 'carpet'].includes(art)) {
      for (let row = 0; row < 4; row++) {
        const y = h * (.24 + row * .075);
        for (let i = 0; i < 32; i++) {
          const x = (i + (row % 2) * .5) * w / 31;
          context.beginPath(); context.fillStyle = `rgba(255,255,255,${.09 + seeded(i + row * 40) * .24})`;
          context.arc(x, y + seeded(i + 8) * 6, 1.5 + seeded(i) * 2.3, 0, Math.PI * 2); context.fill();
        }
      }
    }
    if (art === 'cage') {
      context.save(); context.strokeStyle = 'rgba(220,225,235,.3)'; context.lineWidth = 2;
      for (let x = 0; x < w; x += 32) { context.beginPath(); context.moveTo(x, 0); context.lineTo(x + 30, h * .65); context.stroke(); }
      for (let y = 20; y < h * .65; y += 29) { context.beginPath(); context.moveTo(0, y); context.lineTo(w, y); context.stroke(); }
      context.restore();
    }
    if (['screen', 'stream', 'gaming', 'photo', 'mic'].includes(art)) {
      context.fillStyle = 'rgba(6,8,13,.65)';
      context.fillRect(w * .06, h * .14, w * .33, h * .31);
      context.strokeStyle = rgba(scene.color, .45); context.strokeRect(w * .06, h * .14, w * .33, h * .31);
      context.fillStyle = rgba(scene.color, .12); context.fillRect(w * .09, h * .18, w * .27, h * .19);
      if (art === 'mic' || art === 'stream') {
        context.strokeStyle = 'rgba(220,220,230,.5)'; context.lineWidth = 5; context.beginPath(); context.moveTo(w * .18, h * .65); context.lineTo(w * .27, h * .34); context.stroke();
        context.fillStyle = '#24242b'; context.beginPath(); context.ellipse(w * .28, h * .31, 17, 29, -.4, 0, Math.PI * 2); context.fill();
      }
    }
    if (['gym', 'training', 'mma', 'locker', 'backstage', 'garage'].includes(art)) {
      context.strokeStyle = 'rgba(230,230,235,.25)'; context.lineWidth = 7;
      context.beginPath(); context.moveTo(w * .12, h * .19); context.lineTo(w * .12, h * .64); context.stroke();
      context.fillStyle = 'rgba(15,15,20,.8)'; context.fillRect(w * .055, h * .31, w * .13, h * .27);
      context.fillStyle = rgba(scene.color, .35); context.fillRect(w * .07, h * .34, w * .1, 4);
    }
    if (art === 'car') {
      context.fillStyle = 'rgba(5,6,10,.82)'; context.beginPath(); context.ellipse(w * .25, h * .72, w * .23, h * .09, 0, 0, Math.PI * 2); context.fill();
      context.fillStyle = rgba(scene.color, .22); context.beginPath(); context.ellipse(w * .24, h * .69, w * .17, h * .045, 0, 0, Math.PI * 2); context.fill();
      context.fillStyle = '#09090c'; context.beginPath(); context.arc(w * .12, h * .77, 23, 0, Math.PI * 2); context.arc(w * .37, h * .77, 23, 0, Math.PI * 2); context.fill();
    }
    if (art === 'beach' || art === 'forest') {
      context.fillStyle = art === 'beach' ? 'rgba(31,177,198,.3)' : 'rgba(25,84,48,.42)';
      context.fillRect(0, horizon, w, h - horizon);
      if (art === 'forest') {
        for (let i = 0; i < 18; i++) {
          const x = seeded(i + 2) * w;
          const height = h * (.2 + seeded(i + 9) * .35);
          context.fillStyle = 'rgba(6,25,17,.65)'; context.fillRect(x, horizon - height, 9 + seeded(i) * 13, height);
          context.beginPath(); context.arc(x, horizon - height, 35 + seeded(i) * 35, 0, Math.PI * 2); context.fill();
        }
      } else {
        context.fillStyle = rgba('#f5b942', .65); context.beginPath(); context.arc(w * .76, h * .2, 43, 0, Math.PI * 2); context.fill();
      }
    }

    context.save();
    context.globalAlpha = .12;
    context.fillStyle = '#fff';
    for (let i = 0; i < 80; i++) context.fillRect(seeded(i) * w, seeded(i + 100) * h, 1, 1);
    context.restore();
  }

  function drawCharacter(context, w, h, t) {
    const view = data.references.views.find((item) => item.file === state.config.reference) || data.references.views[0];
    const image = getImage(view.cutout);
    if (!image.complete || !image.naturalWidth) return;
    const camera = state.config.camera;
    const motions = state.config.motions;
    let targetH = h * .77;
    if (camera === 'wide') targetH = h * .46;
    if (camera === 'medium') targetH = h * 1.28;
    if (camera === 'close-up') targetH = h * 2.15;
    const ratio = image.naturalWidth / image.naturalHeight;
    let targetW = targetH * ratio;
    let x = (w - targetW) / 2;
    let y = h * .94 - targetH;
    if (camera === 'medium' || camera === 'over-shoulder') y = h * 1.18 - targetH;
    if (camera === 'close-up' || camera === 'macro') y = h * .67 - targetH;
    if (camera === 'over-shoulder') x += w * .09;
    let rotation = 0;
    let scale = 1;
    const phase = (t % Math.max(1, state.config.duration)) / Math.max(1, state.config.duration);
    if (motions.includes('walk-toward')) scale *= .87 + phase * .17;
    if (motions.includes('walk-away')) scale *= 1.05 - phase * .18;
    if (motions.includes('walk-side')) x += (phase - .5) * w * .48;
    if (motions.includes('run')) { x += (phase - .5) * w * .35; y += Math.abs(Math.sin(t * 8)) * -10; }
    if (motions.includes('jump')) y -= Math.sin(phase * Math.PI) * h * .26;
    if (motions.includes('stage-entrance')) x += (1 - Math.min(1, phase * 1.7)) * -w * .38;
    if (motions.includes('wave') || motions.includes('joy')) rotation = Math.sin(t * 3) * .012;
    if (motions.includes('laugh') || motions.includes('surprise')) y += Math.sin(t * 6) * 2;
    if (camera === 'push-in') scale *= 1 + phase * .1;
    if (camera === 'orbit') { x += Math.sin(phase * Math.PI * 2) * w * .055; scale *= 1 + Math.cos(phase * Math.PI * 2) * .035; }
    if (camera === 'tracking') x += Math.sin(phase * Math.PI) * w * .04;
    if (camera === 'low-angle') y += h * .025;
    if (camera === 'high-angle') y -= h * .025;
    if (state.config.effects.includes('camera-shake') && state.playing) { x += Math.sin(t * 47) * 4; y += Math.cos(t * 39) * 3; }

    context.save();
    context.translate(x + targetW / 2, y + targetH / 2);
    context.rotate(rotation);
    context.scale(scale, scale);
    if (!['close-up', 'medium'].includes(camera)) {
      context.save();
      context.globalAlpha = .3;
      context.fillStyle = '#000';
      context.beginPath(); context.ellipse(0, targetH * .46, targetW * .36, targetH * .035, 0, 0, Math.PI * 2); context.fill();
      context.restore();
    }
    context.shadowColor = 'rgba(0,0,0,.5)';
    context.shadowBlur = 18;
    context.shadowOffsetY = 8;
    context.drawImage(image, -targetW / 2, -targetH / 2, targetW, targetH);
    context.restore();
  }

  function drawEffects(context, w, h, t, foreground) {
    const active = state.config.effects;
    if (!foreground && active.includes('spotlights')) {
      context.save(); context.globalCompositeOperation = 'screen';
      [.12, .84].forEach((position, index) => {
        const gradient = context.createLinearGradient(w * position, 0, w * (position + (index ? -.2 : .2)), h);
        gradient.addColorStop(0, 'rgba(255,244,210,.28)'); gradient.addColorStop(1, 'rgba(255,244,210,0)');
        context.fillStyle = gradient; context.beginPath(); context.moveTo(w * position, 0); context.lineTo(w * (position + (index ? -.34 : .34)), h); context.lineTo(w * (position + (index ? -.08 : .08)), h); context.closePath(); context.fill();
      });
      context.restore();
    }
    if (!foreground && active.includes('lasers')) {
      context.save(); context.globalCompositeOperation = 'screen'; context.lineWidth = 2;
      for (let i = 0; i < 7; i++) {
        context.strokeStyle = i % 2 ? 'rgba(32,201,212,.55)' : 'rgba(229,50,45,.55)';
        context.beginPath(); context.moveTo(w * seeded(i), 0); context.lineTo(w * (.15 + seeded(i + 20) * .7), h * .7); context.stroke();
      }
      context.restore();
    }
    if (foreground && active.includes('fog')) {
      const fog = context.createLinearGradient(0, h * .67, 0, h);
      fog.addColorStop(0, 'rgba(210,220,230,0)'); fog.addColorStop(1, 'rgba(210,220,230,.24)');
      context.fillStyle = fog; context.fillRect(0, h * .62, w, h * .38);
    }
    if (foreground && active.includes('particles')) {
      context.fillStyle = 'rgba(255,235,190,.65)';
      for (let i = 0; i < 36; i++) {
        const x = seeded(i + 3) * w + Math.sin(t + i) * 5;
        const y = ((seeded(i + 50) * h - t * (4 + seeded(i) * 9)) % h + h) % h;
        context.fillRect(x, y, 1 + seeded(i) * 2, 1 + seeded(i) * 2);
      }
    }
    if (!foreground && active.includes('sparks')) {
      context.strokeStyle = 'rgba(245,185,66,.8)'; context.lineWidth = 2;
      for (let i = 0; i < 20; i++) {
        const x = seeded(i + 5) * w;
        const y = seeded(i + 70) * h * .65;
        context.beginPath(); context.moveTo(x, y); context.lineTo(x + 5 + seeded(i) * 12, y - 9 - seeded(i) * 13); context.stroke();
      }
    }
    if (!foreground && active.includes('fire')) {
      const fire = context.createLinearGradient(0, h * .45, 0, h);
      fire.addColorStop(0, 'rgba(229,50,45,0)'); fire.addColorStop(1, 'rgba(229,80,30,.36)');
      context.fillStyle = fire; context.fillRect(0, h * .5, w, h * .5);
    }
    if (!foreground && active.includes('lightning')) {
      context.strokeStyle = 'rgba(160,220,255,.75)'; context.lineWidth = 3; context.shadowBlur = 15; context.shadowColor = '#8bd9ff';
      for (let bolt = 0; bolt < 2; bolt++) {
        let x = w * (.16 + bolt * .65); let y = 0;
        context.beginPath(); context.moveTo(x, y);
        for (let i = 0; i < 6; i++) { x += (seeded(i + bolt * 8) - .5) * 60; y += h * .08; context.lineTo(x, y); }
        context.stroke();
      }
      context.shadowBlur = 0;
    }
    if (foreground && active.includes('energy')) {
      context.save(); context.globalCompositeOperation = 'screen'; context.strokeStyle = 'rgba(32,201,212,.55)'; context.lineWidth = 3;
      for (let i = 0; i < 3; i++) {
        context.beginPath();
        for (let x = 0; x <= w; x += 15) { const y = h * (.3 + i * .15) + Math.sin(x * .018 + t * 2 + i) * 20; if (!x) context.moveTo(x, y); else context.lineTo(x, y); }
        context.stroke();
      }
      context.restore();
    }
    if (foreground && active.includes('flares')) {
      const flare = context.createRadialGradient(w * .78, h * .2, 0, w * .78, h * .2, w * .18);
      flare.addColorStop(0, 'rgba(255,255,255,.5)'); flare.addColorStop(.08, 'rgba(245,185,66,.2)'); flare.addColorStop(1, 'rgba(245,185,66,0)');
      context.fillStyle = flare; context.fillRect(0, 0, w, h);
    }
    if (foreground && active.includes('motion-blur')) {
      context.strokeStyle = 'rgba(255,255,255,.09)'; context.lineWidth = 2;
      for (let i = 0; i < 17; i++) { const y = seeded(i) * h; context.beginPath(); context.moveTo(0, y); context.lineTo(w * .25 * seeded(i + 2), y); context.stroke(); }
    }
    if (foreground && active.includes('impact')) {
      context.save(); context.translate(w * .75, h * .42); context.rotate(t * .1); context.fillStyle = 'rgba(245,185,66,.5)';
      context.beginPath(); for (let i = 0; i < 16; i++) { const radius = i % 2 ? 15 : 47; const angle = i * Math.PI / 8; context.lineTo(Math.cos(angle) * radius, Math.sin(angle) * radius); } context.closePath(); context.fill(); context.restore();
    }
    if (!foreground && active.includes('entrance')) {
      const entrance = context.createRadialGradient(w / 2, h * .55, 0, w / 2, h * .55, h * .65);
      entrance.addColorStop(0, 'rgba(255,255,255,.18)'); entrance.addColorStop(1, 'rgba(255,255,255,0)'); context.fillStyle = entrance; context.fillRect(0, 0, w, h);
    }
    if (foreground && active.includes('time-stop')) { context.fillStyle = 'rgba(32,201,212,.07)'; context.fillRect(0, 0, w, h); }
    if (foreground && active.includes('depth-3d')) {
      context.fillStyle = 'rgba(5,5,10,.25)'; context.beginPath(); context.moveTo(0, 0); context.lineTo(w * .08, 0); context.lineTo(w * .16, h); context.lineTo(0, h); context.fill();
      context.beginPath(); context.moveTo(w, 0); context.lineTo(w * .92, 0); context.lineTo(w * .84, h); context.lineTo(w, h); context.fill();
    }
    if (foreground && active.includes('chrome-type')) {
      const chrome = context.createLinearGradient(0, h * .09, 0, h * .18); chrome.addColorStop(0, '#71757e'); chrome.addColorStop(.45, '#f4f5f7'); chrome.addColorStop(.55, '#7d828d'); chrome.addColorStop(1, '#d4d7dc');
      context.fillStyle = chrome; context.globalAlpha = .55; context.fillRect(w * .08, h * .1, w * .26, h * .018);
    }
    if (!foreground && active.includes('metal')) {
      context.fillStyle = 'rgba(150,155,165,.12)'; for (let i = 0; i < 5; i++) context.fillRect(w * (.04 + i * .04), h * .17, w * .012, h * .5);
    }
    if (foreground && active.includes('glitch')) {
      for (let i = 0; i < 6; i++) { const y = seeded(i + Math.floor(t * 4)) * h; context.fillStyle = i % 2 ? 'rgba(32,201,212,.13)' : 'rgba(229,50,45,.13)'; context.fillRect(seeded(i) * w * .3, y, w * (.15 + seeded(i + 2) * .3), 3 + seeded(i) * 6); }
    }
    if (foreground && active.includes('transitions')) {
      const edge = Math.max(0, Math.sin(t * Math.PI / state.config.duration)) * w * .05;
      context.fillStyle = 'rgba(5,5,9,.65)'; context.fillRect(0, 0, edge, h); context.fillRect(w - edge, 0, edge, h);
    }
    if (foreground && active.includes('neon')) {
      context.strokeStyle = 'rgba(32,201,212,.45)'; context.lineWidth = 3; context.shadowBlur = 16; context.shadowColor = '#20c9d4'; context.strokeRect(9, 9, w - 18, h - 18); context.shadowBlur = 0;
    }
    if (!foreground && active.includes('stadium-lights')) {
      for (let i = 0; i < 6; i++) { context.fillStyle = 'rgba(255,248,220,.7)'; context.beginPath(); context.arc(w * (.1 + i * .16), h * .12, 4, 0, Math.PI * 2); context.fill(); }
    }
  }

  function drawScene(time) {
    if (!ctx) return;
    const w = canvas.width;
    const h = canvas.height;
    const scene = sceneFor(state.config);
    ctx.save();
  drawEnvironment(ctx, scene, w, h, time);
    drawEffects(ctx, w, h, time, false);
    drawCharacter(ctx, w, h, time);
    drawEffects(ctx, w, h, time, true);
    ctx.restore();
    const progress = clamp(time / state.config.duration, 0, 1);
    $('#timelineProgress').style.width = `${progress * 100}%`;
    $('#timelinePlayhead').style.left = `${progress * 100}%`;
    $('#previewTime').textContent = `00:${String(Math.floor(time)).padStart(2, '0')} / 00:${String(state.config.duration).padStart(2, '0')}`;
  }

  function animationLoop(now) {
    if (state.playing) {
      const elapsed = state.playOffset + (now - state.playStarted) / 1000;
      if (elapsed >= state.config.duration) {
        state.playOffset = state.config.duration;
        state.playing = false;
        $('#playPreview').textContent = '▶ Odtwórz';
      } else state.playOffset = elapsed;
    }
    drawScene(state.playOffset);
    requestAnimationFrame(animationLoop);
  }

  function togglePlayback(forceRestart = false) {
    if (state.playing && !forceRestart) {
      state.playOffset += (performance.now() - state.playStarted) / 1000;
      state.playing = false;
      state.dirty = true;
      $('#playPreview').textContent = '▶ Wznów';
      return;
    }
    if (state.playOffset >= state.config.duration || forceRestart) state.playOffset = 0;
    state.playStarted = performance.now();
    state.playing = true;
    $('#playPreview').textContent = '❚❚ Pauza';
  }

  function exportPng() {
    drawScene(state.playOffset);
    canvas.toBlob((blob) => {
      if (!blob) return toast('Nie udało się wyeksportować PNG.');
      downloadBlob(blob, `${fileSlug()}.png`);
      toast('Wyeksportowano klatrę PNG z referencyjną postacią.');
    }, 'image/png');
  }

  function exportWebm() {
    if (state.recording) return;
    if (!canvas.captureStream || !window.MediaRecorder) return toast('Ta przeglądarka nie obsługuje MediaRecorder. Użyj Chrome lub Edge.');
    const mimeType = ['video/webm;codecs=vp9', 'video/webm;codecs=vp8', 'video/webm'].find((type) => MediaRecorder.isTypeSupported(type));
    if (!mimeType) return toast('Brak obsługiwanego enkodera WebM.');
    state.recording = true;
    const button = $('#exportWebm');
    button.disabled = true;
    button.textContent = 'Nagrywanie…';
    $('#renderStatus').textContent = 'Trwa eksport animatyku WebM';
    const stream = canvas.captureStream(30);
    const recorder = new MediaRecorder(stream, { mimeType, videoBitsPerSecond: 6_000_000 });
    const chunks = [];
    recorder.addEventListener('dataavailable', (event) => { if (event.data.size) chunks.push(event.data); });
    recorder.addEventListener('stop', () => {
      const blob = new Blob(chunks, { type: 'video/webm' });
      downloadBlob(blob, `${fileSlug()}-animatic.webm`);
      state.recording = false;
      button.disabled = false;
      button.textContent = 'Eksport WebM';
      $('#renderStatus').textContent = 'Referencje gotowe';
      toast('Wyeksportowano animatic WebM.');
    });
    state.playOffset = 0;
    recorder.start();
    togglePlayback(true);
    setTimeout(() => {
      if (recorder.state !== 'inactive') recorder.stop();
      stream.getTracks().forEach((track) => track.stop());
      state.playing = false;
      $('#playPreview').textContent = '▶ Odtwórz';
    }, state.config.duration * 1000 + 180);
  }

  function apiPayload() {
    const absolute = (path) => new URL(encodePath(path), window.location.href).href;
    return {
      prompt: state.prompt,
      negative_prompt: negativePrompt(),
      references: [data.references.canonical, ...data.references.photos].map(absolute),
      config: state.config
    };
  }

  function renderApiResult(payload) {
    const result = $('#apiResult');
    result.hidden = false;
    result.replaceChildren();
    const pre = document.createElement('pre');
    pre.textContent = typeof payload === 'string' ? payload : JSON.stringify(payload, null, 2);
    result.appendChild(pre);
    const candidate = typeof payload === 'string' ? payload : payload?.url || payload?.image || payload?.video || payload?.output || payload?.data?.[0]?.url;
    if (typeof candidate === 'string' && /^(https?:|data:image|data:video|blob:)/.test(candidate)) {
      const link = document.createElement('a');
      link.href = candidate;
      link.target = '_blank';
      link.rel = 'noopener';
      link.textContent = 'Otwórz wynik ↗';
      result.appendChild(link);
      if (/\.(png|jpe?g|webp)(\?|$)/.test(candidate) || candidate.startsWith('data:image')) {
        const image = document.createElement('img'); image.src = candidate; image.alt = 'Wynik zewnętrznego generatora'; result.appendChild(image);
      }
    }
  }

  async function generateApi() {
    const endpoint = $('#apiEndpoint').value.trim();
    let url;
    try { url = new URL(endpoint); } catch (_) { return toast('Podaj prawidłowy endpoint HTTPS.'); }
    if (url.protocol !== 'https:' && !(url.protocol === 'http:' && ['localhost', '127.0.0.1'].includes(url.hostname))) return toast('Endpoint musi używać HTTPS.');
    const button = $('#generateApi');
    button.disabled = true;
    button.textContent = 'Generowanie…';
    try {
      const key = $('#apiKey').value;
      const response = await fetch(url.href, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...(key ? { Authorization: `Bearer ${key}` } : {}) },
        body: JSON.stringify(apiPayload())
      });
      const text = await response.text();
      let payload; try { payload = JSON.parse(text); } catch (_) { payload = text; }
      if (!response.ok) throw new Error(`HTTP ${response.status}: ${typeof payload === 'string' ? payload.slice(0, 180) : JSON.stringify(payload).slice(0, 180)}`);
      renderApiResult(payload);
      toast('Zewnętrzny generator zwrócił wynik.');
    } catch (error) {
      renderApiResult(`Błąd integracji: ${error.message}\n\nSprawdź endpoint, CORS, klucz i kontrakt API.`);
      toast('Nie udało się połączyć z zewnętrznym API.');
    } finally {
      button.disabled = false;
      button.textContent = 'Generuj przez API';
    }
  }

  function initStaticControls() {
    $('#sceneSelect').innerHTML = data.scenes.map((scene) => `<option value="${scene.id}">${escapeHtml(scene.name)}</option>`).join('');
    $('#referenceSelect').innerHTML = data.references.views.map((view) => `<option value="${view.file}">${escapeHtml(view.label)}</option>`).join('');
    $('#modelSelect').innerHTML = data.models.map((model) => `<option value="${model.id}">${escapeHtml(model.name)} · ${model.type === 'video' ? 'wideo' : 'keyframe'}</option>`).join('');
    $('#sourceReferences').innerHTML = data.references.photos.map((photo, index) => `<a href="${encodePath(photo)}" target="_blank" rel="noopener"><img src="${encodePath(photo)}" alt="BielonIMG ${index + 1}" loading="lazy"><span>BielonIMG ${index + 1}</span></a>`).join('');
    const api = storage.get(KEYS.api, {});
    $('#apiEndpoint').value = api.endpoint || '';
    try { $('#apiKey').value = sessionStorage.getItem('bielonStudio.apiKey') || ''; } catch (_) {}
    $('#apiStatus').textContent = api.endpoint ? 'Endpoint skonfigurowany' : 'Nie skonfigurowano API';
  }

  document.addEventListener('click', (event) => {
    const nav = event.target.closest('#studioNav [data-view]');
    if (nav) return switchView(nav.dataset.view);
    const go = event.target.closest('[data-go-view]');
    if (go) return switchView(go.dataset.goView);
    const sceneFilter = event.target.closest('[data-scene-filter]');
    if (sceneFilter) { state.ui.sceneFilter = sceneFilter.dataset.sceneFilter; return renderScenes(); }
    const conceptFilter = event.target.closest('[data-concept-filter]');
    if (conceptFilter) { state.ui.conceptFilter = conceptFilter.dataset.conceptFilter; return renderConcepts(); }
    const artworkFilter = event.target.closest('[data-artwork-filter]');
    if (artworkFilter) { state.ui.artworkFilter = artworkFilter.dataset.artworkFilter; return renderArtworks(); }
    const button = event.target.closest('[data-action]');
    if (!button) return;
    const { action, id } = button.dataset;
    if (action === 'select-scene') {
      updateConfig({ sceneId: id, conceptId: null });
      return toastAndGo('Sceneria zastosowana.');
    }
    if (action === 'add-motion') return addMotion(id);
    if (action === 'remove-motion') {
      const motions = [...state.config.motions]; motions.splice(Number(button.dataset.index), 1);
      return updateConfig({ motions, conceptId: null });
    }
    if (action === 'move-motion') {
      const motions = [...state.config.motions]; const index = Number(button.dataset.index); const next = index + Number(button.dataset.direction);
      if (next < 0 || next >= motions.length) return;
      [motions[index], motions[next]] = [motions[next], motions[index]];
      return updateConfig({ motions, conceptId: null });
    }
    if (action === 'toggle-effect') {
      const effects = state.config.effects.includes(id) ? state.config.effects.filter((item) => item !== id) : [...state.config.effects, id].slice(0, 10);
      return updateConfig({ effects, conceptId: null });
    }
    if (action === 'select-camera') return updateConfig({ camera: id, conceptId: null });
    if (action === 'select-outfit') return updateConfig({ outfit: id, conceptId: null });
    if (action === 'use-look') {
      const look = byId(data.looks, id);
      if (!look) return;
      state.config = normalizeConfig({
        ...defaultConfig, name: `Look: ${look.name}`, sceneId: look.scene, outfit: look.outfit,
        camera: look.camera, effects: look.effects, motions: ['photo-pose'], ratio: '4:5',
        model: state.config.model, custom: look.description
      });
      refreshPrompt(); render();
      return toastAndGo('Stylizacja wczytana do kreatora.');
    }
    if (action === 'use-artwork') {
      const artwork = byId(data.artworks, id);
      if (!artwork) return;
      state.config = normalizeConfig({
        ...defaultConfig, name: artwork.name, sceneId: artwork.scene, outfit: artwork.outfit,
        camera: artwork.camera, effects: artwork.effects, motions: artwork.motions,
        ratio: artwork.ratio, model: state.config.model, custom: artwork.description
      });
      refreshPrompt(); render();
      return toastAndGo('Konfiguracja materiału wczytana do kreatora.');
    }
    if (action === 'copy-artwork') {
      const artwork = byId(data.artworks, id);
      return artwork ? copyText(artwork.prompt, 'Prompt materiału skopiowany.') : undefined;
    }
    if (action === 'use-concept') {
      const concept = byId(data.concepts, id);
      if (!concept) return;
      state.config = conceptConfig(concept);
      refreshPrompt(); render();
      return toastAndGo('Koncepcja wczytana do edycji.');
    }
    if (action === 'copy-concept') {
      const concept = byId(data.concepts, id);
      return copyText(buildPrompt(conceptConfig(concept)), 'Prompt koncepcji skopiowany.');
    }
    if (action === 'favorite-concept') {
      if (state.favorites.has(id)) state.favorites.delete(id); else state.favorites.add(id);
      storage.set(KEYS.favorites, [...state.favorites]);
      renderConcepts(); renderProjects();
      return toast(state.favorites.has(id) ? 'Dodano do ulubionych.' : 'Usunięto z ulubionych.');
    }
    if (action === 'use-promo') {
      const promo = byId(data.promos, id);
      if (!promo) return;
      state.config = normalizeConfig({
        ...defaultConfig, name: promo.name, sceneId: promo.scene, motions: promo.motion,
        effects: promo.effect.map((effect) => effect === 'dust' ? 'particles' : effect).filter((effect) => byId(data.effects, effect)),
        camera: promo.camera, outfit: promo.outfit, duration: promo.duration, ratio: promo.ratio,
        model: state.config.model, custom: `Format: ${promo.name}. Kategoria: ${promo.category}.`
      });
      refreshPrompt(); render();
      return toastAndGo('Szablon intro/promo jest gotowy do edycji.');
    }
    if (action === 'load-saved' || action === 'load-history') {
      const list = action === 'load-saved' ? state.saved : state.history;
      return loadProject(list.find((item) => item.id === id));
    }
    if (action === 'delete-saved') {
      state.saved = state.saved.filter((item) => item.id !== id);
      storage.set(KEYS.saved, state.saved); renderProjects();
      return toast('Usunięto zapisany projekt.');
    }
  });

  $('#sceneSearch').addEventListener('input', (event) => { state.ui.sceneSearch = event.target.value; renderScenes(); });
  $('#motionSearch').addEventListener('input', (event) => { state.ui.motionSearch = event.target.value; renderMotions(); });
  $('#conceptSearch').addEventListener('input', (event) => { state.ui.conceptSearch = event.target.value; renderConcepts(); });
  $('#favoritesOnly').addEventListener('click', (event) => {
    state.ui.favoritesOnly = !state.ui.favoritesOnly;
    event.currentTarget.setAttribute('aria-pressed', String(state.ui.favoritesOnly));
    renderConcepts();
  });
  $('#sceneSelect').addEventListener('change', (event) => updateConfig({ sceneId: event.target.value, conceptId: null }));
  $('#referenceSelect').addEventListener('change', (event) => updateConfig({ reference: event.target.value }));
  $('#modelSelect').addEventListener('change', (event) => updateConfig({ model: event.target.value }));
  $('#ratioSelect').addEventListener('change', (event) => { state.playOffset = 0; updateConfig({ ratio: event.target.value }); });
  $('#durationInput').addEventListener('change', (event) => { state.playOffset = 0; updateConfig({ duration: clamp(Number(event.target.value) || 6, 2, 20) }); });
  $('#projectName').addEventListener('change', (event) => updateConfig({ name: event.target.value.trim() || defaultConfig.name }));
  $('#customPrompt').addEventListener('input', (event) => {
    state.config.custom = event.target.value.slice(0, 4000);
    refreshPrompt();
    renderInspector();
    saveCurrent();
  });
  $('#useCustomScene').addEventListener('click', () => {
    if (!state.config.custom.trim()) return toast('Najpierw opisz własną sytuację.');
    updateConfig({ sceneId: 'custom', conceptId: null });
    toast('Własna sceneria zastosowana.');
  });
  $('#promptOutput').addEventListener('input', (event) => { state.prompt = event.target.value; state.promptDirty = true; saveCurrent(); });
  $('#clearSequence').addEventListener('click', () => updateConfig({ motions: [], conceptId: null }));
  $('#generateProject').addEventListener('click', () => {
    refreshPrompt(); addHistory(); state.playOffset = 0; togglePlayback(true); switchView('builder');
    toast('Projekt wygenerowany: prompt, animatic i historia.');
  });
  $('#randomPrompt').addEventListener('click', () => randomize(true));
  $('#randomSceneTop').addEventListener('click', () => randomize(true));
  $('#copyPrompt').addEventListener('click', () => copyText(state.prompt));
  $('#saveProject').addEventListener('click', saveProject);
  $('#saveProjectTop').addEventListener('click', saveProject);
  $('#exportSettings').addEventListener('click', exportSettings);
  $('#exportPrompt').addEventListener('click', () => {
    downloadBlob(new Blob([state.prompt, '\n\nNEGATIVE PROMPT:\n', negativePrompt()], { type: 'text/plain;charset=utf-8' }), `${fileSlug()}-prompt.txt`);
    toast('Wyeksportowano prompt TXT.');
  });
  $('#importSettings').addEventListener('change', (event) => { if (event.target.files[0]) importSettings(event.target.files[0]); event.target.value = ''; });
  $('#clearHistory').addEventListener('click', () => { state.history = []; storage.remove(KEYS.history); renderProjects(); toast('Wyczyszczono historię.'); });
  $('#playPreview').addEventListener('click', () => togglePlayback(false));
  $('#exportPng').addEventListener('click', exportPng);
  $('#exportWebm').addEventListener('click', exportWebm);
  $('#openReferences').addEventListener('click', () => $('#referencesDialog').showModal());
  $('#openApi').addEventListener('click', () => $('#apiDialog').showModal());
  $$('[data-close-dialog]').forEach((button) => button.addEventListener('click', () => button.closest('dialog').close()));
  $$('.studio-dialog').forEach((dialog) => dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); }));
  $('#saveApi').addEventListener('click', () => {
    const endpoint = $('#apiEndpoint').value.trim();
    storage.set(KEYS.api, { endpoint });
    try { sessionStorage.setItem('bielonStudio.apiKey', $('#apiKey').value); } catch (_) {}
    $('#apiStatus').textContent = endpoint ? 'Endpoint skonfigurowany' : 'Nie skonfigurowano API';
    $('#apiDialog').close();
    toast('Zapisano konfigurację API. Klucz pozostaje tylko w sesji.');
  });
  $('#generateApi').addEventListener('click', generateApi);

  const navButton = $('.nav-toggle');
  const nav = $('#siteNav');
  navButton.addEventListener('click', () => {
    const open = navButton.getAttribute('aria-expanded') === 'true';
    navButton.setAttribute('aria-expanded', String(!open));
    nav.classList.toggle('is-open', !open);
  });
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) { navButton.setAttribute('aria-expanded', 'false'); nav.classList.remove('is-open'); }
  });

  data.references.views.forEach((view) => getImage(view.cutout));
  initStaticControls();
  render();
  requestAnimationFrame(animationLoop);
})();
