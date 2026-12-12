import type { Ticket, TicketStatus, TriageResult } from "./types";

const BASE = "/api";
const STORAGE_KEY = "helpdesk_api_key";

export function getApiKey(): string {
  return sessionStorage.getItem(STORAGE_KEY) ?? "";
}

export function setApiKey(key: string): void {
  sessionStorage.setItem(STORAGE_KEY, key.trim());
}

export function clearApiKey(): void {
  sessionStorage.removeItem(STORAGE_KEY);
}

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const apiKey = getApiKey();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(init?.headers as Record<string, string> | undefined),
  };
  if (apiKey) {
    headers["X-API-Key"] = apiKey;
  }

  const resp = await fetch(`${BASE}${path}`, {
    ...init,
    headers,
  });
  if (!resp.ok) {
    let detail = `Erro ${resp.status}`;
    try {
      const body = await resp.json();
      detail = typeof body.detail === "string" ? body.detail : detail;
    } catch {
      /* corpo sem JSON */
    }
    throw new ApiError(resp.status, detail);
  }
  return resp.json() as Promise<T>;
}

export function classifyTicket(description: string): Promise<TriageResult> {
  return request<TriageResult>("/triage", {
    method: "POST",
    body: JSON.stringify({ description }),
  });
}

export function openTicket(result: TriageResult, description: string): Promise<Ticket> {
  const { team: _team, team_description: _td, ...payload } = result;
  return request<Ticket>("/tickets", {
    method: "POST",
    body: JSON.stringify({ ...payload, description }),
  });
}

export function listTickets(): Promise<Ticket[]> {
  return request<Ticket[]>("/tickets");
}

export function updateTicketStatus(id: string, status: TicketStatus): Promise<Ticket> {
  return request<Ticket>(`/tickets/${id}`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

/** Valida a chave com um GET autenticado (lista vazia ou dados). */
export async function verifyApiKey(key: string): Promise<void> {
  setApiKey(key);
  try {
    await listTickets();
  } catch (e) {
    clearApiKey();
    throw e;
  }
}
