"use strict";

/* Statyczna replika Audiobookshelf — logika biblioteki i odtwarzacza */

const BOOKS = [
  { id: "01", title: "Pan Tadeusz", author: "Adam Mickiewicz", year: 1834, genre: "epopeja narodowa", duration: 29.3,
    description: "Epopeja narodowa: szlachecki dwór w Soplicowie, intrygi ziemskie i burza napoleońska widziane oczami młodego bohatera.",
    cover: "../audiobooki/covers/01.jpg", audio: "../audiobooki/audio/01.mp3", captions: "../audiobooki/captions/01.vtt" },
  { id: "02", title: "Quo Vadis", author: "Henryk Sienkiewicz", year: 1896, genre: "powieść historyczna", duration: 24.2,
    description: "Rzym za Nerona, miłość Winicjusza do Ligii i narodziny wiary w cieniu prześladowań.",
    cover: "../audiobooki/covers/02.jpg", audio: "../audiobooki/audio/02.mp3" },
  { id: "03", title: "Lalka", author: "Bolesław Prus", year: 1890, genre: "powieść społeczno-obyczajowa", duration: 23.2,
    description: "Warszawa lat 70. XIX wieku: Wokulski, Izabela Łęcka i wielkie uczucie na tle społecznego przewrotu.",
    cover: "../audiobooki/covers/03.jpg", audio: "../audiobooki/audio/03.mp3" },
  { id: "04", title: "Wesele", author: "Stanisław Wyspiański", year: 1901, genre: "dramat", duration: 22.9,
    description: "Weselna noc w Bronowicach, w której duchy przeszłości stają przy stole polskiej inteligencji i chłopstwa.",
    cover: "../audiobooki/covers/04.jpg", audio: "../audiobooki/audio/04.mp3" },
  { id: "05", title: "Chłopi", author: "Władysław Reymont", year: 1904, genre: "powieść społeczna", duration: 20.9,
    description: "Rok wiejskiej pracy i sporów w Lipsku: ziemia, honor i zmieniający się świat na przełomie wieków.",
    cover: "../audiobooki/covers/05.jpg", audio: "../audiobooki/audio/05.mp3" },
  { id: "06", title: "Sklepy cynamonowe", author: "Bruno Schulz", year: 1934, genre: "proza modernistyczna", duration: 24.8,
    description: "Senne miasteczko, sklepy ojca i proza, w której codzienność przechodzi w legendę.",
    cover: "../audiobooki/covers/06.jpg", audio: "../audiobooki/audio/06.mp3" },
  { id: "07", title: "Potop", author: "Henryk Sienkiewicz", year: 1886, genre: "powieść historyczna", duration: 22.2,
    description: "Szwedzki potop oczami Andrzeja Kmicica: zdrada, pokuta i walka o ojczyznę w burzliwym XVII wieku.",
    cover: "../audiobooki/covers/07.jpg", audio: "../audiobooki/audio/07.mp3" },
  { id: "08", title: "Krzyżacy", author: "Henryk Sienkiewicz", year: 1900, genre: "powieść rycerska", duration: 21.5,
    description: "Zbyszko, Danusia i Zakon Krzyżacki — rycerska przygoda na tle starcia Polski z Zakonem.",
    cover: "../audiobooki/covers/08.jpg", audio: "../audiobooki/audio/08.mp3" },
  { id: "09", title: "Nad Niemnem", author: "Eliza Orzeszkowa", year: 1888, genre: "powieść", duration: 21.1,
    description: "Dwór nad Niemnem, rodzinne losy i spory o ziemię w scenerii kresowego pejzażu.",
    cover: "../audiobooki/covers/09.jpg", audio: "../audiobooki/audio/09.mp3" },
  { id: "10", title: "Faraon", author: "Józef Ignacy Kraszewski", year: 1876, genre: "powieść historyczna", duration: 22.3,
    description: "Starożytny Egipt: młody faraon między kapłanami a ludem, wizja władzy i upadku.",
    cover: "../audiobooki/covers/10.jpg", audio: "../audiobooki/audio/10.mp3" }
];

