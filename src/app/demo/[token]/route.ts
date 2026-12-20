import { get } from "@/lib/db";
import { rebaseAppUrls } from "@/lib/env";

// Démo privée : accessible uniquement via un jeton aléatoire non devinable, jamais indexée.
export async function GET(_: Request, { params }: { params: Promise<{ token: string }> }) {
  const { token } = await params;
  const site = await get<{ html: string }>("SELECT html FROM sites WHERE token=?", token);
  if (!site) return new Response("Introuvable", { status: 404 });
  // Formulaire en lien relatif : la démo reste fonctionnelle quelle que soit l'adresse où elle a été générée.
  return new Response(rebaseAppUrls(site.html, ""), {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "X-Robots-Tag": "noindex, nofollow",
      "Cache-Control": "private, no-store",
      "Content-Security-Policy": "default-src 'none'; img-src https: data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'self'; form-action 'self'",
    },
  });
}
