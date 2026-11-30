import { act, renderHook, waitFor } from "@testing-library/react";
import type { FetcherStore, FetcherValue } from "@nanostores/query";
import { atom } from "nanostores";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { fetchCall, stubFetch } from "../test/fetch";
import { useAutosave, useContent, useList } from "./hooks";

/** A stand-in list store whose value the test sets. */
function createFetcherStore<T>() {
    const $value = atom<FetcherValue<T>>({ loading: true });
    return {
        $store: $value as unknown as FetcherStore<T>,
        set: (value: Partial<FetcherValue<T>>) =>
            $value.set({ loading: false, ...value } as FetcherValue<T>),
    };
}

describe("useList", () => {
    it("has no rows before the first response", () => {
        const { $store } = createFetcherStore<number[]>();
        const { result } = renderHook(() => useList($store));
        expect(result.current.rows).toBeUndefined();
    });

    it("shows the rows of the latest response", () => {
        const { $store, set } = createFetcherStore<number[]>();
        const { result } = renderHook(() => useList($store));
        act(() => set({ data: [1, 2] }));
        expect(result.current.rows).toEqual([1, 2]);
        act(() => set({ data: [3] }));
        expect(result.current.rows).toEqual([3]);
    });

    it("keeps the previous rows while a new search loads", () => {
        const { $store, set } = createFetcherStore<number[]>();
        const { result } = renderHook(() => useList($store));
        act(() => set({ data: [1, 2] }));
        act(() => set({ loading: true }));
        expect(result.current.rows).toEqual([1, 2]);
    });

    it("passes the error through", () => {
        const { $store, set } = createFetcherStore<number[]>();
        const { result } = renderHook(() => useList($store));
        const error = new Error("down");
        act(() => set({ error }));
        expect(result.current).toEqual({ rows: undefined, error });
    });
});

describe("useContent", () => {
    it("loads the stored file of a doc", async () => {
        const fetchMock = stubFetch({ body: "# Doc" });
        const { result } = renderHook(() => useContent("doc", 3));
        expect(result.current.content).toBeUndefined();
        await waitFor(() => expect(result.current.content).toBe("# Doc"));
        expect(fetchCall(fetchMock).url).toBe("http://localhost:8000/api/doc/3/content/");
    });

    it("reports a failed load", async () => {
        stubFetch({ status: 404 });
        const { result } = renderHook(() => useContent("message", 3));
        await waitFor(() => expect(result.current.error).toMatchObject({ status: 404 }));
        expect(result.current.content).toBeUndefined();
    });

    it("ignores a response for an id it no longer shows", async () => {
        let answerFirst!: (r: Response) => void;
        const fetchMock = vi
            .fn()
            .mockImplementationOnce(
                () => new Promise<Response>((resolve) => (answerFirst = resolve)),
            )
            .mockImplementationOnce(async () => Response.json("second"));
        vi.stubGlobal("fetch", fetchMock);

        const { result, rerender } = renderHook(({ id }) => useContent("doc", id), {
            initialProps: { id: 1 },
        });
        rerender({ id: 2 });
        await waitFor(() => expect(result.current.content).toBe("second"));
        await act(async () => answerFirst(Response.json("first")));
        expect(result.current.content).toBe("second");
    });
});

describe("useAutosave", () => {
    beforeEach(() => {
        vi.useFakeTimers();
    });

    afterEach(() => {
        vi.useRealTimers();
    });

    function setup(save = vi.fn(async () => {})) {
        const hook = renderHook(({ value }) => useAutosave(value, save, 1000), {
            initialProps: { value: { title: "a" } },
        });
        return { ...hook, save };
    }

    it("is saved at first and does not save", async () => {
        const { result, save } = setup();
        expect(result.current).toBe("saved");
        await act(() => vi.advanceTimersByTimeAsync(5000));
        expect(save).not.toHaveBeenCalled();
    });

    it("saves once the value has stopped changing", async () => {
        const { result, rerender, save } = setup();
        rerender({ value: { title: "ab" } });
        expect(result.current).toBe("unsaved");

        await act(() => vi.advanceTimersByTimeAsync(600));
        rerender({ value: { title: "abc" } });
        await act(() => vi.advanceTimersByTimeAsync(600));
        expect(save).not.toHaveBeenCalled();

        await act(() => vi.advanceTimersByTimeAsync(400));
        expect(save).toHaveBeenCalledTimes(1);
        expect(save).toHaveBeenCalledWith({ title: "abc" }, { title: "a" });
        expect(result.current).toBe("saved");
    });

    it("compares fields, not object identity", async () => {
        const { result, rerender, save } = setup();
        rerender({ value: { title: "a" } });
        expect(result.current).toBe("saved");
        await act(() => vi.advanceTimersByTimeAsync(2000));
        expect(save).not.toHaveBeenCalled();
    });

    it("is saving while the request runs", async () => {
        let finish!: () => void;
        const { result, rerender } = setup(vi.fn(() => new Promise<void>((r) => (finish = r))));
        rerender({ value: { title: "b" } });
        await act(() => vi.advanceTimersByTimeAsync(1000));
        expect(result.current).toBe("saving");
        await act(async () => finish());
        expect(result.current).toBe("saved");
    });

    it("passes the last saved value to the next save", async () => {
        const { rerender, save } = setup();
        rerender({ value: { title: "b" } });
        await act(() => vi.advanceTimersByTimeAsync(1000));
        rerender({ value: { title: "c" } });
        await act(() => vi.advanceTimersByTimeAsync(1000));
        expect(save).toHaveBeenLastCalledWith({ title: "c" }, { title: "b" });
    });

    it("shows an error and retries only after the next change", async () => {
        const save = vi.fn(async () => {}).mockRejectedValueOnce(new Error("down"));
        const { result, rerender } = setup(save);
        rerender({ value: { title: "b" } });
        await act(() => vi.advanceTimersByTimeAsync(1000));
        expect(result.current).toBe("error");

        await act(() => vi.advanceTimersByTimeAsync(10_000));
        expect(save).toHaveBeenCalledTimes(1);

        rerender({ value: { title: "bc" } });
        expect(result.current).toBe("unsaved");
        await act(() => vi.advanceTimersByTimeAsync(1000));
        expect(save).toHaveBeenCalledTimes(2);
        expect(result.current).toBe("saved");
    });

    it("saves a pending change on unmount", async () => {
        const { rerender, unmount, save } = setup();
        rerender({ value: { title: "b" } });
        unmount();
        await act(() => vi.advanceTimersByTimeAsync(0));
        expect(save).toHaveBeenCalledWith({ title: "b" }, { title: "a" });
    });

    it("does not save on unmount when nothing changed", async () => {
        const { unmount, save } = setup();
        unmount();
        await act(() => vi.advanceTimersByTimeAsync(0));
        expect(save).not.toHaveBeenCalled();
    });

    it("runs saves one at a time", async () => {
        const finishers: (() => void)[] = [];
        const save = vi.fn(() => new Promise<void>((r) => finishers.push(r)));
        const { rerender, unmount } = setup(save);
        rerender({ value: { title: "b" } });
        await act(() => vi.advanceTimersByTimeAsync(1000));
        rerender({ value: { title: "c" } });
        unmount();
        await act(() => vi.advanceTimersByTimeAsync(0));
        expect(save).toHaveBeenCalledTimes(1);

        await act(async () => finishers[0]());
        expect(save).toHaveBeenCalledTimes(2);
        expect(save).toHaveBeenLastCalledWith({ title: "c" }, { title: "b" });
    });
});
