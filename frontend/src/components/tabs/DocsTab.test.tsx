import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { invalidateKeys } from "../../store/client";
import type { DocSchema } from "../../store/schemas";
import { doc } from "../../test/data";
import { stubApi, writes, type ApiRequestLog } from "../../test/fetch";
import { DocsTab } from "./DocsTab";

vi.mock("../MarkdownEditor", () => import("../../test/mocks"));

beforeEach(() => {
    invalidateKeys(() => true);
});

/** Autosave waits 1.5 s after the last change. */
const AUTOSAVE = { timeout: 3000 };

function docApi(initial: DocSchema[], extra: Record<string, unknown> = {}) {
    let rows = initial;
    return stubApi({
        "GET /doc/": () => rows,
        "GET /doc/1/content/": "# One",
        "GET /doc/7/content/": "",
        "POST /doc/": () => {
            const created = doc(7, "Untitled");
            rows = [...rows, created];
            return created;
        },
        "PUT /doc/1/": ({ body }: ApiRequestLog) => {
            const { title } = JSON.parse((body as FormData).get("body") as string);
            rows = rows.map((r) => (r.id === 1 ? { ...r, title } : r));
            return rows.find((r) => r.id === 1);
        },
        "DELETE /doc/1/": () => {
            rows = rows.filter((r) => r.id !== 1);
        },
        ...extra,
    });
}

async function openDoc(title: string) {
    const user = userEvent.setup();
    await user.click(await screen.findByText(title));
    await screen.findByRole("textbox", { name: "Body" });
    return user;
}

function uploads(requests: ApiRequestLog[]) {
    return writes(requests).map(({ method, path, body }) => ({
        method,
        path,
        body: JSON.parse((body as FormData).get("body") as string),
        file: (body as FormData).has("file"),
    }));
}

