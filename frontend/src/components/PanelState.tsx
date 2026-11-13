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
