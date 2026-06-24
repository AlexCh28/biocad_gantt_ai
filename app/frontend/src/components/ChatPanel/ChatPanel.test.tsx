import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { formatTaskCount, ru } from "../../locales/ru";
import { sampleTasks } from "../../test/fixtures";
import { ChatPanel } from "./ChatPanel";

describe("ChatPanel", () => {
  it("shows empty state when there are no messages", () => {
    render(<ChatPanel tasks={[]} onSend={vi.fn()} />);

    expect(screen.getByText(ru.chatEmpty)).toBeInTheDocument();
  });

  it("sends message and shows assistant reply", async () => {
    const user = userEvent.setup();
    const onSend = vi.fn().mockResolvedValue("Ответ ассистента");

    render(<ChatPanel tasks={sampleTasks} onSend={onSend} />);

    await user.type(screen.getByPlaceholderText(ru.chatPlaceholder), "Измени план");
    await user.click(screen.getByRole("button", { name: ru.send }));

    expect(onSend).toHaveBeenCalledWith("Измени план");
    expect(await screen.findByText("Измени план")).toBeInTheDocument();
    expect(await screen.findByText("Ответ ассистента")).toBeInTheDocument();
  });

  it("ignores empty submit", async () => {
    const user = userEvent.setup();
    const onSend = vi.fn();

    render(<ChatPanel tasks={sampleTasks} onSend={onSend} />);

    await user.click(screen.getByRole("button", { name: ru.send }));

    expect(onSend).not.toHaveBeenCalled();
  });

  it("disables input and submit when disabled", async () => {
    const user = userEvent.setup();
    const onSend = vi.fn();

    render(<ChatPanel tasks={sampleTasks} disabled onSend={onSend} />);

    expect(screen.getByPlaceholderText(ru.chatPlaceholderDisabled)).toBeDisabled();
    expect(screen.getByRole("button", { name: ru.send })).toBeDisabled();

    await user.type(screen.getByPlaceholderText(ru.chatPlaceholderDisabled), "test");
    await user.click(screen.getByRole("button", { name: ru.send }));

    expect(onSend).not.toHaveBeenCalled();
  });

  it("shows error when onSend rejects", async () => {
    const user = userEvent.setup();
    const onSend = vi.fn().mockRejectedValue(new Error("Сеть недоступна"));

    render(<ChatPanel tasks={sampleTasks} onSend={onSend} />);

    await user.type(screen.getByPlaceholderText(ru.chatPlaceholder), "Ошибка");
    await user.click(screen.getByRole("button", { name: ru.send }));

    expect(await screen.findByText("Сеть недоступна")).toBeInTheDocument();
  });

  it("shows task count meta when tasks are present", () => {
    render(<ChatPanel tasks={sampleTasks} onSend={vi.fn()} />);

    expect(screen.getByText(formatTaskCount(sampleTasks.length))).toBeInTheDocument();
  });
});
