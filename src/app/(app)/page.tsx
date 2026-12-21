import Link from "next/link";
import { all, get } from "@/lib/db";
import { eur, stageLabel } from "@/lib/domain";
import { monthSpendUsd } from "@/lib/ai";
import { getSettings } from "@/lib/settings";
import { dueFollowUps } from "@/lib/agents/sales";
import { Card, Page, Stat, fmtDate, Button } from "@/components/ui";
import { runQueueAction } from "../actions";

const n = async (sql: string) => (await get<{ n: number }>(sql))?.n ?? 0;

export default async function Dashboard() {
  const s = await getSettings();
  const revenue = (await get<{ t: number | null }>("SELECT SUM(amount) t FROM payments"))?.t ?? 0;
  const mrr = (await get<{ t: number | null }>("SELECT SUM(maintenance_price) t FROM clients WHERE maintenance_active=1"))?.t ?? 0;
  const queued = await n("SELECT COUNT(*) n FROM tasks WHERE status='queued'");
  const failed = await n("SELECT COUNT(*) n FROM tasks WHERE status='failed'");
  const toValidate = await n("SELECT COUNT(*) n FROM sites WHERE status='qa_passed'");
  const toApproveEmails = await n("SELECT COUNT(*) n FROM emails WHERE status='draft'");
  const followUps = (await dueFollowUps()).length;
  const leads = await n("SELECT COUNT(*) n FROM contact_messages WHERE created_at >= datetime('now','-7 days')");
  const activity = await all<{ entity: string; entity_id: number; action: string; detail: string | null; created_at: string }>(
    "SELECT entity, entity_id, action, detail, created_at FROM activity ORDER BY id DESC LIMIT 12",
  );
  const pipeline = await all<{ stage: string; n: number }>("SELECT stage, COUNT(*) n FROM prospects GROUP BY stage");

  return (
    <Page title={s.agencyName}>
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat label="Prospects" value={await n("SELECT COUNT(*) n FROM prospects")} href="/prospects" />
        <Stat label="Nouveaux (7 j)" value={await n("SELECT COUNT(*) n FROM prospects WHERE created_at >= datetime('now','-7 days')")} href="/prospects?stage=new" />
        <Stat label="Qualifiés" value={await n("SELECT COUNT(*) n FROM prospects WHERE stage='qualified'")} href="/prospects?stage=qualified" />
        <Stat label="Sites générés" value={await n("SELECT COUNT(*) n FROM sites")} href="/projects" />
        <Stat label="À appeler" value={await n("SELECT COUNT(*) n FROM prospects p WHERE p.opt_out=0 AND p.stage IN ('demo','to_contact','follow_up') AND EXISTS (SELECT 1 FROM sites s WHERE s.prospect_id=p.id)")} href="/calls" tone="warn" />
        <Stat label="Devis envoyés" value={await n("SELECT COUNT(*) n FROM quotes WHERE status IN ('sent','accepted','refused')")} href="/sales" />
        <Stat label="Clients signés" value={await n("SELECT COUNT(*) n FROM clients")} href="/clients" tone="ok" />
        <Stat label="CA encaissé" value={eur(revenue)} href="/clients" />
        <Stat label="Récurrent / mois" value={eur(mrr)} href="/clients" />
      </div>

      <Card title="À faire">
        <ul className="grid gap-2 text-sm">
          <Todo href="/projects?status=qa_passed" n={toValidate} label="démo(s) à valider (étape 9)" />
          <Todo href="/sales" n={toApproveEmails} label="e-mail(s) à relire et autoriser" />
          <Todo href="/sales" n={followUps} label="relance(s) à prévoir" />
          <Todo href="/projects" n={leads} label="demande(s) reçue(s) via les formulaires (7 j)" />
          <Todo href="/agents" n={queued} label="tâche(s) en attente dans la file" />
          <Todo href="/agents" n={failed} label="erreur(s) d'agent" bad />
        </ul>
        {queued > 0 && (
          <form action={runQueueAction} className="mt-3">
            <Button>Exécuter la file maintenant</Button>
          </form>
        )}
      </Card>

      <div className="grid gap-4 sm:grid-cols-2">
        <Card title="Pipeline">
          <ul className="grid gap-1 text-sm">
            {pipeline.length ? pipeline.map((p) => (
              <li key={p.stage} className="flex justify-between"><Link href={`/prospects?stage=${p.stage}`}>{stageLabel(p.stage)}</Link><b>{p.n}</b></li>
            )) : <li className="text-muted">Aucun prospect. Lancez une recherche depuis l&apos;onglet Prospects.</li>}
          </ul>
        </Card>
        <Card title="Coûts IA (mois)">
          <p className="text-2xl font-bold">{(await monthSpendUsd()).toFixed(3)} $</p>
          <p className="text-sm text-muted">Budget : {s.ai.monthlyBudgetUsd} $ · IA {s.ai.enabled ? "activée" : "désactivée (modèles déterministes)"}</p>
        </Card>
      </div>

      <Card title="Activité récente">
        <ul className="grid gap-2 text-sm">
          {activity.map((a, i) => (
            <li key={i} className="flex justify-between gap-3">
              <span>
                {a.entity === "prospect" ? <Link className="underline" href={`/prospects/${a.entity_id}`}>Prospect #{a.entity_id}</Link> : a.entity === "site" ? <Link className="underline" href={`/projects/${a.entity_id}`}>Site #{a.entity_id}</Link> : a.entity}{" "}
                — {a.action}{a.detail ? ` (${a.detail})` : ""}
              </span>
              <span className="shrink-0 text-muted">{fmtDate(a.created_at)}</span>
            </li>
          ))}
        </ul>
      </Card>
    </Page>
  );
}

function Todo({ href, n, label, bad }: { href: string; n: number; label: string; bad?: boolean }) {
  if (!n) return null;
  return (
    <li>
      <Link href={href} className="flex items-center gap-2">
        <span className={`grid h-7 min-w-7 place-items-center rounded-full px-2 text-xs font-bold text-white ${bad ? "bg-bad" : "bg-brand"}`}>{n}</span>
        {label}
      </Link>
    </li>
  );
}
