import { ParsedTikTokUrl } from "./types";

const TIKTOK_HOSTS = new Set([
  "tiktok.com",
  "www.tiktok.com",
  "m.tiktok.com",
  "vm.tiktok.com",
  "vt.tiktok.com",
  "live.tiktok.com",
]);

function cleanUsername(raw: string | undefined): string {
  if (!raw) return "tiktok_user";
  const cleaned = raw.replace(/^@+/, "").replace(/[^a-zA-Z0-9._-]/g, "").slice(0, 48);
  return cleaned || "tiktok_user";
}

export function parseTikTokUrl(rawInput: string): ParsedTikTokUrl {
  const trimmed = (rawInput || "").trim();
  if (!trimmed) {
    return {
      valid: false,
      normalizedUrl: "",
      username: "tiktok_user",
      error: "Wklej poprawny link do transmisji TikTok LIVE lub nagrania wideo.",
    };
  }

  let candidate = trimmed;
  if (!/^https?:\/\//i.test(candidate)) {
    candidate = "https://" + candidate;
  }

  let parsed: URL;
  try {
    parsed = new URL(candidate);
  } catch {
    return {
      valid: false,
      normalizedUrl: trimmed,
      username: "tiktok_user",
      error: "Nieprawidłowy format adresu URL. Sprawdź wklejony link.",
    };
  }

  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    return {
      valid: false,
      normalizedUrl: trimmed,
      username: "tiktok_user",
      error: "Obsługiwane są wyłącznie linki HTTP/HTTPS.",
    };
  }

  const host = parsed.hostname.toLowerCase();
  const pathname = parsed.pathname;

  // 1. Direct legal MP4 / HLS (.m3u8) stream links (also used for verified local/direct recordings)
  if (/\.(mp4|m3u8|ts|mkv|mov)(\?.*)?$/i.test(pathname)) {
    const userParam = parsed.searchParams.get("user") || parsed.searchParams.get("username");
    const baseName = pathname.split("/").filter(Boolean).pop()?.replace(/\.[^.]+$/, "");
    return {
      valid: true,
      normalizedUrl: parsed.toString(),
      kind: "direct_stream",
      username: cleanUsername(userParam || baseName || "tiktok_live"),
    };
  }

  // 2. Official TikTok domains
  if (!TIKTOK_HOSTS.has(host)) {
    return {
      valid: false,
      normalizedUrl: parsed.toString(),
      username: "tiktok_user",
      error: "To nie jest link TikTok. Wklej link z tiktok.com (LIVE lub nagranie wideo).",
    };
  }

  // Short links (vm.tiktok.com / vt.tiktok.com / tiktok.com/t/...)
  if (host === "vm.tiktok.com" || host === "vt.tiktok.com" || /^\/t\/[A-Za-z0-9_-]+/i.test(pathname)) {
    return {
      valid: true,
      normalizedUrl: parsed.toString(),
      kind: "tiktok_short",
      username: "tiktok_creator",
    };
  }

  // TikTok LIVE: https://www.tiktok.com/@lukas.bielon/live
  const liveMatch = pathname.match(/^\/@([^/]+)\/live\/?$/i);
  if (liveMatch) {
    return {
      valid: true,
      normalizedUrl: `https://www.tiktok.com/@${cleanUsername(liveMatch[1])}/live`,
      kind: "tiktok_live",
      username: cleanUsername(liveMatch[1]),
    };
  }

  // TikTok Video / Recording: https://www.tiktok.com/@user/video/7123456789
  const videoMatch = pathname.match(/^\/@([^/]+)\/(video|photo)\/(\d+)/i);
  if (videoMatch) {
    return {
      valid: true,
      normalizedUrl: `https://www.tiktok.com/@${cleanUsername(videoMatch[1])}/video/${videoMatch[3]}`,
      kind: "tiktok_video",
      username: cleanUsername(videoMatch[1]),
      videoId: videoMatch[3],
    };
  }

  // live.tiktok.com/@user or /live/...
  const altLive = pathname.match(/^\/@([^/]+)\/?$/i);
  if (host === "live.tiktok.com" && altLive) {
    return {
      valid: true,
      normalizedUrl: `https://www.tiktok.com/@${cleanUsername(altLive[1])}/live`,
      kind: "tiktok_live",
      username: cleanUsername(altLive[1]),
    };
  }

  return {
    valid: false,
    normalizedUrl: parsed.toString(),
    username: "tiktok_user",
    error: "Link TikTok musi wskazywać na transmisję LIVE (/@nazwa/live) lub konkretne nagranie (/@nazwa/video/ID).",
  };
}
