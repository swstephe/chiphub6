import { atom } from "nanostores";

import { createApiListStore, createApiMutatorStore } from "../client";
import type {
    MessageCreateSchema,
    MessageSchema,
    MessageSearchSchema,
    MessageUpdateSchema,
} from "../schemas";

export const $messageSearch = atom<Partial<MessageSearchSchema> | undefined>();

export const $messages = createApiListStore<MessageSchema>("message", $messageSearch);

export const $messageCreate = createApiMutatorStore<
    { body: MessageCreateSchema },
    MessageSchema
>({
    urlParts: ["message"],
    body: (data) => data.body,
    invalidate: [$messages],
});

export const $messageUpdate = createApiMutatorStore<
    { id: number; body: MessageUpdateSchema },
    MessageSchema
>({
    urlParts: ["message", (data) => data.id],
    method: "PUT",
    body: (data) => data.body,
    invalidate: [$messages],
});

export const $messageDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["message", (data) => data.id],
    method: "DELETE",
    invalidate: [$messages],
});
