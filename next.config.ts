import type { NextConfig } from "next";

// App d'administration 100 % dynamique (SQLite + session) : pas de Cache Components.
const nextConfig: NextConfig = {
  serverExternalPackages: ["@anthropic-ai/sdk"],
  turbopack: {
    rules: {
      "*.css": { loaders: ["@tailwindcss/turbopack"], as: "*.css" },
    },
  },
  poweredByHeader: false,
};

export default nextConfig;
