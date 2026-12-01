// AGENT DESIGNER — règles déterministes : métier -> palette, template, typographie, icônes.
// Zéro appel IA : une table de design couvre 100 % des cas courants.

export type TemplateKey = "classique" | "impact" | "epure";

export interface Design {
  template: TemplateKey;
  primary: string;
  accent: string;
  dark: string;
  light: string;
  font: "sans" | "serif" | "rounded";
  radius: number;
  icon: string; // nom d'icône SVG interne
}

const BY_TRADE: Record<string, Omit<Design, "template"> & { template: TemplateKey }> = {
  plombier: { template: "impact", primary: "#0b5fff", accent: "#00b3a4", dark: "#0b1b33", light: "#f2f7ff", font: "sans", radius: 14, icon: "drop" },
  electricien: { template: "impact", primary: "#f5b301", accent: "#1f6feb", dark: "#121212", light: "#fffaf0", font: "sans", radius: 10, icon: "bolt" },
  couvreur: { template: "classique", primary: "#b33a2b", accent: "#2f4858", dark: "#1d2327", light: "#faf6f4", font: "sans", radius: 8, icon: "roof" },
  menuisier: { template: "classique", primary: "#8a5a2b", accent: "#3e6b48", dark: "#2b1d12", light: "#fbf7f1", font: "serif", radius: 6, icon: "saw" },
  peintre: { template: "epure", primary: "#7b3fe4", accent: "#ff7a59", dark: "#1e1530", light: "#faf7ff", font: "rounded", radius: 18, icon: "brush" },
  macon: { template: "classique", primary: "#c2671b", accent: "#3d4a5c", dark: "#22252b", light: "#f7f5f2", font: "sans", radius: 6, icon: "brick" },
  paysagiste: { template: "epure", primary: "#2f8f46", accent: "#c9a227", dark: "#13261a", light: "#f3faf4", font: "rounded", radius: 20, icon: "leaf" },
  nettoyage: { template: "epure", primary: "#0096c7", accent: "#48cae4", dark: "#0a2a3a", light: "#f0fbff", font: "rounded", radius: 16, icon: "sparkle" },
  garage: { template: "impact", primary: "#d62828", accent: "#fcbf49", dark: "#111418", light: "#f6f6f7", font: "sans", radius: 8, icon: "wrench" },
  renovation: { template: "classique", primary: "#2a6f97", accent: "#e09f3e", dark: "#14213d", light: "#f5f8fb", font: "sans", radius: 10, icon: "house" },
};

export function designFor(trade: string | null | undefined, override?: Partial<Design>): Design {
  const base = BY_TRADE[trade ?? ""] ?? BY_TRADE.renovation;
  return { ...base, ...override };
}

export const TEMPLATES: { key: TemplateKey; label: string }[] = [
  { key: "classique", label: "Classique (artisan de confiance)" },
  { key: "impact", label: "Impact (dépannage, urgence)" },
  { key: "epure", label: "Épuré (services, bien-être)" },
];

export const ICONS: Record<string, string> = {
  drop: '<path d="M12 2.7C8 7.4 5 11 5 14.5a7 7 0 0 0 14 0C19 11 16 7.4 12 2.7z"/>',
  bolt: '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
  roof: '<path d="M3 11 12 4l9 7M5 10v10h14V10"/>',
  saw: '<path d="M3 17 17 3l4 4L7 21H3z"/>',
  brush: '<path d="M14 3l7 7-8 8-7-7zM6 13l-3 8 8-3"/>',
  brick: '<path d="M3 5h18v14H3zM3 12h18M9 5v7M15 12v7"/>',
  leaf: '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15M5 19 14 10"/>',
  sparkle: '<path d="M12 3v6M12 15v6M3 12h6M15 12h6"/>',
  wrench: '<path d="M14 6a4 4 0 0 0 5 5L10 20l-4-4 9-9a4 4 0 0 0-1-1z"/>',
  house: '<path d="M3 11 12 4l9 7v9H3z"/>',
  check: '<path d="m5 12 5 5 9-10"/>',
  phone: '<path d="M5 3h4l2 5-3 2a11 11 0 0 0 6 6l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2"/>',
  pin: '<path d="M12 21s-7-6-7-11a7 7 0 0 1 14 0c0 5-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
  mail: '<path d="M3 5h18v14H3zM3 6l9 7 9-7"/>',
};
