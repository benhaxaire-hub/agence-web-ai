import "server-only";
import { get, run } from "./db";
import { DEFAULT_SETTINGS, type Settings } from "./domain";

function merge<T>(base: T, over: unknown): T {
  if (!over || typeof over !== "object" || Array.isArray(base)) return (over ?? base) as T;
  const out: Record<string, unknown> = { ...(base as Record<string, unknown>) };
  for (const [k, v] of Object.entries(over as Record<string, unknown>)) {
    const b = (base as Record<string, unknown>)[k];
    out[k] = b && typeof b === "object" && !Array.isArray(b) ? merge(b, v) : v;
  }
  return out as T;
}

export async function getSettings(): Promise<Settings> {
  const row = await get<{ value: string }>("SELECT value FROM settings WHERE key='app'");
  let stored: unknown = {};
  try {
    stored = row ? JSON.parse(row.value) : {};
  } catch {
    stored = {};
  }
  return merge(DEFAULT_SETTINGS, stored);
}

export async function saveSettings(s: Settings) {
  await run(
    "INSERT INTO settings (key, value) VALUES ('app', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
    JSON.stringify(s),
  );
}

/** Suivi administratif de la micro-entreprise (cases cochées par l'utilisateur, jamais déduites). */
export interface AdminState { declaration: "monthly" | "quarterly"; checklist: Record<string, boolean> }

export async function getAdmin(): Promise<AdminState> {
  const row = await get<{ value: string }>("SELECT value FROM settings WHERE key='admin'");
  let stored: Partial<AdminState> = {};
  try {
    stored = row ? JSON.parse(row.value) : {};
  } catch {
    stored = {};
  }
  return { declaration: stored.declaration === "monthly" ? "monthly" : "quarterly", checklist: stored.checklist ?? {} };
}

export async function saveAdmin(a: AdminState) {
  await run(
    "INSERT INTO settings (key, value) VALUES ('admin', ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
    JSON.stringify(a),
  );
}
