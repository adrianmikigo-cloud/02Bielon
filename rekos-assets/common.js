/* Wspólne interakcje: menu, konfigurator, galeria, fallback zdjęcia i formularz. */
(function () {
  "use strict";

  const root = document.documentElement;
  const body = document.body;
  const storageKey = "rekos-site-preferences";
  const validLayouts = ["split", "focus", "editorial"];
  const validStyles = ["minimal", "premium", "bold"];
  const validColors = ["#b87938", "#244b3c", "#6e2938", "#1f3a5f", "#b65f3c", "#52606d", "#8a6f3d", "#7b4b2a", "#315c63", "#20262b"];

  function readPreferences() {
    try { return JSON.parse(localStorage.getItem(storageKey) || "{}"); }
    catch (error) { return {}; }
  }

  function savePreferences() {
    try {
      localStorage.setItem(storageKey, JSON.stringify({
        layout: body.dataset.layout,
        style: body.dataset.style,
        color: getComputedStyle(root).getPropertyValue("--accent").trim()
      }));
    } catch (error) { /* Przeglądarka może blokować localStorage. */ }
  }

  function hexToRgb(hex) {
    const value = hex.replace("#", "");
    if (!/^[0-9a-f]{6}$/i.test(value)) return [184, 121, 56];
    return [0, 2, 4].map((start) => parseInt(value.slice(start, start + 2), 16));
  }

  function setColor(color) {
    if (!validColors.includes(color)) return;
    const rgb = hexToRgb(color);
    root.style.setProperty("--accent", color);
    root.style.setProperty("--accent-rgb", rgb.join(", "));
    const luminance = (rgb[0] * .299 + rgb[1] * .587 + rgb[2] * .114) / 255;
    root.style.setProperty("--on-accent", luminance > .62 ? "#20262b" : "#ffffff");
    document.querySelectorAll("[data-color-option]").forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset.colorOption === color));
    });
    savePreferences();
  }

  function setOption(attribute, value, validValues) {
    if (!validValues.includes(value)) return;
    body.dataset[attribute] = value;
    const dataName = attribute === "layout" ? "layoutOption" : "styleOption";
    document.querySelectorAll(`[data-${dataName.replace(/[A-Z]/g, (letter) => `-${letter.toLowerCase()}`)}]`).forEach((button) => {
      button.setAttribute("aria-pressed", String(button.dataset[dataName] === value));
    });
    savePreferences();
  }

  function initCustomizer() {
    const preferences = readPreferences();
    const initialColor = getComputedStyle(root).getPropertyValue("--accent").trim().toLowerCase();
    if (validLayouts.includes(preferences.layout)) setOption("layout", preferences.layout, validLayouts);
    if (validStyles.includes(preferences.style)) setOption("style", preferences.style, validStyles);
    if (validColors.includes(preferences.color)) setColor(preferences.color);
    else if (validColors.includes(initialColor)) setColor(initialColor);

    document.querySelectorAll("[data-layout-option]").forEach((button) => {
      button.addEventListener("click", () => setOption("layout", button.dataset.layoutOption, validLayouts));
    });
    document.querySelectorAll("[data-style-option]").forEach((button) => {
      button.addEventListener("click", () => setOption("style", button.dataset.styleOption, validStyles));
    });
    document.querySelectorAll("[data-color-option]").forEach((button) => {
      button.addEventListener("click", () => setColor(button.dataset.colorOption));
    });
    document.querySelectorAll("[data-customizer-reset]").forEach((button) => {
      button.addEventListener("click", () => {
        setOption("layout", "split", validLayouts);
        setOption("style", "minimal", validStyles);
        setColor(validColors[0]);
      });
    });
  }

  function initNavigation() {
    const toggle = document.querySelector("[data-nav-toggle]");
    const links = document.querySelector("[data-nav-links]");
    if (!toggle || !links) return;
    const close = () => {
      links.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
      body.classList.remove("menu-open");
    };
    toggle.addEventListener("click", () => {
      const open = toggle.getAttribute("aria-expanded") !== "true";
      toggle.setAttribute("aria-expanded", String(open));
      links.classList.toggle("is-open", open);
      body.classList.toggle("menu-open", open);
    });
    links.querySelectorAll("a").forEach((link) => link.addEventListener("click", close));
    document.addEventListener("keydown", (event) => { if (event.key === "Escape") close(); });
    document.addEventListener("click", (event) => {
      if (!links.contains(event.target) && !toggle.contains(event.target)) close();
    });
  }

  function initStockFallback() {
    document.querySelectorAll("img[data-fallback]").forEach((image) => {
      const useFallback = () => {
        if (image.dataset.fallbackApplied) return;
        image.dataset.fallbackApplied = "true";
        image.src = image.dataset.fallback;
      };
      image.addEventListener("error", useFallback, { once: true });
      if (image.complete && image.naturalWidth === 0) useFallback();
    });
  }

  function initGallery() {
    const cards = Array.from(document.querySelectorAll(".gallery-card"));
    const dialog = document.querySelector("[data-lightbox]");
    if (!cards.length || !dialog) return;
    const image = dialog.querySelector("img");
    const caption = dialog.querySelector("[data-lightbox-caption]");
    let current = 0;
    let returnFocus = null;

    const show = (index) => {
      current = (index + cards.length) % cards.length;
      const card = cards[current];
      const cardImage = card.querySelector("img");
      image.src = card.dataset.full || cardImage.src;
      image.alt = cardImage.alt;
      caption.textContent = card.dataset.caption || cardImage.alt;
    };
    const open = (index) => {
      returnFocus = cards[index];
      show(index);
      if (typeof dialog.showModal === "function") dialog.showModal();
      else dialog.setAttribute("open", "");
    };
    const close = () => {
      if (typeof dialog.close === "function") dialog.close();
      else dialog.removeAttribute("open");
      if (returnFocus) returnFocus.focus();
    };

    cards.forEach((card, index) => card.addEventListener("click", () => open(index)));
    dialog.querySelector("[data-lightbox-close]").addEventListener("click", close);
    dialog.querySelector("[data-lightbox-prev]").addEventListener("click", () => show(current - 1));
    dialog.querySelector("[data-lightbox-next]").addEventListener("click", () => show(current + 1));
    dialog.addEventListener("click", (event) => { if (event.target === dialog) close(); });
    dialog.addEventListener("close", () => { if (returnFocus) returnFocus.focus(); });
    dialog.addEventListener("keydown", (event) => {
      if (event.key === "ArrowLeft") { event.preventDefault(); show(current - 1); }
      if (event.key === "ArrowRight") { event.preventDefault(); show(current + 1); }
    });
  }

  function initForm() {
    const form = document.querySelector("[data-contact-form]");
    if (!form) return;
    const status = form.querySelector("[data-form-status]");
    form.addEventListener("submit", (event) => {
      event.preventDefault();
      if (!form.reportValidity()) {
        status.textContent = "Uzupełnij wymagane pola, aby przygotować wiadomość.";
        return;
      }
      const data = new FormData(form);
      const name = String(data.get("name") || "");
      const contact = String(data.get("contact") || "");
      const message = String(data.get("message") || "");
      const subject = `Zapytanie przez stronę Rekos — ${name}`;
      const bodyText = `Imię i nazwisko: ${name}\nTelefon lub e-mail: ${contact}\n\n${message}`;
      status.textContent = "Przygotowuję wiadomość w Twoim programie pocztowym…";
      window.location.href = `mailto:Wood.renovation.pl@gmail.com?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(bodyText)}`;
    });
  }

  function init() {
    initNavigation();
    initCustomizer();
    initStockFallback();
    initGallery();
    initForm();
    document.querySelectorAll("[data-year]").forEach((element) => { element.textContent = new Date().getFullYear(); });
  }

  window.RekosCommon = { init, setColor };
  document.addEventListener("DOMContentLoaded", init);
}());
