import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import type { ContactSchema } from "../store/schemas";
import { ContactPicker } from "./ContactPicker";

const contact = (id: number, name: string): ContactSchema => ({
    id,
    name,
    email: `${name.toLowerCase()}@x.com`,
    createdAt: "2026-01-01T00:00:00Z",
    updatedAt: null,
});

const ann = contact(1, "Ann");
const bob = contact(2, "Bob");

describe("ContactPicker", () => {
    it("shows the selected contacts as chips", () => {
        render(
            <ContactPicker label="To" contacts={[ann, bob]} value={[ann]} onChange={() => {}} />,
        );
        expect(screen.getByRole("button", { name: "Ann <ann@x.com>" })).toBeInTheDocument();
    });

    it("lists contacts by name and email and reports a selection", async () => {
        const user = userEvent.setup();
        const onChange = vi.fn();
        render(
            <ContactPicker label="To" contacts={[ann, bob]} value={[ann]} onChange={onChange} />,
        );

        await user.click(screen.getByRole("combobox", { name: "To" }));
        await user.click(screen.getByRole("option", { name: "Bob <bob@x.com>" }));
        expect(onChange).toHaveBeenCalledWith([ann, bob]);
    });

    it("matches selected contacts by id, not identity", async () => {
        const user = userEvent.setup();
        render(
            <ContactPicker
                label="To"
                contacts={[ann, bob]}
                value={[{ ...ann }]}
                onChange={() => {}}
            />,
        );
        await user.click(screen.getByRole("combobox", { name: "To" }));
        expect(screen.getByRole("option", { name: "Ann <ann@x.com>" })).toHaveAttribute(
            "aria-selected",
            "true",
        );
    });

    it("says when there are no contacts", async () => {
        const user = userEvent.setup();
        render(<ContactPicker label="To" contacts={[]} value={[]} onChange={() => {}} />);
        await user.click(screen.getByRole("combobox", { name: "To" }));
        expect(screen.getByText("No contacts")).toBeInTheDocument();
    });
});
