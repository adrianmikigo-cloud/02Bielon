(() => {
  const toggle = document.querySelector('.toggle');
  const nav = document.querySelector('.navlinks');
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const sections = links.map(link => document.querySelector(link.getAttribute('href'))).filter(Boolean);
  const close = () => { nav.classList.remove('open'); toggle.setAttribute('aria-expanded','false'); };
  toggle.addEventListener('click', () => { const opened = nav.classList.toggle('open'); toggle.setAttribute('aria-expanded', String(opened)); });
  links.forEach(link => link.addEventListener('click', close));
  document.addEventListener('keydown', e => { if(e.key === 'Escape') close(); });
  function update() {
    let active = sections[0];
    sections.forEach(section => { if(section.getBoundingClientRect().top <= 150) active = section; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) active = sections[sections.length - 1];
    links.forEach(link => { const selected = active && link.getAttribute('href') === '#' + active.id; link.classList.toggle('active', selected); if(selected) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current'); });
  }
  window.addEventListener('scroll', update, {passive:true}); window.addEventListener('resize', update); update();
})();
