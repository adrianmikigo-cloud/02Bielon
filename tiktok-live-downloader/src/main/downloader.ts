import { ChildProcess, spawn, spawnSync } from "node:child_process";
import crypto from "node:crypto";
import { EventEmitter } from "node:events";
import fs from "node:fs";
import http from "node:http";
import https from "node:https";
import path from "node:path";

import { buildUniqueMp4Path } from "./filename";
import { HistoryStore } from "./history-store";
import {
  DownloadJobSnapshot,
  MediaProbeResult,
  QualityOption,
} from "./types";
import { parseTikTokUrl } from "./url-parser";

export const DEFAULT_QUALITIES: QualityOption[] = [
  { id: "best", label: "Najlepsza (Oryginał MP4)", formatSelector: "bv*+ba/b" },
  { id: "1080p", label: "1080p Full HD", height: 1080, formatSelector: "bv*[height<=1080]+ba/b[height<=1080]/best" },
  { id: "720p", label: "720p HD", height: 720, formatSelector: "bv*[height<=720]+ba/b[height<=720]/best" },
  { id: "480p", label: "480p SD", height: 480, formatSelector: "bv*[height<=480]+ba/b[height<=480]/best" },
];

export function formatSpeed(bytesPerSec: number): string {
  if (!Number.isFinite(bytesPerSec) || bytesPerSec <= 0) return "0 KB/s";
  if (bytesPerSec >= 1024 * 1024) {
    return `${(bytesPerSec / (1024 * 1024)).toFixed(2)} MB/s`;
  }
  return `${Math.round(bytesPerSec / 1024)} KB/s`;
}

export function formatEta(seconds: number): string {
  if (!Number.isFinite(seconds) || seconds < 0) return "--:--";
  const s = Math.round(seconds);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  const pad = (n: number) => String(n).padStart(2, "0");
  return h > 0 ? `${pad(h)}:${pad(m)}:${pad(rem)}` : `${pad(m)}:${pad(rem)}`;
}

export function resolveFfmpegPath(explicitPath?: string): string {
  if (explicitPath && fs.existsSync(explicitPath)) return explicitPath;
  if (process.env.FFMPEG_PATH && fs.existsSync(process.env.FFMPEG_PATH)) {
    return process.env.FFMPEG_PATH;
  }
  try {
    // eslint-disable-next-line @typescript-eslint/no-var-requires
    const bundled = require("ffmpeg-static") as string | null;
    if (bundled) {
      const unpacked = bundled.replace("app.asar", "app.asar.unpacked");
      if (fs.existsSync(unpacked)) return unpacked;
      if (fs.existsSync(bundled)) return bundled;
    }
  } catch {
    // Fallback to PATH
  }
  return process.platform === "win32" ? "ffmpeg.exe" : "ffmpeg";
}

export function resolveYtDlpPath(resourcesDir?: string): string | null {
  const exe = process.platform === "win32" ? "yt-dlp.exe" : "yt-dlp";
  const candidates: string[] = [];
  if (resourcesDir) {
    candidates.push(path.join(resourcesDir, "bin", exe));
    candidates.push(path.join(resourcesDir, exe));
  }
  candidates.push(path.join(process.cwd(), "resources", exe));
  for (const c of candidates) {
    if (fs.existsSync(c)) return c;
  }
  const check = spawnSync(exe, ["--version"], { encoding: "utf-8", timeout: 4000 });
  if (check.status === 0) return exe;
  return null;
}

interface ActiveControl {
  cancelled: boolean;
  stopAndSaveRequested: boolean;
  child?: ChildProcess;
  abortController?: AbortController;
  tempFiles: string[];
}

export interface DownloaderOptions {
  store: HistoryStore;
  ffmpegPath?: string;
  resourcesDir?: string;
}

export class DownloadManager extends EventEmitter {
  private readonly store: HistoryStore;
  private readonly ffmpegPath: string;
  private readonly resourcesDir?: string;
  private readonly jobs = new Map<string, DownloadJobSnapshot>();
  private readonly controls = new Map<string, ActiveControl>();
  private readonly queue: string[] = [];
  private activeCount = 0;

