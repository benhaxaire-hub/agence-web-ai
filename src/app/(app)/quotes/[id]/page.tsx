import { notFound } from "next/navigation";
import { get, parseJson } from "@/lib/db";
import { eur, VAT_FRANCHISE_MENTION } from "@/lib/domain";
import { getSettings } from "@/lib/settings";
import type { QuoteLine } from "@/lib/agents/sales";
import { Button, Card, LinkButton, Page } from "@/components/ui";
import { setQuoteStatus } from "../../../actions";
import { PrintButton } from "./print-button";

export default async function QuotePage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const q = await get<Record<string, string | number>>(
    "SELECT q.*, p.name, p.address, p.postcode, p.city, p.siren FROM quotes q JOIN prospects p ON p.id=q.prospect_id WHERE q.id=?", Number(id),
  );
  if (!q) notFound();
  const s = await getSettings();
  const lines = parseJson<QuoteLine[]>(q.lines, []);
  const ht = Number(q.total_ht);
  const vat = Number(q.vat_rate);
  const ttc = ht * (1 + vat / 100);
  const deposit = (ttc * Number(q.deposit_pct)) / 100;
  const c = s.company;
  const companyReady = !!(c.legalName && c.siret && c.address && c.status);
  const todo = [!c.legalName && "nom", !c.status && "statut", !c.siret && "SIRET", !c.address && "adresse"].filter(Boolean).join(", ");
  const franchise = c.vatMode !== "normal";

  return (
    <Page title={`Devis ${q.number}`} action={<LinkButton href={`/prospects/${q.prospect_id}`}>Prospect</LinkButton>}>
      {!companyReady && (
        <p className="rounded-xl bg-warn/15 p-3 text-sm text-warn print:hidden">
          Document non définitif : à compléter dans Paramètres → Votre entreprise avant tout envoi : {todo}.
        </p>
      )}
      <Card className="print:border-0 print:p-0">
        <article className="grid gap-4 text-sm">
          {!companyReady && <p className="text-center text-lg font-bold text-bad">BROUILLON — NON VALABLE</p>}
          <header className="flex flex-wrap justify-between gap-4">
            <div>
              <p className="font-bold">{c.legalName || s.agencyName}</p>
              {c.status && <p>{c.status}</p>}
              <p>{c.siret ? `SIRET ${c.siret}` : c.siren ? `SIREN ${c.siren} · SIRET : à compléter` : "SIRET : à compléter"}</p>
              <p>{c.address || "Adresse : à compléter"}</p>
              <p>{[c.email, c.phone].filter(Boolean).join(" · ")}</p>
            </div>
            <div className="text-right">
              <p className="font-bold">{q.name}</p>
              <p>{[q.address, q.postcode, q.city].filter(Boolean).join(", ")}</p>
              {q.siren && <p>SIREN {q.siren}</p>}
            </div>
          </header>
          <p>Devis n° <b>{q.number}</b> — émis le {String(q.created_at).slice(0, 10)} — valable jusqu&apos;au {q.valid_until}</p>
          <table className="w-full border-collapse">
            <thead><tr className="border-b border-line text-left"><th className="py-1">Prestation</th><th>Qté</th><th className="text-right">PU HT</th><th className="text-right">Total HT</th></tr></thead>
            <tbody>
              {lines.map((l, i) => (
                <tr key={i} className="border-b border-line">
                  <td className="py-1">{l.label}{l.recurring ? " (mensuel, hors total)" : ""}</td><td>{l.qty}</td><td className="text-right">{eur(l.unit)}</td><td className="text-right">{l.recurring ? `${eur(l.unit)}/mois` : eur(l.qty * l.unit)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <div className="ml-auto grid w-64 gap-1">
            <p className="flex justify-between"><span>Total HT</span><b>{eur(ht)}</b></p>
            {!franchise ? (
              <p className="flex justify-between"><span>TVA {vat} %</span><span>{eur(ttc - ht)}</span></p>
            ) : null}
            <p className="flex justify-between"><span>{franchise ? "Net à payer" : "Total TTC"}</span><b>{eur(ttc)}</b></p>
            <p className="flex justify-between"><span>Acompte {q.deposit_pct} %</span><span>{eur(deposit)}</span></p>
          </div>
          {franchise && <p className="text-xs font-semibold">{VAT_FRANCHISE_MENTION}</p>}
          {lines.some((l) => l.recurring) && (
            <p className="text-xs">Maintenance : facturée mensuellement à partir de la mise en ligne, hors total ci-dessus.</p>
          )}
          <p className="text-xs">Devis gratuit. Acompte de {q.deposit_pct} % à la signature, solde à la livraison.</p>
          {c.legalMentions && <p className="whitespace-pre-wrap text-xs">{c.legalMentions}</p>}
          <p className="text-xs">Bon pour accord (date, signature) :</p>
        </article>
      </Card>
      <div className="flex flex-wrap gap-2 print:hidden">
        <PrintButton />
        {["draft"].includes(String(q.status)) && (
          <form action={setQuoteStatus}><input type="hidden" name="id" value={q.id} /><input type="hidden" name="status" value="sent" /><Button disabled={!companyReady}>Je l&apos;ai envoyé (autorisé)</Button></form>
        )}
        {["sent", "draft"].includes(String(q.status)) && (
          <>
            <form action={setQuoteStatus}><input type="hidden" name="id" value={q.id} /><input type="hidden" name="status" value="accepted" /><Button variant="ghost">Accepté par le client</Button></form>
            <form action={setQuoteStatus}><input type="hidden" name="id" value={q.id} /><input type="hidden" name="status" value="refused" /><Button variant="ghost">Refusé</Button></form>
          </>
        )}
        <p className="w-full text-sm text-muted">Statut : {q.status}. « Imprimer / PDF » utilise l&apos;export PDF du navigateur (aucune dépendance).</p>
      </div>
    </Page>
  );
}
