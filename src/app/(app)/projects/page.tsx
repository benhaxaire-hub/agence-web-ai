import Link from "next/link";
import { all } from "@/lib/db";
import { Badge, Card, Empty, Page, fmtDate } from "@/components/ui";
import { SITE_STATUS } from "@/lib/domain";


export default async function Projects({ searchParams }: { searchParams: Promise<{ status?: string }> }) {
  const { status } = await searchParams;
  const sites = await all<{ id: number; name: string; status: string; version: number; updated_at: string; leads: number }>(
    `SELECT s.id, p.name, s.status, s.version, s.updated_at,
       (SELECT COUNT(*) FROM contact_messages c WHERE c.site_id=s.id) leads
     FROM sites s JOIN prospects p ON p.id=s.prospect_id ${status ? "WHERE s.status=?" : ""} ORDER BY s.updated_at DESC`,
    ...(status ? [status] : []),
  );
  return (
    <Page title="Sites & projets">
      <div className="flex flex-wrap gap-2 text-sm">
        <Link href="/projects" className="underline">Tous</Link>
        {Object.entries(SITE_STATUS).map(([k, [l]]) => <Link key={k} href={`/projects?status=${k}`} className="underline">{l}</Link>)}
      </div>
      <Card>
        {sites.length ? (
          <ul className="divide-y divide-line">
            {sites.map((s) => (
              <li key={s.id}>
                <Link href={`/projects/${s.id}`} className="flex items-center justify-between gap-2 py-3">
                  <div>
                    <div className="font-semibold">{s.name}</div>
                    <div className="text-xs text-muted">v{s.version} · {fmtDate(s.updated_at)}{s.leads ? ` · ${s.leads} demande(s) reçue(s)` : ""}</div>
                  </div>
                  <Badge tone={SITE_STATUS[s.status]?.[1]}>{SITE_STATUS[s.status]?.[0] ?? s.status}</Badge>
                </Link>
              </li>
            ))}
          </ul>
        ) : <Empty>Aucun site. Créez une démo depuis la fiche d&apos;un prospect.</Empty>}
      </Card>
    </Page>
  );
}
