import type { MetadataRoute } from "next";

// PWA minimale : installation sur l'écran d'accueil du téléphone (pas de service worker :
// l'app a besoin du serveur pour fonctionner, un mode hors-ligne n'apporterait rien).
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Agence Web AI",
    short_name: "Agence",
    start_url: "/",
    display: "standalone",
    background_color: "#f6f7fb",
    theme_color: "#3b5bfd",
    lang: "fr",
    icons: [{ src: "/icon.svg", sizes: "any", type: "image/svg+xml" }],
  };
}
