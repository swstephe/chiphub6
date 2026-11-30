import { act, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";

import { $latestTaskUpdate, $tasks, updateTask } from "../store/tasks";
import { TaskStatusSnackbar } from "./TaskStatusSnackbar";

beforeEach(() => {
    $tasks.set({});
    $latestTaskUpdate.set(null);
});

describe("TaskStatusSnackbar", () => {
    it("shows nothing before a task event", () => {
        render(<TaskStatusSnackbar />);
        expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    });

    it("shows the task's message", () => {
        render(<TaskStatusSnackbar />);
        act(() =>
            updateTask({ taskId: "a", status: "success", updatedAt: "t", message: "Message sent" }),
        );
        expect(screen.getByRole("alert")).toHaveTextContent("Message sent");
        expect(screen.getByRole("alert")).toHaveClass("MuiAlert-colorSuccess");
    });

    it("falls back to the task name and status", () => {
        render(<TaskStatusSnackbar />);
        act(() =>
            updateTask({ taskId: "a", status: "failure", updatedAt: "t", task: "send_message" }),
        );
        expect(screen.getByRole("alert")).toHaveTextContent("send_message: failure");
        expect(screen.getByRole("alert")).toHaveClass("MuiAlert-colorError");
    });

    it("shows the latest of several events", () => {
        render(<TaskStatusSnackbar />);
        act(() => updateTask({ taskId: "a", status: "running", updatedAt: "t", message: "first" }));
        act(() =>
            updateTask({ taskId: "b", status: "running", updatedAt: "t", message: "second" }),
        );
        expect(screen.getByRole("alert")).toHaveTextContent("second");
    });

    it("falls back to the task id without a name", () => {
        render(<TaskStatusSnackbar />);
        act(() => updateTask({ taskId: "abc", status: "running", updatedAt: "t" }));
        expect(screen.getByRole("alert")).toHaveTextContent("abc: running");
    });

    it("closes from its close button", async () => {
        const user = userEvent.setup();
        render(<TaskStatusSnackbar />);
        act(() => updateTask({ taskId: "a", status: "stopped", updatedAt: "t" }));
        await user.click(screen.getByRole("button", { name: /close/i }));
        await waitFor(() => expect(screen.queryByRole("alert")).not.toBeInTheDocument());
    });
});
