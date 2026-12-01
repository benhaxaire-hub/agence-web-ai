import "server-only";
import crypto from "node:crypto";
import Anthropic from "@anthropic-ai/sdk";
import { get, run } from "./db";
import { getSettings } from "./settings";

/**
 * Seul point d'accès aux modèles Claude. Garde-fous :
 * - désactivé par défaut (Paramètres > IA) et sans clé => repli sur les modèles déterministes ;
 * - budget mensuel vérifié AVANT chaque appel ;
 * - cache par empreinte (même entrée = zéro appel) ;
 * - consommation réelle lue dans response.usage (jamais estimée/inventée).
 */

// Tarifs publics USD / million de tokens (entrée, sortie). À mettre à jour si Anthropic les change.
const PRICES: Record<string, [number, number]> = {
  "claude-haiku-5-5": [0.1, 0.5],
  "claude-sonnet-5-5": [2, 10],
  "claude-opus-5-5": [4, 20],
};

export async function aiAvailable() {
  const s = await getSettings();
  return s.ai.enabled && !!(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN);
}

export async function monthSpendUsd(): Promise<number> {
  const r = await get<{ c: number | null }>(
    "SELECT SUM(cost_usd) c FROM ai_calls WHERE created_at >= date('now','start of month')",
  );
  return r?.c ?? 0;
}

export class BudgetError extends Error {}

export async function complete(opts: {
  agent: string;
  tier: "simple" | "complex";
  system: string;
  prompt: string;
  maxTokens?: number;
  prospectId?: number;
  siteId?: number;
}): Promise<string> {
  const s = await getSettings();
  if (!await aiAvailable()) throw new Error("IA désactivée ou clé API absente");
  const model = opts.tier === "simple" ? s.ai.simpleModel : s.ai.complexModel;

  const hash = crypto.createHash("sha256").update([model, opts.system, opts.prompt].join("\u0000")).digest("hex");
  const cached = await get<{ response: string }>("SELECT response FROM ai_cache WHERE hash=?", hash);
  if (cached) {
    await run(
      "INSERT INTO ai_calls (agent, model, input_tokens, output_tokens, cost_usd, from_cache, prospect_id, site_id) VALUES (?,?,0,0,0,1,?,?)",
      opts.agent, model, opts.prospectId ?? null, opts.siteId ?? null,
    );
    return cached.response;
  }

  if (await monthSpendUsd() >= s.ai.monthlyBudgetUsd) {
    throw new BudgetError(`Budget IA mensuel atteint (${s.ai.monthlyBudgetUsd} $)`);
  }

  const client = new Anthropic();
  const response = await client.messages.create({
    model,
    max_tokens: opts.maxTokens ?? 2000,
    // Tâches courtes de rédaction : effort bas = moins de tokens.
    output_config: { effort: "low" },
    system: opts.system,
    messages: [{ role: "user", content: opts.prompt }],
  });

  const u = response.usage;
  const [pin, pout] = PRICES[model] ?? [0, 0];
  const cost = ((u.input_tokens ?? 0) * pin + (u.output_tokens ?? 0) * pout) / 1e6;
  await run(
    "INSERT INTO ai_calls (agent, model, input_tokens, output_tokens, cache_read_tokens, cost_usd, prospect_id, site_id) VALUES (?,?,?,?,?,?,?,?)",
    opts.agent, model, u.input_tokens ?? null, u.output_tokens ?? null, u.cache_read_input_tokens ?? null,
    PRICES[model] ? cost : null, opts.prospectId ?? null, opts.siteId ?? null,
  );

  if (response.stop_reason === "refusal") throw new Error("Le modèle a décliné la demande");
  const text = response.content.flatMap((b) => (b.type === "text" ? [b.text] : [])).join("").trim();
  if (!text) throw new Error("Réponse IA vide");
  await run("INSERT OR REPLACE INTO ai_cache (hash, response) VALUES (?,?)", hash, text);
  return text;
}
