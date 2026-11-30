import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { EmptyState, ErrorState, ListBody, LoadingState } from "./PanelState";

describe("ErrorState", () => {
    it("shows the error's message", () => {
        render(<ErrorState error={new Error("API Error: 500")} />);
        expect(screen.getByRole("alert")).toHaveTextContent("API Error: 500");
    });

    it("falls back to a generic message for non-errors", () => {
        render(<ErrorState error="nope" />);
        expect(screen.getByRole("alert")).toHaveTextContent("Something went wrong");
    });
});

describe("LoadingState and EmptyState", () => {
    it("show a spinner and a label", () => {
        render(
            <>
                <LoadingState />
                <EmptyState label="No todos" />
            </>,
        );
        expect(screen.getByRole("progressbar")).toBeInTheDocument();
        expect(screen.getByText("No todos")).toBeInTheDocument();
    });
});

describe("ListBody", () => {
    const children = vi.fn((rows: string[]) => (
        <ul>
            {rows.map((r) => (
                <li key={r}>{r}</li>
            ))}
        </ul>
    ));

    it("shows a spinner before the first response", () => {
        render(
            <ListBody rows={undefined} error={undefined} empty="None">
                {children}
            </ListBody>,
        );
        expect(screen.getByRole("progressbar")).toBeInTheDocument();
        expect(children).not.toHaveBeenCalled();
    });

    it("shows the error when the first response failed", () => {
        render(
            <ListBody rows={undefined} error={new Error("down")} empty="None">
                {children}
            </ListBody>,
        );
        expect(screen.getByRole("alert")).toHaveTextContent("down");
    });

    it("keeps showing rows despite a later error", () => {
        render(
            <ListBody rows={["a"]} error={new Error("down")} empty="None">
                {children}
            </ListBody>,
        );
        expect(screen.getByRole("listitem")).toHaveTextContent("a");
        expect(screen.queryByRole("alert")).not.toBeInTheDocument();
    });

    it("shows the empty label for no rows", () => {
        render(
            <ListBody rows={[]} error={undefined} empty="None">
                {children}
            </ListBody>,
        );
        expect(screen.getByText("None")).toBeInTheDocument();
    });

    it("renders the rows", () => {
        render(
            <ListBody rows={["a", "b"]} error={undefined} empty="None">
                {children}
            </ListBody>,
        );
        expect(screen.getAllByRole("listitem").map((li) => li.textContent)).toEqual(["a", "b"]);
    });
});
