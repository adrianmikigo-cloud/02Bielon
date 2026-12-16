"use strict";

/* Biblioteka Audiobooków — logika playera (inspirowana Audiobookshelf) */

const BOOKS = [
  { id: "01", title: "Pan Tadeusz",          author: "Adam Mickiewicz",       year: 1834, genre: "epopeja narodowa",            cover: "covers/01.jpg", audio: "audio/01.mp3", captions: "captions/01.vtt" },
  { id: "02", title: "Quo Vadis",            author: "Henryk Sienkiewicz",    year: 1896, genre: "powieść historyczna",         cover: "covers/02.jpg", audio: "audio/02.mp3" },
  { id: "03", title: "Lalka",                author: "Bolesław Prus",         year: 1890, genre: "powieść społeczno-obyczajowa", cover: "covers/03.jpg", audio: "audio/03.mp3" },
  { id: "04", title: "Wesele",               author: "Stanisław Wyspiański",  year: 1901, genre: "dramat",                      cover: "covers/04.jpg", audio: "audio/04.mp3" },
  { id: "05", title: "Chłopi",               author: "Władysław Reymont",     year: 1904, genre: "powieść społeczna",           cover: "covers/05.jpg", audio: "audio/05.mp3" },
  { id: "06", title: "Sklepy cynamonowe",    author: "Bruno Schulz",          year: 1934, genre: "proza modernistyczna",        cover: "covers/06.jpg", audio: "audio/06.mp3" },
  { id: "07", title: "Potop",                author: "Henryk Sienkiewicz",    year: 1886, genre: "powieść historyczna",         cover: "covers/07.jpg", audio: "audio/07.mp3" },
  { id: "08", title: "Krzyżacy",             author: "Henryk Sienkiewicz",    year: 1900, genre: "powieść rycerska",            cover: "covers/08.jpg", audio: "audio/08.mp3" },
  { id: "09", title: "Nad Niemnem",          author: "Eliza Orzeszkowa",      year: 1888, genre: "powieść",                     cover: "covers/09.jpg", audio: "audio/09.mp3" },
  { id: "10", title: "Faraon",               author: "Józef Ignacy Kraszewski", year: 1876, genre: "powieść historyczna",      cover: "covers/10.jpg", audio: "audio/10.mp3" }
];

const SPEEDS = [1, 1.25, 1.5, 2, 0.75];
const $ = (sel) => document.querySelector(sel);

const audio = $("#audio");
const grid = $("#grid");
const continueSection = $("#continueSection");
const continueRow = $("#continueRow");
const emptyState = $("#emptyState");
const queryEcho = $("#queryEcho");
const searchInput = $("#search");

let currentId = null;
let resumeAt = 0;
let speedIdx = 0;
let lastSave = 0;
let lastRender = 0;
let prevVolume = 1;
let ccOn = true;
let textTrack = null;
let trackEl = null;

/* ---------- helpers ---------- */

const key = (id) => "abslib:v1:" + id;

function loadProg(id) {
  try { return JSON.parse(localStorage.getItem(key(id))); }
  catch { return null; }
}
function saveProg(id, t, d) {
  try { localStorage.setItem(key(id), JSON.stringify({ t, d, u: Date.now() })); }
  catch { /* prywatny tryb przeglądarki */ }
}
function fmt(sec) {
  if (!isFinite(sec) || sec < 0) sec = 0;
  const m = Math.floor(sec / 60);
  const s = Math.floor(sec % 60);
  return m + ":" + String(s).padStart(2, "0");
}
function norm(s) {
  return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
}
function pctOf(p) {
  if (!p || !p.d) return 0;
  return Math.max(0, Math.min(100, Math.round((p.t / p.d) * 100)));
}
function bookById(id) { return BOOKS.find((b) => b.id === id); }

/* ---------- rendering ---------- */

const PLAY_SVG = '<svg viewBox="0 0 24 24"><path d="M8 5v14l11-7z"/></svg>';

function cardHTML(b) {
  const p = loadProg(b.id);
  const pct = pctOf(p);
  const done = p && p.d && p.t >= p.d - 1.5;
  const playing = currentId === b.id && !audio.paused;
  return (
    '<article class="card' + (playing ? " playing" : "") + '" data-id="' + b.id + '" tabindex="0" role="button" aria-label="Odtwórz: ' + b.title + '">' +
      '<div class="cover' + (b.anim ? " anim-" + b.anim : "") + '">' +
        '<img src="' + b.cover + '" alt="Okładka: ' + b.title + '" loading="lazy">' +
        '<div class="cover-grad"></div>' +
        '<div class="cover-txt">' +
          '<span class="genre">' + b.genre + " · " + b.year + "</span>" +
          "<h3>" + b.title + "</h3>" +
          "<p>" + b.author + "</p>" +
        "</div>" +
        '<span class="fab" aria-hidden="true">' + PLAY_SVG + "</span>" +
        (pct > 0 && !done ? '<span class="cprog"><i style="width:' + pct + '%"></i></span>' : "") +
        (done ? '<span class="badge-done" title="Ukończone">✓</span>' : "") +
      "</div>" +
    "</article>"
  );
}

function matches(b, q) {
  if (!q) return true;
  const hay = norm(b.title + " " + b.author + " " + b.genre + " " + b.year);
  return hay.includes(q);
}

