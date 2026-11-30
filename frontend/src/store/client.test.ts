import { atom } from "nanostores";
import { describe, expect, it } from "vitest";

import { fetchCall, stubFetch } from "../test/fetch";
import {
    $csrfToken,
    apiFetch,
    clearTokens,
    createApiListStore,
    createApiMutatorStore,
    joinUrlParts,
    markdownForm,
    toSearchParams,
} from "./client";

const API = "http://localhost:8000/api";

describe("joinUrlParts", () => {
    it("joins parts with slashes on both ends", () => {
        expect(joinUrlParts(["todo", 1])).toBe("/todo/1/");
        expect(joinUrlParts(["contact"])).toBe("/contact/");
    });
});

describe("toSearchParams", () => {
    it("omits null and undefined values", () => {
        expect(toSearchParams({ a: "x", b: null, c: undefined })).toBe("a=x");
    });

    it("repeats array values and skips null items", () => {
        expect(toSearchParams({ r: ["a@x", null, "b@x"] })).toBe("r=a%40x&r=b%40x");
    });

    it("stringifies numbers and booleans", () => {
        expect(toSearchParams({ n: 1, done: false })).toBe("n=1&done=false");
    });

    it("is empty for an empty object", () => {
        expect(toSearchParams({})).toBe("");
    });
});

describe("markdownForm", () => {
    it("puts the JSON in a body field", () => {
        const form = markdownForm({ title: "T" });
        expect(form.get("body")).toBe('{"title":"T"}');
        expect(form.has("file")).toBe(false);
    });

    it("uploads the markdown as a file", async () => {
        const form = markdownForm({ title: "T" }, "# Hi");
        const file = form.get("file") as File;
        expect(file.name).toBe("content.md");
        expect(file.type).toBe("text/markdown");
        expect(await file.text()).toBe("# Hi");
    });

    it("uploads an empty markdown string", () => {
        expect(markdownForm({}, "").has("file")).toBe(true);
    });
});

describe("apiFetch", () => {
    it("GETs the API url and returns the JSON", async () => {
        const fetchMock = stubFetch({ body: [{ id: 1 }] });
        await expect(apiFetch({ url: "/todo/" })).resolves.toEqual([{ id: 1 }]);
        const call = fetchCall(fetchMock);
        expect(call.url).toBe(`${API}/todo/`);
        expect(call.method).toBe("GET");
        expect(call.body).toBeUndefined();
    });

    it("sends a JSON body", async () => {
        const fetchMock = stubFetch({ body: { id: 1 } });
        await apiFetch({ url: "/todo/", method: "POST", body: { item: "x" } });
        const call = fetchCall(fetchMock);
        expect(call.method).toBe("POST");
        expect(call.body).toBe('{"item":"x"}');
        expect(call.headers["Content-Type"]).toBe("application/json;charset=UTF-8");
    });

    it("sends FormData as is, letting the browser set the content type", async () => {
        const fetchMock = stubFetch({ body: { id: 1 } });
        const form = markdownForm({ title: "T" }, "x");
        await apiFetch({ url: "/doc/", method: "POST", body: form });
        const call = fetchCall(fetchMock);
        expect(call.body).toBe(form);
        expect(call.headers).not.toHaveProperty("Content-Type");
    });

    it("sends the CSRF token when there is one", async () => {
        const fetchMock = stubFetch({ body: null }, { body: null });
        $csrfToken.set("tok");
        await apiFetch({ url: "/x/" });
        expect(fetchCall(fetchMock, 0).headers["X-CSRFToken"]).toBe("tok");

        clearTokens();
        expect($csrfToken.get()).toBeUndefined();
        await apiFetch({ url: "/x/" });
        expect(fetchCall(fetchMock, 1).headers).not.toHaveProperty("X-CSRFToken");
    });

    it("returns undefined for an empty response", async () => {
        stubFetch({ status: 204 });
        await expect(apiFetch({ url: "/todo/1/", method: "DELETE" })).resolves.toBeUndefined();
    });

    it("throws with the status and response body on an error", async () => {
        stubFetch({ status: 422, body: { detail: "bad" } });
        await expect(apiFetch({ url: "/todo/" })).rejects.toMatchObject({
            message: "API Error: 422",
            status: 422,
            data: { detail: "bad" },
        });
    });
});

