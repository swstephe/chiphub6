import { useState, type FormEvent } from "react";
import { useStore } from "@nanostores/react";
import AddIcon from "@mui/icons-material/Add";
import {
    Box,
    Button,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    Fab,
    List,
    ListItemButton,
    ListItemText,
    TextField,
    Typography,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { EmptyState, ErrorState, LoadingState } from "../PanelState";
import {
    $todoCreate,
    $todoDelete,
    $todos,
    $todoUpdate,
} from "../../store/api/todo";
import type { TodoSchema } from "../../store/schemas/todo";

export function TodosTab() {
    const { data, loading, error } = useStore($todos);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<TodoSchema | null>(null);
    const [item, setItem] = useState("");
    const [saving, setSaving] = useState(false);
    const [deleting, setDeleting] = useState<TodoSchema | null>(null);

    const openCreate = () => {
        setEditing(null);
        setItem("");
        setFormOpen(true);
    };

    const openEdit = (todo: TodoSchema) => {
        setEditing(todo);
        setItem(todo.item);
        setFormOpen(true);
    };

    const closeForm = () => {
        if (saving) return;
        setFormOpen(false);
    };

    const save = async (event?: FormEvent) => {
        event?.preventDefault();
        setSaving(true);
        try {
            if (editing) {
                await $todoUpdate.mutate({ id: editing.id, body: { item } });
            } else {
                await $todoCreate.mutate({ body: { item } });
            }
            setFormOpen(false);
        } finally {
            setSaving(false);
        }
    };

    const confirmDelete = async () => {
        if (!deleting) return;
        setSaving(true);
        try {
            await $todoDelete.mutate({ id: deleting.id });
            setDeleting(null);
            setFormOpen(false);
        } finally {
            setSaving(false);
        }
    };

    if (loading && data === undefined) return <LoadingState />;
    if (error && data === undefined) return <ErrorState error={error} />;

    const todos = data ?? [];

    return (
        <Box className="relative flex min-h-0 flex-1 flex-col">
            {todos.length === 0 ? (
                <EmptyState label="No todos yet" />
            ) : (
                <List disablePadding className="overflow-y-auto">
                    {todos.map((todo) => (
                        <ListItemButton key={todo.id} divider onClick={() => openEdit(todo)}>
                            <ListItemText
                                primary={
                                    <Typography
                                        className={todo.done ? "line-through opacity-60" : undefined}
                                    >
                                        {todo.item}
                                    </Typography>
                                }
                                secondary={todo.done ? "Done" : "Open"}
                            />
                        </ListItemButton>
                    ))}
                </List>
            )}

            <Fab
                color="primary"
                size="medium"
                aria-label="Add todo"
                onClick={openCreate}
                className="absolute bottom-4 right-4"
            >
                <AddIcon />
            </Fab>

            <Dialog open={formOpen} onClose={closeForm} fullWidth maxWidth="xs">
                <form onSubmit={save}>
                    <DialogTitle>{editing ? "Edit todo" : "New todo"}</DialogTitle>
                    <DialogContent className="pt-2!">
                        <TextField
                            label="Item"
                            value={item}
                            onChange={(e) => setItem(e.target.value)}
                            fullWidth
                            required
                            autoFocus
                            margin="dense"
                            multiline
                            minRows={2}
                        />
                    </DialogContent>
                    <DialogActions className="justify-between px-3!">
                        {editing ? (
                            <Button
                                type="button"
                                color="error"
                                onClick={() => setDeleting(editing)}
                                disabled={saving}
                            >
                                Delete
                            </Button>
                        ) : (
                            <span />
                        )}
                        <Box className="flex gap-1">
                            <Button type="button" onClick={closeForm} disabled={saving}>
                                Cancel
                            </Button>
                            <Button type="submit" variant="contained" disabled={saving || !item.trim()}>
                                Save
                            </Button>
                        </Box>
                    </DialogActions>
                </form>
            </Dialog>

            <ConfirmDialog
                open={Boolean(deleting)}
                title="Delete todo"
                message="Delete this todo?"
                loading={saving}
                onCancel={() => setDeleting(null)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}
