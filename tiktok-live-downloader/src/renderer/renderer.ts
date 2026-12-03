import type {
  AppSettings,
  DownloadJobSnapshot,
  HistoryEntry,
  MediaProbeResult,
  QualityOption,
} from "../main/types";

interface TikTokBridge {
  getState: () => Promise<{
    settings: AppSettings;
    jobs: DownloadJobSnapshot[];
    history: HistoryEntry[];
    qualities: QualityOption[];
    tools: { ffmpeg: string; ffmpegAvailable: boolean; ytDlp: string | null };
    version: string;
  }>;
  readClipboard: () => Promise<string>;
  probeUrl: (url: string) => Promise<MediaProbeResult>;
  startDownload: (payload: {
    url: string;
    qualityId?: string;
    title?: string;
    username?: string;
  }) => Promise<DownloadJobSnapshot>;
  cancelDownload: (id: string) => Promise<boolean>;
  stopAndSave: (id: string) => Promise<boolean>;
  chooseFolder: () => Promise<AppSettings>;
  openFolder: (specificPath?: string) => Promise<boolean>;
  openFile: (filePath: string) => Promise<boolean>;
  removeHistory: (id: string) => Promise<HistoryEntry[]>;
  clearHistory: () => Promise<HistoryEntry[]>;
  onDownloadProgress: (cb: (job: DownloadJobSnapshot) => void) => () => void;
  onHistoryUpdated: (cb: (history: HistoryEntry[]) => void) => () => void;
}

declare global {
  interface Window {
    tiktokDownloader: TikTokBridge;
  }
}

const api = window.tiktokDownloader;

const urlInput = document.getElementById("urlInput") as HTMLInputElement;
const pasteBtn = document.getElementById("pasteBtn") as HTMLButtonElement;
const probeBtn = document.getElementById("probeBtn") as HTMLButtonElement;
const downloadBtn = document.getElementById("downloadBtn") as HTMLButtonElement;
const qualitySelect = document.getElementById("qualitySelect") as HTMLSelectElement;
const folderPathEl = document.getElementById("folderPath") as HTMLDivElement;
const changeFolderBtn = document.getElementById("changeFolderBtn") as HTMLButtonElement;
const openFolderBtn = document.getElementById("openFolderBtn") as HTMLButtonElement;
const clearHistoryBtn = document.getElementById("clearHistoryBtn") as HTMLButtonElement;
const probeBanner = document.getElementById("probeBanner") as HTMLDivElement;
const toolBadge = document.getElementById("toolBadge") as HTMLDivElement;
const activeList = document.getElementById("activeList") as HTMLDivElement;
const historyList = document.getElementById("historyList") as HTMLDivElement;
const activeCount = document.getElementById("activeCount") as HTMLSpanElement;
const historyCount = document.getElementById("historyCount") as HTMLSpanElement;
const toastEl = document.getElementById("toast") as HTMLDivElement;

const jobsMap = new Map<string, DownloadJobSnapshot>();
let historyItems: HistoryEntry[] = [];
let lastProbe: MediaProbeResult | null = null;
let toastTimer: number | undefined;

function showToast(msg: string, isError = false): void {
  toastEl.textContent = msg;
  toastEl.className = `toast${isError ? " error" : ""}`;
  if (toastTimer) window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(() => toastEl.classList.add("hidden"), 4000);
}

function formatBytes(bytes: number): string {
  if (!bytes || bytes <= 0) return "0 B";
  if (bytes >= 1024 * 1024 * 1024) return `${(bytes / (1024 ** 3)).toFixed(2)} GB`;
  if (bytes >= 1024 * 1024) return `${(bytes / (1024 ** 2)).toFixed(2)} MB`;
  if (bytes >= 1024) return `${Math.round(bytes / 1024)} KB`;
  return `${bytes} B`;
}

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function statusLabel(status: DownloadJobSnapshot["status"]): string {
  const labels: Record<DownloadJobSnapshot["status"], string> = {
    queued: "W kolejce",
    analyzing: "Analiza…",
    downloading: "Pobieranie",
    muxing: "Zapis MP4",
    completed: "Gotowe",
    cancelled: "Anulowano",
    error: "Błąd",
  };
  return labels[status] || status;
}

function populateQualities(qualities: QualityOption[], preferredId?: string): void {
  qualitySelect.innerHTML = qualities
    .map((q) => `<option value="${escapeHtml(q.id)}">${escapeHtml(q.label)}</option>`)
    .join("");
  if (preferredId && qualities.some((q) => q.id === preferredId)) {
    qualitySelect.value = preferredId;
  }
}

