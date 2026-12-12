import { useCallback, useEffect, useState } from "react";

import { listTickets, updateTicketStatus } from "../lib/api";
import type { Ticket } from "../lib/types";
import { CategoryBadge, StatusBadge, UrgencyBadge } from "./Badges";

const STATUS_OPTIONS: { value: Ticket["status"]; label: string }[] = [
  { value: "open", label: "Aberto" },
  { value: "in_progress", label: "Em andamento" },
  { value: "resolved", label: "Resolvido" },
];

export function TicketsPanel({
  refreshKey,
  onAuthError,
}: {
  refreshKey: number;
  onAuthError?: (e: unknown) => void;
}) {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [urgencyFilter, setUrgencyFilter] = useState<string>("all");
  const [updatedAt, setUpdatedAt] = useState<Date | null>(null);

  const load = useCallback(async (showSpinner = true) => {
    if (showSpinner) setLoading(true);
    setError(null);
    try {
      setTickets(await listTickets());
      setUpdatedAt(new Date());
    } catch (e) {
      onAuthError?.(e);
      setError(e instanceof Error ? e.message : "Erro ao carregar tickets");
    } finally {
      setLoading(false);
    }
  }, [onAuthError]);

  useEffect(() => {
    void load();
    // Polling: atualiza a lista a cada 5s enquanto a aba estiver visível.
    const id = setInterval(() => {
      if (!document.hidden) void load(false);
    }, 5000);
    return () => clearInterval(id);
  }, [load, refreshKey]);

  const counts = { open: 0, in_progress: 0, resolved: 0 };
  for (const t of tickets) counts[t.status]++;

  async function changeStatus(ticket: Ticket, status: Ticket["status"]) {
    setTickets((ts) => ts.map((t) => (t.id === ticket.id ? { ...t, status } : t)));
    try {
      await updateTicketStatus(ticket.id, status);
    } catch {
      void load();
    }
  }

  const visible =
    urgencyFilter === "all" ? tickets : tickets.filter((t) => t.urgency === urgencyFilter);

  return (
    <div className="animate-fade-up rounded-2xl border border-white/10 bg-white/5 p-6 shadow-2xl shadow-indigo-950/40 backdrop-blur-sm sm:p-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-semibold text-white">Tickets abertos</h2>
          <p className="text-xs text-slate-500">
            {updatedAt
              ? `Atualizado às ${updatedAt.toLocaleTimeString("pt-BR")} · atualiza a cada 5s`
              : "Atualiza a cada 5s"}
          </p>
        </div>
        <div className="flex items-center gap-1 rounded-full border border-white/10 bg-slate-900/60 p-1">
          {["all", "critical", "high", "medium", "low"].map((u) => (
            <button
              key={u}
              onClick={() => setUrgencyFilter(u)}
              className={`rounded-full px-3 py-1 text-xs font-medium transition ${
                urgencyFilter === u
                  ? "bg-indigo-500/30 text-indigo-200"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              {u === "all" ? "Todos" : u}
            </button>
          ))}
        </div>
      </div>

      <div className="mt-6 grid grid-cols-3 gap-3">
        {(
          [
            ["open", "Abertos"],
            ["in_progress", "Em andamento"],
            ["resolved", "Resolvidos"],
          ] as const
        ).map(([status, label]) => (
          <div
            key={status}
            className="rounded-xl border border-white/10 bg-slate-900/50 p-4 text-center"
          >
            <p className="text-2xl font-bold text-white">{counts[status]}</p>
            <p className="mt-0.5 text-xs font-medium text-slate-400">{label}</p>
          </div>
        ))}
      </div>

      {loading && <p className="mt-8 text-center text-sm text-slate-400">Carregando tickets...</p>}

      {error && (
        <div className="mt-8 rounded-xl border border-rose-500/30 bg-rose-500/10 p-4 text-sm text-rose-200">
          {error}
        </div>
      )}

      {!loading && !error && visible.length === 0 && (
        <div className="mt-10 mb-6 text-center">
          <p className="text-slate-400">Nenhum ticket por aqui ainda.</p>
          <p className="mt-1 text-sm text-slate-500">
            Faça uma triagem na aba <b>Nova triagem</b> para criar o primeiro.
          </p>
        </div>
      )}

      <div className="mt-6 space-y-4">
        {visible.map((t) => (
          <article
            key={t.id}
            className="rounded-xl border border-white/10 bg-slate-900/50 p-5 transition hover:border-white/20"
          >
            <div className="flex flex-wrap items-center gap-2">
              <UrgencyBadge urgency={t.urgency} />
              <CategoryBadge category={t.category} />
              <StatusBadge status={t.status} />
              <span className="ml-auto text-xs text-slate-500">
                {new Date(t.created_at).toLocaleString("pt-BR")}
              </span>
            </div>
            <p className="mt-3 text-sm leading-relaxed text-slate-200">{t.summary}</p>
            <p className="mt-2 text-xs text-slate-500">
              Equipamento: <span className="text-slate-300">{t.equipment}</span>
              {t.team && (
                <>
                  {" · "}Equipe: <span className="text-violet-300">{t.team}</span>
                </>
              )}
            </p>
            <details className="mt-3">
              <summary className="cursor-pointer text-xs font-medium text-indigo-400 hover:text-indigo-300">
                Ver descrição original e solução sugerida
              </summary>
              <p className="mt-2 text-xs leading-relaxed text-slate-400">{t.description}</p>
              <p className="mt-2 rounded-lg border border-emerald-500/20 bg-emerald-500/5 p-3 text-xs leading-relaxed text-emerald-100/80">
                {t.suggested_solution}
              </p>
            </details>
            <div className="mt-4 flex items-center gap-2">
              {STATUS_OPTIONS.map((opt) => (
                <button
                  key={opt.value}
                  onClick={() => changeStatus(t, opt.value)}
                  disabled={t.status === opt.value}
                  className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                    t.status === opt.value
                      ? "cursor-default border-indigo-500/40 bg-indigo-500/20 text-indigo-200"
                      : "border-white/10 bg-white/5 text-slate-400 hover:bg-white/10 hover:text-slate-200"
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
