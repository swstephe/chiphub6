import type {
    ContactSchema,
    DocSchema,
    EventSchema,
    MessageSchema,
    TodoSchema,
} from "../store/schemas";

const stamps = { createdAt: "2026-01-01T00:00:00Z", updatedAt: null };

export const contact = (id: number, name: string): ContactSchema => ({
    id,
    name,
    email: `${name.toLowerCase()}@x.com`,
    ...stamps,
});

export const todo = (id: number, item: string, done = false): TodoSchema => ({
    id,
    item,
    done,
    completedAt: null,
    ...stamps,
});

export const doc = (id: number, title: string): DocSchema => ({
    id,
    title,
    path: `doc/${id}.md`,
    ...stamps,
});

export const event = (id: number, title: string, attendees: ContactSchema[] = []): EventSchema => ({
    id,
    title,
    description: null,
    start: "2026-05-06T09:00:00Z",
    end: "2026-05-06T10:00:00Z",
    attendees,
    ...stamps,
});

export const message = (
    id: number,
    title: string,
    sender: ContactSchema,
    recipientsTo: ContactSchema[],
    sent = false,
): MessageSchema => ({
    id,
    title,
    path: `message/${id}.md`,
    sender,
    sent,
    recipientsTo,
    recipientsCc: [],
    recipientsBcc: [],
    sentAt: sent ? "2026-01-02T00:00:00Z" : null,
    ...stamps,
});
