import Link from "next/link";
import { all } from "@/lib/db";
import { STAGES } from "@/lib/domain";
import { Page } from "@/components/ui";
import { setStage } from "../../actions";

export default async function Crm() {
  const rows = await all<{ id: number; name: string; city: string | null; score: number; stage: string }>(
    "SELECT id, name, city, score, stage FROM prospects ORDER BY score DESC",
  );
  return (
    <Page title="Pipeline commercial">
      <p className="text-sm text-muted">Faites défiler horizontalement. Changez l&apos;étape avec le sélecteur de chaque fiche.</p>
      <div className="-mx-4 flex snap-x gap-3 overflow-x-auto px-4 pb-4">
        {STAGES.map(([key, label]) => {
          const items = rows.filter((r) => r.stage === key);
          return (
            <section key={key} className="w-72 shrink-0 snap-start rounded-2xl border border-line bg-card p-3">
              <h2 className="mb-2 flex justify-between font-semibold"><span>{label}</span><span className="text-muted">{items.length}</span></h2>
              <ul className="grid max-h-[65dvh] gap-2 overflow-y-auto">
                {items.slice(0, 100).map((r) => (
                  <li key={r.id} className="rounded-xl border border-line p-2">
                    <Link href={`/prospects/${r.id}`} className="block text-sm font-semibold">{r.name}</Link>
                    <div className="text-xs text-muted">{r.city ?? "—"} · score {r.score}</div>
                    <form action={setStage} className="mt-1 flex gap-1">
                      <input type="hidden" name="id" value={r.id} />
                      <select name="stage" defaultValue={key} className="!min-h-9 !py-1 text-sm" aria-label="Étape">
                        {STAGES.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
                      </select>
                      <button className="rounded-lg bg-brand px-2 text-xs font-semibold text-white">OK</button>
                    </form>
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
      </div>
    </Page>
  );
}
