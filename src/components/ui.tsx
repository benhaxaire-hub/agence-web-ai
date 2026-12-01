import Link from "next/link";
import type { ReactNode } from "react";

export function Page({ title, action, children }: { title: string; action?: ReactNode; children: ReactNode }) {
  return (
    <div className="mx-auto max-w-5xl px-4 pb-28 pt-4">
      <div className="mb-4 flex items-center justify-between gap-3">
        <h1 className="text-2xl font-bold">{title}</h1>
        {action}
      </div>
      <div className="grid gap-4">{children}</div>
    </div>
  );
}

export function Card({ title, children, className = "" }: { title?: ReactNode; children: ReactNode; className?: string }) {
  return (
    <section className={`rounded-2xl border border-line bg-card p-4 ${className}`}>
      {title && <h2 className="mb-3 font-semibold">{title}</h2>}
      {children}
    </section>
  );
}

export function Stat({ label, value, href, tone }: { label: string; value: ReactNode; href?: string; tone?: "ok" | "warn" | "bad" }) {
  const color = tone === "ok" ? "text-ok" : tone === "warn" ? "text-warn" : tone === "bad" ? "text-bad" : "";
  const inner = (
    <div className="rounded-2xl border border-line bg-card p-3">
      <div className={`text-2xl font-bold ${color}`}>{value}</div>
      <div className="text-xs text-muted">{label}</div>
    </div>
  );
  return href ? <Link href={href}>{inner}</Link> : inner;
}

const BTN = {
  primary: "bg-brand text-white",
  ghost: "border border-line bg-card",
  danger: "bg-bad text-white",
};
export function Button({ children, variant = "primary", className = "", ...p }: React.ButtonHTMLAttributes<HTMLButtonElement> & { variant?: keyof typeof BTN }) {
  return (
    <button {...p} className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold active:scale-[.98] disabled:opacity-50 ${BTN[variant]} ${className}`}>
      {children}
    </button>
  );
}
export function LinkButton({ href, children, variant = "ghost", ...p }: { href: string; children: ReactNode; variant?: keyof typeof BTN } & React.AnchorHTMLAttributes<HTMLAnchorElement>) {
  return (
    <Link href={href} {...p} className={`inline-flex min-h-11 items-center justify-center gap-2 rounded-xl px-4 py-2 text-sm font-semibold ${BTN[variant]}`}>
      {children}
    </Link>
  );
}

export function Badge({ children, tone }: { children: ReactNode; tone?: "ok" | "warn" | "bad" | "brand" }) {
  const c = { ok: "bg-ok/15 text-ok", warn: "bg-warn/15 text-warn", bad: "bg-bad/15 text-bad", brand: "bg-brand/15 text-brand" }[tone ?? "brand"];
  return <span className={`inline-block rounded-full px-2 py-0.5 text-xs font-semibold ${c}`}>{children}</span>;
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="py-6 text-center text-sm text-muted">{children}</p>;
}

export function ScoreBadge({ score }: { score: number }) {
  return <Badge tone={score >= 65 ? "ok" : score >= 45 ? "warn" : "bad"}>{score}</Badge>;
}

export const fmtDate = (s: string | null | undefined) =>
  s ? new Date(s.includes("T") ? s : s.replace(" ", "T") + "Z").toLocaleString("fr-FR", { timeZone: "Europe/Paris", dateStyle: "short", timeStyle: "short" }) : "—";
