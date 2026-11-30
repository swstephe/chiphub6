import { act, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import App from "./App";
import { updateTask } from "./store/tasks";
import { stubApi } from "./test/fetch";

vi.mock("./components/MarkdownEditor", () => import("./test/mocks"));
vi.mock("@fullcalendar/react", () => import("./test/mocks"));
vi.mock("@fullcalendar/react/daygrid", () => ({ default: {} }));
vi.mock("@fullcalendar/react/interaction", () => ({ default: {} }));
vi.mock("@fullcalendar/react/themes/monarch", () => ({ default: {} }));

describe("App", () => {
    it("starts on Contacts and switches tabs", async () => {
        const user = userEvent.setup();
        stubApi({
            "GET /contact/": [],
            "GET /doc/": [],
            "GET /event/": [],
            "GET /message/": [],
            "GET /todo/": [],
        });
        render(<App />);

        expect(screen.getByRole("tab", { name: "Contacts" })).toHaveAttribute(
            "aria-selected",
            "true",
        );
        expect(await screen.findByText("No contacts")).toBeInTheDocument();

        const panels = [
            ["Docs", "No documents"],
            ["Events", "Pick day"],
            ["Messages", "No messages"],
            ["Todos", "No todos"],
        ];
        for (const [tab, content] of panels) {
            await user.click(screen.getByRole("tab", { name: tab }));
            expect(screen.getByRole("tab", { name: tab })).toHaveAttribute("aria-selected", "true");
            expect(await screen.findByText(content)).toBeInTheDocument();
        }
    });

    it("shows task updates from the websocket", async () => {
        stubApi({ "GET /contact/": [] });
        render(<App />);
        act(() =>
            updateTask({ taskId: "a", status: "success", updatedAt: "t", message: "Message sent" }),
        );
        expect(await screen.findByRole("alert")).toHaveTextContent("Message sent");
    });
});
