import type { Ticket, TicketStatus, TriageResult } from "./types";

const BASE = "/api";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const resp = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!resp.ok) {
    let detail = `Erro ${resp.status}`;
    try {
      const body = await resp.json();
      detail = body.detail ?? detail;
    } catch {
      /* corpo sem JSON */
    }
    throw new Error(detail);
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
  return request<Ticket>("/tickets", {
    method: "POST",
    body: JSON.stringify({ ...result, description }),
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
