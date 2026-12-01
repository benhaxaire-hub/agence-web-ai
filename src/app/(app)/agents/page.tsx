import { all, get } from "@/lib/db";
import { AGENTS } from "@/lib/domain";
import { getSettings } from "@/lib/settings";
import { monthSpendUsd } from "@/lib/ai";
import { Badge, Button, Card, Empty, Page, Stat, fmtDate } from "@/components/ui";
import { cancelTask, retryTask, runQueueAction, toggleAgent } from "../../actions";

export default async function Agents() {
  const s = await getSettings();
  const stats = await all<{ agent: string; status: string; n: number; last: string }>(
    "SELECT agent, status, COUNT(*) n, MAX(COALESCE(finished_at, created_at)) last FROM tasks GROUP BY agent, status",
  );
  const costs = await all<{ agent: string; calls: number; cached: number; tin: number | null; tout: number | null; usd: number | null }>(
    "SELECT agent, COUNT(*) calls, SUM(from_cache) cached, SUM(input_tokens) tin, SUM(output_tokens) tout, SUM(cost_usd) usd FROM ai_calls GROUP BY agent",
  );
  const tasks = await all<{ id: number; agent: string; type: string; status: string; attempts: number; error: string | null; result: string | null; created_at: string }>(
    "SELECT id, agent, type, status, attempts, error, result, created_at FROM tasks ORDER BY id DESC LIMIT 40",
  );
  const totalUsd = (await get<{ t: number | null }>("SELECT SUM(cost_usd) t FROM ai_calls"))?.t ?? 0;
  const prospects = (await get<{ n: number }>("SELECT COUNT(*) n FROM prospects"))!.n;
  const sites = (await get<{ n: number }>("SELECT COUNT(*) n FROM sites"))!.n;
  const spent = await monthSpendUsd();
  const c = (agent: string, status: string) => stats.find((x) => x.agent === agent && x.status === status)?.n ?? 0;

  return (
    <Page title="Agents IA" action={<form action={runQueueAction}><Button>Exécuter la file</Button></form>}>
      {spent >= s.ai.monthlyBudgetUsd * 0.8 && s.ai.enabled && (
        <p className="rounded-xl bg-bad/15 p-3 text-sm text-bad">Alerte : {Math.round((spent / s.ai.monthlyBudgetUsd) * 100)} % du budget IA mensuel consommé.</p>
      )}
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat label="Coût IA ce mois" value={`${spent.toFixed(3)} $`} />
        <Stat label="Budget restant" value={`${Math.max(0, s.ai.monthlyBudgetUsd - spent).toFixed(2)} $`} />
        <Stat label="Coût / prospect" value={prospects ? `${(totalUsd / prospects).toFixed(4)} $` : "—"} />
        <Stat label="Coût / site" value={sites ? `${(totalUsd / sites).toFixed(4)} $` : "—"} />
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        {AGENTS.map(([key, label, desc]) => {
          const cost = costs.find((x) => x.agent === key);
          const last = stats.filter((x) => x.agent === key).map((x) => x.last).sort().at(-1);
          const paused = s.agents[key]?.paused;
          return (
            <Card key={key} title={<span className="flex items-center justify-between">{label} <Badge tone={paused ? "warn" : "ok"}>{paused ? "suspendu" : "actif"}</Badge></span>}>
              <p className="text-sm text-muted">{desc}</p>
              <p className="mt-2 text-sm">En file : {c(key, "queued")} · En cours : {c(key, "running")} · Terminées : {c(key, "done")} · Erreurs : <span className={c(key, "failed") ? "font-bold text-bad" : ""}>{c(key, "failed")}</span></p>
              <p className="text-sm">Dernière activité : {fmtDate(last)}</p>
              <p className="text-sm">
                Appels IA : {cost?.calls ?? 0} (dont {cost?.cached ?? 0} en cache) · Tokens : {cost?.tin != null ? `${cost.tin} in / ${cost.tout} out` : "aucun"} · Coût : {cost?.usd != null ? `${cost.usd.toFixed(4)} $` : "0 $"}
              </p>
              <form action={toggleAgent} className="mt-2"><input type="hidden" name="agent" value={key} /><Button variant="ghost">{paused ? "Reprendre" : "Suspendre"}</Button></form>
            </Card>
          );
        })}
      </div>

      <Card title="Dernières tâches">
        {tasks.length ? (
          <ul className="divide-y divide-line text-sm">
            {tasks.map((t) => (
              <li key={t.id} className="py-2">
                <div className="flex items-center justify-between gap-2">
                  <span>#{t.id} {t.type}</span>
                  <Badge tone={t.status === "done" ? "ok" : t.status === "failed" ? "bad" : "warn"}>{t.status}</Badge>
                </div>
                <div className="text-xs text-muted">{fmtDate(t.created_at)} · tentative(s) {t.attempts}</div>
                {t.error && <div className="text-xs text-bad">{t.error}</div>}
                {t.status === "done" && t.result && <div className="break-all text-xs text-muted">{t.result}</div>}
                {["failed", "paused"].includes(t.status) && <form action={retryTask}><input type="hidden" name="id" value={t.id} /><button className="text-xs underline">Relancer</button></form>}
                {t.status === "queued" && <form action={cancelTask}><input type="hidden" name="id" value={t.id} /><button className="text-xs underline">Mettre en pause</button></form>}
              </li>
            ))}
          </ul>
        ) : <Empty>Aucune tâche pour l&apos;instant.</Empty>}
      </Card>
      <p className="text-xs text-muted">Les tokens et coûts affichés proviennent uniquement des réponses réelles de l&apos;API (champ usage). Les agents déterministes (prospection, design, génération, tests) ne consomment aucun token.</p>
    </Page>
  );
}
