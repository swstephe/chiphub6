import { useState, type FormEvent } from "react";
import AddIcon from "@mui/icons-material/Add";
import {
    Box,
    Button,
    Checkbox,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    Fab,
    List,
    ListItem,
    ListItemButton,
    ListItemIcon,
    ListItemText,
    TextField,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { ListBody } from "../PanelState";
import { SearchBox } from "../SearchBox";
import { useList } from "../../lib/hooks";
import {
    $todoCreate,
    $todoDelete,
    $todoQuery,
    $todos,
    $todoUpdate,
    setTodoDone,
} from "../../store/api/todo";
import type { TodoSchema } from "../../store/schemas/todo";

export function TodosTab() {
    const { rows, error } = useList($todos);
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

    return (
        <Box className="relative flex min-h-0 flex-1 flex-col">
            <Box className="border-b border-slate-200 p-2">
                <SearchBox $query={$todoQuery} label="Search todos" />
            </Box>
            <ListBody rows={rows} error={error} empty="No todos">
                {(todos) => (
                    <List disablePadding className="overflow-y-auto">
                        {todos.map((todo) => (
                            <ListItem key={todo.id} divider disablePadding>
                                <ListItemIcon className="min-w-0! pl-2">
                                    <Checkbox
                                        checked={todo.done}
                                        onChange={(e) => setTodoDone(todo.id, e.target.checked)}
                                        slotProps={{
                                            input: { "aria-label": `Done: ${todo.item}` },
                                        }}
                                    />
                                </ListItemIcon>
                                <ListItemButton onClick={() => openEdit(todo)}>
                                    <ListItemText
                                        primary={todo.item}
                                        className={
                                            todo.done ? "line-through opacity-60" : undefined
                                        }
                                    />
                                </ListItemButton>
                            </ListItem>
                        ))}
                    </List>
                )}
            </ListBody>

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
                            <Button
                                type="submit"
                                variant="contained"
                                disabled={saving || !item.trim()}
                            >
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
