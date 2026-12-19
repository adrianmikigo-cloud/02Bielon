(() => {
  const sections = [...document.querySelectorAll('.chapter[data-scene]')];
  const backgrounds = [...document.querySelectorAll('.backdrop')];
  const links = [...document.querySelectorAll('#navigation a')];
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#navigation');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('img[data-fallback]').forEach(img => {
    const fallback = () => { if (img.dataset.fallback) { const src = img.dataset.fallback; delete img.dataset.fallback; img.src = src; } };
    img.addEventListener('error', fallback);
    if (img.complete && !img.naturalWidth) fallback();
  });
  function update() {
    const line = window.innerHeight * .45;
    let current = 0;
    sections.forEach((section, i) => { if (section.getBoundingClientRect().top <= line) current = i; });
    backgrounds.forEach((bg, i) => bg.classList.toggle('is-active', i === Number(sections[current].dataset.scene)));
    links.forEach(link => { const active = link.getAttribute('href') === '#' + sections[current].id; link.classList.toggle('active', active); if (active) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current'); });
    const max = document.documentElement.scrollHeight - innerHeight;
    document.querySelector('.progress span').style.transform = `scaleX(${max > 0 ? window.scrollY / max : 0})`;
  }
  let scheduled = false;
  window.addEventListener('scroll', () => { if (!scheduled) { scheduled = true; requestAnimationFrame(() => { update(); scheduled = false; }); } }, {passive:true});
  window.addEventListener('resize', update); update();
  menu.addEventListener('click', () => { const opened = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(opened)); nav.classList.toggle('open', opened); });
  links.forEach(link => link.addEventListener('click', () => { menu.setAttribute('aria-expanded','false'); nav.classList.remove('open'); }));
  const track = document.querySelector('.gallery-track');
  document.querySelector('[data-prev]').addEventListener('click', () => track.scrollBy({left:-track.clientWidth*.75,behavior:reduce.matches?'auto':'smooth'}));
  document.querySelector('[data-next]').addEventListener('click', () => track.scrollBy({left:track.clientWidth*.75,behavior:reduce.matches?'auto':'smooth'}));
  const dialog = document.querySelector('.lightbox');
  document.querySelectorAll('.gallery-card').forEach(card => card.addEventListener('click', () => { const img=dialog.querySelector('img'); img.src=card.dataset.image; img.alt=card.dataset.caption; dialog.querySelector('figcaption').textContent=card.dataset.caption; dialog.showModal(); }));
  dialog.querySelector('.close-lightbox').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', e => { if(e.target === dialog) dialog.close(); });
  if (!reduce.matches && window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    document.querySelectorAll('.reveal').forEach(el => gsap.from(el,{opacity:0,y:30,duration:.85,ease:'power2.out',scrollTrigger:{trigger:el,start:'top 92%',once:true}}));
  }
})();
