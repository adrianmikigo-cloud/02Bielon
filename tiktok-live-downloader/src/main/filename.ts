import fs from "node:fs";
import path from "node:path";

export function sanitizeSegment(input: string, fallback = "tiktok"): string {
  const cleaned = (input || "")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-zA-Z0-9._-]+/g, "_")
    .replace(/^[_.-]+|[_.-]+$/g, "")
    .slice(0, 48);
  return cleaned || fallback;
}

export function formatTimestamp(date: Date = new Date()): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return [
    date.getFullYear(),
    pad(date.getMonth() + 1),
    pad(date.getDate()),
  ].join("-") + "_" + [
    pad(date.getHours()),
    pad(date.getMinutes()),
    pad(date.getSeconds()),
  ].join("-");
}

/**
 * Generates a unique MP4 target path containing username and date,
 * guaranteeing that existing files are never overwritten (_2, _3, ...).
 */
export function buildUniqueMp4Path(
  outputDir: string,
  username: string,
  kindTag: string = "live",
  date: Date = new Date()
): { outputPath: string; fileName: string } {
  fs.mkdirSync(outputDir, { recursive: true });
  const safeUser = sanitizeSegment(username, "tiktok_user");
  const safeTag = sanitizeSegment(kindTag, "live");
  const stamp = formatTimestamp(date);

  const base = `tiktok_${safeUser}_${safeTag}_${stamp}`;
  let candidateName = `${base}.mp4`;
  let candidatePath = path.join(outputDir, candidateName);
  let suffix = 2;

  while (fs.existsSync(candidatePath)) {
    candidateName = `${base}_${suffix}.mp4`;
    candidatePath = path.join(outputDir, candidateName);
    suffix += 1;
  }

  return { outputPath: candidatePath, fileName: candidateName };
}
