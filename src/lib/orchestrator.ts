import "server-only";
import { outreachState, ownDomain } from "./contact";
import { all, get, log, parseJson, run } from "./db";
import { getSettings } from "./settings";
import { SERVERLESS, setDeadline, timeBudgetMs } from "./env";
import { auditProspect, searchProspects } from "./agents/prospector";
import { generateSite } from "./agents/developer";
import { runQa } from "./agents/qa";
import { draftEmail } from "./agents/sales";

/**
 * ORCHESTRATEUR — file de tâches persistante (SQLite).
 * - un seul agent par tâche, uniquement celui qui est nécessaire ;
 * - dédoublonnage : une tâche identique déjà en file/en cours n'est pas recréée ;
 * - limites : tâches par exécution, quota journalier par agent, agents suspendus ;
 * - échecs : 3 tentatives max puis statut « failed » (pas de boucle infinie) ;
 * - enchaînements fixes et bornés (jamais de tâche qui se relance elle-même).
 */

export type TaskType = "prospect.search" | "prospect.audit" | "site.generate" | "site.qa" | "sales.email";
const AGENT_OF: Record<TaskType, string> = {
  "prospect.search": "prospector",
  "prospect.audit": "prospector",
  "site.generate": "developer",
  "site.qa": "qa",
  "sales.email": "sales",
};

export async function enqueue(type: TaskType, payload: Record<string, unknown>, dedupe?: string) {
  const key = dedupe ?? `${type}:${JSON.stringify(payload)}`;
  const dup = await get("SELECT id FROM tasks WHERE dedupe_key=? AND status IN ('queued','running')", key);
  if (dup) return null;
  const r = await run("INSERT INTO tasks (agent, type, payload, dedupe_key) VALUES (?,?,?,?)", AGENT_OF[type], type, JSON.stringify(payload), key);
  return Number(r.lastInsertRowid);
}

/**
 * Prospect joignable par e-mail : enchaîne démo puis brouillon sans attendre le passage de scripts/outbox.mjs.
 * Rien n'est envoyé ici.
 */
async function advance(id: number) {
  const p = await get<{ email: string | null; website: string | null; web_audit: string | null; stage: string; site: string | null; mails: number }>(
    `SELECT email, website, web_audit, stage, (SELECT status FROM sites WHERE prospect_id=p.id ORDER BY id DESC LIMIT 1) site,
       (SELECT COUNT(*) FROM emails WHERE prospect_id=p.id) mails
     FROM prospects p WHERE id=? AND email IS NOT NULL AND opt_out=0`, id,
  );
  if (!p || outreachState(p) !== "ok") return;
  if (!p.site) {
    if (["new", "to_verify", "qualified"].includes(p.stage)) await enqueue("site.generate", { prospectId: id }, `site.generate:outbox:${id}`);
  } else if (["qa_passed", "approved", "published"].includes(p.site) && !p.mails) {
    await enqueue("sales.email", { prospectId: id, kind: "initial" }, `sales.email:outbox:${id}`);
  }
}

async function handle(type: TaskType, p: Record<string, number | string>): Promise<unknown> {
  const s = await getSettings();
  switch (type) {
    case "prospect.search": {
      const limit = p.limit ? Number(p.limit) : undefined;
      const r = await searchProspects({ trade: String(p.trade), limit, offset: p.offset ? Number(p.offset) : 0 });
      for (const id of r.newIds) await enqueue("prospect.audit", { prospectId: id });
      // Reprise bornée : l'offset ne fait que croître jusqu'au nombre de candidats, donc la chaîne se termine.
      if (r.next !== null) await enqueue("prospect.search", { trade: String(p.trade), ...(limit ? { limit } : {}), offset: r.next });
      return { ...r, newIds: r.newIds.length };
    }
    case "prospect.audit": {
      const score = await auditProspect(Number(p.prospectId));
      await advance(Number(p.prospectId));
      return { score };
    }
    case "site.generate": {
      const siteId = await generateSite(Number(p.prospectId));
      if (s.automation.autoQaAfterGenerate) await enqueue("site.qa", { siteId }, `site.qa:outbox:${siteId}`);
      return { siteId };
    }
    case "site.qa": {
      const r = await runQa(Number(p.siteId));
      const site = r.passed ? await get<{ prospect_id: number }>("SELECT prospect_id FROM sites WHERE id=?", Number(p.siteId)) : null;
      if (site) await advance(site.prospect_id);
      return { passed: r.passed, score: r.score };
    }
    case "sales.email":
      return { emailId: await draftEmail(Number(p.prospectId), (p.kind as "initial" | "followup") ?? "initial") };
  }
}

