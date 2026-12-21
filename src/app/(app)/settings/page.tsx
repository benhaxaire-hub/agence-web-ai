import { AGENTS, TRADES } from "@/lib/domain";
import { getSettings } from "@/lib/settings";
import { Button, Card, Page } from "@/components/ui";
import { saveSettingsAction } from "../../actions";

export default async function SettingsPage({ searchParams }: { searchParams: Promise<{ saved?: string }> }) {
  const { saved } = await searchParams;
  const s = await getSettings();
  const hasKey = !!(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN);
  return (
    <Page title="Paramètres">
      {saved && <p className="rounded-xl bg-ok/15 p-3 text-sm text-ok">Paramètres enregistrés.</p>}
      <form action={saveSettingsAction} className="grid gap-4">
        <Card title="Agence & zone de prospection">
          <div className="grid gap-2 sm:grid-cols-2">
            <label>Nom de l&apos;agence<input name="agencyName" defaultValue={s.agencyName} /></label>
            <label>Ville de base<input name="city" defaultValue={s.base.city} /></label>
            <label>Latitude<input name="lat" inputMode="decimal" defaultValue={s.base.lat} /></label>
            <label>Longitude<input name="lon" inputMode="decimal" defaultValue={s.base.lon} /></label>
            <label>Rayon (km, max 50)<input name="radiusKm" type="number" min="1" max="50" defaultValue={s.base.radiusKm} /></label>
          </div>
        </Card>

        <Card title="Métiers ciblés">
          <div className="flex flex-wrap gap-2">
            {TRADES.map((t) => (
              <label key={t.key} className="!flex items-center gap-2 rounded-xl border border-line px-3 py-2">
                <input type="checkbox" name="trades" value={t.key} defaultChecked={s.trades.includes(t.key)} /> {t.label}
              </label>
            ))}
          </div>
        </Card>

        <Card title="Tarifs (€ HT, indicatifs)">
          <div className="grid gap-2">
            {s.offers.map((o) => (
              <div key={o.key} className="grid grid-cols-[1fr_110px] gap-2">
                <input name={`offer_label_${o.key}`} defaultValue={o.label} aria-label="Libellé" />
                <input name={`offer_${o.key}`} type="number" min="0" step="1" defaultValue={o.price} aria-label={`Prix ${o.label}`} />
              </div>
            ))}
            <p className="mt-2 text-sm font-semibold">Ajouter une prestation</p>
            <div className="grid grid-cols-[1fr_110px] gap-2">
              <input name="new_offer_label" placeholder="Libellé" />
              <input name="new_offer_price" type="number" min="0" placeholder="Prix" />
            </div>
            <label className="!flex items-center gap-2"><input type="checkbox" name="new_offer_recurring" /> Mensuelle</label>
          </div>
        </Card>

        <Card title="Votre entreprise (obligatoire avant tout devis définitif)">
          <div className="grid gap-2 sm:grid-cols-2">
            <label>Raison sociale / nom<input name="legalName" defaultValue={s.company.legalName} /></label>
            <label>Statut juridique<input name="status" defaultValue={s.company.status} placeholder="ex : micro-entreprise" /></label>
            <label>SIREN<input name="siren" inputMode="numeric" defaultValue={s.company.siren} placeholder="9 chiffres" /></label>
            <label>SIRET<input name="siret" inputMode="numeric" defaultValue={s.company.siret} placeholder="14 chiffres (avis de situation INSEE)" /></label>
            <label>Adresse<input name="address" defaultValue={s.company.address} /></label>
            <label>E-mail<input name="email" type="email" defaultValue={s.company.email} /></label>
            <label>Téléphone<input name="phone" type="tel" defaultValue={s.company.phone} /></label>
            <label>Régime de TVA<select name="vatMode" defaultValue={s.company.vatMode}><option value="franchise">Franchise en base (pas de TVA facturée)</option><option value="normal">TVA facturée</option></select></label>
            <label>Taux de TVA (%)<input name="vatRate" type="number" step="0.1" defaultValue={s.company.vatRate} /></label>
            <label className="sm:col-span-2">Autres mentions du devis (à valider avec votre comptable ; « TVA non applicable, art. 293 B du CGI » est ajoutée automatiquement en franchise)<textarea name="legalMentions" rows={4} defaultValue={s.company.legalMentions} /></label>
          </div>
        </Card>

        <Card title="IA & budget">
          <p className="mb-2 text-sm text-muted">Clé API : {hasKey ? "détectée (variable d'environnement)" : "absente — ajoutez ANTHROPIC_API_KEY dans .env.local"}. Sans IA, tout fonctionne avec les modèles déterministes.</p>
          <div className="grid gap-2 sm:grid-cols-2">
            <label className="!flex items-center gap-2"><input type="checkbox" name="aiEnabled" defaultChecked={s.ai.enabled} /> Activer la personnalisation IA des e-mails</label>
            <label>Budget mensuel ($)<input name="budget" type="number" step="0.5" min="0" defaultValue={s.ai.monthlyBudgetUsd} /></label>
            <label>Modèle tâches simples<input name="simpleModel" defaultValue={s.ai.simpleModel} /></label>
            <label>Modèle tâches complexes<input name="complexModel" defaultValue={s.ai.complexModel} /></label>
          </div>
        </Card>

        <Card title="Agents & limites d'automatisation">
          <div className="grid gap-2 sm:grid-cols-2">
            <label>Tâches max par exécution<input name="maxTasksPerRun" type="number" min="1" max="50" defaultValue={s.automation.maxTasksPerRun} /></label>
            <label>Prospects max par recherche<input name="prospectsPerSearch" type="number" min="5" max="100" defaultValue={s.automation.prospectsPerSearch} /></label>
            <label className="!flex items-center gap-2"><input type="checkbox" name="autoQa" defaultChecked={s.automation.autoQaAfterGenerate} /> Tests qualité automatiques après génération</label>
            {AGENTS.map(([k, l]) => (
              <label key={k}>Quota journalier — {l}<input name={`limit_${k}`} type="number" min="1" defaultValue={s.agents[k]?.dailyLimit} /></label>
            ))}
          </div>
          <p className="mt-2 text-xs text-muted">Toujours soumis à votre autorisation : envoi d&apos;e-mail, devis définitif, publication, suppression, toute dépense.</p>
        </Card>

        <Button className="sticky bottom-20">Enregistrer</Button>
      </form>
    </Page>
  );
}
