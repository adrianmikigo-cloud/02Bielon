(function () {
  'use strict';

  const data = window.PORTFOLIO_DATA;
  if (!data) return;

  const directories = data.directories || [];
  const byPath = new Map(directories.map((entry) => [entry.path, entry]));
  const params = new URLSearchParams(location.search);
  const requestedPath = params.get('sciezka') || '';
  const entry = byPath.get(requestedPath);

  const escapeHtml = (value) => String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  })[char]);
  const encodePath = (path) => path.split('/').map(encodeURIComponent).join('/');
  const rootUrl = (path) => '../' + encodePath(path);
  const mediaRoot = 'multimedia bielon';

  function formatBytes(bytes) {
    if (!Number.isFinite(bytes) || bytes <= 0) return '0 KB';
    if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1).replace('.', ',')} MB`;
  }

  function catalogUrl(path) {
    return 'katalog.html?sciezka=' + encodeURIComponent(path);
  }

  function entryUrl(item) {
    if (item.kind === 'media') {
      const suffix = item.path === mediaRoot ? '' : '#folder=' + encodeURIComponent(item.path);
      return '../multimedia%20bielon/index.html' + suffix;
    }
    if (item.kind === 'website') return rootUrl(item.path) + '/';
    return catalogUrl(item.path);
  }

  function entryIcon(item) {
    if (item.kind === 'media') return '▧';
    if (item.kind === 'website') return '↗';
    if (item.path.startsWith('skills')) return 'S';
    return '□';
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

  function showNotFound() {
    document.title = 'Nie znaleziono katalogu — Portfolio Bielon';
    document.getElementById('catalogTitle').textContent = 'Nie znaleziono katalogu';
    document.getElementById('catalogDescription').textContent = 'Podany adres nie odpowiada żadnemu katalogowi w aktualnym indeksie portfolio.';
    document.getElementById('catalogActions').innerHTML = '<a class="button button--primary" href="../index.html#katalog">Wróć do listy katalogów</a>';
    document.getElementById('emptyCatalog').hidden = false;
  }

  function renderChildren(item) {
    const section = document.getElementById('childrenSection');
    const container = document.getElementById('catalogChildren');
    if (item.directories.length === 0) return;
    section.hidden = false;
    container.innerHTML = item.directories.map((path) => {
      const child = byPath.get(path);
      if (!child) return '';
      return `
        <a class="catalog-child" href="${entryUrl(child)}">
          <span class="catalog-child__icon" aria-hidden="true">${escapeHtml(entryIcon(child))}</span>
          <span class="catalog-child__text">
            <strong>${escapeHtml(child.title)}</strong>
            <small>${child.directFileCount} plików · ${child.directoryCount} podkatalogów</small>
          </span>
        </a>`;
    }).join('');
  }

  function previewType(file) {
    const extension = file.extension;
    if (['jpg', 'jpeg', 'png', 'webp', 'gif', 'svg'].includes(extension)) return 'image';
    if (['mp4', 'webm', 'ogv'].includes(extension)) return 'video';
    if (['mp3', 'wav', 'ogg', 'm4a'].includes(extension)) return 'audio';
    return '';
  }

  function renderFiles(item) {
    const section = document.getElementById('filesSection');
    const container = document.getElementById('catalogFiles');
    if (item.files.length === 0) return;
    section.hidden = false;

    container.innerHTML = item.files.map((file) => {
      const url = rootUrl(file.path);
      const preview = previewType(file);
      const isText = typeof file.text === 'string';
      const isHtml = file.extension === 'html' || file.extension === 'htm';
      const actions = [];
      if (isHtml) actions.push(`<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">Otwórz</a>`);
      if (preview) actions.push(`<button type="button" data-preview-file="${escapeHtml(file.path)}">Podgląd</button>`);
      if (isText) actions.push(`<button type="button" data-text-file="${escapeHtml(file.path)}">Podgląd</button>`);
      actions.push(`<a href="${escapeHtml(url)}" download>Pobierz</a>`);

      return `
        <article class="file-item">
          <div class="file-row">
            <div class="file-row__name">
              <span class="file-row__ext" aria-hidden="true">${escapeHtml(file.extension || 'plik')}</span>
              <div class="file-row__text">
                <strong title="${escapeHtml(file.name)}">${escapeHtml(file.name)}</strong>
                <small>${escapeHtml(formatBytes(file.size))}${file.extension ? ` · .${escapeHtml(file.extension)}` : ''}</small>
              </div>
            </div>
            <div class="file-row__actions">${actions.join('')}</div>
          </div>
          ${preview ? '<div class="file-preview" hidden></div>' : ''}
        </article>`;
    }).join('');
  }

  function openTextFile(path) {
    const file = entry.files.find((item) => item.path === path);
    if (!file) return;
    document.getElementById('textDialogTitle').textContent = file.name;
    document.getElementById('textDialogContent').textContent = file.text;
    const dialog = document.getElementById('textDialog');
    if (!dialog.open) dialog.showModal();
    document.body.classList.add('dialog-open');
  }

  function toggleFilePreview(button, path) {
    const file = entry.files.find((item) => item.path === path);
    if (!file) return;
    const container = button.closest('.file-item').querySelector('.file-preview');
    if (!container) return;
    if (container.dataset.loaded === 'true') {
      container.hidden = !container.hidden;
      button.textContent = container.hidden ? 'Podgląd' : 'Ukryj';
      return;
    }

    const type = previewType(file);
    const url = rootUrl(file.path);
    let media;
    if (type === 'image') {
      media = document.createElement('img');
      media.alt = file.name;
      media.loading = 'lazy';
    } else if (type === 'video') {
      media = document.createElement('video');
      media.controls = true;
      media.preload = 'metadata';
      media.playsInline = true;
    } else if (type === 'audio') {
      media = document.createElement('audio');
      media.controls = true;
      media.preload = 'metadata';
    }
    if (!media) return;
    media.src = url;
    container.replaceChildren(media);
    container.dataset.loaded = 'true';
    container.hidden = false;
    button.textContent = 'Ukryj';
  }

  const filesContainer = document.getElementById('catalogFiles');
  filesContainer.addEventListener('click', (event) => {
    const textButton = event.target.closest('[data-text-file]');
    if (textButton) {
      openTextFile(textButton.dataset.textFile);
      return;
    }
    const previewButton = event.target.closest('[data-preview-file]');
    if (previewButton) toggleFilePreview(previewButton, previewButton.dataset.previewFile);
  });

  const textDialog = document.getElementById('textDialog');
  textDialog.querySelector('.text-dialog__close').addEventListener('click', () => textDialog.close());
  textDialog.addEventListener('click', (event) => {
    if (event.target === textDialog) textDialog.close();
  });
  textDialog.addEventListener('close', () => document.body.classList.remove('dialog-open'));

  function renderEntry(item) {
    document.title = `${item.title} — Portfolio Bielon`;
    document.getElementById('catalogTitle').textContent = item.title;
    document.getElementById('catalogDescription').textContent = item.description;
    document.getElementById('catalogStats').innerHTML = `
      <span><strong>${item.directFileCount}</strong> plików tutaj</span>
      <span><strong>${item.directoryCount}</strong> podkatalogów</span>
      <span><strong>${item.fileCount}</strong> plików łącznie</span>`;

    const breadcrumb = document.getElementById('breadcrumbs');
    const parent = item.parent ? byPath.get(item.parent) : null;
    breadcrumb.innerHTML = '<a href="../index.html">Portfolio</a><span aria-hidden="true">/</span>' +
      (parent ? `<a href="${entryUrl(parent)}">${escapeHtml(parent.title)}</a><span aria-hidden="true">/</span>` : '') +
      `<span aria-current="page">${escapeHtml(item.title)}</span>`;

    const actions = [];
    if (item.kind === 'media') actions.push(`<a class="button button--primary" href="${entryUrl(item)}">Otwórz w galerii <span aria-hidden="true">→</span></a>`);
    if (item.kind === 'website') actions.push(`<a class="button button--primary" href="${rootUrl(item.path)}/" target="_blank" rel="noopener noreferrer">Otwórz stronę <span aria-hidden="true">↗</span></a>`);
    if (item.parent) actions.push(`<a class="button button--ghost" href="${entryUrl(byPath.get(item.parent))}">Katalog nadrzędny</a>`);
    actions.push('<a class="button button--ghost" href="../index.html#katalog">Wszystkie katalogi</a>');
    document.getElementById('catalogActions').innerHTML = actions.join('');

    const sidebar = document.getElementById('catalogSidebar');
    const siblingLinks = [];
    if (item.parent && byPath.get(item.parent)) {
      const parentEntry = byPath.get(item.parent);
      siblingLinks.push(`<a href="${entryUrl(parentEntry)}">← ${escapeHtml(parentEntry.title)}</a>`);
    }
    item.directories.forEach((path) => {
      const child = byPath.get(path);
      if (child) siblingLinks.push(`<a href="${entryUrl(child)}" title="${escapeHtml(child.title)}">${escapeHtml(child.title)}</a>`);
    });
    sidebar.innerHTML = siblingLinks.join('') || '<a href="../index.html#katalog">← Wszystkie katalogi</a>';

    renderChildren(item);
    renderFiles(item);
    if (item.directories.length === 0 && item.files.length === 0) {
      document.getElementById('emptyCatalog').hidden = false;
    }
  }

  setupNavigation();
  if (entry) renderEntry(entry);
  else showNotFound();
})();
