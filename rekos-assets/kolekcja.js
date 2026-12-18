(() => {
  const toggle = document.querySelector('[data-toggle]');
  const nav = document.querySelector('[data-menu]');
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const sections = links.map(a => document.getElementById(a.hash.slice(1))).filter(Boolean);
  const close = () => { nav.classList.remove('open'); toggle.setAttribute('aria-expanded', 'false'); };
  toggle.addEventListener('click', () => { const open = nav.classList.toggle('open'); toggle.setAttribute('aria-expanded', String(open)); });
  links.forEach(a => a.addEventListener('click', close));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  const update = () => {
    let current = sections[0];
    sections.forEach(s => { if (s.getBoundingClientRect().top <= 150) current = s; });
    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 5) current = sections[sections.length - 1];
    links.forEach(a => { const active = current && a.hash === '#' + current.id; a.classList.toggle('active', active); if (active) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current'); });
  };
  document.querySelectorAll('img[data-fallback]').forEach(img => img.addEventListener('error', () => { if (img.dataset.fallback) { img.src = img.dataset.fallback; delete img.dataset.fallback; } }));
  window.addEventListener('scroll', update, {passive:true}); window.addEventListener('resize', update); update();
})();