function renderJobs(): void {
  const list = Array.from(jobsMap.values()).sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  activeCount.textContent = String(list.length);
  if (list.length === 0) {
    activeList.innerHTML = `<div class="empty-state">Wklej link powyżej i kliknij <strong>DOWNLOAD</strong>, aby zapisać nagranie MP4.</div>`;
    return;
  }

  activeList.innerHTML = list.map((job) => {
    const canCancel = job.status === "queued" || job.status === "analyzing" || job.status === "downloading" || job.status === "muxing";
    const canStopSave = job.status === "downloading" && (job.kind === "tiktok_live" || job.etaText.startsWith("LIVE"));
    const isDone = job.status === "completed";
    return `
      <article class="job-item" data-id="${escapeHtml(job.id)}">
        <div class="item-top">
          <div class="item-title" title="${escapeHtml(job.fileName)}">${escapeHtml(job.title)}</div>
          <span class="status-pill ${job.status}">${statusLabel(job.status)}</span>
        </div>
        <div class="progress-track">
          <div class="progress-fill ${isDone ? "done" : ""}" style="width:${Math.max(0, Math.min(100, job.progress))}%"></div>
        </div>
        <div class="item-meta">
          <span>${job.progress}% • ${escapeHtml(job.qualityLabel)} • ${escapeHtml(job.speedText)}</span>
          <span>${job.etaText.startsWith("LIVE") ? `Nagrywanie: <strong>${escapeHtml(job.etaText)}</strong>` : `Pozostało: <strong>${escapeHtml(job.etaText)}</strong>`}</span>
        </div>
        <div class="item-meta">
          <span title="${escapeHtml(job.outputPath)}">📄 ${escapeHtml(job.fileName)}</span>
          <div class="item-actions">
            ${canStopSave ? `<button class="btn btn-xs btn-save" data-action="stop-save" data-id="${escapeHtml(job.id)}">⏹ Zatrzymaj i zapisz MP4</button>` : ""}
            ${canCancel ? `<button class="btn btn-xs btn-danger" data-action="cancel" data-id="${escapeHtml(job.id)}">✕ Anuluj</button>` : ""}
            ${isDone ? `<button class="btn btn-xs" data-action="open-file" data-path="${escapeHtml(job.outputPath)}">▶ Odtwórz</button>` : ""}
            ${isDone ? `<button class="btn btn-xs" data-action="show-folder" data-path="${escapeHtml(job.outputPath)}">📂 Pokaż</button>` : ""}
          </div>
        </div>
        ${job.error ? `<div class="error-line">⚠ ${escapeHtml(job.error)}</div>` : ""}
      </article>
    `;
  }).join("");
}

function renderHistory(): void {
  historyCount.textContent = String(historyItems.length);
  if (historyItems.length === 0) {
    historyList.innerHTML = `<div class="empty-state">Brak pobranych nagrań. Wszystkie ukończone pliki MP4 pojawią się tutaj.</div>`;
    return;
  }

  historyList.innerHTML = historyItems.map((h) => {
    const dt = new Date(h.downloadedAt).toLocaleString("pl-PL");
    return `
      <article class="history-item">
        <div class="item-top">
          <div class="item-title" title="${escapeHtml(h.fileName)}">${escapeHtml(h.fileName)}</div>
          <span class="status-pill completed">${formatBytes(h.sizeBytes)}</span>
        </div>
        <div class="item-meta">
          <span>@${escapeHtml(h.username)} • ${escapeHtml(h.qualityLabel)}</span>
          <span>${escapeHtml(dt)}</span>
        </div>
        <div class="item-actions">
          <button class="btn btn-xs" data-action="open-file" data-path="${escapeHtml(h.outputPath)}">▶ Otwórz MP4</button>
          <button class="btn btn-xs" data-action="show-folder" data-path="${escapeHtml(h.outputPath)}">📂 Pokaż w folderze</button>
          <button class="btn btn-xs btn-danger" data-action="remove-history" data-id="${escapeHtml(h.id)}">Usuń</button>
        </div>
      </article>
    `;
  }).join("");
}

async function handleProbe(): Promise<void> {
  const url = urlInput.value.trim();
  if (!url) {
    showToast("Wklej najpierw link do TikToka.", true);
    return;
  }
  probeBtn.disabled = true;
  probeBtn.textContent = "⏳ Analiza…";
  probeBanner.classList.add("hidden");
  try {
    const res = await api.probeUrl(url);
    lastProbe = res;
    populateQualities(res.qualities, qualitySelect.value);
    probeBanner.className = `probe-banner${res.warning ? " warn" : ""}`;
    probeBanner.textContent =
      `Rozpoznano: ${res.title} (@${res.username}) • ${res.isLive ? "TRANSMISJA LIVE" : "NAGRANIE WIDEO"} • Dostępne jakości: ${res.qualities.map((q) => q.id).join(", ")}` +
      (res.warning ? ` — Uwaga: ${res.warning}` : "");
  } catch (err) {
    lastProbe = null;
    const msg = err instanceof Error ? err.message : String(err);
    showToast(msg, true);
  } finally {
    probeBtn.disabled = false;
    probeBtn.textContent = "🔍 Wykryj jakość";
  }
}