const SPEEDS = [1, 1.25, 1.5, 2, 0.75];
const PLAY_SVG = '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>';
const $ = (s) => document.querySelector(s);

const audio = $("#audio");
const grid = $("#grid");
const homeView = $("#homeView");
const bookView = $("#bookView");
const continueSection = $("#continueSection");
const continueRow = $("#continueRow");
const player = $("#player");

let currentId = null;
let resumeAt = 0;
let speedIdx = 0;
let ccOn = true;
let textTrack = null;
let trackEl = null;
let lastSave = 0;
let lastRender = 0;
let prevVolume = 1;

/* ---------- helpers ---------- */
const key = (id) => "absdemo:v1:" + id;
function loadProg(id) {
  try { return JSON.parse(localStorage.getItem(key(id))); } catch { return null; }
}
function saveProg(id, t, d) {
  try { localStorage.setItem(key(id), JSON.stringify({ t, d, u: Date.now() })); } catch {}
}
function fmt(sec) {
  if (!isFinite(sec) || sec < 0) sec = 0;
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return m + ":" + String(s).padStart(2, "0");
}
function norm(s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); }
function pctOf(p) { return p && p.d ? Math.max(0, Math.min(100, Math.round((p.t / p.d) * 100))) : 0; }
function bookById(id) { return BOOKS.find((b) => b.id === id); }

/* ---------- renderowanie ---------- */
function cardHTML(b) {
  const p = loadProg(b.id);
  const pct = pctOf(p);
  const done = p && p.d && p.t >= p.d - 1.5;
  const playing = currentId === b.id && !audio.paused;
  return (
    '<article class="card' + (playing ? " playing" : "") + '" data-id="' + b.id + '" tabindex="0" role="button" aria-label="Odtwórz: ' + b.title + '">' +
      '<div class="cover">' +
        '<img src="' + b.cover + '" alt="Okładka: ' + b.title + '" loading="lazy">' +
        '<span class="fab" aria-hidden="true">' + PLAY_SVG + "</span>" +
        (pct > 0 && !done ? '<span class="cprog"><i style="width:' + pct + '%"></i></span>' : "") +
      "</div>" +
      '<div class="c-txt"><h3>' + b.title + "</h3><p>" + b.author + "</p></div>" +
    "</article>"
  );
}

function renderGrid() {
  const q = norm($("#search").value.trim());
  const list = BOOKS.filter((b) => !q || norm(b.title + " " + b.author + " " + b.genre + " " + b.year).includes(q));
  grid.innerHTML = list.map(cardHTML).join("");
  $("#gridCount").textContent = "· " + list.length + " z " + BOOKS.length;
  $("#emptyState").hidden = list.length > 0;
  $("#queryEcho").textContent = $("#search").value.trim();
}

function renderContinue() {
  const items = BOOKS
    .map((b) => ({ b, p: loadProg(b.id) }))
    .filter((x) => x.p && x.p.d && x.p.t > 3 && x.p.t < x.p.d - 1.5)
    .sort((a, b) => (b.p.u || 0) - (a.p.u || 0))
    .slice(0, 6);
  continueSection.hidden = items.length === 0;
  continueRow.innerHTML = items.map((x) => {
    const pct = pctOf(x.p);
    return (
      '<div class="mini" data-id="' + x.b.id + '" role="button" tabindex="0">' +
        '<img src="' + x.b.cover + '" alt="">' +
        '<div class="m-meta"><strong>' + x.b.title + "</strong><span>" + x.b.author + "</span>" +
          '<div class="m-bar"><i style="width:' + pct + '%"></i></div>' +
          '<span class="m-pct">' + pct + "% · pozostało " + fmt(x.p.d - x.p.t) + "</span>" +
        "</div></div>"
    );
  }).join("");
}

function renderAll() { renderGrid(); renderContinue(); }

