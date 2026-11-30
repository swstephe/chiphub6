import { act, fireEvent, render, screen } from "@testing-library/react";
import { atom } from "nanostores";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { SearchBox } from "./SearchBox";

beforeEach(() => {
    vi.useFakeTimers();
});

afterEach(() => {
    vi.useRealTimers();
});

function type(text: string) {
    fireEvent.change(screen.getByRole("searchbox", { name: "Search todos" }), {
        target: { value: text },
    });
}

describe("SearchBox", () => {
    it("starts with the atom's text", () => {
        render(<SearchBox $query={atom("milk")} label="Search todos" />);
        expect(screen.getByRole("searchbox")).toHaveValue("milk");
    });

    it("updates the atom only once typing pauses", () => {
        const $query = atom("");
        render(<SearchBox $query={$query} label="Search todos" delay={300} />);

        type("m");
        act(() => vi.advanceTimersByTime(200));
        type("mi");
        act(() => vi.advanceTimersByTime(200));
        expect($query.get()).toBe("");

        act(() => vi.advanceTimersByTime(100));
        expect($query.get()).toBe("mi");
    });

    it("trims the text", () => {
        const $query = atom("");
        render(<SearchBox $query={$query} label="Search todos" />);
        type("  milk  ");
        act(() => vi.advanceTimersByTime(300));
        expect($query.get()).toBe("milk");
        expect(screen.getByRole("searchbox")).toHaveValue("  milk  ");
    });
});
