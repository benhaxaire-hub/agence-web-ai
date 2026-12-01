import Link from "next/link";
import { notFound } from "next/navigation";
import { all, get } from "@/lib/db";
import { eur } from "@/lib/domain";
import { Button, Card, Page, fmtDate } from "@/components/ui";
import { addChangeRequest, addPayment, closeChangeRequest, updateClient } from "../../../actions";

type C = Record<string, string | number | null>;

export default async function ClientPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const c = await get<C>("SELECT c.*, p.name, p.email, p.phone FROM clients c JOIN prospects p ON p.id=c.prospect_id WHERE c.prospect_id=?", Number(id));
  if (!c) notFound();
  const pid = Number(id);
  const quotes = await all<{ id: number; number: string; total_ht: number; status: string }>("SELECT id, number, total_ht, status FROM quotes WHERE prospect_id=?", pid);
  const payments = await all<{ amount: number; kind: string; method: string | null; paid_at: string }>("SELECT amount, kind, method, paid_at FROM payments WHERE prospect_id=? ORDER BY paid_at DESC", pid);
  const sites = await all<{ id: number; status: string }>("SELECT id, status FROM sites WHERE prospect_id=?", pid);
  const reqs = await all<{ id: number; description: string; status: string; created_at: string }>("SELECT * FROM change_requests WHERE prospect_id=? ORDER BY id DESC", pid);
  const history = await all<{ action: string; detail: string | null; created_at: string }>("SELECT action, detail, created_at FROM activity WHERE entity='prospect' AND entity_id=? ORDER BY id DESC LIMIT 30", pid);
  const emails = await all<{ subject: string; status: string; sent_at: string | null }>("SELECT subject, status, sent_at FROM emails WHERE prospect_id=? ORDER BY id DESC", pid);
  const v = (k: string) => (c[k] ?? "") as string;

  return (
    <Page title={String(c.name)}>
      <Card title="Fiche client">
        <form action={updateClient} className="grid gap-2 sm:grid-cols-2">
          <input type="hidden" name="prospectId" value={pid} />
          <label>Contact<input name="contact_name" defaultValue={v("contact_name")} /></label>
          <label>E-mail<input name="contact_email" type="email" defaultValue={v("contact_email") || v("email")} /></label>
          <label>Téléphone<input name="contact_phone" type="tel" defaultValue={v("contact_phone") || v("phone")} /></label>
          <label>Nom de domaine<input name="domain" defaultValue={v("domain")} /></label>
          <label>Hébergement<input name="hosting" defaultValue={v("hosting")} /></label>
          <label>Renouvellement domaine<input name="domain_renewal" type="date" defaultValue={v("domain_renewal")} /></label>
          <label>Réf. contrat<input name="contract_ref" defaultValue={v("contract_ref")} /></label>
          <label>Signé le<input name="contract_signed_at" type="date" defaultValue={v("contract_signed_at")} /></label>
          <label className="!flex items-center gap-2"><input type="checkbox" name="maintenance_active" defaultChecked={!!c.maintenance_active} /> Maintenance active</label>
          <label>Prix maintenance €/mois<input name="maintenance_price" type="number" step="1" defaultValue={v("maintenance_price")} /></label>
          <label className="sm:col-span-2">Notes<textarea name="notes" rows={2} defaultValue={v("notes")} /></label>
          <Button className="sm:col-span-2">Enregistrer</Button>
        </form>
      </Card>

      <Card title="Sites, devis, factures">
        <ul className="text-sm">
          {sites.map((s) => <li key={s.id}><Link className="underline" href={`/projects/${s.id}`}>Site #{s.id} — {s.status}</Link></li>)}
          {quotes.map((q) => <li key={q.id}><Link className="underline" href={`/quotes/${q.id}`}>{q.number} — {eur(q.total_ht)} HT — {q.status}</Link></li>)}
        </ul>
        <p className="mt-2 text-xs text-muted">Factures : non générées par l&apos;application (numérotation et mentions fiscales à faire via votre outil de facturation ou votre comptable).</p>
      </Card>

      <Card title={`Paiements — ${eur(payments.reduce((t, p) => t + p.amount, 0))}`}>
        <ul className="mb-3 text-sm">{payments.map((p, i) => <li key={i}>{p.paid_at} — {eur(p.amount)} — {p.kind}{p.method ? ` (${p.method})` : ""}</li>)}</ul>
        <form action={addPayment} className="grid grid-cols-2 gap-2">
          <input type="hidden" name="prospectId" value={pid} />
          <input name="amount" type="number" step="0.01" min="0" placeholder="Montant €" required />
          <select name="kind"><option value="deposit">Acompte</option><option value="balance">Solde</option><option value="maintenance">Maintenance</option></select>
          <input name="method" placeholder="Moyen (virement…)" />
          <input name="paid_at" type="date" />
          <select name="quoteId"><option value="">— devis —</option>{quotes.map((q) => <option key={q.id} value={q.id}>{q.number}</option>)}</select>
          <Button>Ajouter</Button>
        </form>
      </Card>

      <Card title="Demandes de modification">
        <ul className="mb-3 grid gap-1 text-sm">
          {reqs.map((r) => (
            <li key={r.id} className="flex items-center justify-between gap-2">
              <span className={r.status === "done" ? "text-muted line-through" : ""}>{r.description}</span>
              {r.status === "open" && <form action={closeChangeRequest}><input type="hidden" name="id" value={r.id} /><input type="hidden" name="prospectId" value={pid} /><button className="text-xs underline">Fait</button></form>}
            </li>
          ))}
        </ul>
        <form action={addChangeRequest} className="flex gap-2">
          <input type="hidden" name="prospectId" value={pid} />
          <input name="description" placeholder="Nouvelle demande…" />
          <Button>Ajouter</Button>
        </form>
      </Card>

      <Card title="Historique des échanges">
        <ul className="grid gap-1 text-sm">
          {emails.map((e, i) => <li key={i}>✉️ {e.subject} — {e.status}{e.sent_at ? ` ${fmtDate(e.sent_at)}` : ""}</li>)}
          {history.map((h, i) => <li key={`h${i}`}><span className="text-muted">{fmtDate(h.created_at)}</span> — {h.action}{h.detail ? ` (${h.detail})` : ""}</li>)}
        </ul>
      </Card>
    </Page>
  );
}