  constructor(opts: DownloaderOptions) {
    super();
    this.store = opts.store;
    this.ffmpegPath = resolveFfmpegPath(opts.ffmpegPath);
    this.resourcesDir = opts.resourcesDir;
  }

  getToolStatus(): { ffmpeg: string; ffmpegAvailable: boolean; ytDlp: string | null } {
    const ffCheck = spawnSync(this.ffmpegPath, ["-version"], { encoding: "utf-8", timeout: 4000 });
    return {
      ffmpeg: this.ffmpegPath,
      ffmpegAvailable: ffCheck.status === 0,
      ytDlp: resolveYtDlpPath(this.resourcesDir),
    };
  }

  getJobs(): DownloadJobSnapshot[] {
    return Array.from(this.jobs.values()).sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  }

  private emitUpdate(job: DownloadJobSnapshot): void {
    this.emit("job-updated", { ...job });
  }

  /**
   * Automatically analyzes a TikTok LIVE, TikTok VOD, or direct stream link
   * and returns available qualities & title (strictly public access, no bypass).
   */
  async probeUrl(rawUrl: string): Promise<MediaProbeResult> {
    const parsed = parseTikTokUrl(rawUrl);
    if (!parsed.valid || !parsed.kind) {
      throw new Error(parsed.error || "Nieprawidłowy link TikTok.");
    }

    if (parsed.kind === "direct_stream") {
      const isHls = /\.m3u8(\?.*)?$/i.test(parsed.normalizedUrl);
      return {
        url: parsed.normalizedUrl,
        kind: parsed.kind,
        title: isHls ? `Transmisja HLS (${parsed.username})` : `Nagranie MP4 (${parsed.username})`,
        username: parsed.username,
        isLive: isHls,
        qualities: DEFAULT_QUALITIES,
      };
    }

    const ytDlp = resolveYtDlpPath(this.resourcesDir);
    if (!ytDlp) {
      return {
        url: parsed.normalizedUrl,
        kind: parsed.kind,
        title: parsed.kind === "tiktok_live" ? `TikTok LIVE @${parsed.username}` : `Nagranie TikTok @${parsed.username}`,
        username: parsed.username,
        isLive: parsed.kind === "tiktok_live",
        qualities: DEFAULT_QUALITIES,
        warning: "Nie znaleziono yt-dlp — użyto domyślnego profilu jakości (Oryginał MP4).",
      };
    }

    return new Promise((resolve) => {
      const args = ["--dump-single-json", "--no-playlist", "--no-warnings", parsed.normalizedUrl];
      const proc = spawn(ytDlp, args, { windowsHide: true });
      let stdout = "";
      let stderr = "";
      const timer = setTimeout(() => {
        try { proc.kill(); } catch { /* ignore */ }
      }, 25000);

      proc.stdout.on("data", (d) => { stdout += d.toString(); });
      proc.stderr.on("data", (d) => { stderr += d.toString(); });

      proc.on("close", (code) => {
        clearTimeout(timer);
        if (code !== 0 || !stdout.trim()) {
          const msg = stderr.trim().split("\n").pop() || "Materiał może być offline lub wymagać logowania.";
          resolve({
            url: parsed.normalizedUrl,
            kind: parsed.kind!,
            title: parsed.kind === "tiktok_live" ? `TikTok LIVE @${parsed.username}` : `Nagranie TikTok @${parsed.username}`,
            username: parsed.username,
            isLive: parsed.kind === "tiktok_live",
            qualities: DEFAULT_QUALITIES,
            warning: msg,
          });
          return;
        }

        try {
          const info = JSON.parse(stdout);
          const heights = new Set<number>();
          if (Array.isArray(info.formats)) {
            for (const f of info.formats) {
              if (typeof f.height === "number" && f.height >= 240) {
                heights.add(f.height);
              }
            }
          }
          const dynamicQualities: QualityOption[] = [DEFAULT_QUALITIES[0]];
          for (const h of Array.from(heights).sort((a, b) => b - a)) {
            dynamicQualities.push({
              id: `${h}p`,
              label: `${h}p${h >= 1080 ? " Full HD" : h >= 720 ? " HD" : ""}`,
              height: h,
              formatSelector: `bv*[height<=${h}]+ba/b[height<=${h}]/best`,
            });
          }

          resolve({
            url: parsed.normalizedUrl,
            kind: parsed.kind!,
            title: String(info.title || info.fulltitle || `TikTok @${parsed.username}`).slice(0, 120),
            username: String(info.uploader || info.channel || parsed.username),
            isLive: Boolean(info.is_live || parsed.kind === "tiktok_live"),
            durationSec: typeof info.duration === "number" ? info.duration : undefined,
            qualities: dynamicQualities.length > 1 ? dynamicQualities : DEFAULT_QUALITIES,
          });
        } catch {
          resolve({
            url: parsed.normalizedUrl,
            kind: parsed.kind!,
            title: `TikTok @${parsed.username}`,
            username: parsed.username,
            isLive: parsed.kind === "tiktok_live",
            qualities: DEFAULT_QUALITIES,
          });
        }
      });
    });
  }