/* ---------- routing (widok książki) ---------- */
function showHome() {
  homeView.hidden = false;
  bookView.hidden = true;
  bookView.innerHTML = "";
  $("#pageTitle").textContent = "Strona główna";
  $("#navHome").classList.add("active");
  $("#navLib").classList.remove("active");
}

function showBook(id) {
  const b = bookById(id);
  if (!b) { location.hash = "#/"; return; }
  homeView.hidden = true;
  bookView.hidden = false;
  $("#pageTitle").textContent = b.title;
  $("#navHome").classList.remove("active");
  $("#navLib").classList.add("active");
  const p = loadProg(b.id);
  const pct = pctOf(p);
  bookView.innerHTML =
    '<a class="back" href="#/">← Powrót do biblioteki</a>' +
    '<div class="book-hero">' +
      '<img class="hero-cover" src="' + b.cover + '" alt="Okładka: ' + b.title + '">' +
      '<div class="hero-meta">' +
        '<span class="chip-genre">' + b.genre + "</span>" +
        "<h1>" + b.title + "</h1>" +
        '<p class="by">' + b.author + " · " + b.year + "</p>" +
        '<p class="narr">Czyta Lektor AI — Biblioteka Audiobooków</p>' +
        '<div class="facts"><span>⏱ ok. ' + Math.round(b.duration) + " s</span><span>1 rozdział</span>" +
          (pct > 0 ? "<span>▶ " + pct + "% odsłuchano</span>" : "") + "</div>" +
        '<p class="desc">' + b.description + "</p>" +
        '<button class="btn-play-big" data-play="' + b.id + '">' + PLAY_SVG +
          (currentId === b.id && !audio.paused ? " Wstrzymaj" : " Odtwórz fragment") + "</button>" +
      "</div>" +
    "</div>" +
    "<h2>Rozdziały</h2>" +
    '<ul class="chapters"><li data-play="' + b.id + '" role="button" tabindex="0">' +
      '<span class="num">1</span><span class="ch-title">Fragment otwarcia (rozdział pierwszy)</span>' +
      '<span class="dur">≈ ' + Math.round(b.duration) + " s</span></li></ul>";
}