export async function runQueue(max?: number) {
  const s = await getSettings();
  const limit = max ?? s.automation.maxTasksPerRun;
  const started = Date.now();
  const budget = timeBudgetMs(); // 0 = illimité
  if (budget) setDeadline(started + budget);
  try {
    return await drain(s, limit, started, budget);
  } finally {
    setDeadline(0);
  }
}

/** Tâches qui font des appels réseau externes : en serverless, seulement en début d'exécution (budget plein). */
async function isHeavy(type: TaskType, payload: string) {
  if (type === "prospect.search" || type === "site.generate") return true;
  if (type !== "prospect.audit") return false;
  const id = Number(parseJson<{ prospectId?: number }>(payload, {}).prospectId);
  const p = await get<{ website: string | null; email: string | null }>("SELECT website, email FROM prospects WHERE id=?", id);
  return !!(p?.website || ownDomain(p?.email));
}

async function drain(s: Awaited<ReturnType<typeof getSettings>>, limit: number, started: number, budget: number) {
  const done: { id: number; type: string; ok: boolean; info: string }[] = [];
  // Récupère les tâches restées « running » après un crash.
  await run("UPDATE tasks SET status='queued' WHERE status='running' AND started_at < datetime('now','-15 minutes')");

  for (let i = 0; i < limit; i++) {
    if (budget && i > 0 && Date.now() - started > budget * 0.5) break; // la suite à la prochaine exécution
    const paused = Object.entries(s.agents).filter(([, a]) => a.paused).map(([k]) => k);
    const overQuota = (await all<{ agent: string; n: number }>(
      "SELECT agent, COUNT(*) n FROM tasks WHERE started_at >= date('now') GROUP BY agent",
    )).filter((r) => r.n >= (s.agents[r.agent]?.dailyLimit ?? 200)).map((r) => r.agent);
    const blocked = [...paused, ...overQuota];
    const t = await get<{ id: number; type: TaskType; payload: string; attempts: number; max_attempts: number }>(
      `SELECT id, type, payload, attempts, max_attempts FROM tasks WHERE status='queued'
       ${blocked.length ? `AND agent NOT IN (${blocked.map(() => "?").join(",")})` : ""} 
       ORDER BY CASE WHEN dedupe_key LIKE '%:outbox:%' THEN 0 ELSE 1 END, id LIMIT 1`, // prospects joignables par e-mail d'abord
      ...blocked,
    );
    if (!t) break;
    if (SERVERLESS && i > 0 && (await isHeavy(t.type, t.payload))) break; // budget plein requis
    await run("UPDATE tasks SET status='running', attempts=attempts+1, started_at=datetime('now') WHERE id=?", t.id);
    try {
      const result = await handle(t.type, parseJson(t.payload, {}));
      await run("UPDATE tasks SET status='done', result=?, error=NULL, finished_at=datetime('now') WHERE id=?", JSON.stringify(result ?? null), t.id);
      done.push({ id: t.id, type: t.type, ok: true, info: JSON.stringify(result) });
    } catch (e) {
      const msg = (e as Error).message;
      const final = t.attempts + 1 >= t.max_attempts;
      await run("UPDATE tasks SET status=?, error=?, finished_at=datetime('now') WHERE id=?", final ? "failed" : "queued", msg, t.id);
      if (final) await log("task", t.id, "Échec définitif", msg);
      done.push({ id: t.id, type: t.type, ok: false, info: msg });
    }
  }
  return done;
}
