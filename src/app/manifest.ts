import type { MetadataRoute } from "next";

// PWA minimale : installation sur l'écran d'accueil du téléphone ou comme application sur PC (pas de service worker :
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
    // PNG 192/512 : exigés par Chrome/Edge pour proposer l'installation sur ordinateur.
    icons: [
      { src: "/icon.svg", sizes: "any", type: "image/svg+xml" },
      { src: "/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icon-512.png", sizes: "512x512", type: "image/png" },
    ],
  };
}
