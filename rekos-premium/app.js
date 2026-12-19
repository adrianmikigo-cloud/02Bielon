(() => {
  'use strict';
  const data = window.REKOS_CONTENT;
  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
  const serviceRoot = $('#service-scenes');
  const gallery = $('#gallery');
  data.services.forEach(item => {
    const article = document.createElement('article'); article.className = 'service-scene';
    article.innerHTML = `<div class="service-img"><img src="${item.image}" ${item.stock ? `data-stock="${item.stock}"` : ''} alt="" loading="lazy"></div><div class="service-copy"><span>${item.number} / 06</span><h3>${item.title}</h3><p>${item.text}</p><a href="#kontakt">ZAPYTAJ O USŁUGĘ ↗</a></div>`;
    serviceRoot.append(article);
  });
  data.projects.forEach((item, index) => {
    const button = document.createElement('button'); button.type = 'button'; button.className = 'project';
    button.innerHTML = `<img src="${item.image}" alt="${item.alt}" loading="lazy"><span><b>0${index + 1} / ${item.title.toUpperCase()}</b><b>↗</b></span>`;
    gallery.append(button);
  });
  const loadStock = image => {
    const source = data.stock[image.dataset.stock]; if (!source) return;
    const probe = new Image(); probe.onload = () => { image.src = source; }; probe.src = source;
  };
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => entries.forEach(entry => { if (entry.isIntersecting) { loadStock(entry.target); observer.unobserve(entry.target); } }), {rootMargin:'400px'});
    $$('[data-stock]').forEach(image => observer.observe(image));
  } else $$('[data-stock]').forEach(loadStock);
  const panel = $('#settings'), settingsToggle = $('.settings-toggle');
  const closeSettings = () => { panel.hidden = true; settingsToggle.setAttribute('aria-expanded', 'false'); };
  settingsToggle.addEventListener('click', () => { panel.hidden = !panel.hidden; settingsToggle.setAttribute('aria-expanded', String(!panel.hidden)); });
  $('.settings-close').addEventListener('click', closeSettings);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !panel.hidden) { closeSettings(); settingsToggle.focus(); } });
  const saved = key => { try { return localStorage.getItem('rekos-' + key); } catch (_) { return null; } };
  const save = (key, value) => { try { localStorage.setItem('rekos-' + key, value); } catch (_) {} };
  let animationContext;
  const setupSelect = (key, options) => {
    const select = $('#' + key);
    options.forEach(([value, label]) => select.add(new Option(label, value)));
    const previous = saved(key); if (options.some(([value]) => value === previous)) document.body.dataset[key] = previous;
    select.value = document.body.dataset[key];
    select.addEventListener('change', () => { document.body.dataset[key] = select.value; save(key, select.value); setupMotion(); });
  };
  setupSelect('layout', data.layouts); setupSelect('theme', data.themes);
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  function setupMotion() {
    if (animationContext) animationContext.revert();
    if (!window.gsap || !window.ScrollTrigger || reduced.matches) return;
    gsap.registerPlugin(ScrollTrigger);
    const mobile = matchMedia('(max-width: 800px)').matches;
    const layout = document.body.dataset.layout;
    animationContext = gsap.context(() => {
      gsap.from('.logo', {opacity:0, y:-15, duration:1, ease:'power2.out'});
      gsap.from('.hero-content > *', {y:35, opacity:0, duration:1, stagger:.18, ease:'power2.out'});
      $$('.scene').forEach(scene => {
        const image = $('.scene-bg img', scene); if (!image) return;
        gsap.fromTo(image, {scale:1.12, yPercent:mobile ? -2 : -5}, {scale:1, yPercent:mobile ? 2 : 5, ease:'none', scrollTrigger:{trigger:scene,start:'top bottom',end:'bottom top',scrub:true}});
      });
      $$('.about-inner, .services-heading, .comparison, .projects-heading, .identity-content, .contact-content').forEach(element => gsap.from(element, {y:mobile ? 20 : 55, opacity:0, duration:1, ease:'power2.out', scrollTrigger:{trigger:element,start:'top 88%',once:true}}));
      $$('.service-scene').forEach((scene, index) => {
        const picture = $('.service-img', scene), copy = $('.service-copy', scene);
        gsap.from(picture, {clipPath:layout === 'creative' ? 'inset(0 50% 0 0)' : 'inset(12% 0 12% 0)', ease:'none', scrollTrigger:{trigger:scene,start:'top 90%',end:'center 55%',scrub:true}});
        gsap.from(copy, {y:mobile ? 20 : (layout === 'parallax' ? 100 : 45), opacity:0, duration:.8, scrollTrigger:{trigger:scene,start:'top 75%',once:true}});
      });
      if (!mobile) {
        const identity = $('.identity');
        gsap.timeline({scrollTrigger:{trigger:identity, start:'top top', end:'+=55%', pin:true, scrub:true}})
          .fromTo($('.identity-content', identity), {scale:.96}, {scale:1, ease:'none'})
          .to(identity, {backgroundColor: getComputedStyle(document.body).getPropertyValue('--panel').trim(), ease:'none'}, 0);
      }
      if (!mobile && layout === 'interactive') {
        const hero = $('.hero');
        const move = e => { const x = (e.clientX / innerWidth - .5) * 16, y = (e.clientY / innerHeight - .5) * 12; gsap.to($('.scene-bg img', hero), {x,y,duration:1,overwrite:'auto'}); };
        hero.addEventListener('pointermove', move);
        return () => hero.removeEventListener('pointermove', move);
      }
    });
    ScrollTrigger.refresh();
  }
  setupMotion(); reduced.addEventListener('change', setupMotion);
  const moveGallery = direction => { const card = $('.project', gallery); gallery.scrollBy({left:direction * (card.offsetWidth + 20),behavior:reduced.matches ? 'auto' : 'smooth'}); };
  $('[data-gallery-prev]').addEventListener('click', () => moveGallery(-1)); $('[data-gallery-next]').addEventListener('click', () => moveGallery(1));
  gallery.addEventListener('keydown', event => { if (event.target === gallery && (event.key === 'ArrowLeft' || event.key === 'ArrowRight')) { event.preventDefault(); moveGallery(event.key === 'ArrowRight' ? 1 : -1); } });
  const dialog = $('.lightbox'), lightImage = $('img', dialog), caption = $('figcaption', dialog), cards = $$('.project');
  let current = 0, opener;
  const show = index => { current = (index + data.projects.length) % data.projects.length; const item = data.projects[current]; lightImage.src = item.image; lightImage.alt = item.alt; caption.textContent = `${item.title} · ${current + 1} / ${data.projects.length}`; };
  cards.forEach((card,index) => card.addEventListener('click', () => { opener = card; show(index); dialog.showModal(); document.body.classList.add('dialog-open'); $('.lightbox-close').focus(); }));
  $('.lightbox-close').addEventListener('click', () => dialog.close()); $('.lightbox-prev').addEventListener('click', () => show(current - 1)); $('.lightbox-next').addEventListener('click', () => show(current + 1));
  dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); }); dialog.addEventListener('close', () => { document.body.classList.remove('dialog-open'); if (opener) opener.focus(); });
  dialog.addEventListener('keydown', e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); show(current + (e.key === 'ArrowRight' ? 1 : -1)); } });
  $('#contact-form').addEventListener('submit', e => {
    e.preventDefault(); const form = new FormData(e.currentTarget);
    const subject = encodeURIComponent('Zapytanie o renowację drewna');
    const body = encodeURIComponent(`Imię: ${form.get('name')}\nE-mail: ${form.get('email')}\n\n${form.get('message')}`);
    location.href = `mailto:Wood.renovation.pl@gmail.com?subject=${subject}&body=${body}`;
  });
})();
