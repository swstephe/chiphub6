import { atom, computed } from "nanostores";

import { createApiListStore, createApiMutatorStore } from "../client";
import type {
    EventCreateSchema,
    EventSchema,
    EventUpdateSchema,
} from "../schemas";

/** Text of the Events search box. */
export const $eventQuery = atom("");

const $eventSearch = computed($eventQuery, (text) =>
    text ? { title: text, description: text } : undefined,
);

export const $events = createApiListStore<EventSchema>("event", $eventSearch);

export const $eventCreate = createApiMutatorStore<
    { body: EventCreateSchema },
    EventSchema
>({
    urlParts: ["event"],
    body: (data) => data.body,
    invalidate: [$events],
});

export const $eventUpdate = createApiMutatorStore<
    { id: number; body: EventUpdateSchema },
    EventSchema
>({
    urlParts: ["event", (data) => data.id],
    method: "PUT",
    body: (data) => data.body,
    invalidate: [$events],
});

export const $eventDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["event", (data) => data.id],
    method: "DELETE",
    invalidate: [$events],
});
