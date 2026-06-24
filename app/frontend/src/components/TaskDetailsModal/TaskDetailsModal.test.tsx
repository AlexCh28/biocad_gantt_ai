import type { ComponentProps } from "react";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ru } from "../../locales/ru";
import { makeTask, sampleTasks } from "../../test/fixtures";
import { TaskDetailsModal } from "./TaskDetailsModal";

function renderModal(
  overrides: Partial<ComponentProps<typeof TaskDetailsModal>> = {},
) {
  const onClose = vi.fn();
  const props: ComponentProps<typeof TaskDetailsModal> = {
    task: null,
    tasks: sampleTasks,
    isOpen: false,
    onClose,
    ...overrides,
  };

  render(<TaskDetailsModal {...props} />);
  return { onClose, props };
}

describe("TaskDetailsModal", () => {
  it("renders nothing when closed", () => {
    renderModal({
      isOpen: false,
      task: sampleTasks[0],
    });

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("renders task fields with data", () => {
    const task = makeTask({
      id: "task-1",
      name: "Разработка backend API",
      description: "FastAPI endpoints",
      assignee: "Backend developer",
      duration: 4,
      start_date: "2026-07-05",
      end_date: "2026-07-09",
      predecessors: ["task-a"],
    });

    renderModal({
      isOpen: true,
      task,
      tasks: [...sampleTasks, task],
    });

    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getByText("Разработка backend API")).toBeInTheDocument();
    expect(screen.getByText("FastAPI endpoints")).toBeInTheDocument();
    expect(screen.getByText("Backend developer")).toBeInTheDocument();
    expect(screen.getByText("4 дня")).toBeInTheDocument();
    expect(screen.getByText("2026-07-05")).toBeInTheDocument();
    expect(screen.getByText("2026-07-09")).toBeInTheDocument();
    expect(screen.getByText("Задача A")).toBeInTheDocument();
  });

  it("shows fallback values for empty fields", () => {
    const task = makeTask({
      description: null,
      assignee: null,
      start_date: null,
      end_date: null,
      predecessors: [],
    });

    renderModal({ isOpen: true, task });

    expect(screen.getByText(ru.taskDetails.notSpecified)).toBeInTheDocument();
    expect(screen.getByText(ru.taskDetails.notAssigned)).toBeInTheDocument();
    expect(screen.getAllByText(ru.taskDetails.dateNotCalculated)).toHaveLength(2);
    expect(screen.getByText(ru.taskDetails.noPredecessors)).toBeInTheDocument();
  });

  it("shows predecessor id when task name is not found", () => {
    const task = makeTask({
      predecessors: ["missing-task"],
    });

    renderModal({ isOpen: true, task, tasks: [] });

    expect(screen.getByText("missing-task")).toBeInTheDocument();
  });

  it("closes on close button click", async () => {
    const user = userEvent.setup();
    const { onClose } = renderModal({
      isOpen: true,
      task: sampleTasks[0],
    });

    await user.click(screen.getByRole("button", { name: ru.taskDetails.close }));

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("closes on overlay click", async () => {
    const user = userEvent.setup();
    const { onClose } = renderModal({
      isOpen: true,
      task: sampleTasks[0],
    });

    await user.click(screen.getByRole("dialog").parentElement as HTMLElement);

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("closes on Escape key", async () => {
    const user = userEvent.setup();
    const { onClose } = renderModal({
      isOpen: true,
      task: sampleTasks[0],
    });

    await user.keyboard("{Escape}");

    expect(onClose).toHaveBeenCalledTimes(1);
  });

  it("does not close when clicking inside dialog", async () => {
    const user = userEvent.setup();
    const { onClose } = renderModal({
      isOpen: true,
      task: sampleTasks[0],
    });

    await user.click(screen.getByRole("dialog"));

    expect(onClose).not.toHaveBeenCalled();
  });
});