function renderGrid() {
  const q = norm(searchInput.value.trim());
  const list = BOOKS.filter((b) => matches(b, q));
  grid.innerHTML = list.map(cardHTML).join("");
  emptyState.hidden = list.length > 0;
  queryEcho.textContent = searchInput.value.trim();
}

function renderContinue() {
  const items = BOOKS
    .map((b) => ({ b, p: loadProg(b.id) }))
    .filter((x) => x.p && x.p.d && x.p.t > 3 && x.p.t < x.p.d - 1.5)
    .sort((a, b) => (b.p.u || 0) - (a.p.u || 0))
    .slice(0, 6);

  continueSection.hidden = items.length === 0;
  continueRow.innerHTML = items
    .map((x) => {
      const pct = pctOf(x.p);
      return (
        '<div class="mini" data-id="' + x.b.id + '" role="button" tabindex="0" aria-label="Wznów: ' + x.b.title + '">' +
          '<img src="' + x.b.cover + '" alt="">' +
          '<div class="m-meta">' +
            "<strong>" + x.b.title + "</strong>" +
            "<span>" + x.b.author + "</span>" +
            '<div class="m-bar"><i style="width:' + pct + '%"></i></div>' +
            '<span class="m-pct">' + pct + "% · pozostało " + fmt((x.p.d - x.p.t)) + "</span>" +
          "</div>" +
        "</div>"
      );
    })
    .join("");
}

function renderAll() { renderGrid(); renderContinue(); }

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
  $("#pTitle").textContent = b.title;
  $("#pAuthor").textContent = b.author + " · Rozdział 1 (fragment)";
  const img = $("#pCoverImg");
  img.src = b.cover;
  img.hidden = false;
  $("#pCoverIdle").hidden = true;
}

function updatePlayIcons() {
  const playing = currentId && !audio.paused;
  $("#btnPlay .ic-play").hidden = playing;
  $("#btnPlay .ic-pause").hidden = !playing;
  $("#btnPlay").setAttribute("aria-label", playing ? "Wstrzymaj" : "Odtwórz");
  document.title = playing
    ? "▶ " + bookById(currentId).title + " — Biblioteka Audiobooków"
    : "Biblioteka Audiobooków — player inspirowany Audiobookshelf";
  document.querySelectorAll(".card").forEach((c) => {
    c.classList.toggle("playing", c.dataset.id === currentId && !audio.paused);
  });
}

/* ---------- napisy (.vtt) ---------- */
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
    textTrack.mode = "hidden"; // renderujemy ręcznie w #pCaption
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

/* ---------- playback ---------- */

function togglePlay(id) {
  const b = bookById(id);
  if (!b) return;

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
  const n = (i + delta + BOOKS.length) % BOOKS.length;
  togglePlay(BOOKS[n].id);
}

function persist() {
  if (!currentId || !isFinite(audio.duration) || audio.duration <= 0) return;
  saveProg(currentId, audio.currentTime, audio.duration);
  const now = Date.now();
  if (now - lastRender > 4000) { lastRender = now; renderContinue(); }
}

/* ---------- events ---------- */

audio.addEventListener("play", updatePlayIcons);
audio.addEventListener("pause", () => { updatePlayIcons(); renderAll(); });
audio.addEventListener("ended", () => {
  if (currentId && isFinite(audio.duration)) saveProg(currentId, audio.duration, audio.duration);
  $("#pCaption").hidden = true;
  renderAll();
});
audio.addEventListener("timeupdate", () => {
  const d = audio.duration;
  $("#tCur").textContent = fmt(audio.currentTime);
  updateCaption();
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
$("#btnCC").addEventListener("click", toggleCC);
$("#btnSpeed").addEventListener("click", () => {
  speedIdx = (speedIdx + 1) % SPEEDS.length;
  audio.playbackRate = SPEEDS[speedIdx];
  $("#btnSpeed").textContent = SPEEDS[speedIdx] + "×";
});
$("#btnMute").addEventListener("click", () => {
  if (audio.volume > 0) { prevVolume = audio.volume; audio.volume = 0; }
  else { audio.volume = prevVolume || 1; }
  $("#vol").value = audio.volume;
  setVolFill();
  $("#btnMute .ic-vol").hidden = audio.volume === 0;
  $("#btnMute .ic-mute").hidden = audio.volume !== 0;
});

grid.addEventListener("click", (e) => {
  const card = e.target.closest(".card");
  if (card) togglePlay(card.dataset.id);
});
grid.addEventListener("keydown", (e) => {
  if (e.key !== "Enter" && e.key !== " ") return;
  const card = e.target.closest(".card");
  if (card) { e.preventDefault(); togglePlay(card.dataset.id); }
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

searchInput.addEventListener("input", renderGrid);

document.addEventListener("keydown", (e) => {
  if (e.target.matches("input, textarea, select")) return;
  if (e.key === " ") { e.preventDefault(); $("#btnPlay").click(); }
  else if (e.key === "ArrowLeft" && currentId) { e.preventDefault(); $("#btnBack").click(); }
  else if (e.key === "ArrowRight" && currentId) { e.preventDefault(); $("#btnFwd").click(); }
  else if (e.key.toLowerCase() === "c" && currentId && !$("#btnCC").hidden) { toggleCC(); }
  else if (e.key.toLowerCase() === "m") { $("#btnMute").click(); }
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
