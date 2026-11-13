import { atom } from "nanostores";

import { createApiListStore, createApiMutatorStore } from "../client";
import type {
    ContactCreateSchema,
    ContactSchema,
    ContactSearchSchema,
    ContactUpdateSchema,
} from "../schemas";

export const $contactSearch = atom<Partial<ContactSearchSchema> | undefined>();

export const $contacts = createApiListStore<ContactSchema>("contact", $contactSearch);

export const $contactCreate = createApiMutatorStore<
    { body: ContactCreateSchema },
    ContactSchema
>({
    urlParts: ["contact"],
    body: (data) => data.body,
    invalidate: [$contacts],
});

export const $contactUpdate = createApiMutatorStore<
    { id: number; body: ContactUpdateSchema },
    ContactSchema
>({
    urlParts: ["contact", (data) => data.id],
    method: "PUT",
    body: (data) => data.body,
    invalidate: [$contacts],
});

export const $contactDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["contact", (data) => data.id],
    method: "DELETE",
    invalidate: [$contacts],
});
