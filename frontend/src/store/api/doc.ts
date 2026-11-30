import { atom, computed } from "nanostores";

import { createApiListStore, createApiMutatorStore, markdownForm } from "../client";
import type { DocCreateSchema, DocSchema, DocUpdateSchema } from "../schemas";

/** Text of the Docs search box. */
export const $docQuery = atom("");

const $docSearch = computed($docQuery, (text) => (text ? { title: text } : undefined));

export const $docs = createApiListStore<DocSchema>("doc", $docSearch);

export const $docCreate = createApiMutatorStore<
    { body: DocCreateSchema; markdown: string },
    DocSchema
>({
    urlParts: ["doc"],
    body: (data) => markdownForm(data.body, data.markdown),
    invalidate: [$docs],
});

/** Leave `markdown` out to keep the stored file and change only the title. */
export const $docUpdate = createApiMutatorStore<
    { id: number; body: DocUpdateSchema; markdown?: string },
    DocSchema
>({
    urlParts: ["doc", (data) => data.id],
    method: "PUT",
    body: (data) => markdownForm(data.body, data.markdown),
    invalidate: [$docs],
});

export const $docDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["doc", (data) => data.id],
    method: "DELETE",
    invalidate: [$docs],
});
