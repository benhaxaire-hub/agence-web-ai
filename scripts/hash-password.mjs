// Génère ADMIN_PASSWORD_HASH (scrypt) : node scripts/hash-password.mjs "mon mot de passe"
import crypto from "node:crypto";
const pw = process.argv[2];
if (!pw || pw.length < 12) { console.error("Mot de passe de 12 caractères minimum requis"); process.exit(1); }
const salt = crypto.randomBytes(16).toString("hex");
console.log(`ADMIN_PASSWORD_HASH=scrypt:${salt}:${crypto.scryptSync(pw, salt, 64).toString("hex")}`);
console.log(`SESSION_SECRET=${crypto.randomBytes(32).toString("base64url")}`);
console.log(`CRON_SECRET=${crypto.randomBytes(24).toString("base64url")}`);
