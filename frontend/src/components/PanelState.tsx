import type { ReactNode } from "react";
import { Alert, Box, CircularProgress, Typography } from "@mui/material";

export function LoadingState() {
    return (
        <Box className="flex flex-1 items-center justify-center py-16">
            <CircularProgress size={28} />
        </Box>
    );
}

export function ErrorState({ error }: { error: unknown }) {
    const message =
        error instanceof Error ? error.message : "Something went wrong";
    return (
        <Alert severity="error" className="m-4">
            {message}
        </Alert>
    );
}

export function EmptyState({ label }: { label: string }) {
    return (
        <Box className="flex flex-1 items-center justify-center px-6 py-16">
            <Typography color="text.secondary">{label}</Typography>
        </Box>
    );
}

/** Body of a list panel: a spinner before the first response, then the rows or `empty`. */
export function ListBody<T>({
    rows,
    error,
    empty,
    children,
}: {
    rows: T[] | undefined;
    error: unknown;
    empty: string;
    children: (rows: T[]) => ReactNode;
}) {
    if (rows === undefined) return error ? <ErrorState error={error} /> : <LoadingState />;
    if (rows.length === 0) return <EmptyState label={empty} />;
    return <>{children(rows)}</>;
}
