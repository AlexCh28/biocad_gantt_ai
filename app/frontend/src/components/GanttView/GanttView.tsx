import { useMemo, useRef } from "react";
import { Gantt, Tooltip, Willow } from "@svar-ui/react-gantt";
import { Locale } from "@svar-ui/react-core";
import "@svar-ui/react-gantt/all.css";

import { ru, ruLocale } from "../../locales/ru";
import type { TaskDto } from "../../types/plan";
import {
  ganttColumns,
  ganttScales,
  toGanttLinks,
  toGanttTasks,
} from "../../utils/ganttMapper";

type GanttViewProps = {
  tasks: TaskDto[];
  loading: boolean;
  error: string | null;
  busy: boolean;
  onImportExcel: (file: File) => Promise<void>;
  onExportExcel: () => Promise<void>;
  onRetry: () => Promise<void>;
  onTaskClick: (task: TaskDto) => void;
};

export function GanttView({
  tasks,
  loading,
  error,
  busy,
  onImportExcel,
  onExportExcel,
  onRetry,
  onTaskClick,
}: GanttViewProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const ganttTasks = useMemo(() => toGanttTasks(tasks), [tasks]);
  const ganttLinks = useMemo(() => toGanttLinks(tasks), [tasks]);

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) {
      return;
    }
    await onImportExcel(file);
  };

  return (
    <section className="gantt-view">
      <header className="panel-header gantt-header">
        <h2>{ru.ganttTitle}</h2>
        <div className="toolbar">
          <button
            type="button"
            className="toolbar-button"
            disabled={loading || busy}
            onClick={() => fileInputRef.current?.click()}
          >
            {ru.uploadExcel}
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".xlsx"
            className="hidden-input"
            onChange={(event) => void handleFileChange(event)}
          />
          <button
            type="button"
            className="toolbar-button"
            disabled={loading || busy || tasks.length === 0}
            onClick={() => void onExportExcel()}
          >
            {ru.exportExcel}
          </button>
        </div>
      </header>

      <div className="gantt-content">
        {loading && <div className="status-message">{ru.loadingPlan}</div>}
        {!loading && error && (
          <div className="status-message error">
            <p>{error}</p>
            <button type="button" className="toolbar-button" onClick={() => void onRetry()}>
              {ru.retry}
            </button>
          </div>
        )}
        {!loading && !error && tasks.length > 0 && (
          <div className="gantt-chart">
            <Willow>
              <Locale words={ruLocale}>
                <Tooltip>
                  <Gantt
                    tasks={ganttTasks}
                    links={ganttLinks}
                    scales={[...ganttScales]}
                    columns={ganttColumns}
                    autoScale
                    readonly
                    cellHeight={36}
                    cellWidth={40}
                    cellBorders="full"
                    onSelectTask={(event) => {
                      const task = tasks.find((item) => item.id === String(event.id));
                      if (task) {
                        onTaskClick(task);
                      }
                    }}
                  />
                </Tooltip>
              </Locale>
            </Willow>
          </div>
        )}
      </div>
    </section>
  );
}
