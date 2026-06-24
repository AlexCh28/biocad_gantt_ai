import { createElement, Fragment, type ReactNode } from "react";

type GanttTask = {
  id: string;
  text: string;
};

type GanttProps = {
  tasks?: GanttTask[];
  onSelectTask?: (event: { id: string }) => void;
};

export const ganttModuleMock = {
  Gantt: ({ tasks, onSelectTask }: GanttProps) =>
    createElement(
      "div",
      { "data-testid": "gantt-chart" },
      `${tasks?.length ?? 0} tasks`,
      ...(tasks ?? []).map((task) =>
        createElement(
          "button",
          {
            key: task.id,
            type: "button",
            onClick: () => onSelectTask?.({ id: task.id }),
          },
          task.text,
        ),
      ),
    ),
  Tooltip: ({ children }: { children: ReactNode }) => createElement(Fragment, null, children),
  Willow: ({ children }: { children: ReactNode }) => createElement(Fragment, null, children),
};

export const reactCoreModuleMock = {
  Locale: ({ children }: { children: ReactNode }) => createElement(Fragment, null, children),
};
