/**
 * Tipos do contrato de triagem — espelho de `backend/app/triage.py`.
 * Qualquer mudança aqui exige a mesma mudança no backend
 * (ver .claude/skills/helpdesk-schema).
 */

export type Urgency = "low" | "medium" | "high" | "critical";
export type Category = "hardware" | "software" | "rede" | "acesso" | "outros";
export type TicketStatus = "open" | "in_progress" | "resolved";

export interface TriageResult {
  urgency: Urgency;
  category: Category;
  equipment: string;
  summary: string;
  suggested_solution: string;
  confidence: number;
  model: string;
  team: string;
  team_description: string;
  /** HMAC do rascunho — obrigatório para abrir o ticket sem adulterar a triagem. */
  draft_token: string;
}

export interface Ticket {
  id: string;
  description: string;
  urgency: Urgency;
  category: Category;
  equipment: string;
  summary: string;
  suggested_solution: string;
  team: string;
  confidence: number;
  model: string;
  status: TicketStatus;
  created_at: string;
}
