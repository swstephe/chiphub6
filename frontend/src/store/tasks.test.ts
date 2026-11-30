import { beforeEach, describe, expect, it } from "vitest";

import {
    $latestTaskUpdate,
    $tasks,
    normalizeTaskPayload,
    removeTask,
    taskAlertSeverity,
    updateTask,
} from "./tasks";

beforeEach(() => {
    $tasks.set({});
    $latestTaskUpdate.set(null);
});

describe("normalizeTaskPayload", () => {
    it("rejects anything that is not an object", () => {
        expect(normalizeTaskPayload(null)).toBeNull();
        expect(normalizeTaskPayload("x")).toBeNull();
        expect(normalizeTaskPayload(3)).toBeNull();
    });

    it("rejects a payload without a task id", () => {
        expect(normalizeTaskPayload({ status: "running" })).toBeNull();
    });

    it("rejects an unknown status", () => {
        expect(normalizeTaskPayload({ taskId: "a", status: "exploded" })).toBeNull();
        expect(normalizeTaskPayload({ taskId: "a" })).toBeNull();
    });

    it("accepts camelCase fields", () => {
        expect(
            normalizeTaskPayload({
                taskId: "a",
                status: "running",
                updatedAt: "2026-01-01T00:00:00Z",
                message: "half way",
                progress: 50,
                queue: "doc",
                task: "render",
            }),
        ).toEqual({
            taskId: "a",
            status: "running",
            updatedAt: "2026-01-01T00:00:00Z",
            message: "half way",
            progress: 50,
            queue: "doc",
            task: "render",
        });
    });

    it("accepts snake_case fields", () => {
        const task = normalizeTaskPayload({
            task_id: "b",
            status: "success",
            updated_at: "2026-01-01T00:00:00Z",
        });
        expect(task).toMatchObject({
            taskId: "b",
            status: "success",
            updatedAt: "2026-01-01T00:00:00Z",
        });
    });

    it("fills in updatedAt and drops optional fields of the wrong type", () => {
        const task = normalizeTaskPayload({
            taskId: "c",
            status: "queued",
            progress: "50",
            message: null,
        });
        expect(task?.progress).toBeUndefined();
        expect(task?.message).toBeUndefined();
        expect(Number.isNaN(Date.parse(task!.updatedAt))).toBe(false);
    });

    it("stringifies non-string ids and messages", () => {
        const task = normalizeTaskPayload({ taskId: 7, status: "failure", message: 404 });
        expect(task).toMatchObject({ taskId: "7", message: "404" });
    });
});

describe("updateTask", () => {
    it("stores the task and publishes it as the latest update", () => {
        const event = { taskId: "a", status: "queued", updatedAt: "t1" } as const;
        updateTask(event);
        expect($tasks.get().a).toEqual(event);
        expect($latestTaskUpdate.get()).toEqual(event);
    });

    it("merges with the previous state of the same task", () => {
        updateTask({
            taskId: "a",
            status: "running",
            updatedAt: "t1",
            task: "render",
            progress: 10,
        });
        updateTask({ taskId: "a", status: "success", updatedAt: "t2" });
        expect($tasks.get().a).toEqual({
            taskId: "a",
            status: "success",
            updatedAt: "t2",
            task: "render",
            progress: 10,
        });
        expect($latestTaskUpdate.get()?.task).toBe("render");
    });

    it("keeps tasks apart", () => {
        updateTask({ taskId: "a", status: "running", updatedAt: "t1" });
        updateTask({ taskId: "b", status: "queued", updatedAt: "t1" });
        expect(Object.keys($tasks.get()).sort()).toEqual(["a", "b"]);
    });
});

describe("removeTask", () => {
    it("drops the task", () => {
        updateTask({ taskId: "a", status: "running", updatedAt: "t1" });
        removeTask("a");
        expect("a" in $tasks.get()).toBe(false);
    });
});

describe("taskAlertSeverity", () => {
    it.each([
        ["success", "success"],
        ["failure", "error"],
        ["stopped", "warning"],
        ["queued", "info"],
        ["running", "info"],
    ] as const)("%s → %s", (status, severity) => {
        expect(taskAlertSeverity(status)).toBe(severity);
    });
});
