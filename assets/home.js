(function () {
  'use strict';

  const data = window.PORTFOLIO_DATA;
  if (!data) return;

  const directories = data.directories || [];
  const byPath = new Map(directories.map((entry) => [entry.path, entry]));
  const mediaRoot = 'multimedia bielon';

  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);

  const encodePath = (path) => path.split('/').map(encodeURIComponent).join('/');

  function catalogUrl(path) {
    if (path === mediaRoot || path.startsWith(mediaRoot + '/')) {
      const suffix = path === mediaRoot ? '' : '#folder=' + encodeURIComponent(path);
      return 'multimedia%20bielon/index.html' + suffix;
    }
    const entry = byPath.get(path);
    if (entry && entry.kind === 'website') return encodePath(path) + '/';
    return 'portfolio/katalog.html?sciezka=' + encodeURIComponent(path);
  }

  function actionLabel(entry) {
    if (entry.path === mediaRoot) return 'Otwórz galerię';
    if (entry.kind === 'media') return 'Pokaż w galerii';
    if (entry.kind === 'website') return 'Otwórz stronę';
    return 'Zobacz katalog';
  }

  function iconFor(entry) {
    if (entry.kind === 'media') return '▧';
    if (entry.kind === 'website') return '↗';
    if (entry.path.startsWith('skills')) return 'S';
    return '□';
  }

  function renderCollections() {
    const grid = document.getElementById('collectionGrid');
    if (!grid) return;

    const cards = data.topLevel.map((path) => {
      const entry = byPath.get(path);
      if (!entry) return '';
      const url = catalogUrl(path);

      if (path === mediaRoot) {
        return `
          <a class="collection-card collection-card--media" href="${url}">
            <img class="collection-card__image" src="multimedia%20bielon/podglad-zdjec.jpg" alt="" width="1264" height="1504" loading="lazy">
            <span class="collection-card__overlay" aria-hidden="true"></span>
            <span class="collection-card__body">
              <span class="collection-card__type">Galeria multimediów</span>
              <h3>${escapeHtml(entry.title)}</h3>
              <p>${escapeHtml(entry.description)}</p>
              <span class="collection-card__footer">
                <span class="collection-card__meta">${data.stats.mediaImages} obrazów · ${data.stats.mediaVideos} wideo · ${data.stats.mediaSubtitles} napisów</span>
                <span class="collection-card__arrow" aria-hidden="true">↗</span>
              </span>
            </span>
          </a>`;
      }

      const icon = path === 'skills' ? 'S' : iconFor(entry);
      const meta = path === 'skills'
        ? `${data.stats.skills} skilli w lockfile · ${entry.directoryCount} katalogów`
        : `${entry.fileCount} plików · ${entry.directoryCount} podkatalogów`;
      return `
        <a class="collection-card collection-card--plain" href="${url}">
          <span class="collection-card__body">
            <span class="collection-card__icon" aria-hidden="true">${escapeHtml(icon)}</span>
            <span class="collection-card__type">${entry.kind === 'website' ? 'Strona internetowa' : 'Katalog projektu'}</span>
            <h3>${escapeHtml(entry.title)}</h3>
            <p>${escapeHtml(entry.description)}</p>
            <span class="collection-card__footer">
              <span class="collection-card__meta">${escapeHtml(meta)}</span>
              <span class="collection-card__arrow" aria-hidden="true">↗</span>
            </span>
          </span>
        </a>`;
    });

    grid.innerHTML = cards.join('');
  }

  function flattenTree() {
    const result = [];
    function visit(path) {
      const entry = byPath.get(path);
      if (!entry) return;
      result.push(entry);
      entry.directories.forEach(visit);
    }
    data.topLevel.forEach(visit);
    return result;
  }

  function renderDirectories() {
    const list = document.getElementById('directoryList');
    if (!list) return;
    const entries = flattenTree();
    const initialCount = 14;

    function row(entry) {
      const depth = entry.path.split('/').length - 1;
      return `
        <div class="directory-row" data-directory-row>
          <div class="directory-row__name" style="padding-left:${Math.min(depth, 3) * 18}px">
            <span class="directory-row__icon" aria-hidden="true">${escapeHtml(iconFor(entry))}</span>
            <div>
              <strong title="${escapeHtml(entry.title)}">${escapeHtml(entry.title)}</strong>
              <small>/${escapeHtml(entry.path)}/</small>
            </div>
          </div>
          <p class="directory-row__description">${escapeHtml(entry.description)}</p>
          <a class="directory-row__action" href="${catalogUrl(entry.path)}" aria-label="${escapeHtml(actionLabel(entry))}: ${escapeHtml(entry.title)}">
            ${escapeHtml(actionLabel(entry))} <span aria-hidden="true">→</span>
          </a>
        </div>`;
    }

    list.innerHTML = entries.map((entry, index) => {
      if (index < initialCount) return row(entry);
      return row(entry).replace('data-directory-row', 'data-directory-row data-extra-directory hidden');
    }).join('') + (entries.length > initialCount ? `
      <div class="directory-list__more">
        <button class="button button--ghost button--small" type="button" id="showAllDirectories" aria-expanded="false">
          Pokaż wszystkie katalogi (${entries.length})
        </button>
      </div>` : '');

    const button = document.getElementById('showAllDirectories');
    if (button) {
      button.addEventListener('click', () => {
        const expanded = button.getAttribute('aria-expanded') === 'true';
        document.querySelectorAll('[data-extra-directory]').forEach((rowElement) => {
          rowElement.hidden = expanded;
        });
        button.setAttribute('aria-expanded', String(!expanded));
        button.textContent = expanded ? `Pokaż wszystkie katalogi (${entries.length})` : 'Pokaż mniej katalogów';
      });
    }
  }

  function renderWebsites() {
    const grid = document.getElementById('websiteGrid');
    if (!grid) return;

    const cards = [`
      <a class="website-card" href="./">
        <span class="website-card__top"><span>INDEX.HTML</span><span>● AKTYWNA</span></span>
        <h3>Portfolio Bielon</h3>
        <p>Ta strona — główny katalog multimediów, stron i pozostałych folderów.</p>
        <span class="website-card__link">Otwórz stronę <b aria-hidden="true">↗</b></span>
      </a>`];

    data.websites.forEach((path) => {
      const entry = byPath.get(path);
      if (!entry) return;
      cards.push(`
        <a class="website-card" href="${encodePath(path)}/">
          <span class="website-card__top"><span>/${escapeHtml(path)}/</span><span>● STRONA WWW</span></span>
          <h3>${escapeHtml(entry.title)}</h3>
          <p>${escapeHtml(entry.description)}</p>
          <span class="website-card__link">Otwórz stronę <b aria-hidden="true">↗</b></span>
        </a>`);
    });

    if (data.websites.length === 0) {
      cards.push(`
        <div class="website-card website-card--placeholder">
          <span class="website-card__top"><span>AUTOMATYCZNIE</span><span>NOWY KATALOG</span></span>
          <h3>Twoja kolejna strona</h3>
          <p>Dodaj katalog z plikiem index.html i uruchom ponownie generator portfolio — strona pojawi się tutaj.</p>
          <span class="website-card__link"><code>python3 portfolio/build.py</code></span>
        </div>`);
    }

    grid.innerHTML = cards.join('');
  }

function setupMediaFeed() {
    const grid = document.getElementById('mediaFeedGrid');
    const status = document.getElementById('mediaFeedStatus');
    const moreButton = document.getElementById('mediaFeedMore');
    const moreWrapper = document.getElementById('mediaFeedMoreWrapper');
    const filterButtons = [...document.querySelectorAll('[data-feed-filter]')];
    const feedItems = data.mediaFeed || [];
    if (!grid || !status || !moreButton || !moreWrapper || feedItems.length === 0) return;

    const pageSize = 12;
    let visibleCount = pageSize;
    let activeFilter = 'all';

    const typeLabels = {
      image: 'Zdjęcie',
      video: 'Wideo',
      audio: 'Audio',
      subtitle: 'Napisy',
    };

    function formatFeedBytes(bytes) {
      if (!Number.isFinite(bytes) || bytes <= 0) return '0 KB';
      if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
      return `${(bytes / (1024 * 1024)).toFixed(1).replace('.', ',')} MB`;
    }

    function matchesFilter(item) {
      if (activeFilter === 'all') return true;
      if (activeFilter === 'other') return item.type === 'audio' || item.type === 'subtitle';
      return item.type === activeFilter;
    }

    function itemMeta(item) {
      const parts = [typeLabels[item.type] || 'Plik'];
      if (item.width && item.height) parts.push(`${item.width}×${item.height}`);
      if (item.duration) {
        const minutes = Math.floor(item.duration / 60);
        const seconds = Math.round(item.duration % 60).toString().padStart(2, '0');
        parts.push(`${minutes}:${seconds}`);
      }
      parts.push(formatFeedBytes(item.size));
      return parts.join(' · ');
    }

    function itemFolder(item) {
      return [item.collection, item.folder].filter(Boolean).join(' / ');
    }

    function renderFeedCard(item) {
      const url = encodePath(item.path);
      const title = escapeHtml(item.title);
      const folder = escapeHtml(itemFolder(item));
      const meta = escapeHtml(itemMeta(item));
      const typeLabel = escapeHtml(typeLabels[item.type] || 'Plik');

      if (item.type === 'image') {
        return `
          <article class="media-card">
            <div class="media-card__preview">
              <a href="${url}" target="_blank" rel="noopener noreferrer" aria-label="Otwórz: ${title}">
                <img src="${url}" alt="${title}" width="${item.width || 800}" height="${item.height || 600}" loading="lazy" decoding="async">
              </a>
              <span class="media-card__badge">${typeLabel}</span>
            </div>
            <div class="media-card__body">
              <p class="media-card__folder">/${folder}/</p>
              <h3 title="${title}">${title}</h3>
              <p class="media-card__meta">${meta}</p>
              <div class="media-card__actions">
                <a href="${url}" target="_blank" rel="noopener noreferrer">Otwórz</a>
                <a href="${url}" download>Pobierz</a>
              </div>
            </div>
          </article>`;
      }

      if (item.type === 'video') {
        return `
          <article class="media-card">
            <div class="media-card__preview">
              <video controls playsinline preload="none" src="${url}" aria-label="${title}"></video>
              <span class="media-card__badge">${typeLabel}</span>
            </div>
            <div class="media-card__body">
              <p class="media-card__folder">/${folder}/</p>
              <h3 title="${title}">${title}</h3>
              <p class="media-card__meta">${meta}</p>
              <div class="media-card__actions">
                <a href="${url}" target="_blank" rel="noopener noreferrer">Otwórz</a>
                <a href="${url}" download>Pobierz</a>
              </div>
            </div>
          </article>`;
      }

      return `
        <article class="subtitle-card">
          <span class="subtitle-card__icon" aria-hidden="true">${escapeHtml(item.extension.toUpperCase())}</span>
          <h3 title="${title}">${title}</h3>
          <p>/${folder}/ · ${meta}</p>
          <div class="subtitle-card__actions">
            <a href="${url}" target="_blank" rel="noopener noreferrer">Otwórz</a>
            <a href="${url}" download>Pobierz</a>
          </div>
        </article>`;
    }

    function renderFeed() {
      const filtered = feedItems.filter(matchesFilter);
      const visible = filtered.slice(0, visibleCount);
      grid.innerHTML = visible.map(renderFeedCard).join('');
      status.innerHTML = `<strong>${visible.length}</strong> z ${filtered.length} pozycji`;
      moreWrapper.hidden = visible.length >= filtered.length;
      const remaining = Math.max(0, filtered.length - visible.length);
      moreButton.textContent = `Pokaż kolejne multimedia (${remaining})`;
    }

    filterButtons.forEach((button) => {
      button.addEventListener('click', () => {
        activeFilter = button.dataset.feedFilter;
        visibleCount = pageSize;
        filterButtons.forEach((item) => item.setAttribute('aria-pressed', String(item === button)));
        renderFeed();
      });
    });

    moreButton.addEventListener('click', () => {
      visibleCount += pageSize;
      renderFeed();
    });

    const countAll = document.getElementById('feed-count-all');
    const countImage = document.getElementById('feed-count-image');
    const countVideo = document.getElementById('feed-count-video');
    const countOther = document.getElementById('feed-count-other');
    if (countAll) countAll.textContent = feedItems.length;
    if (countImage) countImage.textContent = feedItems.filter((item) => item.type === 'image').length;
    if (countVideo) countVideo.textContent = feedItems.filter((item) => item.type === 'video').length;
    if (countOther) countOther.textContent = feedItems.filter((item) => item.type === 'audio' || item.type === 'subtitle').length;

    renderFeed();
  }

  function setupNavigation() {
    const button = document.querySelector('.nav-toggle');
    const nav = document.getElementById('siteNav');
    if (!button || !nav) return;

    function closeMenu() {
      button.setAttribute('aria-expanded', 'false');
      button.setAttribute('aria-label', 'Otwórz menu');
      nav.classList.remove('is-open');
      document.body.classList.remove('menu-open');
    }

    button.addEventListener('click', () => {
      const open = button.getAttribute('aria-expanded') === 'true';
      button.setAttribute('aria-expanded', String(!open));
      button.setAttribute('aria-label', open ? 'Otwórz menu' : 'Zamknij menu');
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

  document.getElementById('stat-media').textContent = data.stats.feedItems ?? data.stats.mediaItems;
  document.getElementById('stat-videos').textContent = data.stats.feedVideos ?? data.stats.mediaVideos;
  document.getElementById('stat-directories').textContent = data.stats.directories;
  document.getElementById('stat-skills').textContent = data.stats.skills;

  renderCollections();
  setupMediaFeed();
  renderDirectories();
  renderWebsites();
  setupNavigation();
})();
