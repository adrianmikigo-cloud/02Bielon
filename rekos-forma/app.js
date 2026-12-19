(() => {
  const toggle = document.querySelector('.menu-toggle');
  const menu = document.querySelector('.nav');
  const closeMenu = () => { menu.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); };
  toggle.addEventListener('click', () => { const open = menu.classList.toggle('open'); toggle.setAttribute('aria-expanded', String(open)); });
  menu.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });

  const cards = [...document.querySelectorAll('.gallery-item')];
  const dialog = document.querySelector('.lightbox');
  const image = dialog.querySelector('img');
  const caption = dialog.querySelector('figcaption');
  let selected = 0, opener;
  const show = index => { selected = (index + cards.length) % cards.length; const source = cards[selected].querySelector('img'); image.src = source.currentSrc || source.src; image.alt = source.alt; caption.textContent = `${cards[selected].dataset.title} · ${selected + 1} / ${cards.length}`; };
  cards.forEach((card, index) => card.addEventListener('click', () => { opener = card; show(index); dialog.showModal(); document.body.classList.add('dialog-open'); dialog.querySelector('.close').focus(); }));
  dialog.querySelector('.close').addEventListener('click', () => dialog.close());
  dialog.querySelector('.prev').addEventListener('click', () => show(selected - 1));
  dialog.querySelector('.next').addEventListener('click', () => show(selected + 1));
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('keydown', event => { if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') { event.preventDefault(); show(selected + (event.key === 'ArrowRight' ? 1 : -1)); } });
  dialog.addEventListener('close', () => { document.body.classList.remove('dialog-open'); if (opener) opener.focus(); });
})();