/** A list store with a fresh cache key, subscribed and loaded with `rows`. */
async function loadedList(rows: { id: number; name?: string }[]) {
    const resource = `thing${Math.random().toString(36).slice(2)}`;
    const fetchMock = stubFetch({ body: rows });
    const $list = createApiListStore<{ id: number; name?: string }>(resource);
    const unbind = $list.listen(() => {});
    await expect.poll(() => $list.get().data).toEqual(rows);
    fetchMock.mockClear();
    return { $list, resource, fetchMock, unbind };
}

describe("createApiListStore", () => {
    it("fetches the resource list", async () => {
        const { $list, resource, unbind } = await loadedList([{ id: 1 }]);
        expect($list.key).toBe(resource);
        unbind();
    });

    it("puts the search in the query string and refetches when it changes", async () => {
        const fetchMock = stubFetch({ body: [] }, { body: [{ id: 2 }] }, { body: [] });
        const $search = atom<Record<string, unknown> | undefined>(undefined);
        const resource = `search${Math.random().toString(36).slice(2)}`;
        const $list = createApiListStore(resource, $search);
        const unbind = $list.listen(() => {});

        await expect.poll(() => fetchMock.mock.calls.length).toBe(1);
        expect(fetchCall(fetchMock, 0).url).toBe(`${API}/${resource}/`);

        $search.set({ name: "ann", email: null });
        await expect.poll(() => $list.get().data).toEqual([{ id: 2 }]);
        expect(fetchCall(fetchMock, 1).url).toBe(`${API}/${resource}/?name=ann`);
        unbind();
    });
});

