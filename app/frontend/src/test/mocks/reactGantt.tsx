import { createElement, Fragment, type ReactNode } from "react";

type GanttProps = {
  tasks?: unknown[];
};

export const ganttModuleMock = {
  Gantt: ({ tasks }: GanttProps) =>
    createElement("div", { "data-testid": "gantt-chart" }, `${tasks?.length ?? 0} tasks`),
  Tooltip: ({ children }: { children: ReactNode }) => createElement(Fragment, null, children),
  Willow: ({ children }: { children: ReactNode }) => createElement(Fragment, null, children),
};

export const reactCoreModuleMock = {
  Locale: ({ children }: { children: ReactNode }) => createElement(Fragment, null, children),
};
