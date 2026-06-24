import { ru } from "../locales/ru";
import type { TaskDto } from "../types/plan";

export type GanttTask = {
  id: string;
  text: string;
  start: Date;
  duration: number;
  progress: number;
  parent: number;
  type: "task";
};

export type GanttLink = {
  id: number;
  source: string;
  target: string;
  type: "e2s";
};

function parseDate(value: string): Date {
  return new Date(`${value}T00:00:00`);
}

export function toGanttTasks(tasks: TaskDto[]): GanttTask[] {
  return tasks.map((task) => ({
    id: task.id,
    text: task.name,
    start: task.start_date ? parseDate(task.start_date) : new Date(),
    duration: task.duration,
    progress: 0,
    parent: 0,
    type: "task",
  }));
}

export function toGanttLinks(tasks: TaskDto[]): GanttLink[] {
  const taskIds = new Set(tasks.map((task) => task.id));
  const links: GanttLink[] = [];
  let linkId = 1;

  for (const task of tasks) {
    for (const predecessorId of task.predecessors) {
      if (!taskIds.has(predecessorId)) {
        continue;
      }
      links.push({
        id: linkId,
        source: predecessorId,
        target: task.id,
        type: "e2s",
      });
      linkId += 1;
    }
  }

  return links;
}

export const ganttScales = [
  { unit: "month" as const, step: 1, format: "%F %Y" },
  { unit: "day" as const, step: 1, format: "%j" },
];

export const ganttColumns = [
  { id: "text", header: ru.columnTask, flexgrow: 2 },
  { id: "start", header: ru.columnStart, flexgrow: 1, align: "center" as const },
  { id: "duration", header: ru.columnDuration, width: 60, align: "center" as const },
];
