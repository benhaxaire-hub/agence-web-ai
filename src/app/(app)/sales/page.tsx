import Link from "next/link";
import { all } from "@/lib/db";
import { eur } from "@/lib/domain";
import { rebaseAppUrls } from "@/lib/env";
import { dueFollowUps } from "@/lib/agents/sales";
import { Badge, Button, Card, Empty, Page, fmtDate } from "@/components/ui";
import { approveEmail, deleteEmail, draftEmailAction, markEmailSent, updateEmail } from "../../actions";

export default async function Sales() {
  const emails = (await all<{ id: number; prospect_id: number; name: string; to_email: string | null; subject: string; body: string; status: string; kind: string; ai_generated: number; created_at: string; sent_at: string | null }>(
    `SELECT e.*, p.name, p.email to_email FROM emails e JOIN prospects p ON p.id=e.prospect_id ORDER BY CASE e.status WHEN 'draft' THEN 0 WHEN 'approved' THEN 1 ELSE 2 END, e.id DESC LIMIT 60`,
  )).map((e) => ({ ...e, body: rebaseAppUrls(e.body) }));
  const quotes = await all<{ id: number; number: string; name: string; total_ht: number; status: string; created_at: string }>(
    "SELECT q.id, q.number, p.name, q.total_ht, q.status, q.created_at FROM quotes q JOIN prospects p ON p.id=q.prospect_id ORDER BY q.id DESC LIMIT 50",
  );
  const payments = await all<{ name: string; amount: number; kind: string; paid_at: string }>(
    "SELECT p.name, y.amount, y.kind, y.paid_at FROM payments y JOIN prospects p ON p.id=y.prospect_id ORDER BY y.id DESC LIMIT 20",
  );
  const follow = await dueFollowUps();

  return (
    <Page title="Commercial">
      <Card title={`Relances à prévoir (${follow.length})`}>
        {follow.length ? (
          <ul className="grid gap-2 text-sm">
            {follow.map((f) => (
              <li key={f.id} className="flex items-center justify-between gap-2">
                <Link className="underline" href={`/prospects/${f.id}`}>{f.name}</Link>
                <form action={draftEmailAction}><input type="hidden" name="prospectId" value={f.id} /><input type="hidden" name="kind" value="followup" /><Button variant="ghost">Préparer la relance</Button></form>
              </li>
            ))}
          </ul>
        ) : <Empty>Aucune relance due (délai : 7 jours sans réponse).</Empty>}
      </Card>

      <Card title="E-mails">
        {emails.length ? (
          <ul className="grid gap-4">
            {emails.map((e) => (
              <li key={e.id} className="rounded-xl border border-line p-3">
                <div className="mb-2 flex flex-wrap items-center justify-between gap-2 text-sm">
                  <Link className="font-semibold underline" href={`/prospects/${e.prospect_id}`}>{e.name}</Link>
                  <span className="flex gap-1">
                    {e.ai_generated ? <Badge>IA</Badge> : null}
                    <Badge tone={e.status === "sent" ? "ok" : e.status === "approved" ? "brand" : "warn"}>{e.status === "draft" ? "brouillon" : e.status === "approved" ? "autorisé" : `envoyé ${fmtDate(e.sent_at)}`}</Badge>
                  </span>
                </div>
                <p className="mb-2 text-xs text-muted">À : {e.to_email ?? "aucune adresse vérifiée — à compléter sur la fiche"}</p>
                {e.status === "draft" ? (
                  <form action={updateEmail} className="grid gap-2">
                    <input type="hidden" name="id" value={e.id} />
                    <input name="subject" defaultValue={e.subject} aria-label="Objet" />
                    <textarea name="body" rows={10} defaultValue={e.body} aria-label="Message" />
                    <Button variant="ghost">Enregistrer les modifications</Button>
                  </form>
                ) : (
                  <details><summary className="cursor-pointer text-sm">{e.subject}</summary><pre className="mt-2 whitespace-pre-wrap text-sm">{e.body}</pre></details>
                )}
                <div className="mt-2 flex flex-wrap gap-2">
                  {e.status === "draft" && <form action={approveEmail}><input type="hidden" name="id" value={e.id} /><Button>Autoriser l&apos;envoi</Button></form>}
                  {e.status === "approved" && e.to_email && (
                    <a className="inline-flex min-h-11 items-center rounded-xl bg-brand px-4 text-sm font-semibold text-white" href={`mailto:${e.to_email}?subject=${encodeURIComponent(e.subject)}&body=${encodeURIComponent(e.body)}`}>Ouvrir dans ma messagerie</a>
                  )}
                  {e.status === "approved" && <form action={markEmailSent}><input type="hidden" name="id" value={e.id} /><Button variant="ghost">Marquer comme envoyé</Button></form>}
                  {e.status !== "sent" && <form action={deleteEmail}><input type="hidden" name="id" value={e.id} /><Button variant="ghost">Supprimer</Button></form>}
                </div>
              </li>
            ))}
          </ul>
        ) : <Empty>Aucun e-mail préparé.</Empty>}
      </Card>

      <Card title="Devis">
        {quotes.length ? (
          <ul className="divide-y divide-line text-sm">
            {quotes.map((q) => (
              <li key={q.id}><Link href={`/quotes/${q.id}`} className="flex justify-between py-2"><span>{q.number} — {q.name}</span><span>{eur(q.total_ht)} · {q.status}</span></Link></li>
            ))}
          </ul>
        ) : <Empty>Aucun devis. Créez-en un depuis une fiche prospect.</Empty>}
      </Card>

      <Card title="Derniers paiements">
        {payments.length ? <ul className="text-sm">{payments.map((p, i) => <li key={i}>{p.paid_at} — {p.name} — {eur(p.amount)} ({p.kind})</li>)}</ul> : <Empty>Aucun paiement enregistré.</Empty>}
      </Card>
    </Page>
  );
}