  enqueueDownload(params: {
    url: string;
    qualityId?: string;
    outputDir?: string;
    title?: string;
    username?: string;
  }): DownloadJobSnapshot {
    const parsed = parseTikTokUrl(params.url);
    if (!parsed.valid || !parsed.kind) {
      throw new Error(parsed.error || "Nieprawidłowy link TikTok.");
    }

    const settings = this.store.getSettings();
    const targetDir = params.outputDir || settings.outputDir;
    const qualityId = params.qualityId || settings.defaultQualityId || "best";
    const preset = DEFAULT_QUALITIES.find((q) => q.id === qualityId) || {
      id: qualityId,
      label: qualityId,
      formatSelector: qualityId.endsWith("p")
        ? `bv*[height<=${parseInt(qualityId, 10)}]+ba/b[height<=${parseInt(qualityId, 10)}]/best`
        : "bv*+ba/b",
    };

    const finalUser = params.username || parsed.username;
    const kindTag = parsed.kind === "tiktok_live" ? "live" : parsed.kind === "direct_stream" ? "stream" : "video";
    const { outputPath, fileName } = buildUniqueMp4Path(targetDir, finalUser, kindTag);

    const id = crypto.randomUUID();
    const job: DownloadJobSnapshot = {
      id,
      url: parsed.normalizedUrl,
      kind: parsed.kind,
      username: finalUser,
      title: params.title || (parsed.kind === "tiktok_live" ? `TikTok LIVE @${finalUser}` : `TikTok @${finalUser}`),
      qualityId: preset.id,
      qualityLabel: preset.label,
      status: "queued",
      progress: 0,
      speedText: "—",
      etaText: "--:--",
      downloadedBytes: 0,
      totalBytes: 0,
      outputDir: targetDir,
      outputPath,
      fileName,
      createdAt: new Date().toISOString(),
    };

    this.jobs.set(id, job);
    this.controls.set(id, { cancelled: false, stopAndSaveRequested: false, tempFiles: [] });
    this.queue.push(id);
    this.emitUpdate(job);
    this.pumpQueue();
    return { ...job };
  }

  /**
   * Gracefully stops an ongoing LIVE recording (FFmpeg stdin 'q\n') and
   * finalizes the MP4 file cleanly so everything recorded so far is kept!
   */
  stopAndSave(id: string): boolean {
    const job = this.jobs.get(id);
    const ctrl = this.controls.get(id);
    if (!job || !ctrl) return false;
    if (job.status !== "downloading" && job.status !== "analyzing") return false;

    ctrl.stopAndSaveRequested = true;
    job.status = "muxing";
    job.speedText = "Zapisywanie LIVE MP4…";
    job.etaText = "00:01";
    this.emitUpdate(job);

    if (ctrl.child) {
      try {
        if (ctrl.child.stdin && !ctrl.child.stdin.destroyed) {
          ctrl.child.stdin.write("q\n");
        }
      } catch {
        // fallback below
      }
      setTimeout(() => {
        if (ctrl.child && !ctrl.child.killed && ctrl.child.exitCode === null) {
          try {
            ctrl.child.kill("SIGTERM");
          } catch {
            // ignore
          }
        }
      }, 2500);
    }
    return true;
  }

