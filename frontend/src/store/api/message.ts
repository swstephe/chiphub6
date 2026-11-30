import { atom, computed } from "nanostores";

import {
    apiFetch,
    createApiListStore,
    createApiMutatorStore,
    markdownForm,
} from "../client";
import type {
    MessageCreateSchema,
    MessageSchema,
    MessageUpdateSchema,
} from "../schemas";
import { $tasks } from "../tasks";

/** Text of the Messages search box. */
export const $messageQuery = atom("");

const $messageSearch = computed($messageQuery, (text) =>
    text ? { title: text } : undefined,
);

export const $messages = createApiListStore<MessageSchema>("message", $messageSearch);

export const $messageCreate = createApiMutatorStore<
    { body: MessageCreateSchema; markdown: string },
    MessageSchema
>({
    urlParts: ["message"],
    body: (data) => markdownForm(data.body, data.markdown),
    invalidate: [$messages],
});

/** Leave `markdown` out to keep the stored body. */
export const $messageUpdate = createApiMutatorStore<
    { id: number; body: MessageUpdateSchema; markdown?: string },
    MessageSchema
>({
    urlParts: ["message", (data) => data.id],
    method: "PUT",
    body: (data) => markdownForm(data.body, data.markdown),
    invalidate: [$messages],
});

export const $messageDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["message", (data) => data.id],
    method: "DELETE",
    invalidate: [$messages],
});

/**
 * Sending runs as a background job: the request returns the job's id and the
 * outcome arrives over the task websocket. Resolves with the message as it
 * is once the job has ended, or after `patience` ms if no outcome arrives
 * (the socket may be down).
 */
export async function sendMessage(id: number, patience = 5000) {
    const taskId = await apiFetch<string>({ url: `/message/${id}/send/`, method: "POST" });
    await new Promise<void>((resolve) => {
        const finish = () => {
            clearTimeout(timer);
            queueMicrotask(() => stop());
            resolve();
        };
        const timer = setTimeout(finish, patience);
        const stop = $tasks.subscribe((tasks) => {
            const status = tasks[taskId]?.status;
            if (status === "success" || status === "failure" || status === "stopped") finish();
        });
    });
    $messages.revalidate();
    return apiFetch<MessageSchema>({ url: `/message/${id}/` });
}
