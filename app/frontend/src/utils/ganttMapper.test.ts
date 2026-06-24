import { describe, expect, it } from "vitest";

import { makeTask, projectStart, sampleTasks } from "../test/fixtures";
import { toGanttLinks, toGanttTasks } from "./ganttMapper";

describe("toGanttTasks", () => {
  it("maps start_date to local midnight Date", () => {
    const [ganttTask] = toGanttTasks([
      makeTask({ id: "task-a", name: "Задача A", duration: 2, start_date: projectStart }),
    ]);

    expect(ganttTask.start).toEqual(new Date(`${projectStart}T00:00:00`));
  });

  it("uses current date when start_date is missing", () => {
    const [ganttTask] = toGanttTasks([makeTask({ start_date: null })]);

    expect(ganttTask.start).toBeInstanceOf(Date);
  });

  it("maps task fields to gantt format", () => {
    const [ganttTask] = toGanttTasks([
      makeTask({ id: "task-a", name: "Задача A", duration: 5, start_date: projectStart }),
    ]);

    expect(ganttTask).toMatchObject({
      id: "task-a",
      text: "Задача A",
      duration: 5,
      progress: 0,
      parent: 0,
      type: "task",
    });
  });
});

describe("toGanttLinks", () => {
  it("creates links for a linear task chain", () => {
    const links = toGanttLinks(sampleTasks);

    expect(links).toEqual([
      { id: 1, source: "task-a", target: "task-b", type: "e2s" },
      { id: 2, source: "task-b", target: "task-c", type: "e2s" },
    ]);
  });

  it("skips unknown predecessors", () => {
    const links = toGanttLinks([
      makeTask({ id: "task-a", predecessors: ["missing-task"] }),
    ]);

    expect(links).toEqual([]);
  });

  it("assigns incrementing link ids for multiple predecessors", () => {
    const links = toGanttLinks([
      makeTask({ id: "task-a", duration: 1 }),
      makeTask({ id: "task-b", duration: 1 }),
      makeTask({ id: "task-c", duration: 1, predecessors: ["task-a", "task-b"] }),
    ]);

    expect(links).toEqual([
      { id: 1, source: "task-a", target: "task-c", type: "e2s" },
      { id: 2, source: "task-b", target: "task-c", type: "e2s" },
    ]);
  });
});
