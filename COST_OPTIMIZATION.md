# Stratégie d'économie (tokens, API, temps)

## Coût d'exploitation actuel
| Poste | Coût |
|---|---|
| Prospection (SIRENE + OSM) | 0 € (API publiques, cache 72 h) |
| Design, génération, QA | 0 € (code déterministe, aucun token) |
| E-mails | 0 € sans IA ; avec IA ≈ 0,0002 $ / e-mail (Haiku 5.5 : ~400 tokens in / 250 out) |
| Hébergement | VPS ~4-6 €/mois (aucune base ni service tiers) |

## Mécanismes en place
1. **Déterministe d'abord** : seul `sales.draftEmail` peut appeler l'IA, et seulement si activée.
2. **Modèle adapté** : `simpleModel` (Haiku 5.5) pour la rédaction ; `complexModel` réservé (non utilisé aujourd'hui).
3. **Cache** : `ai_cache` (empreinte modèle+prompt → réponse) ; `http_cache` (sources 72 h).
4. **Budget bloquant** : vérifié avant chaque appel (`BudgetError`), alerte à 80 % sur la page Agents.
5. **Tokens réels uniquement** : lus dans `response.usage`, jamais estimés.
6. **Orchestrateur** : dédoublonnage des tâches, quotas journaliers par agent, 3 tentatives max, enchaînements fixes (pas de boucle).
7. **Effort bas** (`output_config.effort: "low"`) + `max_tokens` borné.

## Pour Claude Code (développement)
- `CLAUDE.md` → `AGENTS.md` : règles centralisées, chargées une fois.
- Reprise via `PROJECT_STATE.md` + `TASKS.md` sans relire le code.
- Un seul skill installé (`frontend-design`, texte seul) pour les évolutions de templates.
- Lire un agent = lire un fichier de `src/lib/agents/`.
