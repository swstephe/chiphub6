import { vi } from "vitest";

/** A `fetch` stub answering each call with the next of `responses` (status, JSON body). */
export function stubFetch(...responses: { status?: number; body?: unknown }[]) {
    const fetchMock = vi.fn(async () => {
        const next = responses.shift() ?? {};
        const status = next.status ?? 200;
        const text = next.body === undefined ? null : JSON.stringify(next.body);
        return new Response(text, { status });
    });
    vi.stubGlobal("fetch", fetchMock);
    return fetchMock;
}

/** URL, method and parsed init of the `index`th fetch call. */
export function fetchCall(fetchMock: ReturnType<typeof stubFetch>, index = 0) {
    const [url, init] = fetchMock.mock.calls[index] as unknown as [string, RequestInit];
    return {
        url,
        method: init.method,
        headers: init.headers as Record<string, string>,
        body: init.body,
    };
}

export interface ApiRequestLog {
    method: string;
    path: string;
    query: string;
    body: unknown;
}

type Route = unknown | ((request: ApiRequestLog) => unknown);

/**
 * A fake backend. `routes` maps "METHOD /path/" (no query string) to a JSON
 * body, a Response, or a function of the request returning either. Unknown
 * routes answer 404. Returns the log of requests made.
 */
export function stubApi(routes: Record<string, Route>) {
    const requests: ApiRequestLog[] = [];
    vi.stubGlobal(
        "fetch",
        vi.fn(async (input: string, init: RequestInit = {}) => {
            const url = new URL(input);
            const method = init.method ?? "GET";
            const raw = init.body;
            const body =
                typeof raw === "string"
                    ? JSON.parse(raw)
                    : raw instanceof FormData
                      ? raw
                      : undefined;
            const request = {
                method,
                path: url.pathname.replace(/^\/api/, ""),
                query: url.search,
                body,
            };
            requests.push(request);
            const key = `${method} ${request.path}`;
            if (!(key in routes)) return new Response(null, { status: 404 });
            const route = routes[key];
            const result = typeof route === "function" ? await route(request) : route;
            if (result instanceof Response) return result;
            return result === undefined
                ? new Response(null, { status: 204 })
                : Response.json(result);
        }),
    );
    return requests;
}

/** Requests other than list reads. */
export function writes(requests: ApiRequestLog[]) {
    return requests.filter((r) => r.method !== "GET");
}
