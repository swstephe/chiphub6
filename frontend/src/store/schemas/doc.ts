export interface DocSchema {
    id: number;
    title: string;
    path: string;
    createdAt: string;
    updatedAt: string | null;
}

export interface DocCreateSchema {
    title: string;
    path: string;
}

export interface DocSearchSchema {
    title: string | null;
}

export interface DocUpdateSchema {
    title: string;
    path: string;
}
