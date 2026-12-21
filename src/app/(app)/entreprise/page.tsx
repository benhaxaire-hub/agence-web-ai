import Link from "next/link";
import { get } from "@/lib/db";
import { ADMIN_STEPS, declarationPeriods, eur } from "@/lib/domain";
import { getAdmin, getSettings } from "@/lib/settings";
import { Badge, Button, Card, Page } from "@/components/ui";
import { saveAdminAction } from "../../actions";

/**
 * Tableau de bord de la micro-entreprise : identité, chiffre d'affaires encaissé par période de déclaration,
 * étapes administratives. Les montants viennent uniquement des paiements saisis ; rien n'est déclaré à la place de l'utilisateur.
 */
const sumBetween = async (start: string, end: string) =>
  (await get<{ t: number | null }>("SELECT SUM(amount) t FROM payments WHERE paid_at BETWEEN ? AND ?", start, end))?.t ?? 0;
const frDate = (d: string) => new Date(`${d}T12:00:00Z`).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });

export default async function Entreprise() {
  const [s, admin] = await Promise.all([getSettings(), getAdmin()]);
  const today = new Date();
  const { current, previous } = declarationPeriods(today, admin.declaration);
  const year = today.getUTCFullYear();
  const [caCurrent, caPrevious, caYear] = await Promise.all([
    sumBetween(current.start, current.end),
    sumBetween(previous.start, previous.end),
    sumBetween(`${year}-01-01`, `${year}-12-31`),
  ]);
  const daysToDue = Math.ceil((new Date(`${previous.due}T23:59:59Z`).getTime() - today.getTime()) / 864e5);
  const c = s.company;
  const identity: [string, string][] = [
    ["Nom / dénomination", c.legalName],
    ["Statut", c.status],
    ["SIRET", c.siret],
    ["Adresse", c.address],
    ["Téléphone", c.phone],
    ["E-mail", c.email],
    ["TVA", c.vatMode === "franchise" ? "Franchise en base (TVA non applicable, art. 293 B du CGI)" : `TVA ${c.vatRate} %`],
  ];
  const done = ADMIN_STEPS.filter(([k]) => admin.checklist[k]).length;

  return (
    <Page title="Mon entreprise">
      <Card title="Chiffre d'affaires encaissé">
        <div className="grid gap-3 sm:grid-cols-3">
          <div className="rounded-xl border border-line p-3">
            <div className="text-xs text-muted">À déclarer : {previous.label}</div>
            <div className="text-2xl font-bold">{eur(caPrevious)}</div>
            <div className="mt-1 text-xs">
              Avant le {frDate(previous.due)}{" "}
              {daysToDue >= 0 ? <Badge tone={daysToDue <= 10 ? "warn" : "brand"}>J-{daysToDue}</Badge> : <Badge tone="bad">échéance passée</Badge>}
            </div>
          </div>
          <div className="rounded-xl border border-line p-3">
            <div className="text-xs text-muted">En cours : {current.label}</div>
            <div className="text-2xl font-bold">{eur(caCurrent)}</div>
            <div className="mt-1 text-xs text-muted">à déclarer avant le {frDate(current.due)}</div>
          </div>
          <div className="rounded-xl border border-line p-3">
            <div className="text-xs text-muted">Depuis le 1er janvier {year}</div>
            <div className="text-2xl font-bold">{eur(caYear)}</div>
          </div>
        </div>
        <p className="mt-3 text-sm text-muted">
          Montants = paiements enregistrés dans l&apos;outil (fiche client → paiement). Déclaration à faire vous-même sur{" "}
          <a className="underline" href="https://www.autoentrepreneur.urssaf.fr" target="_blank" rel="noreferrer">autoentrepreneur.urssaf.fr</a>,
          même à 0 €.
        </p>
        <form action={saveAdminAction} className="mt-3 flex flex-wrap items-end gap-2">
          <label className="text-sm">Fréquence choisie à la création
            <select name="declaration" defaultValue={admin.declaration}>
              <option value="quarterly">Trimestrielle</option>
              <option value="monthly">Mensuelle</option>
            </select>
          </label>
          <Button variant="ghost">Enregistrer</Button>
        </form>
      </Card>

      <Card title={`Démarrage (${done}/${ADMIN_STEPS.length})`}>
        <form action={saveAdminAction} className="grid gap-2">
          <input type="hidden" name="steps" value="1" />
          {ADMIN_STEPS.map(([k, label, help]) => (
            <label key={k} className="flex items-start gap-3 rounded-xl border border-line p-3">
              <input type="checkbox" name={k} defaultChecked={!!admin.checklist[k]} className="mt-1 h-5 w-5" />
              <span>
                <span className="block font-medium">{label}</span>
                <span className="block text-xs text-muted">{help}</span>
              </span>
            </label>
          ))}
          <Button>Enregistrer</Button>
        </form>
      </Card>

      <Card title="Identité de l'entreprise">
        <dl className="grid gap-2 text-sm">
          {identity.map(([k, v]) => (
            <div key={k} className="flex flex-wrap justify-between gap-2 border-b border-line pb-2 last:border-0">
              <dt className="text-muted">{k}</dt>
              <dd className="font-medium">{v || <Badge tone="warn">à compléter</Badge>}</dd>
            </div>
          ))}
        </dl>
        <Link className="mt-3 inline-block text-sm underline" href="/settings">Modifier dans Paramètres</Link>
        {c.siret && (
          <a className="ml-4 mt-3 inline-block text-sm underline" href={`https://annuaire-entreprises.data.gouv.fr/rechercher?terme=${encodeURIComponent(c.siret)}`} target="_blank" rel="noreferrer">
            Vérifier le SIRET
          </a>
        )}
      </Card>

      <Card title="Liens utiles">
        <ul className="grid gap-2 text-sm">
          {[
            ["https://www.autoentrepreneur.urssaf.fr", "URSSAF auto-entrepreneur", "déclarer le chiffre d'affaires, payer les cotisations"],
            ["https://formalites.entreprise.gouv.fr", "Guichet unique", "suivi du dossier de création, modifications"],
            ["https://www.impots.gouv.fr/professionnel", "impots.gouv.fr (professionnel)", "CFE, messagerie"],
            ["https://annuaire-entreprises.data.gouv.fr", "Annuaire des entreprises", "vérifier l'inscription au registre"],
          ].map(([href, label, desc]) => (
            <li key={href}><a className="font-medium underline" href={href} target="_blank" rel="noreferrer">{label}</a> <span className="text-muted">— {desc}</span></li>
          ))}
        </ul>
      </Card>

      <Card title="Installer l'application sur ce PC">
        <p className="text-sm">
          Dans Chrome ou Edge : icône <strong>Installer</strong> à droite de la barre d&apos;adresse (ou menu ⋮ → <em>Caster, enregistrer et partager</em> →{" "}
          <em>Installer la page en tant qu&apos;application</em>). L&apos;agence s&apos;ouvre alors dans sa propre fenêtre, avec une icône sur le bureau et dans la barre des tâches.
        </p>
      </Card>
    </Page>
  );
}
