import Link from "next/link";
import { notFound } from "next/navigation";
import { all, get, parseJson } from "@/lib/db";
import { STAGES, tradeByKey } from "@/lib/domain";
import { getSettings } from "@/lib/settings";
import type { Source } from "@/lib/agents/prospector";
import type { WebAudit } from "@/lib/agents/web-audit";
import { Badge, Button, Card, LinkButton, Page, ScoreBadge, fmtDate } from "@/components/ui";
import { auditAction, createQuoteAction, deleteProspect, draftEmailAction, generateSiteAction, updateProspect } from "../../../actions";

type P = Record<string, string | number | null>;

export default async function ProspectPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const p = await get<P>("SELECT * FROM prospects WHERE id=?", Number(id));
  if (!p) notFound();
  const s = await getSettings();
  const sources = parseJson<Source[]>(p.sources, []);
  const audit = parseJson<WebAudit | null>(p.web_audit, null);
  const detail = parseJson<[string, number][]>(p.score_detail, []);
  const sites = await all<{ id: number; status: string; version: number }>("SELECT id, status, version FROM sites WHERE prospect_id=?", p.id);
  const quotes = await all<{ id: number; number: string; status: string; total_ht: number }>("SELECT id, number, status, total_ht FROM quotes WHERE prospect_id=? ORDER BY id DESC", p.id);
  const timeline = await all<{ action: string; detail: string | null; created_at: string }>(
    "SELECT action, detail, created_at FROM activity WHERE entity='prospect' AND entity_id=? ORDER BY id DESC", p.id,
  );
  const searchQuery = encodeURIComponent(`${p.name} ${p.city ?? ""}`);

  return (
    <Page title={String(p.name)} action={<ScoreBadge score={Number(p.score)} />}>
      <Card>
        <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-1 text-sm">
          <dt className="text-muted">Métier</dt><dd>{tradeByKey(String(p.trade))?.label ?? "—"}</dd>
          <dt className="text-muted">Adresse</dt><dd>{[p.address, p.postcode, p.city].filter(Boolean).join(", ") || "—"}</dd>
          <dt className="text-muted">SIREN</dt><dd>{p.siren ? <a className="underline" href={`https://annuaire-entreprises.data.gouv.fr/entreprise/${p.siren}`} target="_blank" rel="noreferrer">{p.siren}</a> : <Badge tone="warn">non vérifié</Badge>}</dd>
          <dt className="text-muted">Création</dt><dd>{p.created_on ?? "—"}</dd>
          <dt className="text-muted">Téléphone</dt><dd>{p.phone ? <a className="underline" href={`tel:${String(p.phone).replace(/[^\d+]/g, "")}`}>{p.phone}</a> : "—"}</dd>
          <dt className="text-muted">E-mail</dt><dd>{p.email ?? "—"}</dd>
          <dt className="text-muted">Site</dt><dd>{p.website ? <a className="underline break-all" href={String(p.website)} target="_blank" rel="noreferrer">{p.website}</a> : "—"}</dd>
        </dl>
        <div className="mt-3 flex flex-wrap gap-2">
          <a className="text-sm underline" href={`https://www.google.com/search?q=${searchQuery}`} target="_blank" rel="noreferrer">Vérifier sur Google</a>
          <a className="text-sm underline" href={`https://www.pagesjaunes.fr/recherche/${encodeURIComponent(String(p.city ?? ""))}/${encodeURIComponent(String(p.name))}`} target="_blank" rel="noreferrer">Pages Jaunes</a>
        </div>
      </Card>

      <Card title="Actions">
        <div className="flex flex-wrap gap-2">
          <form action={auditAction}><input type="hidden" name="id" value={p.id!} /><Button variant="ghost">Analyser le site / re-scorer</Button></form>
          <form action={generateSiteAction}><input type="hidden" name="prospectId" value={p.id!} /><Button>{sites.length ? "Régénérer la démo" : "Créer la démo"}</Button></form>
          <form action={draftEmailAction}><input type="hidden" name="prospectId" value={p.id!} /><Button variant="ghost" disabled={!!p.opt_out}>Préparer un e-mail</Button></form>
          <form action={draftEmailAction}><input type="hidden" name="prospectId" value={p.id!} /><input type="hidden" name="kind" value="followup" /><Button variant="ghost" disabled={!!p.opt_out}>Préparer une relance</Button></form>
          {p.stage === "signed" && <LinkButton href={`/clients/${p.id}`}>Fiche client</LinkButton>}
        </div>
        {sites.map((x) => <p key={x.id} className="mt-2 text-sm"><Link className="underline" href={`/projects/${x.id}`}>Site #{x.id} (v{x.version}) — {x.status}</Link></p>)}
        {quotes.map((q) => <p key={q.id} className="mt-1 text-sm"><Link className="underline" href={`/quotes/${q.id}`}>{q.number} — {q.total_ht} € HT — {q.status}</Link></p>)}
      </Card>

      <Card title="Vérification & CRM">
        <form action={updateProspect} className="grid gap-2 sm:grid-cols-2">
          <input type="hidden" name="id" value={p.id!} />
          <label>Étape<select name="stage" defaultValue={String(p.stage)}>{STAGES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></label>
          <label>Téléphone<input name="phone" defaultValue={p.phone ?? ""} type="tel" /></label>
          <label>E-mail professionnel<input name="email" defaultValue={p.email ?? ""} type="email" /></label>
          <label>Site web<input name="website" defaultValue={p.website ?? ""} /></label>
          <label className="!flex items-center gap-2"><input type="checkbox" name="no_site" defaultChecked={p.web_status === "none"} /> Absence de site vérifiée manuellement</label>
          <label className="!flex items-center gap-2"><input type="checkbox" name="opt_out" defaultChecked={!!p.opt_out} /> Ne plus contacter (opposition)</label>
          <label className="sm:col-span-2">Notes<textarea name="notes" rows={3} defaultValue={p.notes ?? ""} /></label>
          <Button className="sm:col-span-2">Enregistrer</Button>
        </form>
      </Card>

      <Card title="Score détaillé">
        <ul className="text-sm">{detail.map(([l, v]) => <li key={l} className="flex justify-between"><span>{l}</span><b>+{v}</b></li>)}</ul>
      </Card>

      {audit && (
        <Card title={`Audit du site : ${audit.error ?? `${audit.score}/100`}`}>
          <ul className="grid gap-1 text-sm">{audit.checks.map((c) => <li key={c.label}>{c.ok ? "✅" : "❌"} {c.label}</li>)}</ul>
          <p className="mt-2 text-xs text-muted">Analysé le {fmtDate(audit.at)}{audit.loadMs ? ` · ${audit.loadMs} ms` : ""}</p>
        </Card>
      )}

      <Card title="Sources des informations">
        <ul className="grid gap-1 text-sm">
          {sources.map((x, i) => (
            <li key={i}>{x.url ? <a className="underline" href={x.url} target="_blank" rel="noreferrer">{x.source}</a> : x.source} — {x.field} <span className="text-muted">({fmtDate(x.at)})</span></li>
          ))}
        </ul>
      </Card>

      <Card title="Créer un devis">
        <form action={createQuoteAction} className="grid gap-2">
          <input type="hidden" name="prospectId" value={p.id!} />
          {s.offers.map((o) => (
            <label key={o.key} className="!flex items-center gap-2"><input type="checkbox" name="offer" value={o.key} /> {o.label} — {o.price} €{o.recurring ? "/mois" : ""}</label>
          ))}
          <div className="grid grid-cols-2 gap-2">
            <input name="extraLabel" placeholder="Prestation libre" />
            <input name="extraPrice" type="number" min="0" step="1" placeholder="Prix € HT" />
          </div>
          <Button>Créer le devis (brouillon)</Button>
        </form>
      </Card>

      <Card title="Parcours (traçabilité)">
        <ol className="grid gap-1 text-sm">
          {timeline.map((t, i) => <li key={i}><span className="text-muted">{fmtDate(t.created_at)}</span> — {t.action}{t.detail ? ` (${t.detail})` : ""}</li>)}
        </ol>
      </Card>

      <Card title="Supprimer">
        <form action={deleteProspect} className="flex gap-2">
          <input type="hidden" name="id" value={p.id!} />
          <input name="confirm" placeholder="Tapez SUPPRIMER" aria-label="Confirmation" />
          <Button variant="danger">Supprimer</Button>
        </form>
      </Card>
    </Page>
  );
}
