/* Ekspresyjny wariant: dynamiczne wejście, przesuwany napis i lekko rozchylone kadry. */
document.addEventListener("DOMContentLoaded", () => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!window.gsap || reducedMotion) return;

  const hasScrollTrigger = Boolean(window.ScrollTrigger);
  if (hasScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  gsap.from(".hero-media img", { scale: 1.18, rotate: 2, duration: 1.35, ease: "power4.out" });
  gsap.from(".hero-animate", { y: 55, autoAlpha: 0, duration: .72, stagger: .09, ease: "back.out(1.35)", delay: .2 });
  gsap.to(".hero-media img", { scale: 1.08, duration: 10, repeat: -1, yoyo: true, ease: "sine.inOut" });
  gsap.to(".expressive-strip-track", { xPercent: -50, duration: 16, repeat: -1, ease: "none" });

  gsap.utils.toArray("[data-reveal]:not(.gallery-card)").forEach((element) => {
    gsap.from(element, {
      y: 36,
      autoAlpha: 0,
      duration: .7,
      ease: "power2.out",
      scrollTrigger: hasScrollTrigger ? { trigger: element, start: "top 88%", once: true } : undefined
    });
  });
  gsap.utils.toArray(".gallery-card").forEach((card, index) => {
    gsap.from(card, {
      rotation: index % 2 ? 5 : -5,
      scale: .94,
      autoAlpha: 0,
      duration: .85,
      ease: "back.out(1.25)",
      scrollTrigger: hasScrollTrigger ? { trigger: card, start: "top 88%", once: true } : undefined
    });
  });

  if (hasScrollTrigger) {
    gsap.to(".hero-media img", {
      xPercent: 5,
      ease: "none",
      scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true }
    });
    gsap.to(".about-logo", {
      rotation: -3,
      ease: "none",
      scrollTrigger: { trigger: ".about-logo", start: "top bottom", end: "bottom top", scrub: true }
    });
  }
});
