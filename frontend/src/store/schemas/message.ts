import type { ContactSchema } from "./contact";

export interface MessageSchema {
    id: number;
    title: string;
    path: string;
    sender: ContactSchema;
    sent: boolean;
    recipientsTo: ContactSchema[];
    recipientsCc: ContactSchema[];
    recipientsBcc: ContactSchema[];
    sentAt: string | null;
    createdAt: string;
    updatedAt: string | null;
}

export interface MessageCreateSchema {
    title: string;
    path: string;
    sender: ContactSchema;
    recipientsTo: ContactSchema[];
    recipientsCc: ContactSchema[];
    recipientsBcc: ContactSchema[];
}

export interface MessageSearchSchema {
    title: string | null;
    sender: string | null;
    recipients: string[] | null;
}

export interface MessageUpdateSchema {
    title: string;
    path: string;
    sender: ContactSchema;
    recipientsTo: ContactSchema[];
    recipientsCc: ContactSchema[];
    recipientsBcc: ContactSchema[];
}
