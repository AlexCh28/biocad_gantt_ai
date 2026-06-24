import { useEffect } from "react";

import { formatDurationDays, ru } from "../../locales/ru";
import type { TaskDto } from "../../types/plan";

type TaskDetailsModalProps = {
  task: TaskDto | null;
  tasks?: TaskDto[];
  isOpen: boolean;
  onClose: () => void;
};

function resolvePredecessorLabels(
  predecessorIds: string[],
  tasks: TaskDto[] | undefined,
): string {
  if (predecessorIds.length === 0) {
    return ru.taskDetails.noPredecessors;
  }

  const nameById = new Map((tasks ?? []).map((item) => [item.id, item.name]));

  return predecessorIds
    .map((id) => nameById.get(id) ?? id)
    .join(", ");
}

function formatOptionalText(
  value: string | null | undefined,
  fallback: string,
): string {
  const trimmed = value?.trim();
  return trimmed ? trimmed : fallback;
}

function formatOptionalDate(value: string | null | undefined): string {
  const trimmed = value?.trim();
  return trimmed ? trimmed : ru.taskDetails.dateNotCalculated;
}

export function TaskDetailsModal({
  task,
  tasks,
  isOpen,
  onClose,
}: TaskDetailsModalProps) {
  useEffect(() => {
    if (!isOpen) {
      return;
    }

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onClose();
      }
    };

    document.addEventListener("keydown", handleKeyDown);
    return () => document.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen || !task) {
    return null;
  }

  const labels = ru.taskDetails;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        className="modal-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="task-details-title"
        onClick={(event) => event.stopPropagation()}
      >
        <header className="modal-header">
          <h3 id="task-details-title">{labels.title}</h3>
          <button
            type="button"
            className="modal-close"
            onClick={onClose}
            aria-label={labels.close}
          >
            ×
          </button>
        </header>

        <dl className="task-details">
          <div className="task-details-row">
            <dt>{labels.name}</dt>
            <dd>{task.name}</dd>
          </div>
          <div className="task-details-row">
            <dt>{labels.description}</dt>
            <dd>{formatOptionalText(task.description, labels.notSpecified)}</dd>
          </div>
          <div className="task-details-row">
            <dt>{labels.assignee}</dt>
            <dd>{formatOptionalText(task.assignee, labels.notAssigned)}</dd>
          </div>
          <div className="task-details-row">
            <dt>{labels.duration}</dt>
            <dd>{formatDurationDays(task.duration)}</dd>
          </div>
          <div className="task-details-row">
            <dt>{labels.startDate}</dt>
            <dd>{formatOptionalDate(task.start_date)}</dd>
          </div>
          <div className="task-details-row">
            <dt>{labels.endDate}</dt>
            <dd>{formatOptionalDate(task.end_date)}</dd>
          </div>
          <div className="task-details-row">
            <dt>{labels.predecessors}</dt>
            <dd>{resolvePredecessorLabels(task.predecessors, tasks)}</dd>
          </div>
        </dl>
      </div>
    </div>
  );
}
