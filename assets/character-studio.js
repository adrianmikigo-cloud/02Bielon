(function () {
  'use strict';

  const data = window.BIELON_CHARACTER_MEDIA;
  const grid = document.getElementById('characterGrid');
  const status = document.getElementById('characterStatus');
  const filters = document.getElementById('characterFilters');
  const moreButton = document.getElementById('characterMore');
  const moreWrapper = document.getElementById('characterMoreWrapper');
  const count = document.getElementById('characterCount');
  const navButton = document.querySelector('.nav-toggle');
  const nav = document.getElementById('siteNav');

  if (!data || !grid || !status || !filters || !moreButton || !moreWrapper) return;

  const items = data.items || [];
  const pageSize = 24;
  let activeCategory = 'all';
  let visibleCount = pageSize;

  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
  const encodePath = (path) => path.split('/').map(encodeURIComponent).join('/');
  const itemUrl = (item) => '../' + encodePath(item.path);

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return '0 KB';
    if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1).replace('.', ',')} MB`;
  }

  function categoryLabel(item) {
    return item.categoryLabel || item.folder || 'Biblioteka';
  }

  function renderCard(item) {
    const url = itemUrl(item);
    const title = escapeHtml(item.title);
    const category = escapeHtml(categoryLabel(item));
    const extension = escapeHtml((item.extension || 'plik').toUpperCase());

    if (item.type !== 'image') {
      return `
        <article class="subtitle-card">
          <span class="subtitle-card__icon" aria-hidden="true">${extension}</span>
          <h3 title="${title}">${title}</h3>
          <p>/${category}/ · ${escapeHtml(formatBytes(item.size))}</p>
          <div class="subtitle-card__actions">
            <a href="${url}" target="_blank" rel="noopener noreferrer">Otwórz</a>
            <a href="${url}" download>Pobierz</a>
          </div>
        </article>`;
    }

    return `
      <article class="media-card">
        <div class="media-card__preview">
          <a href="${url}" target="_blank" rel="noopener noreferrer" aria-label="Otwórz: ${title}">
            <img src="${url}" alt="${title}" width="${item.width || 1024}" height="${item.height || 1024}" loading="lazy" decoding="async">
          </a>
          <span class="media-card__badge">${extension}</span>
        </div>
        <div class="media-card__body">
          <p class="media-card__folder">/${category}/</p>
          <h3 title="${title}">${title}</h3>
          <p class="media-card__meta">${escapeHtml(formatBytes(item.size))}</p>
          <div class="media-card__actions">
            <a href="${url}" target="_blank" rel="noopener noreferrer">Otwórz</a>
            <a href="${url}" download>Pobierz</a>
          </div>
        </div>
      </article>`;
  }

  function renderFilters() {
    const categories = [];
    const seen = new Set();
    items.forEach((item) => {
      const key = item.category || 'other';
      if (seen.has(key)) return;
      seen.add(key);
      categories.push({ key, label: categoryLabel(item) });
    });

    filters.innerHTML = `
      <button class="filter-tab" type="button" data-category="all" aria-pressed="true">Wszystko <span>${items.length}</span></button>
      ${categories.map((category) => `
        <button class="filter-tab" type="button" data-category="${escapeHtml(category.key)}" aria-pressed="false">${escapeHtml(category.label)}</button>
      `).join('')}`;

    filters.addEventListener('click', (event) => {
      const button = event.target.closest('[data-category]');
      if (!button) return;
      activeCategory = button.dataset.category;
      visibleCount = pageSize;
      filters.querySelectorAll('[data-category]').forEach((item) => {
        item.setAttribute('aria-pressed', String(item === button));
      });
      render();
    });
  }

  function render() {
    const filtered = activeCategory === 'all'
      ? items
      : items.filter((item) => (item.category || 'other') === activeCategory);
    const visible = filtered.slice(0, visibleCount);

    grid.innerHTML = visible.map(renderCard).join('');
    status.innerHTML = `<strong>${visible.length}</strong> z ${filtered.length} pozycji`;
    moreWrapper.hidden = visible.length >= filtered.length;
    moreButton.textContent = `Pokaż kolejne (${Math.max(0, filtered.length - visible.length)})`;
  }

  moreButton.addEventListener('click', () => {
    visibleCount += pageSize;
    render();
  });

  if (navButton && nav) {
    navButton.addEventListener('click', () => {
      const open = navButton.getAttribute('aria-expanded') === 'true';
      navButton.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('is-open', !open);
      document.body.classList.toggle('menu-open', !open);
    });
    nav.addEventListener('click', (event) => {
      if (!event.target.closest('a')) return;
      navButton.setAttribute('aria-expanded', 'false');
      nav.classList.remove('is-open');
      document.body.classList.remove('menu-open');
    });
  }

  if (count) count.textContent = items.length;
  renderFilters();
  render();
})();