function route() {
  const m = (location.hash || "").match(/^#\/book\/(\w+)$/);
  if (m) showBook(m[1]);
  else showHome();
}
window.addEventListener("hashchange", route);

/* ---------- player UI ---------- */
function setSeekFill() {
  const seek = $("#seek");
  const pct = seek.max > 0 ? (seek.value / seek.max) * 100 : 0;
  seek.style.background = "linear-gradient(to right, #a78bfa " + pct + "%, #333 " + pct + "%)";
}
function setVolFill() {
  const vol = $("#vol");
  const pct = (vol.value / vol.max) * 100;
  vol.style.background = "linear-gradient(to right, #a78bfa " + pct + "%, #333 " + pct + "%)";
}

function updatePlayerInfo() {
  const b = bookById(currentId);
  if (!b) return;
  $("#pCover").src = b.cover;
  $("#pTitle").textContent = b.title;
  $("#pAuthor").textContent = b.author + " · Rozdział 1 (fragment)";
}

function updatePlayIcons() {
  const playing = currentId && !audio.paused;
  $("#btnPlay .ic-play").hidden = playing;
  $("#btnPlay .ic-pause").hidden = !playing;
  $("#btnPlay").setAttribute("aria-label", playing ? "Wstrzymaj" : "Odtwórz");
  document.title = (playing ? "▶ " + bookById(currentId).title + " — " : "") + "Audiobookshelf Demo — Klasyka Polska";
  document.querySelectorAll(".card").forEach((c) => {
    c.classList.toggle("playing", c.dataset.id === currentId && !audio.paused);
  });
}

/* ---------- napisy ---------- */
function clearCaptions() {
  if (trackEl) { trackEl.remove(); trackEl = null; }
  textTrack = null;
  $("#pCaption").hidden = true;
  $("#btnCC").hidden = true;
}
function loadCaptions(b) {
  clearCaptions();
  if (!b.captions) return;
  const btn = $("#btnCC");
  btn.hidden = false;
  btn.classList.toggle("on", ccOn);
  btn.setAttribute("aria-pressed", String(ccOn));
  trackEl = document.createElement("track");
  trackEl.kind = "subtitles";
  trackEl.label = "Polski";
  trackEl.srclang = "pl";
  trackEl.src = b.captions;
  trackEl.default = true;
  trackEl.addEventListener("load", () => {
    textTrack = trackEl.track;
    textTrack.mode = "hidden";
    updateCaption();
  });
  audio.appendChild(trackEl);
}
function updateCaption() {
  const el = $("#pCaption");
  if (!ccOn || !textTrack || !textTrack.activeCues || !textTrack.activeCues.length) {
    el.hidden = true;
    return;
  }
  el.textContent = textTrack.activeCues[0].text;
  el.hidden = false;
}
function toggleCC() {
  ccOn = !ccOn;
  const btn = $("#btnCC");
  btn.setAttribute("aria-pressed", String(ccOn));
  btn.classList.toggle("on", ccOn);
  updateCaption();
}

/* ---------- odtwarzanie ---------- */
function togglePlay(id) {
  const b = bookById(id);
  if (!b) return;
  player.hidden = false;

  if (currentId === id) {
    if (audio.paused) audio.play().catch(() => {});
    else audio.pause();
    return;
  }

  currentId = id;
  const p = loadProg(id);
  resumeAt = p && p.t > 3 && (!p.d || p.t < p.d - 3) ? p.t : 0;

  const onMeta = () => {
    if (resumeAt > 0 && isFinite(audio.duration) && resumeAt < audio.duration - 1) {
      audio.currentTime = resumeAt;
    }
    $("#tDur").textContent = fmt(audio.duration);
    audio.removeEventListener("loadedmetadata", onMeta);
  };
  audio.addEventListener("loadedmetadata", onMeta);

  audio.src = b.audio;
  audio.load();
  updatePlayerInfo();
  loadCaptions(b);
  updatePlayIcons();
  setSeekFill();
  $("#tCur").textContent = fmt(resumeAt);
  audio.play().catch(() => {});
}

function stepBook(delta) {
  if (!currentId) { togglePlay(BOOKS[0].id); return; }
  const i = BOOKS.findIndex((b) => b.id === currentId);
  togglePlay(BOOKS[(i + delta + BOOKS.length) % BOOKS.length].id);
}

function persist() {
  if (!currentId || !isFinite(audio.duration) || audio.duration <= 0) return;
  saveProg(currentId, audio.currentTime, audio.duration);
  const now = Date.now();
  if (now - lastRender > 4000) { lastRender = now; renderContinue(); }
}

/* ---------- zdarzenia audio ---------- */
audio.addEventListener("play", updatePlayIcons);
audio.addEventListener("pause", () => { updatePlayIcons(); renderAll(); });
audio.addEventListener("ended", () => {
  if (currentId && isFinite(audio.duration)) saveProg(currentId, audio.duration, audio.duration);
  $("#pCaption").hidden = true;
  renderAll();
});
audio.addEventListener("timeupdate", () => {
  $("#tCur").textContent = fmt(audio.currentTime);
  updateCaption();
  const d = audio.duration;
  if (isFinite(d) && d > 0) {
    $("#tDur").textContent = fmt(d);
    const seek = $("#seek");
    if (document.activeElement !== seek) seek.value = Math.round((audio.currentTime / d) * 1000);
    setSeekFill();
  }
  const now = Date.now();
  if (now - lastSave > 1500 && !audio.paused) { lastSave = now; persist(); }
});
audio.addEventListener("loadedmetadata", () => {
  if (isFinite(audio.duration)) $("#tDur").textContent = fmt(audio.duration);
});

$("#seek").addEventListener("input", (e) => {
  if (isFinite(audio.duration) && audio.duration > 0) {
    audio.currentTime = (e.target.value / 1000) * audio.duration;
  }
  setSeekFill();
});
$("#vol").addEventListener("input", (e) => {
  audio.volume = Number(e.target.value);
  setVolFill();
});

$("#btnPlay").addEventListener("click", () => {
  if (!currentId) { togglePlay(BOOKS[0].id); return; }
  if (audio.paused) audio.play().catch(() => {}); else audio.pause();
});
$("#btnPrev").addEventListener("click", () => stepBook(-1));
$("#btnNext").addEventListener("click", () => stepBook(1));
$("#btnBack").addEventListener("click", () => { audio.currentTime = Math.max(0, audio.currentTime - 10); });
$("#btnFwd").addEventListener("click", () => {
  if (isFinite(audio.duration)) audio.currentTime = Math.min(audio.duration, audio.currentTime + 30);
});
$("#btnSpeed").addEventListener("click", () => {
  speedIdx = (speedIdx + 1) % SPEEDS.length;
  audio.playbackRate = SPEEDS[speedIdx];
  $("#btnSpeed").textContent = SPEEDS[speedIdx] + "×";
});
$("#btnCC").addEventListener("click", toggleCC);
$("#btnMute").addEventListener("click", () => {
  if (audio.volume > 0) { prevVolume = audio.volume; audio.volume = 0; }
  else { audio.volume = prevVolume || 1; }
  $("#vol").value = audio.volume;
  setVolFill();
  $("#btnMute .ic-vol").hidden = audio.volume === 0;
  $("#btnMute .ic-mute").hidden = audio.volume !== 0;
});

/* ---------- zdarzenia UI ---------- */
grid.addEventListener("click", (e) => {
  const card = e.target.closest(".card");
  if (!card) return;
  if (e.target.closest(".fab")) togglePlay(card.dataset.id);
  else location.hash = "#/book/" + card.dataset.id;
});
grid.addEventListener("keydown", (e) => {
  if (e.key !== "Enter" && e.key !== " ") return;
  const card = e.target.closest(".card");
  if (card) { e.preventDefault(); location.hash = "#/book/" + card.dataset.id; }
});
continueRow.addEventListener("click", (e) => {
  const mini = e.target.closest(".mini");
  if (mini) togglePlay(mini.dataset.id);
});
continueRow.addEventListener("keydown", (e) => {
  if (e.key !== "Enter" && e.key !== " ") return;
  const mini = e.target.closest(".mini");
  if (mini) { e.preventDefault(); togglePlay(mini.dataset.id); }
});
bookView.addEventListener("click", (e) => {
  const el = e.target.closest("[data-play]");
  if (el) togglePlay(el.dataset.play);
});
bookView.addEventListener("keydown", (e) => {
  if (e.key !== "Enter" && e.key !== " ") return;
  const el = e.target.closest("[data-play]");
  if (el) { e.preventDefault(); togglePlay(el.dataset.play); }
});

$("#search").addEventListener("input", () => {
  if (!homeView.hidden) renderGrid();
  else location.hash = "#/";
});

document.addEventListener("keydown", (e) => {
  if (e.target.matches("input, textarea, select")) return;
  if (e.key === " ") { e.preventDefault(); $("#btnPlay").click(); }
  else if (e.key === "ArrowLeft" && currentId) { e.preventDefault(); $("#btnBack").click(); }
  else if (e.key === "ArrowRight" && currentId) { e.preventDefault(); $("#btnFwd").click(); }
  else if (e.key.toLowerCase() === "c" && currentId && !$("#btnCC").hidden) toggleCC();
  else if (e.key.toLowerCase() === "m") $("#btnMute").click();
});

window.addEventListener("beforeunload", () => {
  if (currentId && isFinite(audio.duration) && audio.currentTime > 1) {
    saveProg(currentId, audio.currentTime, audio.duration);
  }
});

/* ---------- init ---------- */
setSeekFill();
setVolFill();
renderAll();
route();
