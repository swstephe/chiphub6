import { atom } from "nanostores";

import { createApiListStore, createApiMutatorStore } from "../client";
import type {
    DocCreateSchema,
    DocSchema,
    DocSearchSchema,
    DocUpdateSchema,
} from "../schemas";

export const $docSearch = atom<Partial<DocSearchSchema> | undefined>();

export const $docs = createApiListStore<DocSchema>("doc", $docSearch);

export const $docCreate = createApiMutatorStore<{ body: DocCreateSchema }, DocSchema>({
    urlParts: ["doc"],
    body: (data) => data.body,
    invalidate: [$docs],
});

export const $docUpdate = createApiMutatorStore<
    { id: number; body: DocUpdateSchema },
    DocSchema
>({
    urlParts: ["doc", (data) => data.id],
    method: "PUT",
    body: (data) => data.body,
    invalidate: [$docs],
});

export const $docDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["doc", (data) => data.id],
    method: "DELETE",
    invalidate: [$docs],
});
