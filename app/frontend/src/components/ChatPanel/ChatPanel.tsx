import { useState } from "react";

import { formatTaskCount, ru } from "../../locales/ru";
import type { TaskDto } from "../../types/plan";

type ChatMessage = {
  id: number;
  role: "user" | "assistant";
  text: string;
};

type ChatPanelProps = {
  tasks: TaskDto[];
  disabled?: boolean;
  onSend: (message: string) => Promise<string>;
};

export function ChatPanel({ tasks, disabled = false, onSend }: ChatPanelProps) {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();
    const message = input.trim();
    if (!message || disabled || sending) {
      return;
    }

    const userMessage: ChatMessage = {
      id: Date.now(),
      role: "user",
      text: message,
    };

    setMessages((current) => [...current, userMessage]);
    setInput("");
    setSending(true);
    setError(null);

    try {
      const assistantText = await onSend(message);
      setMessages((current) => [
        ...current,
        {
          id: Date.now() + 1,
          role: "assistant",
          text: assistantText,
        },
      ]);
    } catch (sendError) {
      const messageText =
        sendError instanceof Error ? sendError.message : ru.errors.sendMessage;
      setError(messageText);
    } finally {
      setSending(false);
    }
  };

  return (
    <section className="chat-panel">
      <header className="panel-header">
        <h2>{ru.chatTitle}</h2>
      </header>

      <div className="chat-messages">
        {messages.length === 0 && <p className="chat-empty">{ru.chatEmpty}</p>}
        {messages.map((message) => (
          <div key={message.id} className={`chat-message ${message.role}`}>
            {message.text}
          </div>
        ))}
        {error && <div className="chat-message error">{error}</div>}
      </div>

      <form className="chat-form" onSubmit={(event) => void handleSubmit(event)}>
        <input
          type="text"
          value={input}
          placeholder={disabled ? ru.chatPlaceholderDisabled : ru.chatPlaceholder}
          disabled={disabled || sending}
          onChange={(event) => setInput(event.target.value)}
        />
        <button type="submit" disabled={disabled || sending || !input.trim()}>
          {ru.send}
        </button>
      </form>
      {tasks.length > 0 && <p className="chat-meta">{formatTaskCount(tasks.length)}</p>}
    </section>
  );
}
