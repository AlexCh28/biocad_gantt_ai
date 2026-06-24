import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import App from "./App";
import * as planApi from "./api/planApi";
import { ru } from "./locales/ru";
import { sampleTasks } from "./test/fixtures";

vi.mock("./api/planApi");
vi.mock("@svar-ui/react-gantt", () =>
  import("./test/mocks/reactGantt").then((module) => module.ganttModuleMock),
);
vi.mock("@svar-ui/react-core", () =>
  import("./test/mocks/reactGantt").then((module) => module.reactCoreModuleMock),
);

describe("App", () => {
  beforeEach(() => {
    vi.mocked(planApi.fetchSeedPlan).mockResolvedValue({ tasks: sampleTasks });
    vi.mocked(planApi.importExcel).mockResolvedValue({ tasks: sampleTasks });
    vi.mocked(planApi.exportExcel).mockResolvedValue(new Blob(["excel"]));
    vi.mocked(planApi.sendChatMessage).mockResolvedValue({
      assistant_message: "Заглушка",
      tasks: sampleTasks,
    });
  });

  it("loads seed plan and renders gantt chart", async () => {
    render(<App />);

    expect(planApi.fetchSeedPlan).toHaveBeenCalledTimes(1);
    expect(await screen.findByTestId("gantt-chart")).toBeInTheDocument();
  });

  it("shows seed load error and retries on button click", async () => {
    const user = userEvent.setup();
    vi.mocked(planApi.fetchSeedPlan).mockRejectedValue(new Error("Seed failed"));

    render(<App />);

    expect(await screen.findByText("Seed failed")).toBeInTheDocument();

    vi.mocked(planApi.fetchSeedPlan).mockResolvedValue({ tasks: sampleTasks });
    await user.click(screen.getByRole("button", { name: ru.retry }));

    expect(await screen.findByTestId("gantt-chart")).toBeInTheDocument();
    expect(planApi.fetchSeedPlan).toHaveBeenCalled();
  });

  it("imports excel and updates tasks", async () => {
    const user = userEvent.setup();
    const importedTasks = [
      ...sampleTasks,
      {
        id: "task-d",
        name: "Задача D",
        duration: 2,
        predecessors: ["task-c"],
      },
    ];
    vi.mocked(planApi.importExcel).mockResolvedValue({ tasks: importedTasks });

    render(<App />);
    await screen.findByTestId("gantt-chart");

    const file = new File(["excel"], "plan.xlsx", {
      type: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    });

    await user.click(screen.getByRole("button", { name: ru.uploadExcel }));
    const fileInput = document.querySelector('input[type="file"]') as HTMLInputElement;
    await user.upload(fileInput, file);

    await waitFor(() => {
      expect(planApi.importExcel).toHaveBeenCalledWith(file);
    });
    expect(await screen.findByText(`${importedTasks.length} tasks`)).toBeInTheDocument();
  });

  it("exports excel with current tasks", async () => {
    const user = userEvent.setup();
    const createObjectURL = vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:mock");
    const revokeObjectURL = vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => {});
    const clickSpy = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});

    render(<App />);
    await screen.findByTestId("gantt-chart");

    await user.click(screen.getByRole("button", { name: ru.exportExcel }));

    await waitFor(() => {
      expect(planApi.exportExcel).toHaveBeenCalledWith({ tasks: sampleTasks });
    });
    expect(createObjectURL).toHaveBeenCalled();
    expect(clickSpy).toHaveBeenCalled();
    expect(revokeObjectURL).toHaveBeenCalledWith("blob:mock");

    createObjectURL.mockRestore();
    revokeObjectURL.mockRestore();
    clickSpy.mockRestore();
  });

  it("disables chat while seed plan is loading", async () => {
    let resolveSeed: ((value: { tasks: typeof sampleTasks }) => void) | undefined;
    vi.mocked(planApi.fetchSeedPlan).mockImplementation(
      () =>
        new Promise((resolve) => {
          resolveSeed = resolve;
        }),
    );

    render(<App />);

    expect(screen.getByPlaceholderText(ru.chatPlaceholderDisabled)).toBeDisabled();

    resolveSeed?.({ tasks: sampleTasks });
    expect(await screen.findByTestId("gantt-chart")).toBeInTheDocument();
  });

  it("opens task details modal when a task is clicked", async () => {
    const user = userEvent.setup();

    render(<App />);
    await screen.findByTestId("gantt-chart");

    await user.click(screen.getByRole("button", { name: "Задача A" }));

    expect(screen.getByRole("dialog")).toBeInTheDocument();
    expect(screen.getAllByText("Задача A").length).toBeGreaterThan(0);

    await user.click(screen.getByRole("button", { name: ru.taskDetails.close }));

    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });
});
