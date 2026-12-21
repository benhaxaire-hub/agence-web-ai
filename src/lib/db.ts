import "server-only";
import type { Client, InValue } from "@libsql/client";
import fs from "node:fs";
import path from "node:path";
import { finiteArgs } from "./sanitize";

/**
 * Base SQLite via libSQL :
 *  - local : fichier (défaut ./data/agence.db) — aucun service ;
 *  - production gratuite : Turso (DATABASE_URL=libsql://…, DATABASE_AUTH_TOKEN=…).
 * Même SQL dans les deux cas.
 */
function dbUrl() {
  if (process.env.DATABASE_URL) return process.env.DATABASE_URL;
  const file = process.env.DATABASE_PATH || path.join(process.cwd(), "data", "agence.db");
  fs.mkdirSync(path.dirname(file), { recursive: true });
  return `file:${file}`;
}

const SCHEMA = `
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS prospects (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  dedupe_key TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  trade TEXT,
  siren TEXT, siret TEXT, naf TEXT, legal_form TEXT, created_on TEXT, staff_band TEXT,
  address TEXT, postcode TEXT, city TEXT, lat REAL, lon REAL,
  phone TEXT, email TEXT, website TEXT,
  sources TEXT NOT NULL DEFAULT '[]',
  web_status TEXT NOT NULL DEFAULT 'unknown',
  web_audit TEXT,
  score INTEGER NOT NULL DEFAULT 0,
  score_detail TEXT,
  stage TEXT NOT NULL DEFAULT 'new',
  next_action_at TEXT,
  opt_out INTEGER NOT NULL DEFAULT 0,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_prospects_stage ON prospects(stage);
CREATE INDEX IF NOT EXISTS idx_prospects_score ON prospects(score DESC);

CREATE TABLE IF NOT EXISTS sites (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  prospect_id INTEGER NOT NULL REFERENCES prospects(id) ON DELETE CASCADE,
  token TEXT UNIQUE NOT NULL,
  template TEXT NOT NULL,
  design TEXT NOT NULL,
  content TEXT NOT NULL,
  html TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft',
  missing TEXT NOT NULL DEFAULT '[]',
  qa_report TEXT,
  version INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS site_versions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
  version INTEGER NOT NULL, html TEXT NOT NULL, note TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS contact_messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  site_id INTEGER NOT NULL REFERENCES sites(id) ON DELETE CASCADE,
  name TEXT, email TEXT, phone TEXT, message TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS emails (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  prospect_id INTEGER NOT NULL REFERENCES prospects(id) ON DELETE CASCADE,
  kind TEXT NOT NULL DEFAULT 'initial',
  subject TEXT NOT NULL, body TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft',
  ai_generated INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  approved_at TEXT, sent_at TEXT
);

CREATE TABLE IF NOT EXISTS quotes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  prospect_id INTEGER NOT NULL REFERENCES prospects(id) ON DELETE CASCADE,
  number TEXT UNIQUE NOT NULL,
  lines TEXT NOT NULL,
  total_ht REAL NOT NULL,
  vat_rate REAL NOT NULL DEFAULT 0,
  deposit_pct REAL NOT NULL DEFAULT 30,
  status TEXT NOT NULL DEFAULT 'draft',
  valid_until TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  sent_at TEXT, decided_at TEXT
);

CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  prospect_id INTEGER NOT NULL REFERENCES prospects(id) ON DELETE CASCADE,
  quote_id INTEGER REFERENCES quotes(id) ON DELETE SET NULL,
  kind TEXT NOT NULL DEFAULT 'deposit',
  amount REAL NOT NULL, method TEXT, note TEXT,
  paid_at TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS clients (
  prospect_id INTEGER PRIMARY KEY REFERENCES prospects(id) ON DELETE CASCADE,
  contact_name TEXT, contact_email TEXT, contact_phone TEXT,
  domain TEXT, hosting TEXT, domain_renewal TEXT,
  maintenance_active INTEGER NOT NULL DEFAULT 0,
  maintenance_price REAL,
  contract_ref TEXT, contract_signed_at TEXT,
  notes TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS change_requests (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  prospect_id INTEGER NOT NULL REFERENCES prospects(id) ON DELETE CASCADE,
  description TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'open',
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  done_at TEXT
);

CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  agent TEXT NOT NULL,
  type TEXT NOT NULL,
  payload TEXT NOT NULL DEFAULT '{}',
  dedupe_key TEXT,
  status TEXT NOT NULL DEFAULT 'queued',
  attempts INTEGER NOT NULL DEFAULT 0,
  max_attempts INTEGER NOT NULL DEFAULT 3,
  result TEXT, error TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  started_at TEXT, finished_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);

CREATE TABLE IF NOT EXISTS ai_calls (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  agent TEXT NOT NULL, model TEXT NOT NULL,
  input_tokens INTEGER, output_tokens INTEGER, cache_read_tokens INTEGER,
  cost_usd REAL, from_cache INTEGER NOT NULL DEFAULT 0,
  prospect_id INTEGER, site_id INTEGER,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS ai_cache (
  hash TEXT PRIMARY KEY, response TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS http_cache (
  url TEXT PRIMARY KEY, body TEXT NOT NULL,
  fetched_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS activity (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  entity TEXT NOT NULL, entity_id INTEGER,
  action TEXT NOT NULL, detail TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_activity_entity ON activity(entity, entity_id);
`;

