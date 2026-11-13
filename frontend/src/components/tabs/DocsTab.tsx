import { useState } from "react";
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
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { EmptyState, ErrorState, LoadingState } from "../PanelState";
import { $docCreate, $docDelete, $docs, $docUpdate } from "../../store/api/doc";
import type { DocSchema } from "../../store/schemas/doc";

interface DocForm {
    title: string;
    path: string;
}

const emptyForm: DocForm = { title: "", path: "" };

export function DocsTab() {
    const { data, loading, error } = useStore($docs);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<DocSchema | null>(null);
    const [form, setForm] = useState<DocForm>(emptyForm);
    const [saving, setSaving] = useState(false);
    const [deleting, setDeleting] = useState<DocSchema | null>(null);

    const openCreate = () => {
        setEditing(null);
        setForm(emptyForm);
        setFormOpen(true);
    };

    const openEdit = (doc: DocSchema) => {
        setEditing(doc);
        setForm({ title: doc.title, path: doc.path });
        setFormOpen(true);
    };

    const closeForm = () => {
        if (saving) return;
        setFormOpen(false);
    };

    const save = async () => {
        setSaving(true);
        try {
            if (editing) {
                await $docUpdate.mutate({ id: editing.id, body: form });
            } else {
                await $docCreate.mutate({ body: form });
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
            await $docDelete.mutate({ id: deleting.id });
            setDeleting(null);
            setFormOpen(false);
        } finally {
            setSaving(false);
        }
    };

    if (loading && data === undefined) return <LoadingState />;
    if (error && data === undefined) return <ErrorState error={error} />;

    const docs = data ?? [];

    return (
        <Box className="relative flex min-h-0 flex-1 flex-col">
            {docs.length === 0 ? (
                <EmptyState label="No documents yet" />
            ) : (
                <List disablePadding className="overflow-y-auto">
                    {docs.map((doc) => (
                        <ListItemButton key={doc.id} divider onClick={() => openEdit(doc)}>
                            <ListItemText primary={doc.title} secondary={doc.path} />
                        </ListItemButton>
                    ))}
                </List>
            )}

            <Fab
                color="primary"
                size="medium"
                aria-label="Add document"
                onClick={openCreate}
                className="absolute bottom-4 right-4"
            >
                <AddIcon />
            </Fab>

            <Dialog open={formOpen} onClose={closeForm} fullWidth maxWidth="xs">
                <DialogTitle>{editing ? "Edit document" : "New document"}</DialogTitle>
                <DialogContent className="flex flex-col gap-3 pt-2!">
                    <TextField
                        label="Title"
                        value={form.title}
                        onChange={(e) => setForm({ ...form, title: e.target.value })}
                        fullWidth
                        required
                        autoFocus
                        margin="dense"
                    />
                    <TextField
                        label="Path"
                        value={form.path}
                        onChange={(e) => setForm({ ...form, path: e.target.value })}
                        fullWidth
                        required
                        margin="dense"
                        helperText="SeaweedFS path (wire-up later)"
                    />
                </DialogContent>
                <DialogActions className="justify-between px-3!">
                    {editing ? (
                        <Button color="error" onClick={() => setDeleting(editing)} disabled={saving}>
                            Delete
                        </Button>
                    ) : (
                        <span />
                    )}
                    <Box className="flex gap-1">
                        <Button onClick={closeForm} disabled={saving}>
                            Cancel
                        </Button>
                        <Button
                            variant="contained"
                            onClick={save}
                            disabled={saving || !form.title.trim() || !form.path.trim()}
                        >
                            Save
                        </Button>
                    </Box>
                </DialogActions>
            </Dialog>

            <ConfirmDialog
                open={Boolean(deleting)}
                title="Delete document"
                message={`Delete ${deleting?.title ?? "this document"}?`}
                loading={saving}
                onCancel={() => setDeleting(null)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}
