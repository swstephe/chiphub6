import { atom, map } from "nanostores";

export type TaskStatus = "queued" | "running" | "success" | "failure" | "stopped";

export interface TaskState {
    taskId: string;
    status: TaskStatus;
    progress?: number;
    message?: string;
    updatedAt: string;
    queue?: string;
    task?: string;
}

const STATUSES = new Set<TaskStatus>([
    "queued",
    "running",
    "success",
    "failure",
    "stopped",
]);

export const $tasks = map<Record<string, TaskState>>({});

/** Most recent websocket task event — drives the App snackbar. */
export const $latestTaskUpdate = atom<TaskState | null>(null);

export function normalizeTaskPayload(raw: unknown): TaskState | null {
    if (!raw || typeof raw !== "object") return null;
    const data = raw as Record<string, unknown>;

    const taskId = String(data.taskId ?? data.task_id ?? "");
    const status = String(data.status ?? "") as TaskStatus;
    if (!taskId || !STATUSES.has(status)) return null;

    const updatedAt = String(
        data.updatedAt ?? data.updated_at ?? new Date().toISOString(),
    );
    const message =
        data.message == null ? undefined : String(data.message);
    const progress =
        typeof data.progress === "number" ? data.progress : undefined;
    const queue = data.queue == null ? undefined : String(data.queue);
    const task = data.task == null ? undefined : String(data.task);

    return { taskId, status, updatedAt, message, progress, queue, task };
}

export function updateTask(event: TaskState) {
    const previous = $tasks.get()[event.taskId];

    const next: TaskState = {
        ...previous,
        ...event,
    };
    $tasks.setKey(event.taskId, next);
    $latestTaskUpdate.set(next);
}

export function removeTask(taskId: string) {
    $tasks.setKey(taskId, undefined);
}

export function taskAlertSeverity(
    status: TaskStatus,
): "info" | "success" | "error" | "warning" {
    switch (status) {
        case "success":
            return "success";
        case "failure":
            return "error";
        case "stopped":
            return "warning";
        default:
            return "info";
    }
}
