export interface TodoCreateSchema {
    item: string | null;
}

export interface TodoSchema {
    id: number;
    item: string;
    done: boolean;
    completedAt: string | null;
    createdAt: string;
    updatedAt: string | null;
}

export interface TodoUpdateSchema {
    item: string;
}
