// Exécute la file de tâches à intervalle régulier en appelant /api/cron.
// Usage : APP_URL=http://localhost:3000 CRON_SECRET=... node scripts/worker.mjs [minutes]
//         node scripts/worker.mjs --once   (une seule exécution : service cron Railway)
const url = (process.env.APP_URL || "http://localhost:3000").replace(/\/$/, "");
const secret = process.env.CRON_SECRET;
const once = process.argv.includes("--once");
const every = Number(process.argv.find((a) => /^\d+$/.test(a)) || 10) * 60_000;
if (!secret) { console.error("CRON_SECRET manquant"); process.exit(1); }
async function tick() {
  try {
    const r = await fetch(`${url}/api/cron`, { method: "POST", headers: { Authorization: `Bearer ${secret}` } });
    const j = await r.json().catch(() => ({}));
    console.log(new Date().toISOString(), r.status, `${j.ran?.length ?? 0} tâche(s)`);
  } catch (e) { console.error(new Date().toISOString(), e.message); }
}
await tick();
if (!once) setInterval(tick, every);
