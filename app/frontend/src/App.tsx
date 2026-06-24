import { useCallback, useEffect, useState } from "react";

import {
  exportExcel,
  fetchSeedPlan,
  importExcel,
  sendChatMessage,
} from "./api/planApi";
import { ChatPanel } from "./components/ChatPanel/ChatPanel";
import { GanttView } from "./components/GanttView/GanttView";
import { TaskDetailsModal } from "./components/TaskDetailsModal/TaskDetailsModal";
import { ru } from "./locales/ru";
import type { TaskDto } from "./types/plan";
import "./styles/app.css";

function App() {
  const [tasks, setTasks] = useState<TaskDto[]>([]);
  const [selectedTask, setSelectedTask] = useState<TaskDto | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const loadSeedPlan = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const plan = await fetchSeedPlan();
      setTasks(plan.tasks);
    } catch (loadError) {
      const message =
        loadError instanceof Error ? loadError.message : ru.errors.loadSeed;
      setError(message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSeedPlan();
  }, [loadSeedPlan]);

  const handleImportExcel = async (file: File) => {
    setBusy(true);
    setError(null);
    try {
      const plan = await importExcel(file);
      setTasks(plan.tasks);
    } catch (importError) {
      const message =
        importError instanceof Error ? importError.message : ru.errors.importExcel;
      setError(message);
    } finally {
      setBusy(false);
    }
  };

  const handleExportExcel = async () => {
    setBusy(true);
    setError(null);
    try {
      const blob = await exportExcel({ tasks });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "gantt-plan.xlsx";
      link.click();
      URL.revokeObjectURL(url);
    } catch (exportError) {
      const message =
        exportError instanceof Error ? exportError.message : ru.errors.exportExcel;
      setError(message);
    } finally {
      setBusy(false);
    }
  };

  const handleChatMessage = async (message: string) => {
    const response = await sendChatMessage(message, tasks);
    setTasks(response.tasks);
    setSelectedTask((current) =>
      current ? response.tasks.find((task) => task.id === current.id) ?? null : null,
    );
    return response.assistant_message;
  };

  const handleTaskClick = (task: TaskDto) => {
    setSelectedTask(task);
  };

  const handleCloseTaskModal = () => {
    setSelectedTask(null);
  };

  return (
    <div className="app-layout">
      <main className="gantt-area">
        <GanttView
          tasks={tasks}
          loading={loading}
          error={error}
          busy={busy}
          onImportExcel={handleImportExcel}
          onExportExcel={handleExportExcel}
          onRetry={loadSeedPlan}
          onTaskClick={handleTaskClick}
        />
      </main>
      <aside className="chat-area">
        <ChatPanel
          tasks={tasks}
          disabled={loading || busy || tasks.length === 0}
          onSend={handleChatMessage}
        />
      </aside>
      <TaskDetailsModal
        task={selectedTask}
        tasks={tasks}
        isOpen={selectedTask !== null}
        onClose={handleCloseTaskModal}
      />
    </div>
  );
}

export default App;
