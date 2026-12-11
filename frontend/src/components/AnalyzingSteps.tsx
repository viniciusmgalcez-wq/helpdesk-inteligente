import { useEffect, useState } from "react";

const STEPS = [
  "Interpretando a descrição do problema...",
  "Classificando urgência e categoria...",
  "Identificando o equipamento afetado...",
  "Gerando sugestão de solução imediata...",
];

export function AnalyzingSteps() {
  const [step, setStep] = useState(0);

  useEffect(() => {
    const id = setInterval(() => setStep((s) => Math.min(s + 1, STEPS.length - 1)), 900);
    return () => clearInterval(id);
  }, []);

  return (
    <div className="animate-fade-up rounded-2xl border border-indigo-500/20 bg-indigo-500/5 p-8 backdrop-blur-sm">
      <div className="flex items-center gap-4">
        <div className="flex h-12 w-12 items-center justify-center rounded-full bg-indigo-500/20 animate-pulse-ring">
          <svg className="h-6 w-6 text-indigo-300" viewBox="0 0 20 20" fill="currentColor">
            <path d="M10 2a1 1 0 0 1 1 1v1.06a6 6 0 0 1 4.94 4.94H17a1 1 0 1 1 0 2h-1.06A6 6 0 0 1 11 15.94V17a1 1 0 1 1-2 0v-1.06A6 6 0 0 1 4.06 11H3a1 1 0 1 1 0-2h1.06A6 6 0 0 1 9 4.06V3a1 1 0 0 1 1-1Z" />
          </svg>
        </div>
        <div>
          <p className="text-lg font-semibold text-shimmer">Análise em andamento</p>
          <p className="text-sm text-slate-400">Structured Outputs garantindo JSON válido</p>
        </div>
      </div>
      <ul className="mt-6 space-y-3">
        {STEPS.map((label, i) => (
          <li key={label} className="flex items-center gap-3 text-sm">
            <span
              className={`flex h-5 w-5 items-center justify-center rounded-full border text-[10px] font-bold transition ${
                i < step
                  ? "border-emerald-400/50 bg-emerald-500/20 text-emerald-300"
                  : i === step
                    ? "border-indigo-400/60 bg-indigo-500/20 text-indigo-300"
                    : "border-white/10 bg-white/5 text-slate-600"
              }`}
            >
              {i < step ? "✓" : i + 1}
            </span>
            <span className={i <= step ? "text-slate-300" : "text-slate-600"}>{label}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
