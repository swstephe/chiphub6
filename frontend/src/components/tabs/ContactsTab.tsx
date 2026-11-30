import { useState, type FormEvent } from "react";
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
import { ListBody } from "../PanelState";
import { SearchBox } from "../SearchBox";
import { useList } from "../../lib/hooks";
import {
    $contactCreate,
    $contactDelete,
    $contactQuery,
    $contacts,
    $contactUpdate,
} from "../../store/api/contact";
import type { ContactSchema } from "../../store/schemas/contact";

interface ContactForm {
    name: string;
    email: string;
}

const emptyForm: ContactForm = { name: "", email: "" };

export function ContactsTab() {
    const { rows, error } = useList($contacts);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<ContactSchema | null>(null);
    const [form, setForm] = useState<ContactForm>(emptyForm);
    const [saving, setSaving] = useState(false);
    const [deleting, setDeleting] = useState<ContactSchema | null>(null);

    const openCreate = () => {
        setEditing(null);
        setForm(emptyForm);
        setFormOpen(true);
    };

    const openEdit = (contact: ContactSchema) => {
        setEditing(contact);
        setForm({ name: contact.name, email: contact.email });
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
                await $contactUpdate.mutate({ id: editing.id, body: form });
            } else {
                await $contactCreate.mutate({ body: form });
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
            await $contactDelete.mutate({ id: deleting.id });
            setDeleting(null);
            setFormOpen(false);
        } finally {
            setSaving(false);
        }
    };

    return (
        <Box className="relative flex min-h-0 flex-1 flex-col">
            <Box className="border-b border-slate-200 p-2">
                <SearchBox $query={$contactQuery} label="Search contacts" />
            </Box>
            <ListBody rows={rows} error={error} empty="No contacts">
                {(contacts) => (
                    <List disablePadding className="overflow-y-auto">
                        {contacts.map((contact) => (
                            <ListItemButton
                                key={contact.id}
                                divider
                                onClick={() => openEdit(contact)}
                            >
                                <ListItemText
                                    primary={contact.name}
                                    secondary={contact.email}
                                />
                            </ListItemButton>
                        ))}
                    </List>
                )}
            </ListBody>

            <Fab
                color="primary"
                size="medium"
                aria-label="Add contact"
                onClick={openCreate}
                className="absolute bottom-4 right-4"
            >
                <AddIcon />
            </Fab>

            <Dialog open={formOpen} onClose={closeForm} fullWidth maxWidth="xs">
                <form onSubmit={save}>
                    <DialogTitle>{editing ? "Edit contact" : "New contact"}</DialogTitle>
                    <DialogContent className="flex flex-col gap-3 pt-2!">
                        <TextField
                            label="Name"
                            value={form.name}
                            onChange={(e) => setForm({ ...form, name: e.target.value })}
                            fullWidth
                            required
                            autoFocus
                            margin="dense"
                        />
                        <TextField
                            label="Email"
                            type="email"
                            value={form.email}
                            onChange={(e) => setForm({ ...form, email: e.target.value })}
                            fullWidth
                            required
                            margin="dense"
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
                                disabled={saving || !form.name.trim() || !form.email.trim()}
                            >
                                Save
                            </Button>
                        </Box>
                    </DialogActions>
                </form>
            </Dialog>

            <ConfirmDialog
                open={Boolean(deleting)}
                title="Delete contact"
                message={`Delete ${deleting?.name ?? "this contact"}?`}
                loading={saving}
                onCancel={() => setDeleting(null)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}
