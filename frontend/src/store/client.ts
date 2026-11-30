import type { ReadableAtom } from "nanostores";
import { computed } from "nanostores";
import { persistentAtom } from "@nanostores/persistent";
import { nanoquery, type FetcherStore } from "@nanostores/query";

import { getConfig } from "../config";

export type UrlPartValue = string | number;

export type UrlPart<Data = never> =
    | UrlPartValue
    | ReadableAtom<UrlPartValue | undefined | null>
    | ((data: Data) => UrlPartValue);

export interface ApiRequest {
    url: string;
    method?: "GET" | "POST" | "PUT" | "DELETE";
    body?: unknown;
}

export interface ApiMutatorOptions<Data = void> {
    urlParts: UrlPart<Data>[];
    method?: ApiRequest["method"];
    /** Map mutation input to JSON body. Defaults to `data` for methods that send a body. */
    body?: (data: Data) => unknown;
    invalidate?: FetcherStore[];
}

export type SearchParams = Record<string, unknown>;

export const $csrfToken = persistentAtom<string | undefined>("csrfToken");

export function clearTokens() {
    $csrfToken.set(undefined);
}

/** Join path segments into an API-relative path, e.g. `["todo", 1]` → `/todo/1/`. */
export function joinUrlParts(parts: UrlPartValue[]): string {
    return `/${parts.map(String).join("/")}/`;
}

/** Serialize a search/filter object into a query string (omits null/undefined). */
export function toSearchParams(search: SearchParams): string {
    const params = new URLSearchParams();
    for (const [key, value] of Object.entries(search)) {
        if (value == null) continue;
        if (Array.isArray(value)) {
            for (const item of value) {
                if (item != null) params.append(key, String(item));
            }
        } else {
            params.set(key, String(value));
        }
    }
    return params.toString();
}

function resolveUrlPart<Data>(part: UrlPart<Data>, data: Data): UrlPartValue {
    if (typeof part === "function") return part(data);
    if (typeof part === "string" || typeof part === "number") return part;
    const value = part.get();
    if (value == null) throw new Error("URL part atom is unset");
    return value;
}

function resolveUrlParts<Data>(parts: UrlPart<Data>[], data: Data): string {
    return joinUrlParts(parts.map((part) => resolveUrlPart(part, data)));
}

/**
 * Multipart body for the doc and message routes: the JSON goes in a "body"
 * field and the markdown, when given, is uploaded as the "file" field.
 */
export function markdownForm(body: unknown, markdown?: string): FormData {
    const form = new FormData();
    form.append("body", JSON.stringify(body));
    if (markdown !== undefined) {
        form.append("file", new Blob([markdown], { type: "text/markdown" }), "content.md");
    }
    return form;
}

export async function apiFetch<T>({ url, method = "GET", body }: ApiRequest): Promise<T> {
    const csrf = $csrfToken.get();
    const isFormData = typeof FormData !== "undefined" && body instanceof FormData;
    const response = await fetch(`${getConfig().api_url}/api${url}`, {
        method,
        headers: {
            // Let the browser set multipart boundary for FormData
            ...(isFormData ? {} : { "Content-Type": "application/json;charset=UTF-8" }),
            ...(csrf ? { "X-CSRFToken": csrf } : {}),
        },
        body: body === undefined ? undefined : isFormData ? body : JSON.stringify(body),
    });
    const data = await response.json().catch(() => undefined);
    if (!response.ok) {
        throw Object.assign(new Error(`API Error: ${response.status}`), {
            status: response.status,
            data,
        });
    }
    return data as T;
}

export const [
    createApiFetcherStore,
    createMutatorStore,
    { invalidateKeys, revalidateKeys, mutateCache },
] = nanoquery({
    fetcher: (...parts) => apiFetch({ url: joinUrlParts(parts as UrlPartValue[]) }),
});

/**
 * List fetcher with optional search atom. Search fields become query params and
 * are included in the cache key so filter changes refetch.
 */
export function createApiListStore<T>(
    resource: string,
    $search?: ReadableAtom<SearchParams | null | undefined>,
) {
    if (!$search) {
        return createApiFetcherStore<T[]>([resource]);
    }

    const $searchKey = computed($search, (search) =>
        search ? toSearchParams(search) : "",
    );

    return createApiFetcherStore<T[]>([resource, $searchKey], {
        fetcher: (res, query) => {
            const q = typeof query === "string" && query.length > 0 ? `?${query}` : "";
            return apiFetch({ url: `/${res}/${q}` });
        },
    });
}

export const createApiMutatorStore = <Data = void, Result = unknown>({
    urlParts,
    method = "POST",
    body,
    invalidate: invalidates = [],
}: ApiMutatorOptions<Data>) =>
    // throttleCalls defaults to true, but loading is only cleared when the mutator
    // store has listeners — our tabs call `.mutate()` without subscribing, so the
    // first call would stick loading=true and silently no-op every later call.
    createMutatorStore<Data, Result>(
        async ({ data, revalidate, getCacheUpdater }) => {
            const sendBody = method !== "GET" && method !== "DELETE";
            const result = await apiFetch<Result>({
                url: resolveUrlParts(urlParts, data),
                method,
                body: sendBody ? (body ? body(data) : data) : undefined,
            });

            // Soft-refresh lists: keep current rows on screen while refetching.
            // (invalidate() deletes cache and briefly clears `data`, which remounts
            // the tab body and looks like a full page refresh.)
            for (const store of invalidates) {
                if (!store.key) continue;
                if (method === "POST" && result != null) {
                    const [updateCache, current] = getCacheUpdater<unknown[]>(
                        store.key,
                        true,
                    );
                    if (Array.isArray(current)) {
                        updateCache([...current, result]);
                        continue;
                    }
                }
                if (method === "DELETE" && data && typeof data === "object" && "id" in data) {
                    const id = (data as { id: number }).id;
                    const [updateCache, current] = getCacheUpdater<unknown[]>(
                        store.key,
                        true,
                    );
                    if (Array.isArray(current)) {
                        updateCache(
                            current.filter(
                                (row) =>
                                    !(
                                        row &&
                                        typeof row === "object" &&
                                        "id" in row &&
                                        (row as { id: number }).id === id
                                    ),
                            ),
                        );
                        continue;
                    }
                }
                if (method === "PUT" && result != null && data && typeof data === "object" && "id" in data) {
                    const id = (data as { id: number }).id;
                    const [updateCache, current] = getCacheUpdater<unknown[]>(
                        store.key,
                        true,
                    );
                    if (Array.isArray(current)) {
                        updateCache(
                            current.map((row) =>
                                row &&
                                typeof row === "object" &&
                                "id" in row &&
                                (row as { id: number }).id === id
                                    ? result
                                    : row,
                            ),
                        );
                        continue;
                    }
                }
                revalidate(store.key);
            }

            return result;
        },
        { throttleCalls: false },
    );
