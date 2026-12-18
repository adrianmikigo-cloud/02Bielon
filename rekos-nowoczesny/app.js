/* Nowoczesny wariant: odsłonięcie kadru, parallax i spokojny pasek specjalizacji. */
document.addEventListener("DOMContentLoaded", () => {
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!window.gsap || reducedMotion) return;

  const hasScrollTrigger = Boolean(window.ScrollTrigger);
  if (hasScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  gsap.from(".hero-media", { clipPath: "inset(0 0 0 100%)", duration: 1.25, ease: "power4.inOut" });
  gsap.from(".hero-animate", { x: 42, autoAlpha: 0, duration: .85, stagger: .1, ease: "power3.out", delay: .35 });
  gsap.to(".hero-media img", { scale: 1.09, duration: 12, repeat: -1, yoyo: true, ease: "sine.inOut" });
  gsap.to(".modern-strip-track", { xPercent: -50, duration: 20, repeat: -1, ease: "none" });

  gsap.utils.toArray("[data-reveal]").forEach((element) => {
    gsap.from(element, {
      x: 34,
      autoAlpha: 0,
      duration: .8,
      ease: "power2.out",
      scrollTrigger: hasScrollTrigger ? { trigger: element, start: "top 88%", once: true } : undefined
    });
  });

  if (hasScrollTrigger) {
    gsap.to(".hero-media img", {
      yPercent: -7,
      ease: "none",
      scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true }
    });
    gsap.from(".about-logo", {
      rotate: 3,
      scrollTrigger: { trigger: ".about-logo", start: "top 85%", end: "bottom 15%", scrub: true }
    });
  }
});
