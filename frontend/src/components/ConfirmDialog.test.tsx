import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { ConfirmDialog } from "./ConfirmDialog";

function renderDialog(props: Partial<Parameters<typeof ConfirmDialog>[0]> = {}) {
    const onCancel = vi.fn();
    const onConfirm = vi.fn();
    render(
        <ConfirmDialog
            open
            title="Delete todo"
            message="Delete this todo?"
            onCancel={onCancel}
            onConfirm={onConfirm}
            {...props}
        />,
    );
    return { onCancel, onConfirm };
}

describe("ConfirmDialog", () => {
    it("shows the title and message with a Delete button by default", () => {
        renderDialog();
        const dialog = screen.getByRole("dialog");
        expect(dialog).toHaveTextContent("Delete todo");
        expect(dialog).toHaveTextContent("Delete this todo?");
        expect(screen.getByRole("button", { name: "Delete" })).toBeInTheDocument();
    });

    it("renders nothing when closed", () => {
        renderDialog({ open: false });
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
    });

    it("uses a custom confirm label", () => {
        renderDialog({ confirmLabel: "Send" });
        expect(screen.getByRole("button", { name: "Send" })).toBeInTheDocument();
    });

    it("calls onConfirm and onCancel", async () => {
        const user = userEvent.setup();
        const { onCancel, onConfirm } = renderDialog();
        await user.click(screen.getByRole("button", { name: "Delete" }));
        await user.click(screen.getByRole("button", { name: "Cancel" }));
        expect(onConfirm).toHaveBeenCalledTimes(1);
        expect(onCancel).toHaveBeenCalledTimes(1);
    });

    it("cancels on Escape", async () => {
        const user = userEvent.setup();
        const { onCancel } = renderDialog();
        await user.keyboard("{Escape}");
        expect(onCancel).toHaveBeenCalled();
    });

    it("disables both buttons while loading", () => {
        renderDialog({ loading: true });
        expect(screen.getByRole("button", { name: "Delete" })).toBeDisabled();
        expect(screen.getByRole("button", { name: "Cancel" })).toBeDisabled();
    });
});
