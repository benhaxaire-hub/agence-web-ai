import Link from "next/link";
import { all } from "@/lib/db";
import { appUrl } from "@/lib/env";
import { cityLabel, displayName, SITE_STATUS, stageLabel, tradeByKey } from "@/lib/domain";
import { getSettings } from "@/lib/settings";
import { Badge, Button, Card, Empty, Page } from "@/components/ui";
import { approveSite, optOutAction, savePhone, setStage } from "../../actions";

/**
 * Liste d'appels : prospects ayant une démo, du plus prêt au moins prêt.
 * Tout ce qui sort de l'outil (appel, SMS) est déclenché à la main par l'utilisateur.
 */
type Row = {
  id: number; name: string; trade: string | null; city: string | null; phone: string | null; stage: string;
  site_id: number; token: string; site_status: string;
};

const telOf = (p: string) => p.replace(/[^\d+]/g, "");
const LINK = "inline-flex min-h-11 items-center justify-center rounded-xl px-4 py-2 text-sm font-semibold";

export default async function Calls() {
  const s = await getSettings();
  const sender = s.company.legalName || s.agencyName;
  const rows = await all<Row>(
    `SELECT p.id, p.name, p.trade, p.city, p.phone, p.stage, s.id site_id, s.token, s.status site_status
     FROM prospects p JOIN sites s ON s.id=(SELECT MAX(id) FROM sites WHERE prospect_id=p.id)
     WHERE p.opt_out=0 AND p.stage IN ('demo','to_contact','contacted','follow_up','replied','qualified','new','to_verify')
     ORDER BY (p.phone IS NULL), CASE p.stage WHEN 'to_contact' THEN 0 WHEN 'demo' THEN 1 WHEN 'follow_up' THEN 2 ELSE 3 END, p.score DESC
     LIMIT 100`,
  );
  const missingCompany = !s.company.legalName || !s.company.phone;

  return (
    <Page title={`À appeler (${rows.length})`}>
      {missingCompany && (
        <Card>
          <p className="text-sm">
            Renseignez d&apos;abord votre nom et votre téléphone dans{" "}
            <Link className="underline" href="/settings">Paramètres → Votre entreprise</Link> : ils apparaissent dans le script et les SMS.
          </p>
        </Card>
      )}
      <Card>
        <details>
          <summary className="cursor-pointer font-semibold">Script d&apos;appel (60 s)</summary>
          <div className="mt-2 grid gap-2 text-sm">
            <p>« Bonjour, ici {sender}, au Havre. Je fais des sites internet pour les artisans du coin.</p>
            <p>Je n&apos;ai pas trouvé de site pour votre entreprise, alors je vous en ai préparé un exemple, gratuit et sans engagement. Il n&apos;est pas publié.</p>
            <p>Je peux vous l&apos;envoyer par SMS pour que vous y jetiez un œil ? … Si ça vous plaît, on le complète avec vos photos et vos vraies prestations, à partir de {Math.min(...s.offers.filter((o) => !o.recurring).map((o) => o.price))} €. »</p>
            <p className="text-muted">Refus ou « ne m&apos;appelez plus » → bouton « Ne plus contacter ».</p>
          </div>
        </details>
      </Card>
      {rows.length ? (
        rows.map((r) => {
          const name = displayName(r.name);
          const city = cityLabel(r.city);
          const q = encodeURIComponent(`${name} ${city}`);
          const approved = r.site_status === "approved" || r.site_status === "published";
          const demo = `${appUrl()}/demo/${r.token}`;
          const sms = `Bonjour, comme convenu voici l'exemple de site préparé pour ${name} : ${demo} (privé, non publié). ${sender}${s.company.phone ? ` · ${s.company.phone}` : ""}`;
          return (
            <Card key={r.id}>
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <Link className="font-semibold underline" href={`/prospects/${r.id}`}>{name}</Link>
                  <div className="text-sm text-muted">{tradeByKey(r.trade)?.label ?? "Artisan"}{city ? ` · ${city}` : ""}</div>
                </div>
                <div className="flex gap-1">
                  <Badge>{stageLabel(r.stage)}</Badge>
                  <Badge tone={SITE_STATUS[r.site_status]?.[1]}>{SITE_STATUS[r.site_status]?.[0] ?? r.site_status}</Badge>
                </div>
              </div>

              <div className="mt-3 flex flex-wrap gap-2">
                <a className={`${LINK} border border-line`} href={`/demo/${r.token}`} target="_blank" rel="noreferrer">Voir la démo</a>
                {!approved && r.site_status === "qa_passed" && (
                  <form action={approveSite}><input type="hidden" name="id" value={r.site_id} /><Button variant="ghost">Valider la démo</Button></form>
                )}
                {r.phone ? (
                  <>
                    <a className={`${LINK} bg-brand text-white`} href={`tel:${telOf(r.phone)}`}>Appeler {r.phone}</a>
                    {approved ? (
                      <a className={`${LINK} border border-line`} href={`sms:${telOf(r.phone)}?&body=${encodeURIComponent(sms)}`}>SMS avec la démo</a>
                    ) : (
                      <span className="self-center text-xs text-muted">SMS possible après validation de la démo</span>
                    )}
                  </>
                ) : (
                  <>
                    <a className={`${LINK} border border-line`} href={`https://www.pagesjaunes.fr/annuaire/chercherlespros?quoiqui=${q}`} target="_blank" rel="noreferrer">PagesJaunes</a>
                    <a className={`${LINK} border border-line`} href={`https://www.google.com/maps/search/?api=1&query=${q}`} target="_blank" rel="noreferrer">Google Maps</a>
                  </>
                )}
              </div>

              {!r.phone && (
                <form action={savePhone} className="mt-3 grid gap-2 sm:grid-cols-[1fr_1fr_auto]">
                  <input type="hidden" name="id" value={r.id} />
                  <input name="phone" type="tel" required placeholder="Numéro trouvé" aria-label="Numéro trouvé" />
                  <input name="source" required placeholder="Source (ex. PagesJaunes)" aria-label="Source du numéro" />
                  <Button variant="ghost">Enregistrer</Button>
                </form>
              )}

              <div className="mt-3 flex flex-wrap gap-2 border-t border-line pt-3">
                {[["contacted", "Appelé"], ["replied", "Intéressé"], ["follow_up", "Rappeler"], ["refused", "Pas intéressé"]].map(([k, label]) => (
                  <form key={k} action={setStage}>
                    <input type="hidden" name="id" value={r.id} /><input type="hidden" name="stage" value={k} />
                    <Button variant="ghost" className="min-h-9 px-3 text-xs">{label}</Button>
                  </form>
                ))}
                <form action={optOutAction}>
                  <input type="hidden" name="id" value={r.id} />
                  <Button variant="ghost" className="min-h-9 px-3 text-xs text-bad">Ne plus contacter</Button>
                </form>
              </div>
            </Card>
          );
        })
      ) : (
        <Empty>Aucun prospect avec démo pour l&apos;instant. Générez des démos depuis la fiche d&apos;un prospect.</Empty>
      )}
    </Page>
  );
}
