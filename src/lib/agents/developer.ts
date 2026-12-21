import "server-only";
import { appUrl } from "../env";
import crypto from "node:crypto";
import { batch, get, parseJson, run } from "../db";
import { cityLabel, displayName, inCity, tradeByKey } from "../domain";
import { getSettings } from "../settings";
import { designFor, ICONS, type Design } from "./designer";

/**
 * AGENT DÉVELOPPEUR — moteur de génération : 1 template paramétrable, 3 variantes, HTML statique
 * autonome (CSS/JS inline, aucune dépendance, aucun appel externe : rapide et conforme RGPD).
 * Règle absolue : seules des données vérifiées sont affichées ; le reste est listé dans `missing`.
 */

export interface SiteContent {
  businessName: string;
  tradeLabel: string;
  city: string;
  postcode?: string;
  address?: string;
  phone?: string;
  email?: string;
  siren?: string;
  registeredYear?: string;
  services: { title: string; toConfirm: boolean }[];
  zone: string;
  intro?: string; // texte fourni/validé par le client (sinon phrase neutre)
  photos: string[]; // URLs fournies par le client uniquement
  legal: { publisher?: string; host?: string; director?: string };
  edited?: boolean; // contenu modifié à la main (formulaire du projet) : jamais écrasé par une régénération
}

const esc = (s: unknown) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]!);
const icon = (n: string, size = 24) =>
  `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICONS[n] ?? ""}</svg>`;
const telHref = (p: string) => `tel:${p.replace(/[^\d+]/g, "")}`;

export function contentFromProspect(p: Record<string, unknown>): { content: SiteContent; missing: string[] } {
  const trade = tradeByKey(p.trade as string);
  const missing: string[] = [];
  const city = cityLabel(p.city as string);
  if (!city) missing.push("Ville de l'entreprise");
  if (!p.phone) missing.push("Téléphone (aucun numéro public vérifié)");
  if (!p.email) missing.push("E-mail de contact (formulaire utilisé à la place)");
  missing.push("Liste des prestations à confirmer par l'entreprise");
  missing.push("Zone d'intervention exacte à confirmer");
  missing.push("Photos / réalisations (à fournir par l'entreprise — aucune image inventée)");
  missing.push("Mentions légales : directeur de la publication et hébergeur");
  missing.push("Texte de présentation validé par l'entreprise");
  return {
    missing,
    content: {
      businessName: displayName(String(p.name)),
      tradeLabel: trade?.label ?? "Artisan",
      city,
      postcode: (p.postcode as string) || undefined,
      address: (p.address as string) || undefined,
      phone: (p.phone as string) || undefined,
      email: (p.email as string) || undefined,
      siren: (p.siren as string) || undefined,
      registeredYear: p.created_on ? String(p.created_on).slice(0, 4) : undefined,
      services: (trade?.services ?? ["Prestation principale"]).map((t) => ({ title: t, toConfirm: true })),
      zone: city ? `${city} et ses environs` : "",
      photos: [],
      // Éditeur = dénomination légale SIRENE (le nom affiché est seulement mis en forme).
      legal: displayName(String(p.name)) !== String(p.name).trim() ? { publisher: String(p.name).trim() } : {},
    },
  };
}

function fontStack(f: Design["font"]) {
  if (f === "serif") return `Georgia, "Times New Roman", serif`;
  if (f === "rounded") return `ui-rounded, "SF Pro Rounded", "Segoe UI", system-ui, sans-serif`;
  return `system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`;
}

