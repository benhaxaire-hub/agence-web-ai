import Link from "next/link";
import { Page } from "@/components/ui";
import { logout } from "../../actions";

const LINKS = [
  ["/entreprise", "Mon entreprise", "Chiffre d'affaires à déclarer, échéances URSSAF, démarches"],
  ["/calls", "À appeler", "Démos prêtes : trouver le numéro, appeler, envoyer la démo"],
  ["/agents", "Agents IA", "File de tâches, erreurs, coûts"],
  ["/sales", "Commercial", "E-mails, devis, relances, paiements"],
  ["/clients", "Clients", "Contrats, maintenance, demandes"],
  ["/settings", "Paramètres", "Zone, métiers, tarifs, IA, entreprise"],
];

export default function More() {
  return (
    <Page title="Plus">
      <ul className="grid gap-2">
        {LINKS.map(([href, label, desc]) => (
          <li key={href}>
            <Link href={href} className="block rounded-2xl border border-line bg-card p-4">
              <div className="font-semibold">{label}</div>
              <div className="text-sm text-muted">{desc}</div>
            </Link>
          </li>
        ))}
      </ul>
      <form action={logout}><button className="text-sm underline">Se déconnecter</button></form>
    </Page>
  );
}
