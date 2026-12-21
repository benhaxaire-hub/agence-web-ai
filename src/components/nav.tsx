"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const ITEMS = [
  ["/", "Accueil", "M3 11 12 4l9 7v9h-6v-6H9v6H3z"],
  ["/prospects", "Prospects", "M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM21 21l-5-5"],
  ["/crm", "CRM", "M4 5h4v14H4zM10 5h4v9h-4zM16 5h4v6h-4z"],
  ["/projects", "Sites", "M3 5h18v14H3zM3 9h18"],
  ["/more", "Plus", "M5 12h.01M12 12h.01M19 12h.01"],
] as const;

const MORE = ["/entreprise", "/calls", "/agents", "/sales", "/clients", "/settings", "/quotes", "/more"];

export function BottomNav() {
  const path = usePathname();
  const active = (href: string) =>
    href === "/" ? path === "/" : href === "/more" ? MORE.some((m) => path.startsWith(m)) : path.startsWith(href) || (href === "/projects" && path.startsWith("/projects"));
  return (
    <nav aria-label="Navigation" className="print:hidden fixed inset-x-0 bottom-0 z-30 border-t border-line bg-card/95 pb-[env(safe-area-inset-bottom)] backdrop-blur">
      <ul className="mx-auto grid max-w-5xl grid-cols-5">
        {ITEMS.map(([href, label, d]) => (
          <li key={href}>
            <Link href={href} className={`flex min-h-14 flex-col items-center justify-center gap-0.5 text-[11px] font-medium ${active(href) ? "text-brand" : "text-muted"}`}>
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d={d} />
              </svg>
              {label}
            </Link>
          </li>
        ))}
      </ul>
    </nav>
  );
}
