import Link from "next/link";
import { all } from "@/lib/db";
import { STAGES, TRADES, stageLabel, tradeByKey } from "@/lib/domain";
import { getSettings } from "@/lib/settings";
import { Badge, Button, Card, Empty, Page, ScoreBadge } from "@/components/ui";
import { addProspect, launchSearch } from "../../actions";

const WEB: Record<string, [string, "ok" | "warn" | "bad" | "brand"]> = {
  none: ["Pas de site", "ok"],
  unknown: ["Site non trouvé (à vérifier)", "brand"],
  outdated: ["Site obsolète", "ok"],
  weak: ["Site moyen", "warn"],
  ok: ["Site correct", "bad"],
  error: ["Site injoignable", "ok"],
};

export default async function Prospects({ searchParams }: { searchParams: Promise<Record<string, string | undefined>> }) {
  const q = await searchParams;
  const s = await getSettings();
  const where: string[] = [];
  const params: string[] = [];
  const filter = (cond: string, v: string | undefined) => {
    if (v) {
      where.push(cond);
      params.push(v);
    }
  };
  filter("trade=?", q.trade);
  filter("stage=?", q.stage);
  filter("city LIKE ?", q.city && `%${q.city}%`);
  filter("web_status=?", q.web);
  filter("name LIKE ?", q.q && `%${q.q}%`);
  const rows = await all<{ id: number; name: string; trade: string; city: string | null; score: number; stage: string; web_status: string; phone: string | null }>(
    `SELECT id, name, trade, city, score, stage, web_status, phone FROM prospects ${where.length ? "WHERE " + where.join(" AND ") : ""} ORDER BY score DESC, id DESC LIMIT 300`,
    ...params,
  );
  const cities = await all<{ city: string }>("SELECT DISTINCT city FROM prospects WHERE city IS NOT NULL ORDER BY city");

  return (
    <Page title="Prospection">
      {q.dup && <p className="rounded-xl bg-warn/15 p-3 text-sm text-warn">Ce prospect existe déjà (doublon évité).</p>}
      <Card title={`Lancer une recherche — ${s.base.radiusKm} km autour de ${s.base.city}`}>
        <form action={launchSearch} className="grid gap-3">
          <div className="flex flex-wrap gap-2">
            {s.trades.map((k) => (
              <label key={k} className="flex !flex items-center gap-2 rounded-xl border border-line px-3 py-2">
                <input type="checkbox" name="trade" value={k} /> {tradeByKey(k)?.label}
              </label>
            ))}
          </div>
          <p className="text-xs text-muted">Sources ouvertes : SIRENE (API Recherche d&apos;entreprises) + OpenStreetMap. Gratuit, sans IA. Résultats mis en cache 72 h.</p>
          <Button>Rechercher et qualifier</Button>
        </form>
      </Card>

      <Card>
        <form className="grid grid-cols-2 gap-2 sm:grid-cols-5">
          <input name="q" placeholder="Nom…" defaultValue={q.q} />
          <select name="trade" defaultValue={q.trade ?? ""}>
            <option value="">Tous métiers</option>
            {TRADES.map((t) => <option key={t.key} value={t.key}>{t.label}</option>)}
          </select>
          <select name="city" defaultValue={q.city ?? ""}>
            <option value="">Toutes villes</option>
            {cities.map((c) => <option key={c.city}>{c.city}</option>)}
          </select>
          <select name="stage" defaultValue={q.stage ?? ""}>
            <option value="">Toutes étapes</option>
            {STAGES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
          </select>
          <select name="web" defaultValue={q.web ?? ""}>
            <option value="">Présence web</option>
            {Object.entries(WEB).map(([k, [l]]) => <option key={k} value={k}>{l}</option>)}
          </select>
          <Button className="col-span-2 sm:col-span-5" variant="ghost">Filtrer</Button>
        </form>
      </Card>

      <Card title={`${rows.length} prospect(s)`}>
        {rows.length ? (
          <ul className="divide-y divide-line">
            {rows.map((r) => (
              <li key={r.id}>
                <Link href={`/prospects/${r.id}`} className="flex items-center justify-between gap-3 py-3">
                  <div className="min-w-0">
                    <div className="truncate font-semibold">{r.name}</div>
                    <div className="text-xs text-muted">{tradeByKey(r.trade)?.label ?? "—"} · {r.city ?? "ville ?"} · {stageLabel(r.stage)}{r.phone ? " · ☎" : ""}</div>
                    <div className="mt-1"><Badge tone={WEB[r.web_status]?.[1]}>{WEB[r.web_status]?.[0] ?? r.web_status}</Badge></div>
                  </div>
                  <ScoreBadge score={r.score} />
                </Link>
              </li>
            ))}
          </ul>
        ) : <Empty>Aucun prospect pour ces filtres.</Empty>}
      </Card>

      <Card title="Ajouter un prospect manuellement">
        <form action={addProspect} className="grid gap-2 sm:grid-cols-2">
          <label>Nom de l&apos;entreprise *<input name="name" required /></label>
          <label>Métier<select name="trade">{TRADES.map((t) => <option key={t.key} value={t.key}>{t.label}</option>)}</select></label>
          <label>Ville<input name="city" /></label>
          <label>Code postal<input name="postcode" inputMode="numeric" /></label>
          <label>Téléphone professionnel<input name="phone" type="tel" /></label>
          <label>E-mail professionnel<input name="email" type="email" /></label>
          <label>Site web<input name="website" type="url" placeholder="https://" /></label>
          <label>SIREN<input name="siren" inputMode="numeric" pattern="\d{9}" /></label>
          <Button className="sm:col-span-2">Ajouter</Button>
        </form>
      </Card>
    </Page>
  );
}
