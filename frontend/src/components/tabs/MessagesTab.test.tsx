import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { invalidateKeys } from "../../store/client";
import type { MessageSchema } from "../../store/schemas";
import { $tasks, updateTask } from "../../store/tasks";
import { contact, message } from "../../test/data";
import { stubApi, writes, type ApiRequestLog } from "../../test/fetch";
import { MessagesTab } from "./MessagesTab";

vi.mock("../MarkdownEditor", () => import("../../test/mocks"));

const ann = contact(1, "Ann");
const bob = contact(2, "Bob");
const cat = contact(3, "Cat");

beforeEach(() => {
    invalidateKeys(() => true);
    $tasks.set({});
});

function bodyOf(request: ApiRequestLog) {
    return JSON.parse((request.body as FormData).get("body") as string);
}

function messageApi(initial: MessageSchema[], extra: Record<string, unknown> = {}) {
    let rows = initial;
    const find = (id: number) => rows.find((r) => r.id === id)!;
    return stubApi({
        "GET /contact/": [ann, bob, cat],
        "GET /message/": () => rows,
        "GET /message/1/content/": "Hello Bob",
        "GET /message/2/content/": "Already sent",
        "GET /message/9/content/": "",
        "POST /message/": ({ body }: ApiRequestLog) => {
            const { title } = JSON.parse((body as FormData).get("body") as string);
            const created = message(9, title, ann, [bob]);
            rows = [...rows, created];
            return created;
        },
        "PUT /message/1/": ({ body }: ApiRequestLog) => {
            const { title } = JSON.parse((body as FormData).get("body") as string);
            rows = rows.map((r) => (r.id === 1 ? { ...r, title } : r));
            return find(1);
        },
        "GET /message/9/": () => find(9),
        "GET /message/1/": () => find(1),
        "POST /message/1/send/": () => {
            rows = rows.map((r) =>
                r.id === 1 ? { ...r, sent: true, sentAt: "2026-01-03T00:00:00Z" } : r,
            );
            setTimeout(() => updateTask({ taskId: "job-1", status: "success", updatedAt: "t" }));
            return "job-1";
        },
        "DELETE /message/1/": () => {
            rows = rows.filter((r) => r.id !== 1);
        },
        ...extra,
    });
}

const draft = message(1, "Lunch?", ann, [bob]);
const sent = message(2, "Done", ann, [bob, cat], true);

async function pick(user: ReturnType<typeof userEvent.setup>, label: string, option: string) {
    await user.click(screen.getByRole("combobox", { name: label }));
    await user.click(await screen.findByRole("option", { name: option }));
}

