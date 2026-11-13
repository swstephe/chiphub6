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

async function apiFetch<T>({ url, method = "GET", body }: ApiRequest): Promise<T> {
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
    createMutatorStore<Data, Result>(({ data, invalidate }) => {
        invalidates.forEach((store) => store.key && invalidate(store.key));
        const sendBody = method !== "GET" && method !== "DELETE";
        return apiFetch<Result>({
            url: resolveUrlParts(urlParts, data),
            method,
            body: sendBody ? (body ? body(data) : data) : undefined,
        });
    });
