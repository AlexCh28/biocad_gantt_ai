import type { TaskDto } from "../types/plan";

export const projectStart = "2026-01-06";

export function makeTask(overrides: Partial<TaskDto> = {}): TaskDto {
  return {
    id: "task-1",
    name: "Задача",
    duration: 1,
    predecessors: [],
    ...overrides,
  };
}

export const sampleTasks: TaskDto[] = [
  makeTask({ id: "task-a", name: "Задача A", duration: 2, start_date: projectStart }),
  makeTask({
    id: "task-b",
    name: "Задача B",
    duration: 3,
    predecessors: ["task-a"],
    start_date: "2026-01-08",
  }),
  makeTask({
    id: "task-c",
    name: "Задача C",
    duration: 1,
    predecessors: ["task-b"],
    start_date: "2026-01-11",
  }),
];
