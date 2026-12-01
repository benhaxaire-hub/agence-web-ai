# Audit des outils — 2026-12-01

Méthode : dépôts clonés en lecture seule (sans exécuter de code), versions vérifiées sur le registre npm.
Critères : utilité réelle, maintenance, licence, dépendances, permissions, coût, gain en tokens.

## Retenus et installés
| Outil | Version | Licence | Catégorie | Pourquoi | Risques |
|---|---|---|---|---|---|
| Next.js | 16.4.6 | MIT | Indispensable | UI + API + server actions en un projet | Breaking changes v16 → docs locales lues (`node_modules/next/dist/docs`) |
| React | 19.3.0 | MIT | Indispensable | — | — |
| Tailwind CSS | 4.3.3 | MIT | Indispensable | UI mobile rapide sans librairie de composants | — |
| TypeScript | 5.9.3 | Apache-2.0 | Indispensable | Typage | — |
| @libsql/client | 0.18.0 | MIT | Indispensable | SQLite local **ou** Turso distant (hébergement gratuit) | Binaire natif pour le mode fichier (linux-x64 inclus) |
| @anthropic-ai/sdk | 1.15.0 | MIT | Utile | Seul accès IA, usage réel des tokens | Clé API en variable d'env uniquement |
| Playwright | 1.63.0 (dev) | Apache-2.0 | Indispensable | E2E + QA navigateur des démos | Dev uniquement |
| Skill `frontend-design` (anthropics/skills @ commit dans `SOURCE_COMMIT`) | 2026-11-16 | Apache-2.0 | Utile | Guide de design pour faire évoluer les templates avec Claude Code | Texte seul : aucune commande, aucun réseau (vérifié) |

## Hébergement gratuit évalué (déc. 2026)
| Option | Verdict |
|---|---|
| **Render Free + Turso Free** | ✅ retenu : 0 €, pas d'administration ; veille après 15 min |
| Koyeb Free | ❌ pas de volume persistant sur l'instance gratuite |
| Oracle Cloud Always Free | ⚠️ gratuit mais carte bancaire, administration serveur, VM « inactives » récupérées |
| Fly.io | ⚠️ gratuité pour nouveaux comptes non confirmée |
| Vercel Hobby | ❌ usage commercial interdit + pas de disque |

## Sources de données (API publiques, sans clé)
| Source | Licence | Usage | Statut |
|---|---|---|---|
| API Recherche d'entreprises (`recherche-entreprises.api.gouv.fr`) | Licence Ouverte 2.0 | Identité, SIREN, NAF, adresse, ancienneté | ✅ testée (résultats réels) |
| Overpass / OpenStreetMap | ODbL | Téléphone, site, e-mail publiés | ⚠️ codée, non testée (réseau du conteneur) |

## Examinés, non installés
| Outil | Catégorie | Raison |
|---|---|---|
| anthropics/skills `webapp-testing` | Facultatif | Redondant avec nos scripts Playwright |
| anthropics/skills `pdf`, `docx`, `xlsx`, `pptx` | Facultatif | Devis via impression navigateur ; utiles plus tard pour export comptable |
| anthropics/skills `mcp-builder`, `skill-creator` | Facultatif | Pas de MCP sur mesure nécessaire aujourd'hui |
| claude-plugins-official `frontend-design` | Facultatif | Même contenu que le skill installé |
| claude-plugins-official `code-review`, `security-guidance`, `code-simplifier` | Utiles | Disponibles à la demande (`/code-review`, `/security-review` déjà fournis par Claude Code) — pas d'installation permanente |
| claude-plugins-official `typescript-lsp` | Utile | Gain de précision, mais demande un serveur LSP local ; à activer sur le poste de dev |
| MCP `fetch` | Facultatif | Le code fait ses propres requêtes avec cache ; inutile pour l'app |
| MCP `filesystem`, `git`, `memory`, `time`, `sequentialthinking`, `everything` | À éviter | Déjà couverts par Claude Code (fichiers, git) ou sans valeur ici ; `memory` dupliquerait `PROJECT_STATE.md` |
| Vercel AI SDK (`vercel/ai`) | À éviter (ici) | Abstraction multi-fournisseurs inutile pour 1 appel ; le SDK Anthropic suffit |
| Supabase | Facultatif | Prévu si multi-utilisateur ; aujourd'hui compte + réseau + coût sans besoin |
| Auth.js / Clerk | À éviter | Surdimensionné pour 1 utilisateur ; Clerk payant au-delà du gratuit |
| Frameworks multi-agents LLM (LangGraph, CrewAI, AutoGen) | À éviter | Multiplient les appels LLM pour des tâches déterministes |
| CRM open source (Twenty, EspoCRM, SuiteCRM) | À éviter | Lourds (Postgres/Redis/PHP), pipeline à 12 étapes intégré en ~100 lignes |
| Générateurs de sites (Astro, Eleventy) | Facultatif | Un template HTML paramétré suffit ; Astro envisageable pour des sites multi-pages |
| Scraping Google Maps / Pages Jaunes | À éviter | Contraire aux CGU, risque juridique |
| Google Places API | Facultatif | Payante ; à évaluer si les sources ouvertes manquent de téléphones |
| pdf-lib / Puppeteer (PDF serveur) | Facultatif | Remplacé par l'impression navigateur |

## Gains en tokens
- 4 agents sur 5 sans IA → 0 token par prospect, par site, par test.
- Règles centralisées dans `AGENTS.md` (importé par `CLAUDE.md`) + état court dans `PROJECT_STATE.md`.
- Aucun MCP installé → pas de définitions d'outils supplémentaires dans le contexte.
