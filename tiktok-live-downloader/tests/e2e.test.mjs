import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { parseTikTokUrl } = require("../dist/main/url-parser.js");
const { buildUniqueMp4Path } = require("../dist/main/filename.js");
const { HistoryStore } = require("../dist/main/history-store.js");
const { DownloadManager, resolveFfmpegPath } = require("../dist/main/downloader.js");

const ffmpegBin = resolveFfmpegPath();

function probeMediaStreams(mp4Path) {
  const res = spawnSync(ffmpegBin, ["-i", mp4Path], { encoding: "utf-8" });
  const out = `${res.stdout || ""}\n${res.stderr || ""}`;
  return {
    hasVideo: /Video:\s*h264/i.test(out),
    hasAudio: /Audio:\s*aac/i.test(out),
    hasDuration: /Duration:\s*00:00:0[2-4]/i.test(out),
    raw: out,
  };
}

function waitForTerminalJob(manager, jobId, onProgress) {
  return new Promise((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error(`Timeout waiting for job ${jobId}`)), 30000);
    const listener = (job) => {
      if (job.id !== jobId) return;
      if (onProgress) onProgress(job);
      if (job.status === "completed" || job.status === "cancelled" || job.status === "error") {
        clearTimeout(timer);
        manager.off("job-updated", listener);
        resolve(job);
      }
    };
    manager.on("job-updated", listener);
  });
}

test("1. URL parser: recognizes TikTok LIVE (with tracking query params), VOD, short links and rejects invalid links", () => {
  const live = parseTikTokUrl(
    "https://www.tiktok.com/@lukas.bielon/live?enter_from_merge=homepage_follow&enter_method=top_window&entrance_detail=homepage_follow"
  );
  assert.equal(live.valid, true);
  assert.equal(live.kind, "tiktok_live");
  assert.equal(live.username, "lukas.bielon");
  assert.equal(live.normalizedUrl, "https://www.tiktok.com/@lukas.bielon/live");

  const vod = parseTikTokUrl("https://www.tiktok.com/@lukas.bielon/video/7412345678901234567");
  assert.equal(vod.valid, true);
  assert.equal(vod.kind, "tiktok_video");
  assert.equal(vod.videoId, "7412345678901234567");

  const shortLink = parseTikTokUrl("https://vm.tiktok.com/ZM8xyz123/");
  assert.equal(shortLink.valid, true);
  assert.equal(shortLink.kind, "tiktok_short");

  const badDomain = parseTikTokUrl("https://example.com/not-tiktok");
  assert.equal(badDomain.valid, false);
  assert.match(badDomain.error, /TikTok/i);

  const empty = parseTikTokUrl("   ");
  assert.equal(empty.valid, false);

  const malformed = parseTikTokUrl("ht!tp://::bad url");
  assert.equal(malformed.valid, false);
});

test("2. Filename builder: includes username + date and never overwrites existing MP4", () => {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "ttdl-name-"));
  const fixedDate = new Date(2026, 11, 3, 20, 15, 30);

  const first = buildUniqueMp4Path(tmp, "lukas.bielon", "live", fixedDate);
  assert.equal(first.fileName, "tiktok_lukas.bielon_live_2026-12-03_20-15-30.mp4");
  fs.writeFileSync(first.outputPath, "dummy");

  const second = buildUniqueMp4Path(tmp, "lukas.bielon", "live", fixedDate);
  assert.equal(second.fileName, "tiktok_lukas.bielon_live_2026-12-03_20-15-30_2.mp4");
  fs.writeFileSync(second.outputPath, "dummy2");

  const third = buildUniqueMp4Path(tmp, "lukas.bielon", "live", fixedDate);
  assert.equal(third.fileName, "tiktok_lukas.bielon_live_2026-12-03_20-15-30_3.mp4");

  fs.rmSync(tmp, { recursive: true, force: true });
});

