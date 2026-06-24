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

export async function fetchSeedPlan(): Promise<PlanDto> {
  const response = await fetch(`${API_BASE_URL}/api/plan/seed`);
  if (!response.ok) {
    throw await parseError(response);
  }
  return response.json() as Promise<PlanDto>;
}

export async function recalculatePlan(
  tasks: TaskDto[],
  projectStartDate?: string,
): Promise<PlanDto> {
  const response = await fetch(`${API_BASE_URL}/api/plan/recalculate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      tasks,
      project_start_date: projectStartDate ?? null,
    }),
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  const payload = (await response.json()) as { tasks: TaskDto[] };
  return { tasks: payload.tasks };
}

export async function importExcel(file: File): Promise<PlanDto> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/plan/import-excel`, {
    method: "POST",
    body: formData,
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return response.json() as Promise<PlanDto>;
}

export async function exportExcel(plan: PlanDto): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}/api/plan/export-excel`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(plan),
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return response.blob();
}

export async function sendChatMessage(
  message: string,
  tasks: TaskDto[],
): Promise<ChatResponseDto> {
  const response = await fetch(`${API_BASE_URL}/api/plan/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, tasks }),
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return response.json() as Promise<ChatResponseDto>;
}
