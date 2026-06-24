import { ru } from "../locales/ru";
import type { ChatResponseDto, PlanDto, TaskDto } from "../types/plan";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function parseError(response: Response): Promise<Error> {
  try {
    const payload = (await response.json()) as { detail?: string | { msg?: string }[] };
    if (typeof payload.detail === "string") {
      return new Error(payload.detail);
    }
    if (Array.isArray(payload.detail) && payload.detail.length > 0) {
      const first = payload.detail[0];
      if (first && typeof first.msg === "string") {
        return new Error(first.msg);
      }
    }
  } catch {
    // Fall back to generic message below.
  }
  return new Error(ru.errors.httpStatus(response.status));
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  try {
    const response = await fetch(url, init);
    if (!response.ok) {
      throw await parseError(response);
    }
    return response.json() as Promise<T>;
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(ru.errors.network);
    }
    throw error;
  }
}

async function requestBlob(url: string, init?: RequestInit): Promise<Blob> {
  try {
    const response = await fetch(url, init);
    if (!response.ok) {
      throw await parseError(response);
    }
    return response.blob();
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(ru.errors.network);
    }
    throw error;
  }
}

export async function fetchSeedPlan(): Promise<PlanDto> {
  return request<PlanDto>(`${API_BASE_URL}/api/plan/seed`);
}

export async function recalculatePlan(
  tasks: TaskDto[],
  projectStartDate?: string,
): Promise<PlanDto> {
  const payload = await request<{ tasks: TaskDto[] }>(`${API_BASE_URL}/api/plan/recalculate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      tasks,
      project_start_date: projectStartDate ?? null,
    }),
  });
  return { tasks: payload.tasks };
}

export async function importExcel(file: File): Promise<PlanDto> {
  const formData = new FormData();
  formData.append("file", file);

  return request<PlanDto>(`${API_BASE_URL}/api/plan/import-excel`, {
    method: "POST",
    body: formData,
  });
}

export async function exportExcel(plan: PlanDto): Promise<Blob> {
  return requestBlob(`${API_BASE_URL}/api/plan/export-excel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(plan),
  });
}

export async function sendChatMessage(
  message: string,
  tasks: TaskDto[],
): Promise<ChatResponseDto> {
  return request<ChatResponseDto>(`${API_BASE_URL}/api/plan/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, tasks }),
  });
}