  cancelDownload(id: string): boolean {
    const job = this.jobs.get(id);
    const ctrl = this.controls.get(id);
    if (!job || !ctrl) return false;
    if (job.status === "completed" || job.status === "cancelled" || job.status === "error") {
      return false;
    }

    ctrl.cancelled = true;
    const qIdx = this.queue.indexOf(id);
    if (qIdx >= 0) this.queue.splice(qIdx, 1);

    if (ctrl.abortController) {
      ctrl.abortController.abort();
    }
    if (ctrl.child && ctrl.child.pid) {
      this.killProcessTree(ctrl.child);
    }

    this.cleanupTempFiles(ctrl, job.outputPath);
    job.status = "cancelled";
    job.speedText = "Anulowano";
    job.etaText = "--:--";
    job.finishedAt = new Date().toISOString();
    this.emitUpdate(job);
    return true;
  }

  private killProcessTree(child: ChildProcess): void {
    try {
      if (process.platform === "win32" && child.pid) {
        spawnSync("taskkill", ["/pid", String(child.pid), "/T", "/F"], { windowsHide: true });
      } else {
        child.kill("SIGTERM");
        setTimeout(() => {
          try { child.kill("SIGKILL"); } catch { /* ignore */ }
        }, 1200);
      }
    } catch {
      // ignore
    }
  }

  private cleanupTempFiles(ctrl: ActiveControl, outputPath: string): void {
    for (const f of [...ctrl.tempFiles, outputPath, `${outputPath}.part`]) {
      try {
        if (fs.existsSync(f)) fs.unlinkSync(f);
      } catch {
        // ignore
      }
    }
  }

  private pumpQueue(): void {
    const maxConcurrent = Math.max(1, this.store.getSettings().maxConcurrent || 3);
    while (this.activeCount < maxConcurrent && this.queue.length > 0) {
      const nextId = this.queue.shift()!;
      const job = this.jobs.get(nextId);
      const ctrl = this.controls.get(nextId);
      if (!job || !ctrl || ctrl.cancelled) continue;

      this.activeCount += 1;
      this.runJob(job, ctrl)
        .catch((err) => {
          if (!ctrl.cancelled) {
            job.status = "error";
            job.error = err instanceof Error ? err.message : String(err);
            job.speedText = "Błąd";
            job.etaText = "--:--";
            job.finishedAt = new Date().toISOString();
            this.emitUpdate(job);
          }
        })
        .finally(() => {
          this.activeCount = Math.max(0, this.activeCount - 1);
          this.pumpQueue();
        });
    }
  }

  private async runJob(job: DownloadJobSnapshot, ctrl: ActiveControl): Promise<void> {
    fs.mkdirSync(job.outputDir, { recursive: true });
    job.status = "analyzing";
    this.emitUpdate(job);

    if (job.kind === "direct_stream") {
      if (/\.m3u8(\?.*)?$/i.test(job.url)) {
        await this.downloadViaFfmpegHls(job, ctrl);
      } else {
        await this.downloadDirectHttpAndRemux(job, ctrl);
      }
    } else if (job.kind === "tiktok_live") {
      await this.recordTikTokLive(job, ctrl);
    } else {
      await this.downloadViaYtDlp(job, ctrl);
    }

    if (ctrl.cancelled) return;

    if (!fs.existsSync(job.outputPath)) {
      throw new Error("Nie utworzono finalnego pliku MP4.");
    }
    const stat = fs.statSync(job.outputPath);
    if (stat.size <= 0) {
      throw new Error("Zapisany plik MP4 jest pusty.");
    }

    job.status = "completed";
    job.progress = 100;
    job.downloadedBytes = stat.size;
    job.totalBytes = stat.size;
    job.speedText = "Gotowe";
    job.etaText = "00:00";
    job.finishedAt = new Date().toISOString();
    this.emitUpdate(job);

    this.store.addHistory({
      id: job.id,
      url: job.url,
      kind: job.kind,
      username: job.username,
      title: job.title,
      qualityLabel: job.qualityLabel,
      fileName: job.fileName,
      outputPath: job.outputPath,
      sizeBytes: stat.size,
      downloadedAt: job.finishedAt,
    });
    this.emit("history-updated", this.store.getHistory());
  }