test("3. End-to-end MP4 + HLS LIVE downloads, FFmpeg video/audio check, progress, multi-queue, cancel & history", async () => {
  const workDir = fs.mkdtempSync(path.join(os.tmpdir(), "ttdl-e2e-"));
  const fixtureDir = path.join(workDir, "fixtures");
  const dataDir = path.join(workDir, "appdata");
  const outputDir = path.join(workDir, "custom_saved_mp4s");
  fs.mkdirSync(fixtureDir, { recursive: true });

  // Generate real 3-second H.264 + AAC 48kHz stereo MP4 fixture + HLS playlist via bundled FFmpeg!
  const sampleMp4 = path.join(fixtureDir, "sample.mp4");
  const genMp4 = spawnSync(ffmpegBin, [
    "-y",
    "-f", "lavfi", "-i", "testsrc=duration=3:size=640x360:rate=30",
    "-f", "lavfi", "-i", "sine=frequency=440:duration=3:sample_rate=48000",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
    "-c:a", "aac", "-ac", "2", "-b:a", "128k",
    "-movflags", "+faststart",
    sampleMp4,
  ], { encoding: "utf-8" });
  assert.equal(genMp4.status, 0, `FFmpeg fixture generation failed: ${genMp4.stderr}`);

  const hlsPlaylist = path.join(fixtureDir, "live.m3u8");
  const genHls = spawnSync(ffmpegBin, [
    "-y", "-i", sampleMp4, "-c", "copy",
    "-hls_time", "1", "-hls_list_size", "0",
    "-hls_segment_filename", path.join(fixtureDir, "seg_%03d.ts"),
    hlsPlaylist,
  ], { encoding: "utf-8" });
  assert.equal(genHls.status, 0, `FFmpeg HLS fixture generation failed: ${genHls.stderr}`);

  // Local HTTP test server (normal MP4, HLS LIVE stream, and throttled slow stream for cancel test)
  const sampleBuf = fs.readFileSync(sampleMp4);
  let liveSeq = 0;
  const server = http.createServer((req, res) => {
    const reqPath = new URL(req.url, "http://127.0.0.1").pathname;
    if (reqPath === "/slow.mp4") {
      res.writeHead(200, { "Content-Type": "video/mp4", "Content-Length": String(sampleBuf.length * 10) });
      let sent = 0;
      const iv = setInterval(() => {
        if (res.writableEnded || res.destroyed) {
          clearInterval(iv);
          return;
        }
        res.write(sampleBuf.subarray(0, 4096));
        sent += 4096;
        if (sent >= sampleBuf.length * 10) {
          clearInterval(iv);
          res.end();
        }
      }, 150);
      req.on("close", () => clearInterval(iv));
      return;
    }

    if (reqPath === "/ongoing-live.m3u8") {
      // Real sliding-window LIVE HLS playlist advancing media sequence on each poll
      const s = liveSeq++;
      const body = [
        "#EXTM3U",
        "#EXT-X-VERSION:3",
        "#EXT-X-TARGETDURATION:1",
        `#EXT-X-MEDIA-SEQUENCE:${s}`,
        "#EXTINF:1.000,",
        `seg_00${s % 3}.ts`,
        "#EXTINF:1.000,",
        `seg_00${(s + 1) % 3}.ts`,
        "#EXTINF:1.000,",
        `seg_00${(s + 2) % 3}.ts`,
        "",
      ].join("\n");
      res.writeHead(200, { "Content-Type": "application/vnd.apple.mpegurl", "Content-Length": String(Buffer.byteLength(body)) });
      res.end(body);
      return;
    }

    const filePath = path.join(fixtureDir, path.basename(reqPath));
    if (fs.existsSync(filePath)) {
      const buf = fs.readFileSync(filePath);
      res.writeHead(200, { "Content-Length": String(buf.length) });
      res.end(buf);
    } else {
      res.writeHead(404);
      res.end("Not Found");
    }
  });

  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const port = server.address().port;

  try {
    const store = new HistoryStore(dataDir, outputDir);
    const manager = new DownloadManager({ store, ffmpegPath: ffmpegBin });
    assert.equal(manager.getToolStatus().ffmpegAvailable, true);

    // A) Bad link rejection
    assert.throws(() => manager.enqueueDownload({ url: "https://not-a-valid-site.example/xyz" }), /TikTok/i);

    // B) Single MP4 download with progress, speed, ETA & FFmpeg verification
    const progressEvents = [];
    const job1 = manager.enqueueDownload({
      url: `http://127.0.0.1:${port}/sample.mp4?user=lukas.bielon`,
      outputDir,
    });
    const done1 = await waitForTerminalJob(manager, job1.id, (j) => progressEvents.push(j));
    assert.equal(done1.status, "completed", `Job 1 failed: ${done1.error}`);
    assert.equal(done1.progress, 100);
    assert.ok(done1.outputPath.startsWith(outputDir), "Saved inside chosen custom folder");
    assert.ok(done1.fileName.includes("lukas.bielon"), "Filename contains username");
    assert.ok(progressEvents.some((p) => p.status === "downloading" || p.status === "muxing"));

    const media1 = probeMediaStreams(done1.outputPath);
    assert.equal(media1.hasVideo, true, "Output MP4 has valid H.264 video stream");
    assert.equal(media1.hasAudio, true, "Output MP4 has valid AAC audio stream");
    assert.equal(media1.hasDuration, true, "Output MP4 preserves duration");

    // C) HLS LIVE stream capture -> valid MP4
    const jobHls = manager.enqueueDownload({
      url: `http://127.0.0.1:${port}/live.m3u8?user=bielon_live`,
      outputDir,
    });
    const doneHls = await waitForTerminalJob(manager, jobHls.id);
    assert.equal(doneHls.status, "completed", `HLS job failed: ${doneHls.error}`);
    const mediaHls = probeMediaStreams(doneHls.outputPath);
    assert.equal(mediaHls.hasVideo, true, "HLS MP4 has valid H.264 video");
    assert.equal(mediaHls.hasAudio, true, "HLS MP4 has valid AAC audio");

    // D) Multi-download concurrency (3 simultaneous jobs)
    const multiJobs = [1, 2, 3].map((n) =>
      manager.enqueueDownload({
        url: `http://127.0.0.1:${port}/sample.mp4?user=creator_${n}`,
        outputDir,
      })
    );
    const multiDone = await Promise.all(multiJobs.map((j) => waitForTerminalJob(manager, j.id)));
    for (const d of multiDone) {
      assert.equal(d.status, "completed", `Multi job failed: ${d.error}`);
      assert.equal(fs.existsSync(d.outputPath), true);
    }

    // E) Cancellation of active slow download + partial file cleanup
    const slowJob = manager.enqueueDownload({
      url: `http://127.0.0.1:${port}/slow.mp4?user=cancel_test`,
      outputDir,
    });
    const slowDonePromise = waitForTerminalJob(manager, slowJob.id);
    await new Promise((r) => setTimeout(r, 350));
    const cancelled = manager.cancelDownload(slowJob.id);
    assert.equal(cancelled, true);
    const slowResult = await slowDonePromise;
    assert.equal(slowResult.status, "cancelled");
    assert.equal(fs.existsSync(slowJob.outputPath), false, "Cancelled download leaves no partial MP4");

    // E2) Graceful LIVE Stop & Save MP4 (FFmpeg stdin 'q\n' -> playable MP4 + history entry!)
    const liveStopJob = manager.enqueueDownload({
      url: `http://127.0.0.1:${port}/ongoing-live.m3u8?user=lukas.bielon`,
      outputDir,
    });
    const liveStopDonePromise = waitForTerminalJob(manager, liveStopJob.id);
    await new Promise((r) => setTimeout(r, 900));
    const stopOk = manager.stopAndSave(liveStopJob.id);
    assert.equal(stopOk, true, "stopAndSave accepted on active LIVE recording");
    const liveStopRes = await liveStopDonePromise;
    assert.equal(liveStopRes.status, "completed", `LIVE Stop & Save failed: ${liveStopRes.error}`);
    const mediaLiveStop = probeMediaStreams(liveStopRes.outputPath);
    assert.equal(mediaLiveStop.hasVideo, true, "Stopped LIVE MP4 has valid H.264 video");
    assert.equal(mediaLiveStop.hasAudio, true, "Stopped LIVE MP4 has valid AAC audio");

    // F) Persistent History Store check
    const persisted = new HistoryStore(dataDir, outputDir).getHistory();
    assert.equal(persisted.length, 6, "History contains all 6 completed MP4 downloads");
  } finally {
    server.close();
    fs.rmSync(workDir, { recursive: true, force: true });
  }
});