describe("DocsTab", () => {
    it("lists documents and asks to pick one", async () => {
        docApi([doc(1, "One"), doc(2, "Two")]);
        render(<DocsTab />);
        expect(await screen.findByText("One")).toBeInTheDocument();
        expect(screen.getByText("Two")).toBeInTheDocument();
        expect(screen.getByText("Select a document, or create a new one")).toBeInTheDocument();
    });

    it("says when there are none", async () => {
        docApi([]);
        render(<DocsTab />);
        expect(await screen.findByText("No documents")).toBeInTheDocument();
    });

    it("opens a document with its stored text", async () => {
        docApi([doc(1, "One")]);
        render(<DocsTab />);
        await openDoc("One");
        expect(screen.getByRole("textbox", { name: "Title" })).toHaveValue("One");
        expect(screen.getByRole("textbox", { name: "Body" })).toHaveValue("# One");
        expect(screen.getByRole("status")).toHaveTextContent("Saved");
    });

    it("shows a failed content load", async () => {
        const user = userEvent.setup();
        docApi([doc(1, "One")], { "GET /doc/1/content/": new Response(null, { status: 500 }) });
        render(<DocsTab />);
        await user.click(await screen.findByText("One"));
        expect(await screen.findByRole("alert")).toHaveTextContent("API Error: 500");
    });

    it("creates an untitled empty document and opens it", async () => {
        const user = userEvent.setup();
        const requests = docApi([]);
        render(<DocsTab />);
        await user.click(screen.getByRole("button", { name: "New document" }));

        expect(await screen.findByRole("textbox", { name: "Title" })).toHaveValue("Untitled");
        expect(uploads(requests)).toEqual([
            { method: "POST", path: "/doc/", body: { title: "Untitled" }, file: true },
        ]);
    });

    it("autosaves a title change without re-uploading the text", async () => {
        const requests = docApi([doc(1, "One")]);
        render(<DocsTab />);
        const user = await openDoc("One");

        await user.type(screen.getByRole("textbox", { name: "Title" }), "!");
        expect(screen.getByRole("status")).toHaveTextContent("Unsaved changes");

        await waitFor(
            () => expect(screen.getByRole("status")).toHaveTextContent("Saved"),
            AUTOSAVE,
        );
        expect(uploads(requests)).toEqual([
            { method: "PUT", path: "/doc/1/", body: { title: "One!" }, file: false },
        ]);
        expect(
            await screen.findByText("One!", { selector: ".MuiListItemText-primary" }),
        ).toBeInTheDocument();
    });

    it("autosaves a text change by uploading the file", async () => {
        const requests = docApi([doc(1, "One")]);
        render(<DocsTab />);
        const user = await openDoc("One");

        await user.type(screen.getByRole("textbox", { name: "Body" }), " more");
        await waitFor(() => expect(writes(requests)).toHaveLength(1), AUTOSAVE);
        const form = writes(requests)[0].body as FormData;
        expect(await (form.get("file") as File).text()).toBe("# One more");
    });

    it("saves a blank title as Untitled", async () => {
        const requests = docApi([doc(1, "One")]);
        render(<DocsTab />);
        const user = await openDoc("One");
        await user.clear(screen.getByRole("textbox", { name: "Title" }));
        await waitFor(() => expect(writes(requests)).toHaveLength(1), AUTOSAVE);
        expect(uploads(requests)[0].body).toEqual({ title: "Untitled" });
    });

    it("saves pending changes when switching documents", async () => {
        const requests = docApi([doc(1, "One"), doc(7, "Seven")]);
        render(<DocsTab />);
        const user = await openDoc("One");
        await user.type(screen.getByRole("textbox", { name: "Title" }), "!");
        await user.click(screen.getByText("Seven"));

        await waitFor(() => expect(writes(requests)).toHaveLength(1));
        expect(uploads(requests)[0]).toMatchObject({ path: "/doc/1/", body: { title: "One!" } });
    });

    // BUG: nanoquery's mutate() resolves undefined on failure instead of throwing, so
    // useAutosave never sees the error and reports the change as saved.
    it.fails("reports a failed save", async () => {
        const requests = docApi([doc(1, "One")], {
            "PUT /doc/1/": new Response(null, { status: 500 }),
        });
        render(<DocsTab />);
        const user = await openDoc("One");
        await user.type(screen.getByRole("textbox", { name: "Title" }), "!");
        await waitFor(() => expect(writes(requests)).toHaveLength(1), AUTOSAVE);
        await waitFor(() => expect(screen.getByRole("status")).toHaveTextContent("Save failed"));
    });

    it("deletes the open document after confirming", async () => {
        const requests = docApi([doc(1, "One")]);
        render(<DocsTab />);
        const user = await openDoc("One");
        await user.click(screen.getByRole("button", { name: "Delete document" }));
        const confirm = screen.getByRole("dialog", { name: "Delete document" });
        expect(confirm).toHaveTextContent("Delete One?");
        await user.click(within(confirm).getByRole("button", { name: "Delete" }));

        expect(
            await screen.findByText("Select a document, or create a new one"),
        ).toBeInTheDocument();
        expect(await screen.findByText("No documents")).toBeInTheDocument();
        expect(writes(requests).map((r) => r.method)).toEqual(["DELETE"]);
    });

    it("does not save a deleted document's pending changes", async () => {
        const requests = docApi([doc(1, "One")]);
        render(<DocsTab />);
        const user = await openDoc("One");
        await user.type(screen.getByRole("textbox", { name: "Title" }), "!");
        await user.click(screen.getByRole("button", { name: "Delete document" }));
        await user.click(
            within(screen.getByRole("dialog", { name: "Delete document" })).getByRole("button", {
                name: "Delete",
            }),
        );

        await screen.findByText("Select a document, or create a new one");
        await new Promise((r) => setTimeout(r, 50));
        expect(writes(requests).map((r) => r.method)).toEqual(["DELETE"]);
    });
});
