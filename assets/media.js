(function () {
  'use strict';

  const manifest = window.BIELON_MEDIA;
  if (!manifest) return;

  const folderLabels = {
    'zdjecia/BielonIMG': 'Zdjęcia · BielonIMG',
    'zdjecia/web': 'Zdjęcia · Internet',
    'zdjecia/plansze': 'Zdjęcia · Plansze',
    'wideo/zrodlowe': 'Wideo · Materiały źródłowe',
    'wideo/rolki': 'Wideo · Gotowe rolki',
    'wideo/animacje-zdjec': 'Wideo · Animacje zdjęć'
  };
  const folderOrder = Object.keys(folderLabels);
  const items = (manifest.pozycje || []).map((item, index) => ({ ...item, _index: index }));
  const grid = document.getElementById('mediaGrid');
  const status = document.getElementById('mediaStatus');
  const folderFilter = document.getElementById('folderFilter');
  const filterButtons = [...document.querySelectorAll('[data-filter]')];

  let activeType = 'all';
  let activeFolder = 'all';
  let filteredItems = [];
  let lightboxItems = [];
  let lightboxPosition = 0

  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
  const encodePath = (path) => path.split('/').map(encodeURIComponent).join('/');
  const itemFolder = (item) => item.plik.split('/').slice(0, -1).join('/');
  const itemUrl = (item) => encodePath(item.plik);

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return '0 KB';
    if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1).replace('.', ',')} MB`;
  }

  function formatDuration(seconds) {
    if (!Number.isFinite(seconds)) return '';
    const minutes = Math.floor(seconds / 60);
    const rest = Math.round(seconds % 60).toString().padStart(2, '0');
    return `${minutes}:${rest}`;
  }

  function itemMeta(item) {
    const parts = [];
    if (item.szerokosc && item.wysokosc) parts.push(`${item.szerokosc}×${item.wysokosc}`);
    if (item.czas_trwania_s) parts.push(formatDuration(item.czas_trwania_s));
    parts.push(formatBytes(item.rozmiar_bajtow));
    return parts.join(' · ');
  }

  function sourceUrl(item) {
    if (item.strona_zrodlowa) return item.strona_zrodlowa;
    if (item.zrodlo_url) return item.zrodlo_url;
    if (item.zrodlo_repozytorium && item.zrodlo_repozytorium.startsWith('adrianmikigo-cloud/01:')) {
      const path = item.zrodlo_repozytorium.slice('adrianmikigo-cloud/01:'.length);
      return 'https://github.com/adrianmikigo-cloud/01/blob/main/' + encodePath(path);
    }
    return '';
  }

  function posterFor(item) {
    if (item.typ !== 'wideo') return '';
    if (item.plik === 'wideo/rolki/bielon-s001-rolka.mp4') return 'wideo/rolki/bielon-s001-okladka.jpg';
    if (item.plik === 'wideo/rolki/bielon-s002-rolka.mp4') return 'wideo/rolki/bielon-s002-okladka.jpg';
    return '';
  }

  function renderImageCard(item, index) {
    const source = sourceUrl(item);
    return `
      <article class="media-card">
        <div class="media-card__preview">
          <button class="media-card__zoom" type="button" data-preview="${item._index}" aria-label="Powiększ: ${escapeHtml(item.tytul)}">
            <img src="${escapeHtml(itemUrl(item))}" alt="${escapeHtml(item.tytul)}" width="${item.szerokosc || 800}" height="${item.wysokosc || 600}" loading="${index < 4 ? 'eager' : 'lazy'}" decoding="async">
          </button>
          <span class="media-card__badge">Zdjęcie</span>
        </div>
        <div class="media-card__body">
          <p class="media-card__folder">/${escapeHtml(itemFolder(item))}/</p>
          <h3 title="${escapeHtml(item.tytul)}">${escapeHtml(item.tytul)}</h3>
          <p class="media-card__meta">${escapeHtml(itemMeta(item))}</p>
          <div class="media-card__actions">
            <button type="button" data-preview="${item._index}">Powiększ</button>
            <a href="${escapeHtml(itemUrl(item))}" download>Pobierz</a>
            ${source ? `<a href="${escapeHtml(source)}" target="_blank" rel="noopener noreferrer">Źródło ↗</a>` : ''}
          </div>
        </div>
      </article>`;
  }

  function renderVideoCard(item) {
    const poster = posterFor(item);
    const source = sourceUrl(item);
    return `
      <article class="media-card">
        <div class="media-card__preview">
          <video controls playsinline preload="${poster ? 'none' : 'metadata'}" ${poster ? `poster="${escapeHtml(encodePath(poster))}"` : ''} aria-label="${escapeHtml(item.tytul)}">
            <source src="${escapeHtml(itemUrl(item))}" type="video/mp4">
            Twoja przeglądarka nie obsługuje wideo HTML5.
          </video>
          <span class="media-card__badge">Wideo</span>
        </div>
        <div class="media-card__body">
          <p class="media-card__folder">/${escapeHtml(itemFolder(item))}/</p>
          <h3 title="${escapeHtml(item.tytul)}">${escapeHtml(item.tytul)}</h3>
          <p class="media-card__meta">${escapeHtml(itemMeta(item))}</p>
          <div class="media-card__actions">
            <a href="${escapeHtml(itemUrl(item))}" target="_blank" rel="noopener noreferrer">Otwórz</a>
            <a href="${escapeHtml(itemUrl(item))}" download>Pobierz</a>
            ${source ? `<a href="${escapeHtml(source)}" target="_blank" rel="noopener noreferrer">Repozytorium ↗</a>` : ''}
          </div>
        </div>
      </article>`;
  }

  function renderSubtitleCard(item) {
    const extension = item.plik.split('.').pop().toUpperCase();
    return `
      <article class="subtitle-card">
        <span class="subtitle-card__icon" aria-hidden="true">${escapeHtml(extension)}</span>
        <h3 title="${escapeHtml(item.tytul)}">${escapeHtml(item.tytul)}</h3>
        <p>/${escapeHtml(itemFolder(item))}/ · ${escapeHtml(formatBytes(item.rozmiar_bajtow))}</p>
        <div class="subtitle-card__actions">
          <button type="button" data-subtitle="${item._index}">Podgląd</button>
          <a href="${escapeHtml(itemUrl(item))}" download>Pobierz</a>
        </div>
      </article>`;
  }

  function render() {
    filteredItems = items.filter((item) => {
      const typeMatches = activeType === 'all' || item.typ === activeType;
      const folderMatches = activeFolder === 'all' || itemFolder(item) === activeFolder;
      return typeMatches && folderMatches;
    }).sort((a, b) => {
      const folderA = folderOrder.indexOf(itemFolder(a));
      const folderB = folderOrder.indexOf(itemFolder(b));
      if (folderA !== folderB) return folderA - folderB;
      return a.plik.localeCompare(b.plik, 'pl', { numeric: true });
    });

    if (filteredItems.length === 0) {
      grid.innerHTML = '<div class="empty-state"><h3>Brak wyników</h3><p>W tym katalogu nie ma pozycji wybranego typu.</p></div>';
    } else {
      let imageIndex = 0;
      grid.innerHTML = filteredItems.map((item) => {
        if (item.typ === 'obraz') return renderImageCard(item, imageIndex++);
        if (item.typ === 'wideo') return renderVideoCard(item);
        return renderSubtitleCard(item);
      }).join('');
    }

    status.innerHTML = `<strong>${filteredItems.length}</strong> ${filteredItems.length === 1 ? 'pozycja' : 'pozycji'} z ${items.length}`;
    lightboxItems = filteredItems.filter((item) => item.typ === 'obraz');
  }

  function setupFolders() {
    const available = [...new Set(items.map(itemFolder))].sort((a, b) => folderOrder.indexOf(a) - folderOrder.indexOf(b));
    folderFilter.innerHTML = '<option value="all">Wszystkie katalogi</option>' + available.map((folder) => (
      `<option value="${escapeHtml(folder)}">${escapeHtml(folderLabels[folder] || folder)}</option>`
    )).join('');

    const prefix = '#folder=';
    if (location.hash.startsWith(prefix)) {
      let requested = decodeURIComponent(location.hash.slice(prefix.length));
      if (requested === 'multimedia bielon' || requested.startsWith('multimedia bielon/')) {
        requested = requested.slice('multimedia bielon'.length).replace(/^\//, '');
      }
      if (available.includes(requested)) {
        activeFolder = requested;
        folderFilter.value = requested;
      }
    }
  }

  function updateFolderHash() {
    const base = location.pathname + location.search;
    history.replaceState(null, '', activeFolder === 'all' ? base : `${base}#folder=${encodeURIComponent(activeFolder)}`);
  }

  filterButtons.forEach((button) => {
    button.addEventListener('click', () => {
      activeType = button.dataset.filter;
      filterButtons.forEach((item) => item.setAttribute('aria-selected', String(item === button)));
      render();
    });
  });

  folderFilter.addEventListener('change', () => {
    activeFolder = folderFilter.value;
    updateFolderHash();
    render();
  });

  const lightbox = document.getElementById('lightbox');
  const lightboxImage = document.getElementById('lightboxImage');
  const lightboxTitle = document.getElementById('lightboxTitle');
  const lightboxMeta = document.getElementById('lightboxMeta');
  const lightboxSource = document.getElementById('lightboxSource');

  function updateLightbox() {
    const item = lightboxItems[lightboxPosition];
    if (!item) return;
    lightboxImage.src = itemUrl(item);
    lightboxImage.alt = item.tytul;
    lightboxTitle.textContent = item.tytul;
    lightboxMeta.textContent = `/${itemFolder(item)}/ · ${itemMeta(item)}`;
    const source = sourceUrl(item);
    lightboxSource.hidden = !source;
    if (source) lightboxSource.href = source;
  }

  function openLightbox(itemId) {
    const position = lightboxItems.findIndex((item) => item._index === Number(itemId));
    if (position < 0) return;
    lightboxPosition = position;
    updateLightbox();
    if (!lightbox.open) lightbox.showModal();
    document.body.classList.add('dialog-open');
  }

  function stepLightbox(direction) {
    if (lightboxItems.length === 0) return;
    lightboxPosition = (lightboxPosition + direction + lightboxItems.length) % lightboxItems.length;
    updateLightbox();
  }

  grid.addEventListener('click', (event) => {
    const preview = event.target.closest('[data-preview]');
    if (preview) {
      openLightbox(preview.dataset.preview);
      return;
    }
    const subtitle = event.target.closest('[data-subtitle]');
    if (subtitle) {
      const item = items.find((entry) => entry._index === Number(subtitle.dataset.subtitle));
      if (!item) return;
      document.getElementById('subtitleTitle').textContent = item.tytul;
      document.getElementById('subtitleContent').textContent = item.text || 'Podgląd tekstu nie jest dostępny. Pobierz plik, aby go otworzyć.';
      const dialog = document.getElementById('subtitleDialog');
      if (!dialog.open) dialog.showModal();
      document.body.classList.add('dialog-open');
    }
  });

  lightbox.querySelector('.lightbox__close').addEventListener('click', () => lightbox.close());
  lightbox.querySelector('.lightbox__nav--prev').addEventListener('click', () => stepLightbox(-1));
  lightbox.querySelector('.lightbox__nav--next').addEventListener('click', () => stepLightbox(1));
  lightbox.addEventListener('click', (event) => {
    if (event.target === lightbox) lightbox.close();
  });
  lightbox.addEventListener('close', () => document.body.classList.remove('dialog-open'));
  document.addEventListener('keydown', (event) => {
    if (!lightbox.open) return;
    if (event.key === 'ArrowLeft') stepLightbox(-1);
    if (event.key === 'ArrowRight') stepLightbox(1);
  });

  const subtitleDialog = document.getElementById('subtitleDialog');
  subtitleDialog.querySelector('.text-dialog__close').addEventListener('click', () => subtitleDialog.close());
  subtitleDialog.addEventListener('click', (event) => {
    if (event.target === subtitleDialog) subtitleDialog.close();
  });
  subtitleDialog.addEventListener('close', () => document.body.classList.remove('dialog-open'));

  const navButton = document.querySelector('.nav-toggle');
  const nav = document.getElementById('siteNav');
  if (navButton && nav) {
    function closeMenu() {
      navButton.setAttribute('aria-expanded', 'false');
      navButton.setAttribute('aria-label', 'Otwórz menu');
      nav.classList.remove('is-open');
      document.body.classList.remove('menu-open');
    }
    navButton.addEventListener('click', () => {
      const open = navButton.getAttribute('aria-expanded') === 'true';
      navButton.setAttribute('aria-expanded', String(!open));
      navButton.setAttribute('aria-label', open ? 'Otwórz menu' : 'Zamknij menu');
      nav.classList.toggle('is-open', !open);
      document.body.classList.toggle('menu-open', !open);
    });
    nav.addEventListener('click', (event) => {
      if (event.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') closeMenu();
    });
  }

  setupFolders();
  render();
})();
