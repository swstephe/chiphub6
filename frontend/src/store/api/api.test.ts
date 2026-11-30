import type { WritableAtom } from "nanostores";
import { afterEach, describe, expect, it, vi } from "vitest";

import { fetchCall, stubFetch } from "../../test/fetch";
import { $tasks, updateTask } from "../tasks";
import {
    $contactCreate,
    $contactDelete,
    $contactQuery,
    $contacts,
    $contactUpdate,
    $docCreate,
    $docQuery,
    $docs,
    $docUpdate,
    $eventQuery,
    $events,
    $eventUpdate,
    $messageQuery,
    $messages,
    $todoQuery,
    $todos,
    sendMessage,
    setTodoDone,
} from ".";

const API = "http://localhost:8000/api";

afterEach(() => {
    vi.useRealTimers();
    $tasks.set({});
});

describe("list searches", () => {
    it.each<[string, WritableAtom<string>, { listen: (cb: () => void) => () => void }, string]>([
        ["contact", $contactQuery, $contacts, "name=ann&email=ann"],
        ["doc", $docQuery, $docs, "title=ann"],
        ["event", $eventQuery, $events, "title=ann&description=ann"],
        ["message", $messageQuery, $messages, "title=ann"],
        ["todo", $todoQuery, $todos, "search=ann"],
    ])("%s: the search text becomes the query string", async (resource, $query, $list, query) => {
        const fetchMock = stubFetch({ body: [] }, { body: [] });
        $query.set("");
        const unbind = $list.listen(() => {});
        await expect.poll(() => fetchMock.mock.calls.length).toBeGreaterThan(0);
        expect(fetchCall(fetchMock, 0).url).toBe(`${API}/${resource}/`);

        $query.set("ann");
        await expect.poll(() => fetchMock.mock.calls.length).toBe(2);
        expect(fetchCall(fetchMock, 1).url).toBe(`${API}/${resource}/?${query}`);

        unbind();
        $query.set("");
    });
});

describe("contact requests", () => {
    it("create, update and delete hit the contact routes", async () => {
        const fetchMock = stubFetch({ body: { id: 4 } }, { body: { id: 4 } }, { status: 204 });
        const body = { name: "Ann", email: "ann@x" };
        await $contactCreate.mutate({ body });
        await $contactUpdate.mutate({ id: 4, body });
        await $contactDelete.mutate({ id: 4 });

        expect(
            [0, 1, 2]
                .map((i) => fetchCall(fetchMock, i))
                .map(({ url, method, body }) => ({ url, method, body })),
        ).toEqual([
            { url: `${API}/contact/`, method: "POST", body: JSON.stringify(body) },
            { url: `${API}/contact/4/`, method: "PUT", body: JSON.stringify(body) },
            { url: `${API}/contact/4/`, method: "DELETE", body: undefined },
        ]);
    });
});

describe("doc requests", () => {
    it("create uploads the markdown with the JSON body", async () => {
        const fetchMock = stubFetch({ body: { id: 1 } });
        await $docCreate.mutate({ body: { title: "T" }, markdown: "# T" });
        const form = fetchCall(fetchMock).body as FormData;
        expect(form.get("body")).toBe('{"title":"T"}');
        expect(await (form.get("file") as File).text()).toBe("# T");
    });

    it("update without markdown keeps the stored file", async () => {
        const fetchMock = stubFetch({ body: { id: 1 } });
        await $docUpdate.mutate({ id: 1, body: { title: "T2" } });
        const call = fetchCall(fetchMock);
        expect(call.url).toBe(`${API}/doc/1/`);
        expect(call.method).toBe("PUT");
        expect((call.body as FormData).has("file")).toBe(false);
    });
});

describe("event requests", () => {
    it("update sends the body as JSON", async () => {
        const fetchMock = stubFetch({ body: { id: 2 } });
        const body = { title: "T", description: null, start: "s", end: "e", attendees: ["a@x"] };
        await $eventUpdate.mutate({ id: 2, body });
        expect(fetchCall(fetchMock).body).toBe(JSON.stringify(body));
    });
});

describe("setTodoDone", () => {
    it("posts to the complete route with the flag", async () => {
        const fetchMock = stubFetch({ body: null });
        await setTodoDone(3, true);
        const call = fetchCall(fetchMock);
        expect(call.url).toBe(`${API}/todo/3/complete/?done=true`);
        expect(call.method).toBe("POST");
    });
});

describe("sendMessage", () => {
    const message = { id: 8, title: "Hi", sent: true };

    it("waits for the task to end, then returns the message", async () => {
        const fetchMock = stubFetch({ body: "task-1" }, { body: message });
        const result = sendMessage(8);
        await expect.poll(() => fetchMock.mock.calls.length).toBe(1);
        expect(fetchCall(fetchMock).url).toBe(`${API}/message/8/send/`);
        expect(fetchCall(fetchMock).method).toBe("POST");

        updateTask({ taskId: "task-1", status: "running", updatedAt: "t" });
        await Promise.resolve();
        expect(fetchMock).toHaveBeenCalledTimes(1);

        updateTask({ taskId: "task-1", status: "success", updatedAt: "t" });
        await expect(result).resolves.toEqual(message);
        expect(fetchCall(fetchMock, 1).url).toBe(`${API}/message/8/`);
    });

    it.each(["failure", "stopped"] as const)("also returns after a %s", async (status) => {
        const fetchMock = stubFetch({ body: "task-2" }, { body: message });
        const result = sendMessage(8);
        await expect.poll(() => fetchMock.mock.calls.length).toBe(1);
        await Promise.resolve();
        updateTask({ taskId: "task-2", status, updatedAt: "t" });
        await expect(result).resolves.toEqual(message);
    });

    it("gives up waiting after the patience runs out", async () => {
        vi.useFakeTimers();
        const fetchMock = stubFetch({ body: "task-3" }, { body: message });
        const result = sendMessage(8, 1000);
        await vi.advanceTimersByTimeAsync(999);
        expect(fetchMock).toHaveBeenCalledTimes(1);
        await vi.advanceTimersByTimeAsync(1);
        await expect(result).resolves.toEqual(message);
    });

    it("ignores other tasks finishing", async () => {
        vi.useFakeTimers();
        const fetchMock = stubFetch({ body: "task-4" }, { body: message });
        const result = sendMessage(8, 1000);
        await vi.advanceTimersByTimeAsync(0);
        updateTask({ taskId: "other", status: "success", updatedAt: "t" });
        await vi.advanceTimersByTimeAsync(500);
        expect(fetchMock).toHaveBeenCalledTimes(1);
        await vi.advanceTimersByTimeAsync(500);
        await expect(result).resolves.toEqual(message);
    });

    it("rejects if the send request fails", async () => {
        stubFetch({ status: 500 });
        await expect(sendMessage(8)).rejects.toMatchObject({ status: 500 });
    });
});
