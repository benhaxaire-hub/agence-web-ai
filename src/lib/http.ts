import "server-only";
import { get, run } from "./db";
import { netTimeout } from "./env";

export const USER_AGENT = "AgenceWebAI/1.0 (prospection B2B locale; audit ponctuel de page d'accueil)";

/**
 * fetch JSON/texte avec cache SQLite (évite de rappeler une source pour la même requête)
 * et délai maximal. ttlHours = 0 désactive le cache.
 */
export async function cachedFetch(
  url: string,
  opts: { ttlHours?: number; init?: RequestInit; timeoutMs?: number } = {},
): Promise<string> {
  const ttl = opts.ttlHours ?? 24;
  const key = opts.init?.body ? `${url}#${String(opts.init.body)}` : url;
  if (ttl > 0) {
    const hit = await get<{ body: string }>(
      "SELECT body FROM http_cache WHERE url=? AND fetched_at > datetime('now', ?)",
      key,
      `-${ttl} hours`,
    );
    if (hit) return hit.body;
  }
  const res = await fetch(url, {
    ...opts.init,
    headers: { "User-Agent": USER_AGENT, ...(opts.init?.headers ?? {}) },
    signal: AbortSignal.timeout(netTimeout(opts.timeoutMs ?? 20000)),
  });
  if (!res.ok) throw new Error(`HTTP ${res.status} sur ${new URL(url).host}`);
  const body = await res.text();
  if (ttl > 0) {
    await run(
      "INSERT INTO http_cache (url, body, fetched_at) VALUES (?,?,datetime('now')) ON CONFLICT(url) DO UPDATE SET body=excluded.body, fetched_at=excluded.fetched_at",
      key,
      body,
    );
  }
  return body;
}

export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
