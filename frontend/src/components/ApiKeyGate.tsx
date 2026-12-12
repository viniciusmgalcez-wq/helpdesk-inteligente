import { useState, type FormEvent } from "react";

import { ApiError, verifyApiKey } from "../lib/api";

export function ApiKeyGate({ onUnlocked }: { onUnlocked: () => void }) {
  const [key, setKey] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await verifyApiKey(key);
      onUnlocked();
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setError("Chave inválida. Confira HELPDESK_API_KEY no arquivo .env.");
      } else {
        setError(err instanceof Error ? err.message : "Não foi possível validar a chave");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-md animate-fade-up rounded-2xl border border-white/10 bg-white/5 p-8 shadow-2xl shadow-indigo-950/40 backdrop-blur-sm">
      <h2 className="text-xl font-semibold text-white">Acesso ao helpdesk</h2>
      <p className="mt-2 text-sm leading-relaxed text-slate-400">
        Informe a <span className="text-slate-200">HELPDESK_API_KEY</span> definida no{" "}
        <code className="rounded bg-slate-900 px-1.5 py-0.5 text-xs text-indigo-300">.env</code>{" "}
        da raiz do projeto. A chave fica só nesta sessão do navegador.
      </p>
      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <label className="block text-xs font-medium uppercase tracking-wide text-slate-500">
          API key
          <input
            type="password"
            autoComplete="off"
            value={key}
            onChange={(e) => setKey(e.target.value)}
            className="mt-2 w-full rounded-xl border border-white/10 bg-slate-950/80 px-4 py-3 text-sm text-slate-100 outline-none ring-indigo-500/40 placeholder:text-slate-600 focus:ring-2"
            placeholder="Cole a chave aqui"
            required
            minLength={8}
          />
        </label>
        {error && (
          <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-200">
            {error}
          </div>
        )}
        <button
          type="submit"
          disabled={loading || key.trim().length < 8}
          className="w-full rounded-xl bg-indigo-500 px-4 py-3 text-sm font-semibold text-white transition hover:bg-indigo-400 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? "Validando..." : "Entrar"}
        </button>
      </form>
    </div>
  );
}
