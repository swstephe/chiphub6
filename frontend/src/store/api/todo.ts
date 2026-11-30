import { atom, computed } from "nanostores";

import { apiFetch, createApiListStore, createApiMutatorStore } from "../client";
import type { TodoCreateSchema, TodoSchema, TodoUpdateSchema } from "../schemas";

/** Text of the Todos search box. */
export const $todoQuery = atom("");

const $todoSearch = computed($todoQuery, (text) => (text ? { search: text } : undefined));

export const $todos = createApiListStore<TodoSchema>("todo", $todoSearch);

export const $todoCreate = createApiMutatorStore<
    { body: TodoCreateSchema },
    TodoSchema
>({
    urlParts: ["todo"],
    body: (data) => data.body,
    invalidate: [$todos],
});

export const $todoUpdate = createApiMutatorStore<
    { id: number; body: TodoUpdateSchema },
    TodoSchema
>({
    urlParts: ["todo", (data) => data.id],
    method: "PUT",
    body: (data) => data.body,
    invalidate: [$todos],
});

export const $todoDelete = createApiMutatorStore<{ id: number }>({
    urlParts: ["todo", (data) => data.id],
    method: "DELETE",
    invalidate: [$todos],
});

export async function setTodoDone(id: number, done: boolean) {
    await apiFetch({ url: `/todo/${id}/complete/?done=${done}`, method: "POST" });
    $todos.revalidate();
}
