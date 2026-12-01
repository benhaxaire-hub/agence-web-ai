import Link from "next/link";
import { all } from "@/lib/db";
import { eur } from "@/lib/domain";
import { Badge, Card, Empty, Page } from "@/components/ui";

export default async function Clients() {
  const rows = await all<{ id: number; name: string; city: string | null; domain: string | null; maintenance_active: number; maintenance_price: number | null; paid: number | null; open_requests: number }>(
    `SELECT p.id, p.name, p.city, c.domain, c.maintenance_active, c.maintenance_price,
      (SELECT SUM(amount) FROM payments y WHERE y.prospect_id=p.id) paid,
      (SELECT COUNT(*) FROM change_requests r WHERE r.prospect_id=p.id AND r.status='open') open_requests
     FROM clients c JOIN prospects p ON p.id=c.prospect_id ORDER BY p.name`,
  );
  return (
    <Page title="Clients">
      <Card>
        {rows.length ? (
          <ul className="divide-y divide-line">
            {rows.map((r) => (
              <li key={r.id}>
                <Link href={`/clients/${r.id}`} className="flex items-center justify-between gap-2 py-3">
                  <div>
                    <div className="font-semibold">{r.name}</div>
                    <div className="text-xs text-muted">{r.city} · {r.domain ?? "domaine ?"} · encaissé {eur(r.paid ?? 0)}</div>
                  </div>
                  <div className="flex gap-1">
                    {r.open_requests ? <Badge tone="warn">{r.open_requests} demande(s)</Badge> : null}
                    {r.maintenance_active ? <Badge tone="ok">maintenance {eur(r.maintenance_price ?? 0)}</Badge> : null}
                  </div>
                </Link>
              </li>
            ))}
          </ul>
        ) : <Empty>Aucun client signé pour l&apos;instant.</Empty>}
      </Card>
    </Page>
  );
}
