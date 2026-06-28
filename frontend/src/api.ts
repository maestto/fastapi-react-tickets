import axios from "axios";

export const STATUSES = ["new", "in_progress", "done"] as const;
export const PRIORITIES = ["low", "normal", "high"] as const;

export type Status = (typeof STATUSES)[number];
export type Priority = (typeof PRIORITIES)[number];

export interface Ticket {
  id: number;
  title: string;
  description: string | null;
  status: Status;
  priority: Priority;
  created_at: string;
  updated_at: string;
}

export interface TicketList {
  items: Ticket[];
  total: number;
  page: number;
  page_size: number;
}

export interface ListParams {
  q?: string;
  status?: Status | "";
  priority?: Priority | "";
  sort: "created_at" | "priority";
  order: "asc" | "desc";
  page: number;
  page_size: number;
}

export interface CreateTicketInput {
  title: string;
  description?: string;
  priority: Priority;
}

const api = axios.create({ baseURL: "/api" });

export function basicAuthHeader(username: string, password: string): string {
  return "Basic " + btoa(`${username}:${password}`);
}

export async function listTickets(params: ListParams): Promise<TicketList> {
  const query: Record<string, string | number> = {
    sort: params.sort,
    order: params.order,
    page: params.page,
    page_size: params.page_size,
  };
  if (params.q) query.q = params.q;
  if (params.status) query.status = params.status;
  if (params.priority) query.priority = params.priority;

  const { data } = await api.get<TicketList>("/tickets", { params: query });
  return data;
}

export async function createTicket(input: CreateTicketInput): Promise<Ticket> {
  const { data } = await api.post<Ticket>("/tickets", input);
  return data;
}

export async function updateStatus(id: number, status: Status): Promise<Ticket> {
  const { data } = await api.patch<Ticket>(`/tickets/${id}/status`, { status });
  return data;
}

export async function deleteTicket(id: number, authHeader: string): Promise<void> {
  await api.delete(`/tickets/${id}`, {
    headers: { Authorization: authHeader },
  });
}

export async function checkAdmin(authHeader: string): Promise<string> {
  const { data } = await api.get<{ username: string }>("/auth/me", {
    headers: { Authorization: authHeader },
  });
  return data.username;
}

// Вытаскиваем текст ошибки из ответа FastAPI (detail), иначе сообщение axios.
export function errorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
    return err.message;
  }
  return "Неизвестная ошибка";
}