  private async downloadDirectHttpAndRemux(job: DownloadJobSnapshot, ctrl: ActiveControl): Promise<void> {
    const rawTmp = `${job.outputPath}.raw.part`;
    ctrl.tempFiles.push(rawTmp);
    const ac = new AbortController();
    ctrl.abortController = ac;

    await new Promise<void>((resolve, reject) => {
      const client = job.url.startsWith("https:") ? https : http;
      const req = client.get(job.url, { signal: ac.signal }, (res) => {
        if (res.statusCode && res.statusCode >= 400) {
          reject(new Error(`Serwer zwrócił błąd HTTP ${res.statusCode}.`));
          return;
        }
        const total = parseInt(res.headers["content-length"] || "0", 10) || 0;
        job.totalBytes = total;
        job.status = "downloading";
        this.emitUpdate(job);

        const outStream = fs.createWriteStream(rawTmp);
        let received = 0;
        const startMs = Date.now();
        let lastEmit = 0;

        res.on("data", (chunk: Buffer) => {
          if (ctrl.cancelled) {
            req.destroy();
            outStream.destroy();
            return;
          }
          received += chunk.length;
          const now = Date.now();
          if (now - lastEmit >= 120 || (total > 0 && received >= total)) {
            const elapsedSec = Math.max(0.05, (now - startMs) / 1000);
            const bps = received / elapsedSec;
            job.downloadedBytes = received;
            job.progress = total > 0 ? Math.min(92, Math.round((received / total) * 92)) : 50;
            job.speedText = formatSpeed(bps);
            job.etaText = total > 0 ? formatEta((total - received) / Math.max(1, bps)) : "--:--";
            this.emitUpdate(job);
            lastEmit = now;
          }
        });

        res.pipe(outStream);
        outStream.on("finish", () => resolve());
        outStream.on("error", (err) => reject(err));
        res.on("error", (err) => reject(err));
      });

      req.on("error", (err) => {
        if (ctrl.cancelled) resolve();
        else reject(err);
      });
    });

    if (ctrl.cancelled) return;

    // Remux via FFmpeg preserving original video & audio streams (+faststart MP4!)
    job.status = "muxing";
    job.progress = 95;
    job.speedText = "FFmpeg MP4…";
    job.etaText = "00:01";
    this.emitUpdate(job);

    await this.runFfmpegRemux(rawTmp, job.outputPath, ctrl);
    try {
      if (fs.existsSync(rawTmp)) fs.unlinkSync(rawTmp);
    } catch {
      // ignore
    }
  }

  private runFfmpegRemux(inputPath: string, outputPath: string, ctrl: ActiveControl): Promise<void> {
    return new Promise((resolve, reject) => {
      const args = [
        "-y",
        "-i", inputPath,
        "-c", "copy",
        "-movflags", "+faststart",
        outputPath,
      ];
      const proc = spawn(this.ffmpegPath, args, { windowsHide: true });
      ctrl.child = proc;
      let errBuf = "";
      proc.stderr.on("data", (d) => { errBuf += d.toString(); });
      proc.on("error", (err) => reject(new Error(`Nie udało się uruchomić FFmpeg: ${err.message}`)));
      proc.on("close", (code) => {
        ctrl.child = undefined;
        if (ctrl.cancelled) {
          resolve();
        } else if (code === 0) {
          resolve();
        } else {
          reject(new Error(`FFmpeg zakończył się błędem (kod ${code}): ${errBuf.slice(-300)}`));
        }
      });
    });
  }

