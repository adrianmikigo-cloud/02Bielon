(() => {
  const sections = [...document.querySelectorAll('.chapter[data-scene]')];
  const backgrounds = [...document.querySelectorAll('.backdrop')];
  const links = [...document.querySelectorAll('#navigation a')];
  const menu = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#navigation');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  document.querySelectorAll('img[data-fallback]').forEach(img => {
    const fallback = () => { if (img.dataset.fallback) { const src = img.dataset.fallback; delete img.dataset.fallback; img.src = src; const card=img.closest('.gallery-card'); if(card) { card.dataset.image=src; card.dataset.caption=src.includes('deski-') ? 'Zdjęcie zastępcze: Digital Buggu / Pexels — inspiracja' : 'Zdjęcie zastępcze: Diana / Pexels — inspiracja'; img.alt=card.dataset.caption; } } };
    img.addEventListener('error', fallback);
    if (img.complete && !img.naturalWidth) fallback();
  });
  const fonts = ['Manrope','Inter','Montserrat','Raleway','Nunito Sans','Source Sans 3','Lora','Merriweather','Playfair Display','Roboto'];
  const layouts = ['Panorama','Editorial','Atelier','Minimal','Studio','Galeria','Asymetria','Klasyczny','Architektura','Rytm'];
  const moduleNames = {home:'Start',about:'O nas',services:'Usługi',projects:'Realizacje',gallery:'Galeria',process:'Jak pracujemy',details:'Galeria detali',inspiration:'Inspiracje drewnem','logo-effect':'Animacja logo',contact:'Kontakt'};
  const panel = document.querySelector('.appearance');
  const layoutBox = panel.querySelector('.layout-options');
  const fontSelect = panel.querySelector('#font-choice');
  const bodyFontSelect = panel.querySelector('#body-font-choice');
  const moduleBox = panel.querySelector('.module-options');
  const opacityInput = panel.querySelector('#panel-opacity');
  const opacityValue = panel.querySelector('#opacity-value');
  const defaults = () => ({layout:0,font:0,bodyFont:0,opacity:30,modules:sections.map(() => true)});
  let state = defaults();
  try { const saved=JSON.parse(localStorage.getItem('rekos03-settings')); if (saved && Number.isInteger(saved.layout) && saved.layout>=0 && saved.layout<10 && Number.isInteger(saved.font) && saved.font>=0 && saved.font<10 && Number.isInteger(saved.bodyFont) && saved.bodyFont>=0 && saved.bodyFont<10 && Number.isInteger(saved.opacity) && saved.opacity>=0 && saved.opacity<=90 && Array.isArray(saved.modules) && saved.modules.length===sections.length && saved.modules.every(v=>typeof v==='boolean')) state=saved; } catch (_) {}
  layouts.forEach((name,i) => { const label=document.createElement('label'); label.innerHTML=`<input type="radio" name="layout" value="${i}"><span class="layout-mini layout-mini-${i}" aria-hidden="true"><i></i><b></b></span><strong>${String(i+1).padStart(2,'0')} / ${name}</strong>`; layoutBox.append(label); });
  fonts.forEach((name,i) => { const option=document.createElement('option'); option.value=String(i); option.textContent=name; fontSelect.append(option); bodyFontSelect.append(option.cloneNode(true)); });
  sections.forEach((section,i) => { const label=document.createElement('label'); label.className='module-choice'; label.innerHTML=`<span>${moduleNames[section.id] || section.dataset.moduleName || section.id}</span><input type="checkbox" role="switch" data-module="${i}"><span class="switch" aria-hidden="true"></span>`; moduleBox.append(label); });
  function applySettings(save=true) {
    document.body.dataset.layout=String(state.layout);
    document.documentElement.style.setProperty('--main-font', `'${fonts[state.font]} Variable', sans-serif`);
    fontSelect.value=String(state.font);
    document.documentElement.style.setProperty('--body-font', `'${fonts[state.bodyFont]} Variable', sans-serif`);
    bodyFontSelect.value=String(state.bodyFont);
    document.documentElement.style.setProperty('--panel-alpha', String(state.opacity / 100));
    opacityInput.value=String(state.opacity); opacityValue.value=state.opacity+'%'; opacityValue.textContent=state.opacity+'%';
    layoutBox.querySelectorAll('input').forEach(input=>{input.checked=Number(input.value)===state.layout;});
    moduleBox.querySelectorAll('input').forEach(input=>{input.checked=state.modules[Number(input.dataset.module)];});
    sections.forEach((section,i)=>{section.hidden=!state.modules[i]; const link=links.find(a=>a.getAttribute('href')==='#'+section.id); if(link) link.hidden=!state.modules[i];});
    if(save) try {localStorage.setItem('rekos03-settings',JSON.stringify(state));} catch (_) {}
    update(); if(window.ScrollTrigger) requestAnimationFrame(()=>ScrollTrigger.refresh());
  }
  document.querySelector('.appearance-open').addEventListener('click',()=>panel.showModal());
  panel.querySelector('.appearance-close').addEventListener('click',()=>panel.close());
  panel.addEventListener('click',e=>{if(e.target===panel)panel.close();});
  layoutBox.addEventListener('change',e=>{state.layout=Number(e.target.value);applySettings();});
  fontSelect.addEventListener('change',()=>{state.font=Number(fontSelect.value);applySettings();});
  bodyFontSelect.addEventListener('change',()=>{state.bodyFont=Number(bodyFontSelect.value);applySettings();});
  opacityInput.addEventListener('input',()=>{state.opacity=Number(opacityInput.value);applySettings();});
  moduleBox.addEventListener('change',e=>{state.modules[Number(e.target.dataset.module)]=e.target.checked;applySettings();});
  panel.querySelector('.reset-settings').addEventListener('click',()=>{state=defaults();applySettings();});
  function update() {
    const line = window.innerHeight * .45;
    const visible=sections.filter(section=>!section.hidden);
    let current = visible[0];
    visible.forEach(section => { if (section.getBoundingClientRect().top <= line) current = section; });
    backgrounds.forEach((bg, i) => bg.classList.toggle('is-active', !!current && i === Number(current.dataset.scene)));
    const navId = current && ({process:'services', details:'gallery', inspiration:'gallery', 'logo-effect':'contact'}[current.id] || current.id);
    links.forEach(link => { const active = !!current && !link.hidden && link.getAttribute('href') === '#' + navId; link.classList.toggle('active', active); if (active) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current'); });
    const max = document.documentElement.scrollHeight - innerHeight;
    document.querySelector('.progress span').style.transform = `scaleX(${max > 0 ? window.scrollY / max : 0})`;
  }
  let scheduled = false;
  window.addEventListener('scroll', () => { if (!scheduled) { scheduled = true; requestAnimationFrame(() => { update(); scheduled = false; }); } }, {passive:true});
  window.addEventListener('resize', update); applySettings(false);
  menu.addEventListener('click', () => { const opened = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(opened)); nav.classList.toggle('open', opened); });
  links.forEach(link => link.addEventListener('click', () => { menu.setAttribute('aria-expanded','false'); nav.classList.remove('open'); }));
  const track = document.querySelector('.inspiration-track');
  document.querySelector('[data-prev]').addEventListener('click', () => track.scrollBy({left:-track.clientWidth*.75,behavior:reduce.matches?'auto':'smooth'}));
  document.querySelector('[data-next]').addEventListener('click', () => track.scrollBy({left:track.clientWidth*.75,behavior:reduce.matches?'auto':'smooth'}));
  const dialog = document.querySelector('.lightbox');
  document.querySelectorAll('.gallery-card').forEach(card => card.addEventListener('click', () => { const img=dialog.querySelector('img'); img.onerror=()=>{img.onerror=null;if(card.dataset.fallback) { img.src=card.dataset.fallback; const text=card.dataset.fallback.includes('deski-') ? 'Zdjęcie zastępcze: Digital Buggu / Pexels — inspiracja' : 'Zdjęcie zastępcze: Diana / Pexels — inspiracja'; img.alt=text; dialog.querySelector('figcaption').textContent=text; }}; img.src=card.dataset.image; img.alt=card.dataset.caption; dialog.querySelector('figcaption').textContent=card.dataset.caption; dialog.showModal(); }));
  dialog.querySelector('.close-lightbox').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', e => { if(e.target === dialog) dialog.close(); });
  if (!reduce.matches && window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    document.querySelectorAll('.reveal').forEach(el => gsap.from(el,{opacity:0,y:30,duration:.85,ease:'power2.out',scrollTrigger:{trigger:el,start:'top 92%',once:true}}));
  }
})();