describe("createApiMutatorStore", () => {
    it("resolves function and atom url parts", async () => {
        const fetchMock = stubFetch({ body: { ok: true } });
        const $id = atom<number | undefined>(5);
        const $mutate = createApiMutatorStore<{ sub: string }>({
            urlParts: ["thing", $id, (data) => data.sub],
        });
        await $mutate.mutate({ sub: "go" });
        expect(fetchCall(fetchMock).url).toBe(`${API}/thing/5/go/`);
    });

    it("fails when an atom url part is unset", async () => {
        const fetchMock = stubFetch();
        const $mutate = createApiMutatorStore({ urlParts: ["thing", atom(undefined)] });
        const unbind = $mutate.listen(() => {});
        await expect($mutate.mutate()).resolves.toBeUndefined();
        expect($mutate.get().error).toMatchObject({ message: "URL part atom is unset" });
        expect(fetchMock).not.toHaveBeenCalled();
        unbind();
    });

    it("sends the data as body by default, or the mapped body", async () => {
        const fetchMock = stubFetch({ body: null }, { body: null });
        await createApiMutatorStore<{ a: number }>({ urlParts: ["x"] }).mutate({ a: 1 });
        await createApiMutatorStore<{ a: number }>({
            urlParts: ["x"],
            body: (data) => ({ wrapped: data.a }),
        }).mutate({ a: 1 });
        expect(fetchCall(fetchMock, 0).body).toBe('{"a":1}');
        expect(fetchCall(fetchMock, 1).body).toBe('{"wrapped":1}');
    });

    it("sends no body for DELETE", async () => {
        const fetchMock = stubFetch({ status: 204 });
        await createApiMutatorStore<{ id: number }>({
            urlParts: ["x", (d) => d.id],
            method: "DELETE",
        }).mutate({ id: 3 });
        const call = fetchCall(fetchMock);
        expect(call.method).toBe("DELETE");
        expect(call.body).toBeUndefined();
    });

    it("appends a created row to the list at once, then refetches it", async () => {
        const { $list, resource, fetchMock, unbind } = await loadedList([{ id: 1 }]);
        fetchMock
            .mockImplementationOnce(async () => Response.json({ id: 2 }))
            .mockImplementationOnce(async () =>
                Response.json([{ id: 1 }, { id: 2, name: "server" }]),
            );
        const $create = createApiMutatorStore<{ name: string }>({
            urlParts: [resource],
            invalidate: [$list],
        });

        await $create.mutate({ name: "b" });
        expect($list.get().data).toEqual([{ id: 1 }, { id: 2 }]);
        await expect.poll(() => $list.get().data).toEqual([{ id: 1 }, { id: 2, name: "server" }]);
        expect(fetchCall(fetchMock, 1).url).toBe(`${API}/${resource}/`);
        unbind();
    });

    it("replaces an updated row in the list at once", async () => {
        const { $list, resource, fetchMock, unbind } = await loadedList([
            { id: 1, name: "a" },
            { id: 2, name: "b" },
        ]);
        fetchMock
            .mockImplementationOnce(async () => Response.json({ id: 2, name: "B" }))
            .mockImplementationOnce(async () => new Promise<Response>(() => {}));
        const $update = createApiMutatorStore<{ id: number }>({
            urlParts: [resource, (d) => d.id],
            method: "PUT",
            invalidate: [$list],
        });

        await $update.mutate({ id: 2 });
        expect($list.get().data).toEqual([
            { id: 1, name: "a" },
            { id: 2, name: "B" },
        ]);
        unbind();
    });

    it("removes a deleted row from the list at once", async () => {
        const { $list, resource, fetchMock, unbind } = await loadedList([{ id: 1 }, { id: 2 }]);
        fetchMock
            .mockImplementationOnce(async () => new Response(null, { status: 204 }))
            .mockImplementationOnce(async () => new Promise<Response>(() => {}));
        const $delete = createApiMutatorStore<{ id: number }>({
            urlParts: [resource, (d) => d.id],
            method: "DELETE",
            invalidate: [$list],
        });

        await $delete.mutate({ id: 1 });
        expect($list.get().data).toEqual([{ id: 2 }]);
        unbind();
    });

    it("keeps the rows on screen while the list refetches", async () => {
        const { $list, resource, fetchMock, unbind } = await loadedList([{ id: 1 }]);
        fetchMock
            .mockImplementationOnce(async () => Response.json({ id: 2 }))
            .mockImplementationOnce(async () => new Promise<Response>(() => {}));
        const seen: unknown[] = [];
        const stop = $list.listen((value) => seen.push(value.data));
        await createApiMutatorStore({ urlParts: [resource], invalidate: [$list] }).mutate();
        await expect.poll(() => fetchMock.mock.calls.length).toBe(2);
        expect(seen).not.toContain(undefined);
        stop();
        unbind();
    });

    it("refetches the list when the result cannot be applied to the cache", async () => {
        const { $list, resource, fetchMock, unbind } = await loadedList([{ id: 1 }]);
        fetchMock
            .mockImplementationOnce(async () => new Response(null, { status: 204 }))
            .mockImplementationOnce(async () => Response.json([{ id: 1 }, { id: 9 }]));
        const $post = createApiMutatorStore({ urlParts: [resource], invalidate: [$list] });

        await $post.mutate();
        await expect.poll(() => $list.get().data).toEqual([{ id: 1 }, { id: 9 }]);
        expect(fetchCall(fetchMock, 1).url).toBe(`${API}/${resource}/`);
        unbind();
    });

    it("allows a second call without anyone subscribed to the mutator", async () => {
        const fetchMock = stubFetch({ body: 1 }, { body: 2 });
        const $post = createApiMutatorStore<void, number>({ urlParts: ["x"] });
        await expect($post.mutate()).resolves.toBe(1);
        await expect($post.mutate()).resolves.toBe(2);
        expect(fetchMock).toHaveBeenCalledTimes(2);
    });
});