  private downloadViaFfmpegHls(job: DownloadJobSnapshot, ctrl: ActiveControl, streamUrl?: string): Promise<void> {
    return new Promise((resolve, reject) => {
      job.status = "downloading";
      job.etaText = "LIVE 00:00:00";
      this.emitUpdate(job);

      const inputUrl = streamUrl || job.url;
      const isHttp = /^https?:\/\//i.test(inputUrl);
      const args = [
        "-y",
        "-stdin",
        ...(isHttp ? ["-reconnect", "1", "-reconnect_streamed", "1", "-reconnect_delay_max", "5", "-rw_timeout", "5000000"] : []),
        "-i", inputUrl,
        "-c", "copy",
        ...(/\.m3u8(\?.*)?$/i.test(inputUrl) ? ["-bsf:a", "aac_adtstoasc"] : []),
        "-movflags", "+faststart",
        job.outputPath,
      ];
      const proc = spawn(this.ffmpegPath, args, { windowsHide: true, stdio: ["pipe", "pipe", "pipe"] });
      ctrl.child = proc;
      const startMs = Date.now();
      let errBuf = "";

      proc.stderr.on("data", (chunk) => {
        const line = chunk.toString();
        errBuf += line;
        const sizeMatch = line.match(/size=\s*(\d+)\s*k?i?B/i);
        const timeMatch = line.match(/time=(\d{2}:\d{2}:\d{2})/);
        if (sizeMatch || timeMatch) {
          const kb = sizeMatch ? parseInt(sizeMatch[1], 10) : 0;
          const bytes = kb * 1024;
          const elapsed = Math.max(0.1, (Date.now() - startMs) / 1000);
          job.downloadedBytes = Math.max(job.downloadedBytes, bytes);
          job.speedText = formatSpeed(job.downloadedBytes / elapsed);
          if (timeMatch) {
            job.etaText = `LIVE ${timeMatch[1]}`;
          }
          job.progress = Math.min(95, Math.max(job.progress + 3, 25));
          this.emitUpdate(job);
        }
      });

      proc.on("error", (err) => reject(new Error(`Błąd FFmpeg LIVE/HLS: ${err.message}`)));
      proc.on("close", (code) => {
        ctrl.child = undefined;
        if (ctrl.cancelled) resolve();
        else if (code === 0 || (ctrl.stopAndSaveRequested && fs.existsSync(job.outputPath) && fs.statSync(job.outputPath).size > 0)) {
          resolve();
        } else {
          reject(new Error(`FFmpeg LIVE/HLS zakończył się błędem (${code}): ${errBuf.slice(-300)}`));
        }
      });
    });
  }

