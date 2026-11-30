import { describe, expect, it } from "vitest";

import { formatDateTime, fromDateTimeLocal, toDateTimeLocal } from "./datetime";

describe("formatDateTime", () => {
    it("shows a dash for a missing value", () => {
        expect(formatDateTime(null)).toBe("—");
        expect(formatDateTime(undefined)).toBe("—");
        expect(formatDateTime("")).toBe("—");
    });

    it("returns an unparseable value unchanged", () => {
        expect(formatDateTime("not a date")).toBe("not a date");
    });

    it("formats a valid ISO datetime in the local format", () => {
        const iso = "2026-03-04T05:06:00Z";
        const expected = new Date(iso).toLocaleString(undefined, {
            dateStyle: "medium",
            timeStyle: "short",
        });
        expect(formatDateTime(iso)).toBe(expected);
    });
});

describe("toDateTimeLocal", () => {
    it("returns an empty string for a missing or invalid value", () => {
        expect(toDateTimeLocal(null)).toBe("");
        expect(toDateTimeLocal(undefined)).toBe("");
        expect(toDateTimeLocal("garbage")).toBe("");
    });

    it("formats local time with zero padding and no seconds", () => {
        const local = new Date(2026, 0, 2, 3, 4, 59);
        expect(toDateTimeLocal(local.toISOString())).toBe("2026-01-02T03:04");
    });
});

describe("fromDateTimeLocal", () => {
    it("turns a datetime-local value into an ISO string", () => {
        expect(fromDateTimeLocal("2026-01-02T03:04")).toBe(
            new Date(2026, 0, 2, 3, 4).toISOString(),
        );
    });

    it("round-trips with toDateTimeLocal", () => {
        expect(toDateTimeLocal(fromDateTimeLocal("2026-12-31T23:59"))).toBe("2026-12-31T23:59");
    });
});
