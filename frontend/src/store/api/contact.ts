import { atom, computed } from "nanostores";

import { createApiListStore, createApiMutatorStore } from "../client";
import type {
    ContactCreateSchema,
    ContactSchema,
    ContactUpdateSchema,
} from "../schemas";

/** Text of the Contacts search box. */
export const $contactQuery = atom("");

const $contactSearch = computed($contactQuery, (text) =>
    text ? { name: text, email: text } : undefined,
);

export const $contacts = createApiListStore<ContactSchema>("contact", $contactSearch);

/** Every contact, whatever the search box says: for the attendee and recipient pickers. */
export const $allContacts = createApiListStore<ContactSchema>("contact");

export const $contactCreate = createApiMutatorStore<
    { body: ContactCreateSchema },
    ContactSchema
>({
    urlParts: ["contact"],
    body: (data) => data.body,
    invalidate: [$contacts, $allContacts],
});

export const $contactUpdate = createApiMutatorStore<
    { id: number; body: ContactUpdateSchema },
    ContactSchema
>({
    urlParts: ["contact", (data) => data.id],
    method: "PUT",
    body: (data) => data.body,
    invalidate: [$contacts, $allContacts],
});

export const $contactDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["contact", (data) => data.id],
    method: "DELETE",
    invalidate: [$contacts, $allContacts],
});
