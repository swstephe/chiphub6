import { useEffect, useState } from "react";
import { useStore } from "@nanostores/react";
import { Alert, Snackbar } from "@mui/material";

import {
    $latestTaskUpdate,
    taskAlertSeverity,
    type TaskState,
} from "../store/tasks";

function toastMessage(task: TaskState): string {
    if (task.message) return task.message;
    const label = task.task ?? task.taskId;
    return `${label}: ${task.status}`;
}

export function TaskStatusSnackbar() {
    const latest = useStore($latestTaskUpdate);
    const [open, setOpen] = useState(false);
    const [toast, setToast] = useState<TaskState | null>(null);

    useEffect(() => {
        if (!latest) return;
        setToast(latest);
        setOpen(true);
    }, [latest]);

    return (
        <Snackbar
            open={open}
            autoHideDuration={4000}
            onClose={(_, reason) => {
                if (reason === "clickaway") return;
                setOpen(false);
            }}
            anchorOrigin={{ vertical: "bottom", horizontal: "center" }}
        >
            {toast ? (
                <Alert
                    severity={taskAlertSeverity(toast.status)}
                    variant="filled"
                    onClose={() => setOpen(false)}
                    sx={{ width: "100%" }}
                >
                    {toastMessage(toast)}
                </Alert>
            ) : undefined}
        </Snackbar>
    );
}
