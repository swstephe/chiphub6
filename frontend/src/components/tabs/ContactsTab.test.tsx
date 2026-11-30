import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";

import { invalidateKeys } from "../../store/client";
import type { ContactSchema } from "../../store/schemas";
import { contact } from "../../test/data";
import { stubApi, writes } from "../../test/fetch";
import { ContactsTab } from "./ContactsTab";

const ann = contact(1, "Ann");
const bob = contact(2, "Bob");

beforeEach(() => {
    invalidateKeys(() => true);
});

/** A contact backend holding `rows`. */
function contactApi(initial: ContactSchema[]) {
    let rows = initial;
    return stubApi({
        "GET /contact/": () => rows,
        "POST /contact/": ({ body }: { body: unknown }) => {
            const created = { ...ann, ...(body as object), id: 99 };
            rows = [...rows, created];
            return created;
        },
        "PUT /contact/1/": ({ body }: { body: unknown }) => {
            rows = rows.map((r) => (r.id === 1 ? { ...r, ...(body as object) } : r));
            return rows.find((r) => r.id === 1);
        },
        "DELETE /contact/1/": () => {
            rows = rows.filter((r) => r.id !== 1);
        },
    });
}

describe("ContactsTab", () => {
    it("lists contacts with their email", async () => {
        contactApi([ann, bob]);
        render(<ContactsTab />);
        expect(await screen.findByText("Ann")).toBeInTheDocument();
        expect(screen.getByText("ann@x.com")).toBeInTheDocument();
        expect(screen.getByText("Bob")).toBeInTheDocument();
    });

    it("says when there are none", async () => {
        contactApi([]);
        render(<ContactsTab />);
        expect(await screen.findByText("No contacts")).toBeInTheDocument();
    });

    it("creates a contact, requiring name and email", async () => {
        const user = userEvent.setup();
        const requests = contactApi([]);
        render(<ContactsTab />);
        await screen.findByText("No contacts");

        await user.click(screen.getByRole("button", { name: "Add contact" }));
        const dialog = screen.getByRole("dialog", { name: "New contact" });
        const save = within(dialog).getByRole("button", { name: "Save" });
        await user.type(within(dialog).getByRole("textbox", { name: "Name" }), "Cat");
        expect(save).toBeDisabled();
        await user.type(within(dialog).getByRole("textbox", { name: "Email" }), "cat@x.com");
        await user.click(save);

        expect(await screen.findByText("cat@x.com")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({
                method: "POST",
                path: "/contact/",
                body: { name: "Cat", email: "cat@x.com" },
            }),
        ]);
    });

    it("edits a contact", async () => {
        const user = userEvent.setup();
        const requests = contactApi([ann]);
        render(<ContactsTab />);
        await user.click(await screen.findByText("Ann"));

        const dialog = screen.getByRole("dialog", { name: "Edit contact" });
        const email = within(dialog).getByRole("textbox", { name: "Email" });
        expect(email).toHaveValue("ann@x.com");
        await user.clear(email);
        await user.type(email, "ann@y.com");
        await user.click(within(dialog).getByRole("button", { name: "Save" }));

        expect(await screen.findByText("ann@y.com")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({
                method: "PUT",
                path: "/contact/1/",
                body: { name: "Ann", email: "ann@y.com" },
            }),
        ]);
    });

    it("deletes a contact after confirming by name", async () => {
        const user = userEvent.setup();
        const requests = contactApi([ann, bob]);
        render(<ContactsTab />);
        await user.click(await screen.findByText("Ann"));
        await user.click(screen.getByRole("button", { name: "Delete" }));

        const confirm = screen.getByRole("dialog", { name: "Delete contact" });
        expect(confirm).toHaveTextContent("Delete Ann?");
        await user.click(within(confirm).getByRole("button", { name: "Delete" }));

        await waitFor(() => expect(screen.queryByText("Ann")).not.toBeInTheDocument());
        expect(screen.getByText("Bob")).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({ method: "DELETE", path: "/contact/1/" }),
        ]);
    });

    it("searches by name and email", async () => {
        const user = userEvent.setup();
        const requests = contactApi([ann, bob]);
        render(<ContactsTab />);
        await screen.findByText("Ann");
        await user.type(screen.getByRole("searchbox", { name: "Search contacts" }), "bo");
        await waitFor(() =>
            expect(requests.at(-1)).toMatchObject({
                path: "/contact/",
                query: "?name=bo&email=bo",
            }),
        );
    });
});