describe("MessagesTab", () => {
    it("lists messages with sender, recipients and state", async () => {
        messageApi([draft, sent]);
        render(<MessagesTab />);
        const draftRow = (await screen.findByText("Lunch?")).closest<HTMLElement>("[role=button]")!;
        expect(draftRow).toHaveTextContent("Ann to Bob");
        expect(draftRow).toHaveTextContent("Draft");
        const sentRow = screen.getByText("Done").closest<HTMLElement>("[role=button]")!;
        expect(sentRow).toHaveTextContent("Ann to Bob, Cat");
        expect(sentRow).toHaveTextContent("Sent");
        expect(screen.getByText("Select a message, or compose a new one")).toBeInTheDocument();
    });

    it("says when there are none", async () => {
        messageApi([]);
        render(<MessagesTab />);
        expect(await screen.findByText("No messages")).toBeInTheDocument();
    });

    it("needs a sender, a recipient and a subject before saving", async () => {
        const user = userEvent.setup();
        messageApi([]);
        render(<MessagesTab />);
        await user.click(screen.getByRole("button", { name: "Compose" }));
        const saveDraft = screen.getByRole("button", { name: "Save draft" });
        const send = screen.getByRole("button", { name: "Send" });
        expect(saveDraft).toBeDisabled();

        await pick(user, "From", "Ann <ann@x.com>");
        await user.type(screen.getByRole("textbox", { name: "Subject" }), "Hi");
        expect(saveDraft).toBeDisabled();
        await pick(user, "To", "Bob <bob@x.com>");
        expect(saveDraft).toBeEnabled();
        expect(send).toBeEnabled();
    });

    it("keeps a contact out of both To and Cc", async () => {
        const user = userEvent.setup();
        messageApi([]);
        render(<MessagesTab />);
        await user.click(screen.getByRole("button", { name: "Compose" }));
        await pick(user, "To", "Bob <bob@x.com>");
        await user.click(screen.getByRole("combobox", { name: "Cc" }));
        const options = await screen.findAllByRole("option");
        expect(options.map((o) => o.textContent)).toEqual(["Ann <ann@x.com>", "Cat <cat@x.com>"]);
    });

    it("saves a new draft with the sender's id and recipients' emails", async () => {
        const user = userEvent.setup();
        const requests = messageApi([]);
        render(<MessagesTab />);
        await user.click(screen.getByRole("button", { name: "Compose" }));
        await pick(user, "From", "Ann <ann@x.com>");
        await pick(user, "To", "Bob <bob@x.com>");
        await pick(user, "Cc", "Cat <cat@x.com>");
        await user.type(screen.getByRole("textbox", { name: "Subject" }), " Hi ");
        await user.type(screen.getByRole("textbox", { name: "Body" }), "Hello");
        await user.click(screen.getByRole("button", { name: "Save draft" }));

        await waitFor(() => expect(writes(requests)).toHaveLength(1));
        const [post] = writes(requests);
        expect(post).toMatchObject({ method: "POST", path: "/message/" });
        expect(bodyOf(post)).toEqual({
            title: "Hi",
            sender: "1",
            recipientsTo: ["bob@x.com"],
            recipientsCc: ["cat@x.com"],
            recipientsBcc: [],
        });
        expect(await ((post.body as FormData).get("file") as File).text()).toBe("Hello");
        expect(await screen.findByRole("button", { name: "Delete" })).toBeInTheDocument();
    });

    it("opens a draft with its fields and text", async () => {
        const user = userEvent.setup();
        messageApi([draft]);
        render(<MessagesTab />);
        await user.click(await screen.findByText("Lunch?"));

        expect(await screen.findByRole("textbox", { name: "Body" })).toHaveValue("Hello Bob");
        expect(screen.getByRole("textbox", { name: "Subject" })).toHaveValue("Lunch?");
        expect(screen.getByRole("combobox", { name: "From" })).toHaveTextContent("Ann <ann@x.com>");
        expect(screen.getByRole("button", { name: "Bob <bob@x.com>" })).toBeInTheDocument();
    });

    it("updates a draft, uploading the text only when it changed", async () => {
        const user = userEvent.setup();
        const requests = messageApi([draft]);
        render(<MessagesTab />);
        await user.click(await screen.findByText("Lunch?"));
        const subject = await screen.findByRole("textbox", { name: "Subject" });

        await user.type(subject, "!");
        await user.click(screen.getByRole("button", { name: "Save draft" }));
        await waitFor(() => expect(writes(requests)).toHaveLength(1));
        expect(writes(requests)[0]).toMatchObject({ method: "PUT", path: "/message/1/" });
        expect(bodyOf(writes(requests)[0])).toMatchObject({
            title: "Lunch?!",
            sender: ann,
            recipientsTo: [bob],
            recipientsCc: [],
            recipientsBcc: [],
        });
        expect((writes(requests)[0].body as FormData).has("file")).toBe(false);

        await user.type(screen.getByRole("textbox", { name: "Body" }), "!");
        await user.click(screen.getByRole("button", { name: "Save draft" }));
        await waitFor(() => expect(writes(requests)).toHaveLength(2));
        expect((writes(requests)[1].body as FormData).has("file")).toBe(true);
    });

    it("saves, sends, then shows the message as sent", async () => {
        const user = userEvent.setup();
        const requests = messageApi([draft]);
        render(<MessagesTab />);
        await user.click(await screen.findByText("Lunch?"));
        await screen.findByRole("textbox", { name: "Body" });
        await user.click(screen.getByRole("button", { name: "Send" }));

        expect(await screen.findByText(/^Sent /)).toBeInTheDocument();
        expect(writes(requests).map((r) => `${r.method} ${r.path}`)).toEqual([
            "PUT /message/1/",
            "POST /message/1/send/",
        ]);
        expect(screen.queryByRole("button", { name: "Send" })).not.toBeInTheDocument();
        expect(screen.getByRole("textbox", { name: "Subject" })).toBeDisabled();
        await waitFor(() =>
            expect(screen.getByText("Lunch?").closest("[role=button]")).toHaveTextContent("Sent"),
        );
    });

    it("shows a sent message read-only", async () => {
        const user = userEvent.setup();
        messageApi([sent]);
        render(<MessagesTab />);
        await user.click(await screen.findByText("Done"));

        expect(await screen.findByRole("textbox", { name: "Body" })).toHaveAttribute("readonly");
        expect(screen.getByText(/^Sent /)).toBeInTheDocument();
        expect(screen.getByRole("textbox", { name: "Subject" })).toBeDisabled();
        expect(screen.getByRole("combobox", { name: "To" })).toBeDisabled();
        expect(screen.queryByRole("button", { name: "Save draft" })).not.toBeInTheDocument();
        expect(screen.getByRole("button", { name: "Delete" })).toBeEnabled();
    });

    it("shows an error when sending fails", async () => {
        const user = userEvent.setup();
        messageApi([draft], { "POST /message/1/send/": new Response(null, { status: 502 }) });
        render(<MessagesTab />);
        await user.click(await screen.findByText("Lunch?"));
        await screen.findByRole("textbox", { name: "Body" });
        await user.click(screen.getByRole("button", { name: "Send" }));

        expect(await screen.findByRole("alert")).toHaveTextContent("API Error: 502");
        expect(screen.getByRole("button", { name: "Send" })).toBeEnabled();
    });

    // BUG: nanoquery's mutate() resolves undefined on failure instead of throwing, so a
    // failed save is passed on as the saved message and the draft disappears.
    it.fails("shows an error when saving a draft fails", async () => {
        const user = userEvent.setup();
        messageApi([draft], { "PUT /message/1/": new Response(null, { status: 500 }) });
        render(<MessagesTab />);
        await user.click(await screen.findByText("Lunch?"));
        await screen.findByRole("textbox", { name: "Body" });
        await user.click(screen.getByRole("button", { name: "Save draft" }));

        expect(await screen.findByRole("alert")).toHaveTextContent("API Error: 500");
    });

    it("discards a new message without a request", async () => {
        const user = userEvent.setup();
        const requests = messageApi([]);
        render(<MessagesTab />);
        await user.click(screen.getByRole("button", { name: "Compose" }));
        await user.click(screen.getByRole("button", { name: "Discard" }));
        const confirm = screen.getByRole("dialog", { name: "Discard draft" });
        await user.click(within(confirm).getByRole("button", { name: "Delete" }));

        expect(
            await screen.findByText("Select a message, or compose a new one"),
        ).toBeInTheDocument();
        expect(writes(requests)).toEqual([]);
    });

    it("deletes a saved message after confirming", async () => {
        const user = userEvent.setup();
        const requests = messageApi([draft]);
        render(<MessagesTab />);
        await user.click(await screen.findByText("Lunch?"));
        await user.click(await screen.findByRole("button", { name: "Delete" }));
        const confirm = screen.getByRole("dialog", { name: "Delete message" });
        expect(confirm).toHaveTextContent("Delete Lunch??");
        await user.click(within(confirm).getByRole("button", { name: "Delete" }));

        expect(await screen.findByText("No messages")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({ method: "DELETE", path: "/message/1/" }),
        ]);
    });
});
