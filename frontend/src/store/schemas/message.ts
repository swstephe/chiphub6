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

/** Create takes the sender's id and the recipients' email addresses. */
export interface MessageCreateSchema {
    title: string;
    sender: string;
    recipientsTo: string[];
    recipientsCc: string[];
    recipientsBcc: string[];
}

export interface MessageSearchSchema {
    title: string | null;
    sender: string | null;
    recipients: string[] | null;
}

export interface MessageUpdateSchema {
    title: string;
    sender: ContactSchema;
    recipientsTo: ContactSchema[];
    recipientsCc: ContactSchema[];
    recipientsBcc: ContactSchema[];
}
