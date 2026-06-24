import type { ComponentProps } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ru } from "../../locales/ru";
import { sampleTasks } from "../../test/fixtures";
import { GanttView } from "./GanttView";

vi.mock("@svar-ui/react-gantt", () =>
  import("../../test/mocks/reactGantt").then((module) => module.ganttModuleMock),
);
vi.mock("@svar-ui/react-core", () =>
  import("../../test/mocks/reactGantt").then((module) => module.reactCoreModuleMock),
);

function renderGanttView(
  overrides: Partial<ComponentProps<typeof GanttView>> = {},
) {
  const props: ComponentProps<typeof GanttView> = {
    tasks: [],
    loading: false,
    error: null,
    busy: false,
    onImportExcel: vi.fn().mockResolvedValue(undefined),
    onExportExcel: vi.fn().mockResolvedValue(undefined),
    onRetry: vi.fn().mockResolvedValue(undefined),
    onTaskClick: vi.fn(),
    ...overrides,
  };

  render(<GanttView {...props} />);
  return props;
}

describe("GanttView", () => {
  it("shows loading state without gantt chart", () => {
    renderGanttView({ loading: true });

    expect(screen.getByText(ru.loadingPlan)).toBeInTheDocument();
    expect(screen.queryByTestId("gantt-chart")).not.toBeInTheDocument();
  });

  it("shows error and calls onRetry", async () => {
    const user = userEvent.setup();
    const props = renderGanttView({ error: "Не удалось загрузить план" });

    expect(screen.getByText("Не удалось загрузить план")).toBeInTheDocument();

    await user.click(screen.getByRole("button", { name: ru.retry }));

    expect(props.onRetry).toHaveBeenCalledTimes(1);
  });

  it("renders gantt chart when tasks are loaded", () => {
    renderGanttView({ tasks: sampleTasks });

    expect(screen.getByTestId("gantt-chart")).toBeInTheDocument();
    expect(screen.getByText(`${sampleTasks.length} tasks`)).toBeInTheDocument();
  });

  it("disables export when there are no tasks", () => {
    renderGanttView({ tasks: [] });

    expect(screen.getByRole("button", { name: ru.exportExcel })).toBeDisabled();
  });

  it("disables toolbar buttons while loading or busy", () => {
    const { rerender } = render(
      <GanttView
        tasks={sampleTasks}
        loading
        error={null}
        busy={false}
        onImportExcel={vi.fn()}
        onExportExcel={vi.fn()}
        onRetry={vi.fn()}
        onTaskClick={vi.fn()}
      />,
    );

    expect(screen.getByRole("button", { name: ru.uploadExcel })).toBeDisabled();
    expect(screen.getByRole("button", { name: ru.exportExcel })).toBeDisabled();

    rerender(
      <GanttView
        tasks={sampleTasks}
        loading={false}
        error={null}
        busy
        onImportExcel={vi.fn()}
        onExportExcel={vi.fn()}
        onRetry={vi.fn()}
        onTaskClick={vi.fn()}
      />,
    );

    expect(screen.getByRole("button", { name: ru.uploadExcel })).toBeDisabled();
    expect(screen.getByRole("button", { name: ru.exportExcel })).toBeDisabled();
  });

  it("calls onImportExcel when file is selected", async () => {
    const user = userEvent.setup();
    const props = renderGanttView({ tasks: sampleTasks });
    const file = new File(["excel"], "plan.xlsx", {
      type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    });

    await user.click(screen.getByRole("button", { name: ru.uploadExcel }));
    const fileInput = document.querySelector('input[type="file"]') as HTMLInputElement;
    await user.upload(fileInput, file);

    expect(props.onImportExcel).toHaveBeenCalledWith(file);
  });

  it("calls onTaskClick when a task is selected in gantt", async () => {
    const user = userEvent.setup();
    const props = renderGanttView({ tasks: sampleTasks });

    await user.click(screen.getByRole("button", { name: "Задача A" }));

    expect(props.onTaskClick).toHaveBeenCalledWith(sampleTasks[0]);
  });
});
