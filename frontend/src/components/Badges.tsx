import type { Category, TicketStatus, Urgency } from "../lib/types";

const URGENCY_STYLES: Record<Urgency, { label: string; classes: string }> = {
  low: { label: "Baixa", classes: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30" },
  medium: { label: "Média", classes: "bg-amber-500/15 text-amber-300 border-amber-500/30" },
  high: { label: "Alta", classes: "bg-orange-500/15 text-orange-300 border-orange-500/30" },
  critical: { label: "Crítica", classes: "bg-rose-500/15 text-rose-300 border-rose-500/30" },
};

const CATEGORY_LABELS: Record<Category, string> = {
  hardware: "Hardware",
  software: "Software",
  rede: "Rede",
  acesso: "Acesso",
  outros: "Outros",
};

const STATUS_STYLES: Record<TicketStatus, { label: string; classes: string }> = {
  open: { label: "Aberto", classes: "bg-sky-500/15 text-sky-300 border-sky-500/30" },
  in_progress: {
    label: "Em andamento",
    classes: "bg-violet-500/15 text-violet-300 border-violet-500/30",
  },
  resolved: { label: "Resolvido", classes: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30" },
};

export function UrgencyBadge({ urgency }: { urgency: Urgency }) {
  const s = URGENCY_STYLES[urgency];
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold ${s.classes}`}
    >
      <span className="h-1.5 w-1.5 rounded-full bg-current" />
      {s.label}
    </span>
  );
}

export function CategoryBadge({ category }: { category: Category }) {
  return (
    <span className="inline-flex items-center rounded-full border border-indigo-500/30 bg-indigo-500/15 px-3 py-1 text-xs font-semibold text-indigo-300">
      {CATEGORY_LABELS[category]}
    </span>
  );
}

export function StatusBadge({ status }: { status: TicketStatus }) {
  const s = STATUS_STYLES[status];
  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${s.classes}`}
    >
      {s.label}
    </span>
  );
}
