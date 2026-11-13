import { createApiFetcherStore, createApiMutatorStore } from "../client";
import type { TodoCreateSchema, TodoSchema, TodoUpdateSchema } from "../schemas";

export const $todos = createApiFetcherStore<TodoSchema[]>(["todo"]);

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
