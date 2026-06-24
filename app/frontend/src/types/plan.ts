export type TaskDto = {
  id: string;
  name: string;
  description?: string | null;
  assignee?: string | null;
  duration: number;
  predecessors: string[];
  start_offset_days?: number;
  start_date?: string | null;
  end_date?: string | null;
};

export type PlanDto = {
  tasks: TaskDto[];
};

export type ChatResponseDto = {
  assistant_message: string;
  tasks: TaskDto[];
};
