"use client";
import { useActionState } from "react";
import { login } from "../actions";

export default function LoginPage() {
  const [state, action, pending] = useActionState(login, null);
  return (
    <main className="grid min-h-dvh place-items-center p-4">
      <form action={action} className="grid w-full max-w-sm gap-4 rounded-2xl border border-line bg-card p-6">
        <h1 className="text-xl font-bold">Agence Web AI</h1>
        <label>
          Mot de passe
          <input name="password" type="password" autoComplete="current-password" required autoFocus />
        </label>
        {state?.error && <p className="text-sm text-bad" role="alert">{state.error}</p>}
        <button disabled={pending} className="min-h-11 rounded-xl bg-brand font-semibold text-white disabled:opacity-50">
          {pending ? "Connexion…" : "Se connecter"}
        </button>
      </form>
    </main>
  );
}
