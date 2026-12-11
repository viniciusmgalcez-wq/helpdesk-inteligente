import { CategoryBadge, UrgencyBadge } from "./Badges";
import { ConfidenceBar } from "./ConfidenceBar";
import type { TriageResult } from "../lib/types";

interface Props {
  result: TriageResult;
  opening: boolean;
  opened: boolean;
  onOpenTicket: () => void;
  onReset: () => void;
}

export function TriageResultCard({ result, opening, opened, onOpenTicket, onReset }: Props) {
  return (
    <div className="animate-fade-up space-y-4">
      <div className="rounded-2xl border border-white/10 bg-white/5 p-6 shadow-2xl shadow-indigo-950/40 backdrop-blur-sm sm:p-8">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-semibold text-white">Resultado da triagem</h2>
          <span className="rounded-full border border-white/10 bg-slate-900/60 px-3 py-1 text-xs text-slate-400">
            {result.model === "heuristic-fallback" ? "modo heurístico" : result.model}
          </span>
        </div>

        <div className="mt-5 flex flex-wrap items-center gap-2">
          <UrgencyBadge urgency={result.urgency} />
          <CategoryBadge category={result.category} />
        </div>

        <dl className="mt-6 grid gap-5 sm:grid-cols-2">
          <div className="rounded-xl border border-white/10 bg-slate-900/50 p-4">
            <dt className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Equipamento afetado
            </dt>
            <dd className="mt-1.5 flex items-center gap-2 text-sm font-medium text-slate-100">
              <svg className="h-4 w-4 shrink-0 text-indigo-400" viewBox="0 0 20 20" fill="currentColor">
                <path d="M3 4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h5v1H6v2h8v-2h-2v-1h5a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2H3Z" />
              </svg>
              {result.equipment}
            </dd>
          </div>
          <div className="rounded-xl border border-white/10 bg-slate-900/50 p-4">
            <dt className="text-xs font-medium uppercase tracking-wider text-slate-500">
              Confiança da classificação
            </dt>
            <dd className="mt-3">
              <ConfidenceBar value={result.confidence} />
            </dd>
          </div>
        </dl>

        <div className="mt-5 rounded-xl border border-white/10 bg-slate-900/50 p-4">
          <dt className="text-xs font-medium uppercase tracking-wider text-slate-500">Resumo</dt>
          <p className="mt-1.5 text-sm leading-relaxed text-slate-200">{result.summary}</p>
        </div>

        <div className="mt-5 rounded-xl border border-violet-500/20 bg-violet-500/5 p-4">
          <dt className="flex items-center gap-2 text-xs font-medium uppercase tracking-wider text-violet-300">
            <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
              <path d="M7 4a3 3 0 1 1 6 0v1h2a1 1 0 0 1 1 1v3a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V6a1 1 0 0 1 1-1h2V4Zm2 1h2V4a1 1 0 1 0-2 0v1Zm-5 9.5a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1V16a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-1.5Z" />
            </svg>
            Encaminhado para a equipe
          </dt>
          <p className="mt-2 text-sm font-semibold text-violet-100">{result.team}</p>
          <p className="mt-0.5 text-xs text-violet-200/70">{result.team_description}</p>
        </div>

        <div className="mt-5 rounded-xl border border-emerald-500/20 bg-emerald-500/5 p-4">
          <dt className="flex items-center gap-2 text-xs font-medium uppercase tracking-wider text-emerald-400">
            <svg className="h-4 w-4" viewBox="0 0 20 20" fill="currentColor">
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 1 0 0-16 8 8 0 0 0 0 16Zm3.7-9.3a1 1 0 0 0-1.4-1.4L9 10.6 7.7 9.3a1 1 0 0 0-1.4 1.4l2 2a1 1 0 0 0 1.4 0l4-4Z"
                clipRule="evenodd"
              />
            </svg>
            Solução imediata sugerida — tente antes de abrir o ticket
          </dt>
          <p className="mt-2 text-sm leading-relaxed text-emerald-100/90">
            {result.suggested_solution}
          </p>
        </div>

        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <button
            onClick={onOpenTicket}
            disabled={opening || opened}
            className="flex-1 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-emerald-950/40 transition enabled:hover:from-emerald-400 enabled:hover:to-teal-400 enabled:active:scale-[0.99] disabled:opacity-50"
          >
            {opened ? "Ticket aberto com sucesso" : opening ? "Abrindo ticket..." : "Confirmar e abrir ticket"}
          </button>
          <button
            onClick={onReset}
            disabled={opening}
            className="rounded-xl border border-white/10 bg-white/5 px-6 py-3 text-sm font-medium text-slate-300 transition hover:bg-white/10 disabled:opacity-40"
          >
            Nova triagem
          </button>
        </div>
      </div>

      {opened && (
        <div className="animate-fade-up flex items-center gap-3 rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-sm text-emerald-200">
          <svg className="h-5 w-5 shrink-0" viewBox="0 0 20 20" fill="currentColor">
            <path
              fillRule="evenodd"
              d="M10 18a8 8 0 1 0 0-16 8 8 0 0 0 0 16Zm3.7-9.3a1 1 0 0 0-1.4-1.4L9 10.6 7.7 9.3a1 1 0 0 0-1.4 1.4l2 2a1 1 0 0 0 1.4 0l4-4Z"
              clipRule="evenodd"
            />
          </svg>
          Ticket registrado com todo o contexto estruturado. Acompanhe na aba <b>Tickets</b>.
        </div>
      )}
    </div>
  );
}
