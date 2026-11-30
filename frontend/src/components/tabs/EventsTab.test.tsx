import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { toDateTimeLocal } from "../../lib/datetime";
import { invalidateKeys } from "../../store/client";
import type { EventSchema } from "../../store/schemas";
import { contact, event } from "../../test/data";
import { stubApi, writes } from "../../test/fetch";
import { PICKED_DAY } from "../../test/mocks";
import { EventsTab } from "./EventsTab";

vi.mock("@fullcalendar/react", () => import("../../test/mocks"));
vi.mock("@fullcalendar/react/daygrid", () => ({ default: {} }));
vi.mock("@fullcalendar/react/interaction", () => ({ default: {} }));
vi.mock("@fullcalendar/react/themes/monarch", () => ({ default: {} }));

const ann = contact(1, "Ann");
const bob = contact(2, "Bob");

beforeEach(() => {
    invalidateKeys(() => true);
});

function eventApi(initial: EventSchema[], extra: Record<string, unknown> = {}) {
    let rows = initial;
    return stubApi({
        "GET /contact/": [ann, bob],
        "GET /event/": () => rows,
        "POST /event/": ({ body }: { body: unknown }) => {
            const created = { ...event(99, ""), ...(body as object), attendees: [] };
            rows = [...rows, created];
            return created;
        },
        "PUT /event/1/": ({ body }: { body: unknown }) => {
            rows = rows.map((r) => (r.id === 1 ? { ...r, ...(body as object), attendees: [] } : r));
            return rows[0];
        },
        "DELETE /event/1/": () => {
            rows = rows.filter((r) => r.id !== 1);
        },
        ...extra,
    });
}

const localAt = (hour: number) =>
    new Date(
        PICKED_DAY.getFullYear(),
        PICKED_DAY.getMonth(),
        PICKED_DAY.getDate(),
        hour,
    ).toISOString();

describe("EventsTab", () => {
    it("puts the events on the calendar", async () => {
        eventApi([event(1, "Standup"), event(2, "Review")]);
        render(<EventsTab />);
        expect(await screen.findByRole("button", { name: "Standup" })).toBeInTheDocument();
        expect(screen.getByRole("button", { name: "Review" })).toBeInTheDocument();
    });

    it("shows a failed first load", async () => {
        stubApi({ "GET /contact/": [], "GET /event/": new Response(null, { status: 503 }) });
        render(<EventsTab />);
        expect(await screen.findByRole("alert")).toHaveTextContent("API Error: 503");
    });

    it("clicking a day starts a one-hour event at 9:00 that day", async () => {
        const user = userEvent.setup();
        eventApi([]);
        render(<EventsTab />);
        await user.click(screen.getByRole("button", { name: "Pick day" }));

        const dialog = screen.getByRole("dialog", { name: "New event" });
        expect(within(dialog).getByLabelText(/^Start/)).toHaveValue(toDateTimeLocal(localAt(9)));
        expect(within(dialog).getByLabelText(/^End/)).toHaveValue(toDateTimeLocal(localAt(10)));
    });

    it("creates an event with attendees", async () => {
        const user = userEvent.setup();
        const requests = eventApi([]);
        render(<EventsTab />);
        await user.click(screen.getByRole("button", { name: "Pick day" }));

        const dialog = screen.getByRole("dialog", { name: "New event" });
        await user.type(within(dialog).getByRole("textbox", { name: "Title" }), "  Lunch  ");
        await user.click(within(dialog).getByRole("combobox", { name: "Attendees" }));
        await user.click(await screen.findByRole("option", { name: "Bob <bob@x.com>" }));
        await user.click(within(dialog).getByRole("button", { name: "Save" }));

        expect(await screen.findByRole("button", { name: "Lunch" })).toBeInTheDocument();
        expect(writes(requests)).toEqual([
            expect.objectContaining({
                method: "POST",
                path: "/event/",
                body: {
                    title: "Lunch",
                    description: null,
                    start: localAt(9),
                    end: localAt(10),
                    attendees: ["bob@x.com"],
                },
            }),
        ]);
    });

    it("refuses a blank title", async () => {
        const user = userEvent.setup();
        const requests = eventApi([]);
        render(<EventsTab />);
        await user.click(screen.getByRole("button", { name: "Pick day" }));
        await user.type(screen.getByRole("textbox", { name: "Title" }), "   ");
        await user.click(screen.getByRole("button", { name: "Save" }));

        expect(screen.getByRole("alert")).toHaveTextContent("Title, start, and end are required.");
        expect(writes(requests)).toEqual([]);

        await user.type(screen.getByRole("textbox", { name: "Title" }), "x");
        expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    });

    // BUG: nanoquery's mutate() resolves undefined on failure instead of throwing, so
    // the tab never reaches its catch: the form closes as if the save had worked.
    it.fails("shows a failed save in the form", async () => {
        const user = userEvent.setup();
        eventApi([], { "POST /event/": new Response(null, { status: 400 }) });
        render(<EventsTab />);
        await user.click(screen.getByRole("button", { name: "Pick day" }));
        await user.type(screen.getByRole("textbox", { name: "Title" }), "Lunch");
        await user.click(screen.getByRole("button", { name: "Save" }));

        expect(await screen.findByRole("alert")).toHaveTextContent("API Error: 400");
        expect(screen.getByRole("dialog", { name: "New event" })).toBeInTheDocument();
    });

    it("opens an event for editing with its fields and attendees", async () => {
        const user = userEvent.setup();
        const requests = eventApi([{ ...event(1, "Standup", [ann]), description: "Daily" }]);
        render(<EventsTab />);
        await user.click(await screen.findByRole("button", { name: "Standup" }));

        const dialog = screen.getByRole("dialog", { name: "Edit event" });
        expect(within(dialog).getByRole("textbox", { name: "Title" })).toHaveValue("Standup");
        expect(within(dialog).getByRole("textbox", { name: "Description" })).toHaveValue("Daily");
        expect(within(dialog).getByLabelText(/^Start/)).toHaveValue(
            toDateTimeLocal("2026-05-06T09:00:00Z"),
        );
        await waitFor(() =>
            expect(
                within(dialog).getByRole("button", { name: "Ann <ann@x.com>" }),
            ).toBeInTheDocument(),
        );

        await user.clear(within(dialog).getByRole("textbox", { name: "Description" }));
        await user.click(within(dialog).getByRole("button", { name: "Save" }));
        await waitFor(() => expect(writes(requests)).toHaveLength(1));
        expect(writes(requests)[0]).toMatchObject({
            method: "PUT",
            path: "/event/1/",
            body: {
                title: "Standup",
                description: null,
                start: "2026-05-06T09:00:00.000Z",
                end: "2026-05-06T10:00:00.000Z",
                attendees: ["ann@x.com"],
            },
        });
    });

    it("deletes an event after confirming", async () => {
        const user = userEvent.setup();
        const requests = eventApi([event(1, "Standup")]);
        render(<EventsTab />);
        await user.click(await screen.findByRole("button", { name: "Standup" }));
        await user.click(screen.getByRole("button", { name: "Delete" }));
        const confirm = screen.getByRole("dialog", { name: "Delete event" });
        expect(confirm).toHaveTextContent("Delete Standup?");
        await user.click(within(confirm).getByRole("button", { name: "Delete" }));

        await waitFor(() =>
            expect(screen.queryByRole("button", { name: "Standup" })).not.toBeInTheDocument(),
        );
        expect(writes(requests)).toEqual([
            expect.objectContaining({ method: "DELETE", path: "/event/1/" }),
        ]);
    });
});