type G = typeof globalThis & { __agenceDb?: Promise<Client> };

async function init(): Promise<Client> {
  const url = dbUrl();
  // Base distante : client « web » (HTTP pur, aucun binaire natif — compatible serverless).
  const { createClient } = url.startsWith("file:") ? await import("@libsql/client") : await import("@libsql/client/web");
  const c = createClient({ url, authToken: process.env.DATABASE_AUTH_TOKEN, intMode: "number" });
  if (url.startsWith("file:")) await c.executeMultiple("PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000;");
  await c.executeMultiple(SCHEMA);
  return c;
}

export function db(): Promise<Client> {
  const g = globalThis as G;
  g.__agenceDb ??= init().catch((e) => {
    g.__agenceDb = undefined;
    throw e;
  });
  return g.__agenceDb;
}

export type Param = InValue;
export type Row = Record<string, unknown>;

function toObjects(rs: { columns: string[]; rows: ArrayLike<unknown>[] }) {
  return rs.rows.map((r) => Object.fromEntries(rs.columns.map((c, i) => [c, r[i]])));
}

export async function all<T = Row>(sql: string, ...args: Param[]): Promise<T[]> {
  return toObjects(await (await db()).execute({ sql, args: finiteArgs(args) })) as T[];
}
export async function get<T = Row>(sql: string, ...args: Param[]): Promise<T | undefined> {
  return (await all<T>(sql, ...args))[0];
}
export async function run(sql: string, ...args: Param[]) {
  const rs = await (await db()).execute({ sql, args: finiteArgs(args) });
  return { changes: rs.rowsAffected, lastInsertRowid: Number(rs.lastInsertRowid ?? 0) };
}
/** Plusieurs écritures atomiques (transaction côté serveur). */
export async function batch(stmts: [string, ...Param[]][]) {
  await (await db()).batch(stmts.map(([sql, ...args]) => ({ sql, args: finiteArgs(args) })), "write");
}

/** Journal d'activité (traçabilité de chaque étape du workflow). */
export async function log(entity: string, entityId: number | null, action: string, detail?: string) {
  await run("INSERT INTO activity (entity, entity_id, action, detail) VALUES (?,?,?,?)", entity, entityId, action, detail ?? null);
}

export function parseJson<T>(s: unknown, fallback: T): T {
  if (typeof s !== "string" || !s) return fallback;
  try {
    return JSON.parse(s) as T;
  } catch {
    return fallback;
  }
}
