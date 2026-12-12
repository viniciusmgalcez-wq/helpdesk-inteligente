import { useState } from "react";

import { AnalyzingSteps } from "./components/AnalyzingSteps";
import { ApiKeyGate } from "./components/ApiKeyGate";
import { TicketsPanel } from "./components/TicketsPanel";
import { TriageForm } from "./components/TriageForm";
import { TriageResultCard } from "./components/TriageResult";
import { ApiError, classifyTicket, clearApiKey, getApiKey, openTicket } from "./lib/api";
import type { TriageResult } from "./lib/types";

type Phase = "idle" | "analyzing" | "result";

export default function App() {
  const [authed, setAuthed] = useState(() => Boolean(getApiKey()));
  const [view, setView] = useState<"triage" | "tickets">("triage");
  const [phase, setPhase] = useState<Phase>("idle");
  const [description, setDescription] = useState("");
  const [result, setResult] = useState<TriageResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [opening, setOpening] = useState(false);
  const [opened, setOpened] = useState(false);
  const [ticketsKey, setTicketsKey] = useState(0);

  function handleAuthError(e: unknown) {
    if (e instanceof ApiError && e.status === 401) {
      clearApiKey();
      setAuthed(false);
      setError("Sessão expirada ou chave inválida. Entre novamente.");
      return;
    }
    setError(e instanceof Error ? e.message : "Erro inesperado");
  }

  async function handleClassify(text: string) {
    setDescription(text);
    setPhase("analyzing");
    setError(null);
    setOpened(false);
    setResult(null);
    try {
      const r = await classifyTicket(text);
      setResult(r);
      setPhase("result");
    } catch (e) {
      handleAuthError(e);
      setPhase("idle");
    }
  }

  async function handleOpenTicket() {
    if (!result) return;
    setOpening(true);
    try {
      await openTicket(result, description);
      setOpened(true);
      setTicketsKey((k) => k + 1);
    } catch (e) {
      handleAuthError(e);
    } finally {
      setOpening(false);
    }
  }

  function logout() {
    clearApiKey();
    setAuthed(false);
  }

  function reset() {
    setPhase("idle");
    setResult(null);
    setError(null);
    setOpened(false);
  }

  return (
    <div className="min-h-screen">
      <header className="border-b border-white/5">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-5 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 shadow-lg shadow-indigo-950/50">
              <svg className="h-5 w-5 text-white" viewBox="0 0 20 20" fill="currentColor">
                <path d="M10 2a1 1 0 0 1 1 1v1.06a6 6 0 0 1 4.94 4.94H17a1 1 0 1 1 0 2h-1.06A6 6 0 0 1 11 15.94V17a1 1 0 1 1-2 0v-1.06A6 6 0 0 1 4.06 11H3a1 1 0 1 1 0-2h1.06A6 6 0 0 1 9 4.06V3a1 1 0 0 1 1-1Zm-1 4.1a4 4 0 1 0 2 0V9a1 1 0 1 1-2 0V6.1Z" />
              </svg>
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight text-white sm:text-lg">
                Helpdesk Inteligente
              </h1>
              <p className="text-xs text-slate-400">Triagem e roteamento automático de chamados</p>
            </div>
          </div>
          {authed && (
            <div className="flex items-center gap-2">
              <nav className="flex items-center gap-1 rounded-full border border-white/10 bg-white/5 p-1">
                {(
                  [
                    ["triage", "Nova triagem"],
                    ["tickets", "Tickets"],
                  ] as const
                ).map(([key, label]) => (
                  <button
                    key={key}
                    onClick={() => setView(key)}
                    className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
                      view === key
                        ? "bg-indigo-500/30 text-indigo-100"
                        : "text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {label}
                  </button>
                ))}
              </nav>
              <button
                onClick={logout}
                className="rounded-full border border-white/10 px-3 py-1.5 text-xs text-slate-400 transition hover:border-rose-500/40 hover:text-rose-200"
              >
                Sair
              </button>
            </div>
          )}
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
        {!authed ? (
          <ApiKeyGate onUnlocked={() => setAuthed(true)} />
        ) : view === "triage" ? (
          <>
            <section className="mb-8 text-center">
              <h2 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">
                Descreva o problema.{" "}
                <span className="bg-gradient-to-r from-indigo-400 to-violet-400 bg-clip-text text-transparent">
                  A IA faz o resto.
                </span>
              </h2>
              <p className="mx-auto mt-3 max-w-xl text-sm leading-relaxed text-slate-400">
                Classificação de urgência, categoria e equipamento em JSON estruturado — com uma
                solução imediata sugerida antes de abrir o ticket.
              </p>
            </section>

            {phase === "analyzing" && <AnalyzingSteps />}

            {phase === "idle" && (
              <>
                <TriageForm onClassify={handleClassify} disabled={false} />
                {error && (
                  <div className="animate-fade-up mt-4 rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200">
                    {error}
                  </div>
                )}
              </>
            )}

            {phase === "result" && result && (
              <TriageResultCard
                result={result}
                opening={opening}
                opened={opened}
                onOpenTicket={handleOpenTicket}
                onReset={reset}
              />
            )}
          </>
        ) : (
          <TicketsPanel refreshKey={ticketsKey} onAuthError={handleAuthError} />
        )}
      </main>

      <footer className="border-t border-white/5 py-6 text-center text-xs text-slate-600">
        Projeto 2 — Triagem Automática de Chamados · Nemotron via OpenRouter · Structured Outputs
      </footer>
    </div>
  );
}
