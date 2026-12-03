(() => {
  'use strict';

  const state = {
    fighters: [],
    query: '',
    federation: '',
    sort: 'popularity',
    featuredId: null,
    current: null,
    index: 0,
  };

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

  const el = {
    grid: $('#fighterGrid'),
    count: $('#resultCount'),
    empty: $('#emptyState'),
    error: $('#loadError'),
    search: $('#searchInput'),
    federation: $('#federationSelect'),
    sort: $('#sortSelect'),
    active: $('#activeFilters'),
    featured: $('#featuredCard'),
    randomResult: $('#randomResult'),
    lightbox: $('#lightbox'),
    lbImage: $('#lbImage'),
    lbFallback: $('#lbFallback'),
    lbTitle: $('#lbTitle'),
    lbNick: $('#lbNick'),
    lbDesc: $('#lbDesc'),
    lbMeta: $('#lbMeta'),
    lbThumbs: $('#lbThumbs'),
    lbSource: $('#lbSource'),
    lbOpen: $('#lbOpen'),
    lbCounter: $('#lbCounter'),
    lbNextFighter: $('#lbNextFighter'),
    stats: {
      fighters: $('#statFighters'),
      photos: $('#statPhotos'),
      feds: $('#statFeds'),
      descriptions: $('#statDescriptions'),
    },
  };

  const fold = (value) => (value || '')
    .toLocaleLowerCase('pl')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/ł/g, 'l');

  const initials = (fighter) => fighter.nickname
    .replace(/[^\p{L}\s]/gu, '')
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((word) => word[0])
    .join('')
    .toUpperCase();

  const escapeHtml = (value) => String(value)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

  const withBase = (path) => new URL(path, document.baseURI).href;

  function fallbackMarkup(fighter, note = 'Brak zdjęcia') {
    return `<div class="media-fallback"><div><span>${escapeHtml(initials(fighter))}</span><small>${escapeHtml(note)}</small></div></div>`;
  }

  function photoMarkup(fighter, image, className = '') {
    if (!image) return fallbackMarkup(fighter);
    return `<img class="${className}" src="${escapeHtml(withBase(image.file))}" alt="${escapeHtml(fighter.name)} — ${escapeHtml(image.category)}" loading="lazy" data-fallback="${escapeHtml(initials(fighter))}">`;
  }

  function decorateImages(root) {
    $$('img[data-fallback]', root).forEach((img) => {
      img.addEventListener('error', () => {
        const holder = document.createElement('div');
        holder.className = 'media-fallback';
        holder.innerHTML = `<div><span>${escapeHtml(img.dataset.fallback)}</span><small>Zdjęcie niedostępne</small></div>`;
        img.replaceWith(holder);
      }, { once: true });
    });
  }

  function load() {
    fetch(withBase('data/fighters.json'), { cache: 'no-cache' })
      .then((response) => {
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        return response.json();
      })
      .then((data) => {
        state.fighters = data.fighters || [];
        if (!state.fighters.length) throw new Error('Pusta baza');
        initFilters();
        initStats();
        renderFeatured();
        render();
      })
      .catch((error) => {
        console.error(error);
        el.error.hidden = false;
        el.count.textContent = 'Nie udało się wczytać danych.';
      });
  }

  function initStats() {
    const photos = state.fighters.reduce((sum, f) => sum + f.gallery.filter((g) => g.available !== false).length, 0);
    const feds = new Set(state.fighters.flatMap((f) => f.federations));
    el.stats.fighters.textContent = String(state.fighters.length);
    el.stats.photos.textContent = String(photos);
    el.stats.feds.textContent = String(feds.size);
    el.stats.descriptions.textContent = String(state.fighters.filter((f) => f.description).length);
  }

  function initFilters() {
    const feds = [...new Set(state.fighters.flatMap((f) => f.federations))].sort((a, b) => a.localeCompare(b, 'pl'));
    el.federation.insertAdjacentHTML('beforeend', feds.map((fed) => `<option value="${escapeHtml(fed)}">${escapeHtml(fed)}</option>`).join(''));
  }

  function featuredOfTheDay() {
    const day = Math.floor(Date.now() / 86400000);
    return state.fighters[day % state.fighters.length];
  }

  function renderFeatured() {
    const fighter = state.fighters.find((f) => f.id === state.featuredId) || featuredOfTheDay();
    state.featuredId = fighter.id;
    const image = fighter.gallery.find((g) => g.available !== false) || fighter.gallery[0];
    el.featured.innerHTML = `
      <div class="featured-card__media">${photoMarkup(fighter, image)}</div>
      <div class="featured-card__body">
        <p class="featured-card__eyebrow">POSTAĆ DNIA · ${escapeHtml(fighter.federations[0])}</p>
        <p class="featured-card__nick">${escapeHtml(fighter.nickname)}</p>
        <h3 class="featured-card__name">${escapeHtml(fighter.name)}</h3>
        <p class="featured-card__title">„${escapeHtml(fighter.title)}”</p>
        <p class="featured-card__desc">${escapeHtml(fighter.description)}</p>
        <div class="featured-card__actions">
          <button class="button button-primary" type="button" data-open="${fighter.id}">Otwórz galerię</button>
          <button class="button button-ghost" type="button" data-action="random">Losuj inną</button>
        </div>
      </div>`;
    decorateImages(el.featured);
  }

  function matches(fighter) {
    if (state.federation && !fighter.federations.includes(state.federation)) return false;
    if (!state.query) return true;
    const haystack = fold([fighter.name, fighter.nickname, fighter.title, fighter.federations.join(' ')].join(' '));
    return state.query.split(/\s+/).filter(Boolean).every((term) => haystack.includes(term));
  }

  function sortedFighters(list) {
    const copy = [...list];
    if (state.sort === 'name') copy.sort((a, b) => a.name.localeCompare(b.name, 'pl'));
    else if (state.sort === 'nickname') copy.sort((a, b) => a.nickname.localeCompare(b.nickname, 'pl'));
    else copy.sort((a, b) => b.popularity - a.popularity);
    return copy;
  }

  function cardMarkup(fighter) {
    const image = fighter.gallery.find((g) => g.available !== false) || fighter.gallery[0];
    const verified = fighter.gallery.some((g) => g.verified);
    return `<article class="card" tabindex="0" role="button" data-open="${fighter.id}" aria-label="${escapeHtml(fighter.name)}, pseudonim ${escapeHtml(fighter.nickname)}">
      <div class="card__media">
        ${photoMarkup(fighter, image)}
        <span class="card__rank">#${fighter.popularity} POP</span>
        <span class="card__badge ${verified ? 'card__badge--verified' : ''}">${verified ? 'źródło potwierdzone' : 'materiał poglądowy'}</span>
      </div>
      <div class="card__body">
        <p class="card__nick">${escapeHtml(fighter.nickname)}</p>
        <h3 class="card__name">${escapeHtml(fighter.name)}</h3>
        <p class="card__title">„${escapeHtml(fighter.title)}”</p>
        <p class="card__desc">${escapeHtml(fighter.description)}</p>
        <div class="card__feds">${fighter.federations.map((fed) => `<span class="fed">${escapeHtml(fed)}</span>`).join('')}</div>
      </div>
      <div class="card__footer">
        <span class="card__pop"><span class="pop-bar"><i style="width:${fighter.popularity}%"></i></span><b>${fighter.popularity}</b>/100</span>
        <span class="card__go">Galeria ${fighter.distinctImages} zdjęć →</span>
      </div>
    </article>`;
  }

  function render() {
    const results = sortedFighters(state.fighters.filter(matches));
    el.grid.innerHTML = results.map(cardMarkup).join('');
    decorateImages(el.grid);

    const total = state.fighters.length;
    el.count.innerHTML = `Znaleziono <strong>${results.length}</strong> z ${total} postaci`;
    el.empty.hidden = results.length > 0;

    const chips = [];
    if (state.query) chips.push(`<span class="chip">Szukaj: ${escapeHtml(state.query)}<button type="button" data-clear="query" aria-label="Usuń frazę">✕</button></span>`);
    if (state.federation) chips.push(`<span class="chip">${escapeHtml(state.federation)}<button type="button" data-clear="federation" aria-label="Usuń filtr federacji">✕</button></span>`);
    el.active.innerHTML = chips.join('');
    el.active.hidden = chips.length === 0;
  }

  function resetFilters() {
    state.query = '';
    state.federation = '';
    el.search.value = '';
    el.federation.value = '';
    render();
  }

  function openFighter(id, index = 0) {
    const fighter = state.fighters.find((f) => f.id === id);
    if (!fighter) return;
    state.current = fighter;
    state.index = Math.min(index, fighter.gallery.length - 1);
    if (!fighter.gallery[state.index] || fighter.gallery[state.index].available === false) {
      const first = fighter.gallery.findIndex((g) => g.available !== false);
      state.index = first === -1 ? state.index : first;
    }
    renderLightbox();
    if (el.lightbox.hidden) {
      el.lightbox.hidden = false;
      document.body.style.overflow = 'hidden';
      $('.lightbox-close', el.lightbox).focus();
    }
  }

  function renderLightbox() {
    const fighter = state.current;
    if (!fighter) return;
    const image = fighter.gallery[state.index];
    const usable = Boolean(image && image.available !== false);

    const showFallback = () => {
      el.lbImage.hidden = true;
      el.lbFallback.hidden = false;
      el.lbFallback.innerHTML = `<div><span>${escapeHtml(initials(fighter))}</span><small>Brak zweryfikowanego zdjęcia</small></div>`;
    };
    if (usable) {
      el.lbImage.hidden = false;
      el.lbFallback.hidden = true;
      el.lbImage.onerror = showFallback;
      el.lbImage.src = withBase(image.file);
      el.lbImage.alt = `${fighter.name} — ${image.category}`;
    } else {
      el.lbImage.removeAttribute('src');
      showFallback();
    }

    el.lbNick.textContent = fighter.nickname;
    el.lbTitle.textContent = fighter.name;
    $('#lbTitle').setAttribute('aria-label', `${fighter.name}, ${fighter.nickname}`);
    el.lbDesc.textContent = `„${fighter.title}” — ${fighter.description}`;
    const omitted = fighter.omittedSlots ? ` · ${fighter.omittedSlots} kadrów do uzupełnienia` : '';
    el.lbMeta.textContent = `${fighter.federations.join(' · ')} · popularność ${fighter.popularity}/100 · zdjęcie ${state.index + 1} z ${fighter.gallery.length}${omitted}`;
    el.lbCounter.textContent = `${state.index + 1} / ${fighter.gallery.length}`;
    el.lbSource.textContent = usable
      ? `Źródło: ${image.sourceName} · ${image.verified ? 'tożsamość potwierdzona na profilu źródłowym' : 'materiał poglądowy, wymaga ręcznej weryfikacji'}`
      : 'Ten slot nie ma unikalnego zdjęcia — galeria wymaga uzupełnienia.';
    el.lbOpen.href = usable ? image.source : (fighter.sources[0] || '#');

    el.lbThumbs.innerHTML = fighter.gallery.map((item, index) => `
      <button type="button" role="tab" aria-selected="${index === state.index}" data-thumb="${index}" aria-label="Zdjęcie ${index + 1}: ${escapeHtml(item.category)}">
        ${item.available === false ? '<span class="missing">do uzupełn.</span>' : `<img src="${escapeHtml(withBase(item.file))}" alt="" loading="lazy">`}
      </button>`).join('');
  }

  function closeLightbox() {
    el.lightbox.hidden = true;
    document.body.style.overflow = '';
  }

  function step(delta) {
    if (!state.current) return;
    const length = state.current.gallery.length;
    state.index = (state.index + delta + length) % length;
    renderLightbox();
  }

  function nextFighter() {
    const order = sortedFighters(state.fighters);
    const index = order.findIndex((f) => f.id === state.current.id);
    openFighter(order[(index + 1) % order.length].id, 0);
  }

  function randomFighter() {
    const pool = state.fighters.filter(matches);
    const list = pool.length ? pool : state.fighters;
    const fighter = list[Math.floor(Math.random() * list.length)];
    const image = fighter.gallery.find((g) => g.available !== false) || fighter.gallery[0];
    el.randomResult.innerHTML = `
      <button class="random-card" type="button" data-open="${fighter.id}" aria-label="Otwórz ${escapeHtml(fighter.name)}">
        ${photoMarkup(fighter, image)}
        <span><span>${escapeHtml(fighter.nickname)}</span><b>${escapeHtml(fighter.name)}</b><span>„${escapeHtml(fighter.title)}”</span></span>
      </button>`;
    decorateImages(el.randomResult);
    openFighter(fighter.id, 0);
  }

  // Events
  document.addEventListener('click', (event) => {
    const open = event.target.closest('[data-open]');
    if (open) return openFighter(open.dataset.open, 0);
    const action = event.target.closest('[data-action="random"]');
    if (action) return randomFighter();
    const clear = event.target.closest('[data-clear]');
    if (clear) {
      if (clear.dataset.clear === 'query') { state.query = ''; el.search.value = ''; }
      if (clear.dataset.clear === 'federation') { state.federation = ''; el.federation.value = ''; }
      return render();
    }
    if (event.target.closest('[data-close]')) return closeLightbox();
    if (event.target.closest('[data-prev]')) return step(-1);
    if (event.target.closest('[data-next]')) return step(1);
    const thumb = event.target.closest('[data-thumb]');
    if (thumb) { state.index = Number(thumb.dataset.thumb); return renderLightbox(); }
    if (event.target.closest('#lbNextFighter')) return nextFighter();
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !el.lightbox.hidden) return closeLightbox();
    if (el.lightbox.hidden) {
      if (event.key === 'Enter' || event.key === ' ') {
        const card = event.target.closest('.card');
        if (card) { event.preventDefault(); openFighter(card.dataset.open, 0); }
      }
      return;
    }
    if (event.key === 'ArrowLeft') { event.preventDefault(); step(-1); }
    if (event.key === 'ArrowRight') { event.preventDefault(); step(1); }
  });

  el.search.addEventListener('input', (event) => {
    state.query = event.target.value.trim();
    render();
  });
  el.federation.addEventListener('change', (event) => {
    state.federation = event.target.value;
    render();
  });
  el.sort.addEventListener('change', (event) => {
    state.sort = event.target.value;
    render();
  });
  $('#resetBtn').addEventListener('click', resetFilters);
  $('#emptyReset').addEventListener('click', resetFilters);

  // Swipe gestures in lightbox (mobile)
  let touchX = null;
  el.lightbox.addEventListener('touchstart', (event) => {
    touchX = event.changedTouches[0].clientX;
  }, { passive: true });
  el.lightbox.addEventListener('touchend', (event) => {
    if (touchX === null) return;
    const delta = event.changedTouches[0].clientX - touchX;
    if (Math.abs(delta) > 45) step(delta > 0 ? -1 : 1);
    touchX = null;
  }, { passive: true });

  load();
})();
