/* Klasyczny wariant: ciepłe wejście, spokojny zoom i reveal przy przewijaniu. */
document.addEventListener("DOMContentLoaded", () => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!window.gsap || reducedMotion) return;

  const hasScrollTrigger = Boolean(window.ScrollTrigger);
  if (hasScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  const intro = gsap.timeline({ defaults: { ease: "power3.out" } });
  intro
    .from(".hero-media img", { scale: 1.12, duration: 1.8 }, 0)
    .from(".hero-animate", { y: 36, autoAlpha: 0, duration: .8, stagger: .11 }, .18)
    .from(".about-logo", { rotate: -5, y: 30, duration: 1, scrollTrigger: hasScrollTrigger ? { trigger: ".about-logo", start: "top 85%", once: true } : undefined });

  gsap.to(".hero-media img", { scale: 1.065, duration: 14, repeat: -1, yoyo: true, ease: "sine.inOut", delay: 1.8 });

  gsap.utils.toArray("[data-reveal]").forEach((element) => {
    gsap.from(element, {
      y: 28,
      autoAlpha: 0,
      duration: .75,
      ease: "power2.out",
      scrollTrigger: hasScrollTrigger ? { trigger: element, start: "top 88%", once: true } : undefined
    });
  });

  if (hasScrollTrigger) {
    gsap.to(".hero-media img", {
      yPercent: 8,
      ease: "none",
      scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true }
    });
  }
});