export function renderSite(c: SiteContent, d: Design, opts: { demo: boolean; agencyName: string; formEndpoint: string }) {
  const title = `${c.businessName} — ${c.tradeLabel}${c.city ? ` ${inCity(c.city)}` : ""}`;
  const desc = `${c.businessName}, ${c.tradeLabel.toLowerCase()}${c.city ? ` ${inCity(c.city)}` : ""}. ${c.services.slice(0, 3).map((s) => s.title).join(", ")}. Contactez-nous pour un devis.`;
  const call = c.phone
    ? `<a class="btn" href="${telHref(c.phone)}">${icon("phone", 18)} Appeler ${esc(c.phone)}</a>`
    : `<a class="btn" href="#contact">${icon("mail", 18)} Demander un devis</a>`;
  const conf = (b: boolean) => (opts.demo && b ? ' <span class="tc" title="À confirmer par l\'entreprise">à confirmer</span>' : "");
  const heroClass = { classique: "hero hero-split", impact: "hero hero-dark", epure: "hero hero-center" }[d.template];

  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    name: c.businessName,
    ...(c.phone ? { telephone: c.phone } : {}),
    ...(c.email ? { email: c.email } : {}),
    ...(c.address || c.city
      ? { address: { "@type": "PostalAddress", streetAddress: c.address, postalCode: c.postcode, addressLocality: c.city, addressCountry: "FR" } }
      : {}),
  };

  const photos = c.photos.length
    ? `<section id="realisations" class="sec"><div class="wrap"><h2>Réalisations</h2><div class="grid g3">${c.photos
        .map((u, i) => `<img src="${esc(u)}" alt="Réalisation ${i + 1} de ${esc(c.businessName)}" loading="lazy" width="600" height="400">`)
        .join("")}</div></div></section>`
    : "";

  return `<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<meta name="description" content="${esc(desc)}">
${opts.demo ? '<meta name="robots" content="noindex, nofollow">' : ""}
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
<meta name="theme-color" content="${d.primary}">
<script type="application/ld+json">${JSON.stringify(jsonLd).replace(/</g, "\\u003c")}</script>
<style>
:root{--p:${d.primary};--a:${d.accent};--d:${d.dark};--l:${d.light};--r:${d.radius}px}
*{box-sizing:border-box;margin:0}html{scroll-behavior:smooth}
body{font-family:${fontStack(d.font)};color:#1d1d1f;background:#fff;line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:var(--p)}img{max-width:100%;height:auto;border-radius:var(--r)}
.wrap{max-width:1100px;margin:0 auto;padding:0 20px}
.demo{background:#111;color:#fff;font-size:13px;text-align:center;padding:8px 12px}
header{position:sticky;top:0;z-index:10;background:rgba(255,255,255,.92);backdrop-filter:blur(8px);border-bottom:1px solid #0001}
.nav{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:64px}
.logo{display:flex;align-items:center;gap:10px;font-weight:800;color:var(--d);text-decoration:none;font-size:18px}
.logo span{display:grid;place-items:center;width:38px;height:38px;border-radius:calc(var(--r)/1.5);background:var(--p);color:#fff}
nav ul{display:flex;gap:22px;list-style:none;padding:0}nav a{color:#333;text-decoration:none;font-weight:500}
.btn{display:inline-flex;align-items:center;gap:8px;background:var(--p);color:#fff;padding:13px 20px;border-radius:var(--r);font-weight:700;text-decoration:none;border:0;cursor:pointer;font-size:16px;min-height:48px}
.btn.alt{background:transparent;color:inherit;border:2px solid currentColor}
.btn:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid var(--a);outline-offset:2px}
.hero{padding:72px 0;background:var(--l)}
.hero h1{font-size:clamp(30px,6vw,54px);line-height:1.1;color:var(--d);letter-spacing:-.02em}
.hero p{font-size:clamp(17px,2.4vw,20px);margin:16px 0 28px;max-width:640px;color:#444}
.hero .cta{display:flex;flex-wrap:wrap;gap:12px}
.hero-dark{background:linear-gradient(135deg,var(--d),color-mix(in srgb,var(--d) 70%,var(--p)));color:#fff}
.hero-dark h1,.hero-dark p{color:#fff}.hero-dark .btn.alt{color:#fff}
.hero-center{text-align:center}.hero-center p{margin-left:auto;margin-right:auto}.hero-center .cta{justify-content:center}
.hero-split .wrap{display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:center}
.badge{display:inline-flex;gap:6px;align-items:center;font-weight:600;font-size:14px;color:var(--p);background:#fff;padding:6px 12px;border-radius:99px;margin-bottom:16px}
.hero-dark .badge{background:#ffffff1a;color:#fff}
.card-ill{aspect-ratio:4/3;border-radius:calc(var(--r)*1.5);background:radial-gradient(circle at 30% 30%,var(--a),var(--p));display:grid;place-items:center;color:#fff}
.sec{padding:64px 0}.sec h2{font-size:clamp(24px,4vw,36px);color:var(--d);margin-bottom:24px}
.grid{display:grid;gap:18px}.g2{grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}.g3{grid-template-columns:repeat(auto-fit,minmax(220px,1fr))}
.card{background:#fff;border:1px solid #0000001a;border-radius:var(--r);padding:22px;transition:transform .2s,box-shadow .2s}
.card:hover{transform:translateY(-3px);box-shadow:0 10px 30px #0000001a}
.card .ic{width:46px;height:46px;border-radius:calc(var(--r)/1.4);display:grid;place-items:center;background:var(--l);color:var(--p);margin-bottom:12px}
.card h3{font-size:18px;color:var(--d)}
.tc{font-size:11px;font-weight:600;background:#fff3cd;color:#7a5a00;padding:2px 6px;border-radius:6px;vertical-align:middle}
.alt-bg{background:var(--l)}
.info li{display:flex;gap:10px;align-items:flex-start;margin-bottom:12px;list-style:none}.info{padding:0}.info svg{color:var(--p);flex:none;margin-top:3px}
form{display:grid;gap:12px}label{font-weight:600;font-size:14px;display:grid;gap:6px}
input,textarea{font:inherit;padding:12px 14px;border:1px solid #0003;border-radius:calc(var(--r)/1.5);width:100%;min-height:48px}
.hp{position:absolute;left:-9999px}.msg{font-weight:600}
footer{background:var(--d);color:#ddd;padding:40px 0;font-size:14px}footer a{color:#fff}
.legal{margin-top:20px;font-size:13px;color:#bbb}
.reveal{opacity:0;transform:translateY(16px);transition:opacity .6s,transform .6s}.reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.reveal{opacity:1;transform:none;transition:none}html{scroll-behavior:auto}.card{transition:none}}
@media (max-width:760px){nav ul{display:none}.hero{padding:48px 0}.hero-split .wrap{grid-template-columns:1fr}.card-ill{display:none}.sec{padding:48px 0}
.callbar{position:fixed;left:12px;right:12px;bottom:12px;z-index:20;justify-content:center;box-shadow:0 8px 24px #0004}body{padding-bottom:80px}}
@media (min-width:761px){.callbar{display:none}}
</style>
</head>
<body>
${opts.demo ? `<div class="demo" role="note">Proposition de site <strong>non officielle</strong> réalisée par ${esc(opts.agencyName)} — démonstration privée, non publiée.</div>` : ""}
<header><div class="wrap nav">
<a class="logo" href="#top"><span>${icon(d.icon, 20)}</span>${esc(c.businessName)}</a>
<nav aria-label="Navigation principale"><ul><li><a href="#services">Services</a></li><li><a href="#zone">Zone</a></li><li><a href="#contact">Contact</a></li></ul></nav>
</div></header>
<main id="top">
<section class="${heroClass}"><div class="wrap"><div>
<div class="badge">${icon(d.icon, 16)} ${esc(c.tradeLabel)}${c.city ? ` · ${esc(c.city)}` : ""}</div>
<h1>${esc(c.tradeLabel)}${c.city ? ` ${esc(inCity(c.city))}` : ""}<br>${esc(c.businessName)}</h1>
<p>${esc(c.intro || `${c.businessName} vous accompagne pour vos travaux${c.zone ? ` ${inCity(c.zone)}` : ""}. Contactez-nous pour en parler et obtenir un devis.`)}</p>
<div class="cta">${call}<a class="btn alt" href="#services">Nos services</a></div>
</div>${d.template === "classique" ? `<div class="card-ill">${icon(d.icon, 96)}</div>` : ""}</div></section>

<section id="services" class="sec"><div class="wrap reveal">
<h2>Nos services</h2>
<div class="grid g2">${c.services.map((s) => `<article class="card"><div class="ic">${icon("check")}</div><h3>${esc(s.title)}${conf(s.toConfirm)}</h3></article>`).join("")}</div>
</div></section>
${photos}
<section id="zone" class="sec alt-bg"><div class="wrap reveal grid g2">
<div><h2>Zone d'intervention</h2><p>${esc(c.zone || "Zone à préciser")}${conf(true)}</p></div>
<ul class="info">
${c.address ? `<li>${icon("pin")}<span>${esc(c.address)}${c.postcode || c.city ? `<br>${esc([c.postcode, c.city].filter(Boolean).join(" "))}` : ""}</span></li>` : ""}
${c.registeredYear ? `<li>${icon("check")}<span>Entreprise immatriculée en ${esc(c.registeredYear)}</span></li>` : ""}
${c.siren ? `<li>${icon("check")}<span>SIREN ${esc(c.siren)}</span></li>` : ""}
</ul></div></section>

<section id="contact" class="sec"><div class="wrap grid g2 reveal">
<div><h2>Contact</h2><ul class="info">
${c.phone ? `<li>${icon("phone")}<a href="${telHref(c.phone)}">${esc(c.phone)}</a></li>` : ""}
${c.email ? `<li>${icon("mail")}<a href="mailto:${esc(c.email)}">${esc(c.email)}</a></li>` : ""}
${c.city ? `<li>${icon("pin")}<span>${esc(c.city)}</span></li>` : ""}
</ul></div>
<form id="f" novalidate>
<label>Nom<input name="name" autocomplete="name" required></label>
<label>Téléphone<input name="phone" type="tel" autocomplete="tel"></label>
<label>E-mail<input name="email" type="email" autocomplete="email" required></label>
<label>Votre besoin<textarea name="message" rows="4" required></textarea></label>
<label class="hp" aria-hidden="true">Ne pas remplir<input name="company_url" tabindex="-1" autocomplete="off"></label>
<p style="font-size:13px;color:#555">Vos informations servent uniquement à répondre à votre demande. Voir <a href="#confidentialite">confidentialité</a>.</p>
<button class="btn" type="submit">Envoyer ma demande</button>
<p class="msg" role="status" aria-live="polite"></p>
</form></div></section>
</main>
<footer><div class="wrap">
<p><strong>${esc(c.businessName)}</strong> — ${esc(c.tradeLabel)}${c.city ? ` ${esc(inCity(c.city))}` : ""}</p>
<div class="legal" id="mentions"><strong>Mentions légales.</strong> Éditeur : ${esc(c.legal.publisher || c.businessName)}${c.siren ? `, SIREN ${esc(c.siren)}` : ""}${c.address ? `, ${esc(c.address)}` : ""}. Directeur de la publication : ${esc(c.legal.director || "[à compléter]")}. Hébergeur : ${esc(c.legal.host || "[à compléter]")}.</div>
<div class="legal" id="confidentialite"><strong>Confidentialité.</strong> Les données du formulaire (nom, coordonnées, message) sont utilisées uniquement pour répondre à votre demande et ne sont ni cédées ni utilisées à d'autres fins. Vous pouvez demander leur suppression à tout moment en nous contactant. Ce site n'utilise pas de cookies de suivi.</div>
</div></footer>
<a class="btn callbar" href="${c.phone ? telHref(c.phone) : "#contact"}">${icon(c.phone ? "phone" : "mail", 18)} ${c.phone ? "Appeler maintenant" : "Demander un devis"}</a>
<script>
(()=>{const io='IntersectionObserver'in window?new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}}),{threshold:.1}):null;
document.querySelectorAll('.reveal').forEach(el=>io?io.observe(el):el.classList.add('in'));
const f=document.getElementById('f'),m=f.querySelector('.msg');
f.addEventListener('submit',async ev=>{ev.preventDefault();if(!f.checkValidity()){m.textContent='Merci de remplir les champs obligatoires.';f.reportValidity();return}
const b=f.querySelector('button');b.disabled=true;m.textContent='Envoi…';
try{const r=await fetch(${JSON.stringify(opts.formEndpoint)},{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))});
m.textContent=r.ok?'Merci, votre demande a bien été envoyée.':'Envoi impossible, merci de réessayer.';if(r.ok)f.reset()}catch{m.textContent='Envoi impossible, merci de réessayer.'}b.disabled=false})})();
</script>
</body>
</html>`;
}



