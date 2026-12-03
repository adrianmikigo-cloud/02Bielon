export type LinkKind = "tiktok_live" | "tiktok_video" | "tiktok_short" | "direct_stream";

export interface ParsedTikTokUrl {
  valid: boolean;
  normalizedUrl: string;
  kind?: LinkKind;
  username: string;
  videoId?: string;
  error?: string;
}

export interface QualityOption {
  id: string;
  label: string;
  height?: number;
  formatSelector: string;
}

export interface MediaProbeResult {
  url: string;
  kind: LinkKind;
  title: string;
  username: string;
  isLive: boolean;
  durationSec?: number;
  qualities: QualityOption[];
  warning?: string;
}

export type DownloadStatus =
  | "queued"
  | "analyzing"
  | "downloading"
  | "muxing"
  | "completed"
  | "cancelled"
  | "error";

export interface DownloadJobSnapshot {
  id: string;
  url: string;
  kind: LinkKind;
  username: string;
  title: string;
  qualityId: string;
  qualityLabel: string;
  status: DownloadStatus;
  progress: number;          // 0..100
  speedText: string;         // e.g. "4.2 MB/s"
  etaText: string;           // e.g. "00:18" or "LIVE"
  downloadedBytes: number;
  totalBytes: number;
  outputDir: string;
  outputPath: string;
  fileName: string;
  createdAt: string;
  finishedAt?: string;
  error?: string;
}

export interface HistoryEntry {
  id: string;
  url: string;
  kind: LinkKind;
  username: string;
  title: string;
  qualityLabel: string;
  fileName: string;
  outputPath: string;
  sizeBytes: number;
  downloadedAt: string;
}

export interface AppSettings {
  outputDir: string;
  defaultQualityId: string;
  maxConcurrent: number;
}
