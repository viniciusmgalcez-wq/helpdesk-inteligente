import { useState } from "react";

const EXAMPLES = [
  "A impressora do 3º andar não imprime e fica piscando luz vermelha desde ontem.",
  "O servidor de arquivos está fora do ar e ninguém consegue acessar os relatórios do mês.",
  "Meu Outlook não conecta e pede senha repetidamente mesmo depois de digitar corretamente.",
  "O wifi do escritório está caindo toda hora, às vezes volta sozinho depois de alguns minutos.",
];

interface Props {
  onClassify: (description: string) => void;
  disabled: boolean;
}

export function TriageForm({ onClassify, disabled }: Props) {
  const [description, setDescription] = useState("");
  const valid = description.trim().length >= 10;

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-6 shadow-2xl shadow-indigo-950/40 backdrop-blur-sm sm:p-8">
      <label
        htmlFor="problem"
        className="mb-3 block text-sm font-medium text-slate-300"
      >
        Descreva o problema com suas palavras
      </label>
      <textarea
        id="problem"
        value={description}
        onChange={(e) => setDescription(e.target.value)}
        placeholder="Ex.: A impressora do 3º andar não imprime e fica piscando luz vermelha..."
        rows={5}
        className="w-full resize-none rounded-xl border border-white/10 bg-slate-900/70 p-4 text-slate-100 placeholder-slate-500 outline-none transition focus:border-indigo-400/60 focus:ring-2 focus:ring-indigo-500/30"
        maxLength={4000}
      />
      <div className="mt-2 flex items-center justify-between text-xs text-slate-500">
        <span>Mínimo de 10 caracteres</span>
        <span>{description.length}/4000</span>
      </div>

      <button
        onClick={() => onClassify(description.trim())}
        disabled={!valid || disabled}
        className="mt-4 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-indigo-500 to-violet-500 px-6 py-3.5 text-base font-semibold text-white shadow-lg shadow-indigo-950/50 transition enabled:hover:from-indigo-400 enabled:hover:to-violet-400 enabled:active:scale-[0.99] disabled:cursor-not-allowed disabled:opacity-40"
      >
        {disabled ? (
          <>
            <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/30 border-t-white" />
            Analisando...
          </>
        ) : (
          <>
            <svg className="h-5 w-5" viewBox="0 0 20 20" fill="currentColor">
              <path d="M10 2a1 1 0 0 1 1 1v1.06a6 6 0 0 1 4.94 4.94H17a1 1 0 1 1 0 2h-1.06A6 6 0 0 1 11 15.94V17a1 1 0 1 1-2 0v-1.06A6 6 0 0 1 4.06 11H3a1 1 0 1 1 0-2h1.06A6 6 0 0 1 9 4.06V3a1 1 0 0 1 1-1Zm-1 4.1a4 4 0 1 0 2 0V9a1 1 0 1 1-2 0V6.1Z" />
            </svg>
            Analisar com IA
          </>
        )}
      </button>

      <div className="mt-6">
        <p className="mb-2 text-xs font-medium uppercase tracking-wider text-slate-500">
          Exemplos rápidos
        </p>
        <div className="grid gap-2 sm:grid-cols-2">
          {EXAMPLES.map((ex) => (
            <button
              key={ex}
              onClick={() => setDescription(ex)}
              disabled={disabled}
              className="rounded-lg border border-white/10 bg-slate-900/50 p-3 text-left text-xs leading-relaxed text-slate-400 transition hover:border-indigo-400/40 hover:bg-slate-900 hover:text-slate-200 disabled:opacity-40"
            >
              {ex}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
