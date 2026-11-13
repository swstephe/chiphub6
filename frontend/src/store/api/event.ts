import { atom } from "nanostores";

import { createApiListStore, createApiMutatorStore } from "../client";
import type {
    EventCreateSchema,
    EventSchema,
    EventSearchSchema,
    EventUpdateSchema,
} from "../schemas";

export const $eventSearch = atom<Partial<EventSearchSchema> | undefined>();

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
