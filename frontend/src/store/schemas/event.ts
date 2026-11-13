import type { ContactSchema } from "./contact";

export type EventStatus = "accepted" | "declined" | "tentative";

export interface EventSchema {
    id: number;
    title: string;
    description: string | null;
    start: string;
    end: string;
    attendees: ContactSchema[];
    createdAt: string;
    updatedAt: string | null;
}

export interface EventCreateSchema {
    title: string;
    description: string | null;
    start: string;
    end: string;
    attendees: string[];
}

export interface EventRespondSchema {
    attendee: string;
    status: EventStatus;
}

export interface EventSearchSchema {
    title: string | null;
    description: string | null;
    before: string | null;
    after: string | null;
    attendee: string | null;
}

export interface EventUpdateSchema {
    title: string;
    description: string | null;
    start: string;
    end: string;
    attendees: string[];
}
