(() => {
  if (!window.gsap || !window.ScrollTrigger || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  gsap.registerPlugin(ScrollTrigger);
  const scene = document.querySelector('.wood-scene');
  if (!scene) return;
  const trigger = { trigger: scene, start: 'top 90%', once: true };
  gsap.from('.wood-scene-copy > *', { y: 24, opacity: 0, duration: .8, stagger: .12, ease: 'power2.out', clearProps: 'transform,opacity', scrollTrigger: trigger });
  gsap.to('.main-photo', { y: -15, rotation: -3, rotationY: 7, duration: 3.4, ease: 'sine.inOut', repeat: -1, yoyo: true });
  gsap.to('.detail-photo', { y: 13, rotation: 5, rotationY: -6, duration: 2.9, ease: 'sine.inOut', repeat: -1, yoyo: true });
  gsap.to('.float-chip', { y: -10, rotation: 1, duration: 3.1, ease: 'sine.inOut', repeat: -1, yoyo: true });
  gsap.to('.float-ring', { rotation: 360, duration: 26, ease: 'none', repeat: -1 });
})();
