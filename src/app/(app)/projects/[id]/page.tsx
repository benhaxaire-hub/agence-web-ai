import Link from "next/link";
import { notFound } from "next/navigation";
import { all, get, parseJson } from "@/lib/db";
import type { SiteContent } from "@/lib/agents/developer";
import { TEMPLATES, type Design } from "@/lib/agents/designer";
import type { QaReport } from "@/lib/agents/qa";
import { Badge, Button, Card, Page, fmtDate } from "@/components/ui";
import { approveSite, editSite, markPublished, qaAction } from "../../../actions";
import { SITE_STATUS } from "@/lib/domain";

export default async function ProjectPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const s = await get<Record<string, string | number>>("SELECT s.*, p.name FROM sites s JOIN prospects p ON p.id=s.prospect_id WHERE s.id=?", Number(id));
  if (!s) notFound();
  const content = parseJson<SiteContent>(s.content, {} as SiteContent);
  const design = parseJson<Design>(s.design, {} as Design);
  const qa = parseJson<QaReport | null>(s.qa_report, null);
  const missing = parseJson<string[]>(s.missing, []);
  const versions = await all<{ version: number; created_at: string; note: string }>("SELECT version, created_at, note FROM site_versions WHERE site_id=? ORDER BY id DESC", s.id);
  const leads = await all<{ name: string; email: string; phone: string; message: string; created_at: string }>("SELECT * FROM contact_messages WHERE site_id=? ORDER BY id DESC", s.id);
  const status = String(s.status);

  return (
    <Page title={String(s.name)} action={<Badge tone={SITE_STATUS[status]?.[1]}>{SITE_STATUS[status]?.[0]}</Badge>}>
      <Card title="Aperçu de la démo privée">
        <div className="mb-3 flex flex-wrap gap-2 text-sm">
          <a className="underline" href={`/demo/${s.token}`} target="_blank" rel="noreferrer">Ouvrir en plein écran</a>
          <Link className="underline" href={`/prospects/${s.prospect_id}`}>Fiche prospect</Link>
          {["approved", "published"].includes(status) && <a className="underline" href={`/api/sites/${s.id}/export`}>Télécharger la version publiable (HTML)</a>}
        </div>
        <div className="grid gap-3 sm:grid-cols-[375px_1fr]">
          <iframe title="Aperçu mobile" src={`/demo/${s.token}`} className="h-[640px] w-full rounded-xl border border-line bg-white sm:w-[375px]" />
          <iframe title="Aperçu ordinateur" src={`/demo/${s.token}`} className="hidden h-[640px] w-full rounded-xl border border-line bg-white sm:block" />
        </div>
      </Card>

      <Card title="Informations manquantes (non inventées)">
        {missing.length ? <ul className="list-disc pl-5 text-sm">{missing.map((m) => <li key={m}>{m}</li>)}</ul> : <p className="text-sm text-ok">Tout est renseigné.</p>}
      </Card>

      <Card title={qa ? `Rapport qualité : ${qa.passed ? "réussi" : "échec"} — ${qa.score}%` : "Rapport qualité"}>
        {qa ? (
          <ul className="grid gap-1 text-sm">
            {qa.checks.map((c) => <li key={c.id}>{c.ok ? "✅" : c.severity === "bloquant" ? "⛔" : "⚠️"} {c.label}{c.info ? <span className="text-muted"> — {c.info}</span> : null}</li>)}
          </ul>
        ) : <p className="text-sm text-muted">Pas encore testé.</p>}
        <p className="mt-2 text-xs text-muted">Tests navigateur (mobile 375 px + ordinateur) : <code>npm run qa:browser -- {String(s.id)}</code></p>
        <form action={qaAction} className="mt-3"><input type="hidden" name="id" value={s.id} /><Button variant="ghost">Relancer les tests</Button></form>
      </Card>

      <Card title="Validation humaine & publication">
        {status === "qa_passed" && (
          <form action={approveSite}>
            <input type="hidden" name="id" value={s.id} />
            <p className="mb-2 text-sm">Les tests sont réussis. En validant, un e-mail de prospection sera <b>préparé</b> (jamais envoyé automatiquement).</p>
            <Button>Valider la démo (étape 9)</Button>
          </form>
        )}
        {status === "qa_failed" && <p className="text-sm text-bad">Corrigez les points bloquants avant validation.</p>}
        {status === "draft" && <p className="text-sm">Lancez les tests pour pouvoir valider.</p>}
        {status === "approved" && (
          <form action={markPublished} className="grid gap-2">
            <input type="hidden" name="id" value={s.id} />
            <p className="text-sm">Publication officielle : uniquement après accord écrit du client et mentions légales complètes. Téléchargez le HTML, déployez-le (Vercel, Netlify, hébergeur du client), puis déclarez-le publié.</p>
            <label className="!flex items-center gap-2"><input type="checkbox" name="confirm" required /> Le client a validé et j&apos;ai publié le site</label>
            <Button>Déclarer publié (étape 15)</Button>
          </form>
        )}
        {status === "published" && <p className="text-sm text-ok">Site publié.</p>}
      </Card>

      <Card title="Personnaliser (informations validées par l'entreprise)">
        <form action={editSite} className="grid gap-2 sm:grid-cols-2">
          <input type="hidden" name="id" value={s.id} />
          <label>Nom affiché<input name="businessName" defaultValue={content.businessName} /></label>
          <label>Template<select name="template" defaultValue={design.template}>{TEMPLATES.map((t) => <option key={t.key} value={t.key}>{t.label}</option>)}</select></label>
          <label>Couleur principale<input name="primary" type="color" defaultValue={design.primary} /></label>
          <label>Zone d&apos;intervention<input name="zone" defaultValue={content.zone} /></label>
          <label>Téléphone<input name="phone" type="tel" defaultValue={content.phone ?? ""} /></label>
          <label>E-mail<input name="email" type="email" defaultValue={content.email ?? ""} /></label>
          <label className="sm:col-span-2">Présentation (texte fourni par le client)<textarea name="intro" rows={3} defaultValue={content.intro ?? ""} /></label>
          <label className="sm:col-span-2">Services (un par ligne ; préfixe « ? » = à confirmer)<textarea name="services" rows={5} defaultValue={content.services?.map((x) => `${x.toConfirm ? "? " : ""}${x.title}`).join("\n")} /></label>
          <label className="sm:col-span-2">Photos de réalisations (URL https fournies par le client, une par ligne)<textarea name="photos" rows={3} defaultValue={content.photos?.join("\n")} /></label>
          <label>Éditeur (raison sociale)<input name="publisher" defaultValue={content.legal?.publisher ?? ""} /></label>
          <label>Directeur de la publication<input name="director" defaultValue={content.legal?.director ?? ""} /></label>
          <label className="sm:col-span-2">Hébergeur (nom, adresse)<input name="host" defaultValue={content.legal?.host ?? ""} /></label>
          <Button className="sm:col-span-2">Enregistrer et régénérer (nouvelle version + tests)</Button>
        </form>
      </Card>

      <Card title={`Demandes reçues via le formulaire (${leads.length})`}>
        <ul className="grid gap-2 text-sm">
          {leads.map((l, i) => <li key={i} className="rounded-xl border border-line p-2"><b>{l.name}</b> · {l.email} {l.phone}<br />{l.message}<br /><span className="text-muted">{fmtDate(l.created_at)}</span></li>)}
        </ul>
      </Card>

      <Card title="Historique des versions">
        <ul className="text-sm">
          <li>v{s.version} (actuelle) — {fmtDate(String(s.updated_at))}</li>
          {versions.map((v) => <li key={v.version}>v{v.version} — {fmtDate(v.created_at)} — {v.note}</li>)}
        </ul>
      </Card>
    </Page>
  );
}
