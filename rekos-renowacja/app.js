(() => {
  'use strict';
  const menu = document.querySelector('[data-menu]');
  const toggle = document.querySelector('[data-menu-toggle]');
  const links = [...menu.querySelectorAll('a[href^="#"]')];
  const sections = links.map(link => document.getElementById(link.hash.slice(1))).filter(Boolean);
  const closeMenu = () => { menu.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); toggle.setAttribute('aria-label', 'Otwórz menu'); };
  toggle.addEventListener('click', () => {
    const open = menu.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Zamknij menu' : 'Otwórz menu');
  });
  links.forEach(link => link.addEventListener('click', closeMenu));
  document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });
  const updateNav = () => {
    let current = sections[0];
    sections.forEach(section => { if (section.getBoundingClientRect().top <= 155) current = section; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 5) current = sections[sections.length - 1];
    links.forEach(link => {
      const active = current && link.hash === '#' + current.id;
      link.classList.toggle('active', !!active);
      if (active) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');
    });
  };
  window.addEventListener('scroll', updateNav, { passive: true });
  window.addEventListener('resize', updateNav); updateNav();

  document.querySelectorAll('img[data-fallback]').forEach(img => {
    const fallback = () => { if (img.dataset.fallback) { img.src = img.dataset.fallback; delete img.dataset.fallback; } };
    img.addEventListener('error', fallback);
    if (img.complete && !img.naturalWidth) fallback();
  });
  const rail = document.querySelector('[data-gallery]');
  const cards = [...rail.querySelectorAll('.gallery-card')];
  const status = document.querySelector('[data-gallery-status]');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const cardPosition = index => cards[index].offsetLeft - rail.offsetLeft;
  function currentCard() {
    return cards.reduce((best, card, index) => Math.abs(cardPosition(index) - rail.scrollLeft) < Math.abs(cardPosition(best) - rail.scrollLeft) ? index : best, 0);
  }
  function moveRail(index) {
    const next = Math.max(0, Math.min(cards.length - 1, index));
    rail.scrollTo({ left: cardPosition(next), behavior: motion.matches ? 'auto' : 'smooth' });
  }
  document.querySelector('[data-prev]').addEventListener('click', () => moveRail(currentCard() - 1));
  document.querySelector('[data-next]').addEventListener('click', () => moveRail(currentCard() + 1));
  rail.addEventListener('scroll', () => { status.textContent = `${String(currentCard() + 1).padStart(2, '0')} / ${String(cards.length).padStart(2, '0')}`; }, { passive: true });
  rail.addEventListener('keydown', event => {
    if (event.target !== rail) return;
    if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') { event.preventDefault(); moveRail(currentCard() + (event.key === 'ArrowRight' ? 1 : -1)); }
  });
  let pointerStart = null, dragged = false;
  rail.addEventListener('pointerdown', event => { if (event.pointerType === 'mouse' && event.button === 0) { pointerStart = { x: event.clientX, scroll: rail.scrollLeft }; dragged = false; } });
  window.addEventListener('pointermove', event => {
    if (!pointerStart) return;
    const delta = event.clientX - pointerStart.x;
    if (Math.abs(delta) > 7) { dragged = true; rail.scrollLeft = pointerStart.scroll - delta; }
  });
  window.addEventListener('pointerup', () => { pointerStart = null; });
  rail.addEventListener('click', event => { if (dragged) { event.preventDefault(); event.stopPropagation(); dragged = false; } }, true);

  const dialog = document.querySelector('.lightbox');
  const dialogImage = dialog.querySelector('img');
  const caption = dialog.querySelector('figcaption');
  let selected = 0;
  let opener = null;
  function showImage(index) {
    selected = (index + cards.length) % cards.length;
    const img = cards[selected].querySelector('img');
    dialogImage.src = img.currentSrc || img.src;
    dialogImage.alt = img.alt;
    caption.textContent = `${cards[selected].dataset.title} · ${String(selected + 1).padStart(2, '0')} / ${String(cards.length).padStart(2, '0')}`;
  }
  cards.forEach((card, index) => card.addEventListener('click', () => {
    opener = card; showImage(index); dialog.showModal(); document.body.classList.add('dialog-open');
    dialog.querySelector('.lightbox-close').focus();
  }));
  dialog.querySelector('.lightbox-close').addEventListener('click', () => dialog.close());
  dialog.querySelector('.lightbox-prev').addEventListener('click', () => showImage(selected - 1));
  dialog.querySelector('.lightbox-next').addEventListener('click', () => showImage(selected + 1));
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('close', () => { document.body.classList.remove('dialog-open'); if (opener) opener.focus(); });
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') { event.preventDefault(); showImage(selected - 1); }
    if (event.key === 'ArrowRight') { event.preventDefault(); showImage(selected + 1); }
  });

  if (window.gsap && window.ScrollTrigger && !motion.matches) {
    gsap.registerPlugin(ScrollTrigger);
    gsap.from('.hero-anim', { opacity: 0, y: 25, duration: 1, stagger: .13, ease: 'power2.out', clearProps: 'transform,opacity' });
    document.querySelectorAll('.reveal').forEach(element => {
      gsap.from(element, { opacity: 0, y: 32, duration: .85, ease: 'power2.out', clearProps: 'transform,opacity', scrollTrigger: { trigger: element, start: 'top 91%', once: true } });
    });
    gsap.to('.business-card', { y: -18, rotation: -5, rotationX: 19, rotationY: -5, duration: 2.8, ease: 'sine.inOut', repeat: -1, yoyo: true });
    gsap.to('.hero-bg img', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
  }
})();