async function handleDownload(): Promise<void> {
  const url = urlInput.value.trim();
  if (!url) {
    showToast("Wklej link do transmisji TikTok LIVE lub nagrania.", true);
    urlInput.focus();
    return;
  }
  downloadBtn.disabled = true;
  try {
    const useProbe = lastProbe && lastProbe.url === url;
    const job = await api.startDownload({
      url,
      qualityId: qualitySelect.value,
      title: useProbe ? lastProbe!.title : undefined,
      username: useProbe ? lastProbe!.username : undefined,
    });
    jobsMap.set(job.id, job);
    renderJobs();
    urlInput.value = "";
    lastProbe = null;
    probeBanner.classList.add("hidden");
    showToast(`Dodano do pobierania: ${job.fileName}`);
  } catch (err) {
    const msg = err instanceof Error ? err.message : String(err);
    showToast(msg, true);
  } finally {
    downloadBtn.disabled = false;
  }
}

pasteBtn.addEventListener("click", async () => {
  const text = await api.readClipboard();
  if (text) {
    urlInput.value = text;
    showToast("Wklejono link ze schowka.");
  } else {
    showToast("Schowek jest pusty.", true);
  }
});

probeBtn.addEventListener("click", handleProbe);
downloadBtn.addEventListener("click", handleDownload);
urlInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") handleDownload();
});

changeFolderBtn.addEventListener("click", async () => {
  const updated = await api.chooseFolder();
  folderPathEl.textContent = updated.outputDir;
  folderPathEl.title = updated.outputDir;
  showToast(`Katalog zapisu: ${updated.outputDir}`);
});

openFolderBtn.addEventListener("click", async () => {
  await api.openFolder();
});

clearHistoryBtn.addEventListener("click", async () => {
  historyItems = await api.clearHistory();
  renderHistory();
  showToast("Historia pobierania została wyczyszczona.");
});

document.addEventListener("click", async (evt) => {
  const target = (evt.target as HTMLElement).closest<HTMLButtonElement>("button[data-action]");
  if (!target) return;
  const action = target.dataset.action;
  if (action === "cancel" && target.dataset.id) {
    await api.cancelDownload(target.dataset.id);
    showToast("Pobieranie anulowane.");
  } else if (action === "stop-save" && target.dataset.id) {
    await api.stopAndSave(target.dataset.id);
    showToast("Zatrzymywanie transmisji LIVE i zapisywanie MP4…");
  } else if (action === "open-file" && target.dataset.path) {
    const ok = await api.openFile(target.dataset.path);
    if (!ok) showToast("Plik nie istnieje już na dysku.", true);
  } else if (action === "show-folder" && target.dataset.path) {
    await api.openFolder(target.dataset.path);
  } else if (action === "remove-history" && target.dataset.id) {
    historyItems = await api.removeHistory(target.dataset.id);
    renderHistory();
  }
});

api.onDownloadProgress((job) => {
  jobsMap.set(job.id, job);
  renderJobs();
  if (job.status === "completed") {
    showToast(`Zapisano MP4: ${job.fileName}`);
  } else if (job.status === "error") {
    showToast(`Błąd pobierania: ${job.error || "nieznany błąd"}`, true);
  }
});

api.onHistoryUpdated((history) => {
  historyItems = history;
  renderHistory();
});

(async () => {
  const state = await api.getState();
  folderPathEl.textContent = state.settings.outputDir;
  folderPathEl.title = state.settings.outputDir;
  populateQualities(state.qualities, state.settings.defaultQualityId);

  for (const job of state.jobs) jobsMap.set(job.id, job);
  historyItems = state.history;
  renderJobs();
  renderHistory();

  if (state.tools.ffmpegAvailable && state.tools.ytDlp) {
    toolBadge.textContent = "✓ FFmpeg + yt-dlp gotowe";
    toolBadge.className = "tool-badge";
  } else if (state.tools.ffmpegAvailable) {
    toolBadge.textContent = "✓ FFmpeg gotowe (dodaj yt-dlp.exe dla TikTok)";
    toolBadge.className = "tool-badge warn";
  } else {
    toolBadge.textContent = "⚠ Brak FFmpeg";
    toolBadge.className = "tool-badge warn";
  }
})();