/** Crée (ou régénère) la démo d'un prospect. Renvoie l'id du site. */
export async function generateSite(prospectId: number, override?: { design?: Partial<Design>; content?: Partial<SiteContent> }) {
  const p = await get<Record<string, unknown>>("SELECT * FROM prospects WHERE id=?", prospectId);
  if (!p) throw new Error("Prospect introuvable");
  const s = await getSettings();
  const existing = await get<{ id: number; token: string; version: number; content: string; design: string; html: string; missing: string }>(
    "SELECT id, token, version, content, design, html, missing FROM sites WHERE prospect_id=? ORDER BY id DESC LIMIT 1",
    prospectId,
  );
  const fresh = contentFromProspect(p);
  // Contenu modifié à la main : conservé tel quel. Sinon, les champs déduits du prospect sont recalculés
  // (corrections de mise en forme du nom, de la ville, nouveau téléphone vérifié…).
  const stored = parseJson<Partial<SiteContent>>(existing?.content, {});
  const content: SiteContent = stored.edited
    ? { ...fresh.content, ...stored, ...override?.content }
    : { ...stored, ...fresh.content, ...override?.content };
  const design: Design = { ...designFor(p.trade as string), ...parseJson<Partial<Design>>(existing?.design, {}), ...override?.design };
  const token = existing?.token ?? crypto.randomBytes(12).toString("base64url");
  const html = renderSite(content, design, { demo: true, agencyName: s.agencyName, formEndpoint: `${appUrl()}/api/contact/${token}` });
  const missing = fresh.missing.filter((m) => {
    if (m.startsWith("Photos") && content.photos.length) return false;
    if (m.startsWith("Téléphone") && content.phone) return false;
    if (m.startsWith("E-mail") && content.email) return false;
    if (m.startsWith("Mentions") && content.legal.director && content.legal.host) return false;
    if (m.startsWith("Texte") && content.intro) return false;
    if (m.startsWith("Liste des prestations") && content.services.every((x) => !x.toConfirm)) return false;
    return true;
  });

  if (existing) {
    await batch([
      ["INSERT INTO site_versions (site_id, version, html, note) VALUES (?,?,?,?)", existing.id, existing.version, existing.html, "avant régénération"],
      [
        "UPDATE sites SET design=?, content=?, html=?, missing=?, template=?, status='draft', qa_report=NULL, version=version+1, updated_at=datetime('now') WHERE id=?",
        JSON.stringify(design), JSON.stringify(content), html, JSON.stringify(missing), design.template, existing.id,
      ],
      ["INSERT INTO activity (entity, entity_id, action, detail) VALUES ('site',?,?,?)", existing.id, "Démo régénérée", `v${existing.version + 1}`],
      ["INSERT INTO activity (entity, entity_id, action, detail) VALUES ('prospect',?,?,?)", prospectId, "Étape 5-6 — démo régénérée", `site #${existing.id}`],
    ]);
    return existing.id;
  }
  const r = await run(
    "INSERT INTO sites (prospect_id, token, template, design, content, html, missing) VALUES (?,?,?,?,?,?,?)",
    prospectId, token, design.template, JSON.stringify(design), JSON.stringify(content), html, JSON.stringify(missing),
  );
  const id = r.lastInsertRowid;
  await batch([
    ["UPDATE prospects SET stage='demo', updated_at=datetime('now') WHERE id=? AND stage IN ('new','to_verify','qualified')", prospectId],
    ["INSERT INTO activity (entity, entity_id, action, detail) VALUES ('site',?,?,?)", id, "Démo créée", design.template],
    ["INSERT INTO activity (entity, entity_id, action, detail) VALUES ('prospect',?,?,?)", prospectId, "Étape 5-6 — démo privée générée", `site #${id}`],
  ]);
  return id;
}

/** Version publiable : sans bandeau ni noindex (publication = action manuelle autorisée). */
export async function exportHtml(siteId: number) {
  const site = await get<{ content: string; design: string; token: string }>("SELECT content, design, token FROM sites WHERE id=?", siteId);
  if (!site) throw new Error("Site introuvable");
  return renderSite(parseJson(site.content, {} as SiteContent), parseJson(site.design, {} as Design), {
    demo: false,
    agencyName: (await getSettings()).agencyName,
    formEndpoint: `${appUrl()}/api/contact/${site.token}`,
  });
}