  /**
   * Records a live public TikTok LIVE broadcast:
   * 1) Resolves the public stream URL legally via yt-dlp -g
   * 2) Captures directly via FFmpeg (-c copy -movflags +faststart) so the user can
   *    click "Zatrzymaj i zapisz MP4" at any moment without corrupting the MP4 file.
   */
  private async recordTikTokLive(job: DownloadJobSnapshot, ctrl: ActiveControl): Promise<void> {
    const ytDlp = resolveYtDlpPath(this.resourcesDir);
    if (!ytDlp) {
      throw new Error(
        "Brak narzędzia yt-dlp w pakiecie lub PATH. Zainstaluj oficjalną paczkę Windows lub dodaj yt-dlp.exe do folderu resources/."
      );
    }

    const preset = DEFAULT_QUALITIES.find((q) => q.id === job.qualityId);
    const fmt = preset ? preset.formatSelector : "best";

    const resolvedUrl = await new Promise<string | null>((resolve, reject) => {
      const proc = spawn(ytDlp, ["--no-warnings", "--no-playlist", "-g", "-f", fmt, job.url], {
        windowsHide: true,
      });
      ctrl.child = proc;
      let out = "";
      let err = "";
      proc.stdout.on("data", (d) => { out += d.toString(); });
      proc.stderr.on("data", (d) => { err += d.toString(); });
      proc.on("error", (e) => reject(new Error(`Nie udało się uruchomić yt-dlp: ${e.message}`)));
      proc.on("close", (code) => {
        ctrl.child = undefined;
        if (ctrl.cancelled) {
          resolve(null);
          return;
        }
        const firstUrl = out.trim().split(/\r?\n/).find((l) => /^https?:\/\//i.test(l.trim()));
        if (code === 0 && firstUrl) {
          resolve(firstUrl.trim());
          return;
        }
        const lowerErr = err.toLowerCase();
        if (
          lowerErr.includes("not currently live") ||
          lowerErr.includes("offline") ||
          lowerErr.includes("live has ended") ||
          lowerErr.includes("user is not live") ||
          lowerErr.includes("room is not live")
        ) {
          reject(new Error(`Transmisja LIVE @${job.username} jest obecnie offline lub zakończona.`));
          return;
        }
        // Fallback to standard yt-dlp capture if direct stream URL wasn't returned
        resolve(null);
      });
    });

    if (ctrl.cancelled) return;
    if (resolvedUrl) {
      await this.downloadViaFfmpegHls(job, ctrl, resolvedUrl);
    } else {
      await this.downloadViaYtDlp(job, ctrl);
    }
  }

  private downloadViaYtDlp(job: DownloadJobSnapshot, ctrl: ActiveControl): Promise<void> {
    const ytDlp = resolveYtDlpPath(this.resourcesDir);
    if (!ytDlp) {
      throw new Error(
        "Brak narzędzia yt-dlp w pakiecie lub PATH. Zainstaluj oficjalną paczkę Windows lub dodaj yt-dlp.exe do folderu resources/."
      );
    }

    const preset = DEFAULT_QUALITIES.find((q) => q.id === job.qualityId);
    const fmt = preset
      ? preset.formatSelector
      : job.qualityId.endsWith("p")
        ? `bv*[height<=${parseInt(job.qualityId, 10)}]+ba/b[height<=${parseInt(job.qualityId, 10)}]/best`
        : "bv*+ba/b";

    const args = [
      "--no-playlist",
      "--newline",
      "--progress",
      "-f", fmt,
      "--merge-output-format", "mp4",
      "--remux-video", "mp4",
      "--ffmpeg-location", this.ffmpegPath,
      "-o", job.outputPath,
      job.url,
    ];

    return new Promise((resolve, reject) => {
      job.status = "downloading";
      this.emitUpdate(job);

      const proc = spawn(ytDlp, args, { windowsHide: true });
      ctrl.child = proc;
      let errBuf = "";

      const handleLine = (line: string) => {
        // [download]  42.3% of 28.45MiB at  3.12MiB/s ETA 00:05
        const m = line.match(/\[download\]\s+(\d+(?:\.\d+)?)%\s+of\s+~?([^\s]+)\s+at\s+([^\s]+)\s+ETA\s+([^\s]+)/i);
        if (m) {
          job.progress = Math.min(98, Math.round(parseFloat(m[1])));
          job.speedText = m[3];
          job.etaText = m[4];
          this.emitUpdate(job);
          return;
        }
        // Live HLS progress: [download] 12.50MiB at 1.80MiB/s
        const liveM = line.match(/\[download\]\s+([\d.]+\w+)\s+at\s+([^\s]+)/i);
        if (liveM) {
          job.speedText = liveM[2];
          job.etaText = "LIVE";
          job.progress = Math.min(95, job.progress + 3);
          this.emitUpdate(job);
          return;
        }
        if (/\[Merger\]|\[VideoRemuxer\]/i.test(line)) {
          job.status = "muxing";
          job.progress = 98;
          job.speedText = "Scalanie MP4…";
          job.etaText = "00:01";
          this.emitUpdate(job);
        }
      };

      proc.stdout.on("data", (d) => {
        for (const line of d.toString().split(/\r?\n/)) handleLine(line);
      });
      proc.stderr.on("data", (d) => {
        const txt = d.toString();
        errBuf += txt;
        for (const line of txt.split(/\r?\n/)) handleLine(line);
      });

      proc.on("error", (err) => reject(new Error(`Nie udało się uruchomić yt-dlp: ${err.message}`)));
      proc.on("close", (code) => {
        ctrl.child = undefined;
        if (ctrl.cancelled) resolve();
        else if (code === 0) resolve();
        else {
          const reason = errBuf.trim().split("\n").filter(Boolean).pop() || `Kod wyjścia ${code}`;
          reject(new Error(`Nie udało się pobrać nagrania: ${reason}`));
        }
      });
    });
  }
}
