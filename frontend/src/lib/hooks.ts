import { useEffect, useRef, useState } from "react";
import { useStore } from "@nanostores/react";
import type { FetcherStore } from "@nanostores/query";

import { apiFetch } from "../store/client";

/**
 * Rows of a list store. While a new search is loading, the previous rows are
 * kept so the list does not flash empty; `rows` is undefined only before the
 * first response.
 */
export function useList<T>($store: FetcherStore<T[]>) {
    const { data, error } = useStore($store);
    const [previous, setPrevious] = useState(data);
    if (data !== undefined && data !== previous) setPrevious(data);
    return { rows: data ?? previous, error };
}

/** The text of a doc's or message's stored file; undefined while loading. */
export function useContent(resource: "doc" | "message", id: number) {
    const [content, setContent] = useState<string>();
    const [error, setError] = useState<unknown>();

    useEffect(() => {
        let current = true;
        apiFetch<string>({ url: `/${resource}/${id}/content/` }).then(
            (text) => current && setContent(text),
            (reason) => current && setError(reason),
        );
        return () => {
            current = false;
        };
    }, [resource, id]);

    return { content, error };
}

export type SaveStatus = "saved" | "unsaved" | "saving" | "error";

function sameFields<T extends object>(a: T, b: T) {
    return (Object.keys(a) as (keyof T)[]).every((key) => a[key] === b[key]);
}

/**
 * Saves `value` once it has stopped changing for `delay` ms, and on unmount if
 * a change is still pending. `save` also receives the last saved value, so it
 * can send only what changed. Saves run one at a time.
 */
export function useAutosave<T extends object>(
    value: T,
    save: (value: T, saved: T) => Promise<unknown>,
    delay = 1500,
): SaveStatus {
    const [saved, setSaved] = useState(value);
    const [failed, setFailed] = useState<T | null>(null);
    const [saving, setSaving] = useState(false);
    const latest = useRef({ value, saved, save });
    const queue = useRef(Promise.resolve());

    const flush = () => {
        queue.current = queue.current.then(async () => {
            const { value, saved, save } = latest.current;
            if (sameFields(value, saved)) return;
            setSaving(true);
            try {
                await save(value, saved);
                latest.current.saved = value;
                setSaved(value);
            } catch {
                setFailed(value);
            }
            setSaving(false);
        });
    };

    const dirty = !sameFields(value, saved);
    // A failed save is retried on the next change, not on a timer.
    const hasFailed = failed !== null && sameFields(value, failed);

    useEffect(() => {
        latest.current = { value, saved, save };
        if (!dirty || hasFailed) return;
        const timer = setTimeout(flush, delay);
        return () => clearTimeout(timer);
    });

    useEffect(() => flush, []);

    if (!dirty) return "saved";
    if (saving) return "saving";
    return hasFailed ? "error" : "unsaved";
}
