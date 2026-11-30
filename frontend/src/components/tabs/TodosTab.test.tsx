import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";

import { invalidateKeys } from "../../store/client";
import { todo } from "../../test/data";
import { stubApi, writes } from "../../test/fetch";
import { TodosTab } from "./TodosTab";

beforeEach(() => {
    invalidateKeys(() => true);
});

describe("TodosTab", () => {
    it("lists the todos, crossing out done ones", async () => {
        stubApi({ "GET /todo/": [todo(1, "Milk"), todo(2, "Eggs", true)] });
        render(<TodosTab />);
        expect(await screen.findByText("Milk")).not.toHaveClass("line-through");
        expect(screen.getByText("Eggs").closest(".line-through")).not.toBeNull();
        expect(screen.getByRole("checkbox", { name: "Done: Eggs" })).toBeChecked();
    });

    it("says when there are none", async () => {
        stubApi({ "GET /todo/": [] });
        render(<TodosTab />);
        expect(await screen.findByText("No todos")).toBeInTheDocument();
    });

    it("shows a failed load", async () => {
        stubApi({ "GET /todo/": new Response(null, { status: 500 }) });
        render(<TodosTab />);
        expect(await screen.findByRole("alert")).toHaveTextContent("API Error: 500");
    });

    it("creates a todo", async () => {
        const user = userEvent.setup();
        let rows = [todo(1, "Milk")];
        const requests = stubApi({
            "GET /todo/": () => rows,
            "POST /todo/": () => {
                rows = [...rows, todo(2, "Bread")];
                return rows[1];
            },
        });
        render(<TodosTab />);
        await screen.findByText("Milk");

        await user.click(screen.getByRole("button", { name: "Add todo" }));
        const dialog = screen.getByRole("dialog", { name: "New todo" });
        const save = within(dialog).getByRole("button", { name: "Save" });
        expect(save).toBeDisabled();
        await user.type(within(dialog).getByRole("textbox", { name: "Item" }), "Bread");
        await user.click(save);

        expect(await screen.findByText("Bread")).toBeInTheDocument();
        await waitFor(() => expect(screen.queryByRole("dialog")).not.toBeInTheDocument());
        await waitFor(() => expect(requests.filter((r) => r.method === "GET")).toHaveLength(2));
        expect(screen.getByText("Milk")).toBeInTheDocument();
        expect(screen.getByText("Bread")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({ method: "POST", path: "/todo/", body: { item: "Bread" } }),
        ]);
    });

    it("does not allow saving only whitespace", async () => {
        const user = userEvent.setup();
        stubApi({ "GET /todo/": [] });
        render(<TodosTab />);
        await user.click(screen.getByRole("button", { name: "Add todo" }));
        await user.type(screen.getByRole("textbox", { name: "Item" }), "   ");
        expect(screen.getByRole("button", { name: "Save" })).toBeDisabled();
    });

    it("edits a todo", async () => {
        const user = userEvent.setup();
        let rows = [todo(1, "Milk")];
        const requests = stubApi({
            "GET /todo/": () => rows,
            "PUT /todo/1/": () => (rows = [todo(1, "Oat milk")])[0],
        });
        render(<TodosTab />);
        await user.click(await screen.findByText("Milk"));

        const item = screen.getByRole("textbox", { name: "Item" });
        expect(item).toHaveValue("Milk");
        await user.clear(item);
        await user.type(item, "Oat milk");
        await user.click(screen.getByRole("button", { name: "Save" }));

        expect(await screen.findByText("Oat milk")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({
                method: "PUT",
                path: "/todo/1/",
                body: { item: "Oat milk" },
            }),
        ]);
    });

    it("deletes a todo after confirming", async () => {
        const user = userEvent.setup();
        let rows = [todo(1, "Milk"), todo(2, "Eggs")];
        const requests = stubApi({
            "GET /todo/": () => rows,
            "DELETE /todo/1/": () => {
                rows = rows.filter((r) => r.id !== 1);
            },
        });
        render(<TodosTab />);
        await user.click(await screen.findByText("Milk"));
        await user.click(screen.getByRole("button", { name: "Delete" }));

        const confirm = screen.getByRole("dialog", { name: "Delete todo" });
        await user.click(within(confirm).getByRole("button", { name: "Delete" }));

        await waitFor(() => expect(screen.queryByText("Milk")).not.toBeInTheDocument());
        expect(screen.getByText("Eggs")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({ method: "DELETE", path: "/todo/1/" }),
        ]);
    });

    it("keeps the todo when deleting is cancelled", async () => {
        const user = userEvent.setup();
        const requests = stubApi({ "GET /todo/": [todo(1, "Milk")] });
        render(<TodosTab />);
        await user.click(await screen.findByText("Milk"));
        await user.click(screen.getByRole("button", { name: "Delete" }));
        await user.click(
            within(screen.getByRole("dialog", { name: "Delete todo" })).getByRole("button", {
                name: "Cancel",
            }),
        );
        expect(writes(requests)).toEqual([]);
    });

    it("marks a todo done", async () => {
        const user = userEvent.setup();
        let done = false;
        const requests = stubApi({
            "GET /todo/": () => [todo(1, "Milk", done)],
            "POST /todo/1/complete/": () => {
                done = true;
                return null;
            },
        });
        render(<TodosTab />);
        await user.click(await screen.findByRole("checkbox", { name: "Done: Milk" }));

        await waitFor(() =>
            expect(screen.getByRole("checkbox", { name: "Done: Milk" })).toBeChecked(),
        );
        expect(writes(requests)).toEqual([
            expect.objectContaining({
                method: "POST",
                path: "/todo/1/complete/",
                query: "?done=true",
            }),
        ]);
    });

    it("searches", async () => {
        const user = userEvent.setup();
        const requests = stubApi({
            "GET /todo/": ({ query }: { query: string }) =>
                query ? [todo(2, "Eggs")] : [todo(1, "Milk"), todo(2, "Eggs")],
        });
        render(<TodosTab />);
        await screen.findByText("Milk");
        await user.type(screen.getByRole("searchbox", { name: "Search todos" }), "egg");

        await waitFor(() => expect(screen.queryByText("Milk")).not.toBeInTheDocument());
        expect(screen.getByText("Eggs")).toBeInTheDocument();
        expect(requests.at(-1)).toMatchObject({ path: "/todo/", query: "?search=egg" });
    });
});
