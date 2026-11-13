export interface ContactSchema {
    id: number;
    name: string;
    email: string;
    createdAt: string;
    updatedAt: string | null;
}

export interface ContactCreateSchema {
    name: string;
    email: string;
}

export interface ContactSearchSchema {
    name: string | null;
    email: string | null;
}

export interface ContactUpdateSchema {
    name: string;
    email: string;
}
