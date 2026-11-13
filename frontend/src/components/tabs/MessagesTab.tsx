import { useState } from "react";
import { useStore } from "@nanostores/react";
import AddIcon from "@mui/icons-material/Add";
import {
    Box,
    Button,
    Checkbox,
    Chip,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    Fab,
    FormControl,
    FormControlLabel,
    FormGroup,
    FormLabel,
    InputLabel,
    List,
    ListItemButton,
    ListItemText,
    MenuItem,
    Select,
    TextField,
    Typography,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { EmptyState, ErrorState, LoadingState } from "../PanelState";
import { $contacts } from "../../store/api/contact";
import {
    $messageCreate,
    $messageDelete,
    $messages,
    $messageUpdate,
} from "../../store/api/message";
import type { ContactSchema } from "../../store/schemas/contact";
import type { MessageSchema } from "../../store/schemas/message";

interface MessageForm {
    title: string;
    path: string;
    senderId: number | "";
    toIds: number[];
    ccIds: number[];
}

const emptyForm: MessageForm = {
    title: "",
    path: "",
    senderId: "",
    toIds: [],
    ccIds: [],
};

function contactById(contacts: ContactSchema[], id: number) {
    return contacts.find((c) => c.id === id);
}

function recipientLabel(contacts: ContactSchema[]) {
    if (contacts.length === 0) return "No recipients";
    return contacts.map((c) => c.name).join(", ");
}

export function MessagesTab() {
    const { data, loading, error } = useStore($messages);
    const contactsState = useStore($contacts);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<MessageSchema | null>(null);
    const [form, setForm] = useState<MessageForm>(emptyForm);
    const [saving, setSaving] = useState(false);
    const [deleting, setDeleting] = useState<MessageSchema | null>(null);

    const contacts = contactsState.data ?? [];

    const openCreate = () => {
        setEditing(null);
        setForm(emptyForm);
        setFormOpen(true);
    };

    const openEdit = (message: MessageSchema) => {
        setEditing(message);
        setForm({
            title: message.title,
            path: message.path,
            senderId: message.sender?.id ?? "",
            toIds: message.recipientsTo.map((c) => c.id),
            ccIds: message.recipientsCc.map((c) => c.id),
        });
        setFormOpen(true);
    };

    const closeForm = () => {
        if (saving) return;
        setFormOpen(false);
    };

    const toggleId = (key: "toIds" | "ccIds", id: number) => {
        setForm((prev) => ({
            ...prev,
            [key]: prev[key].includes(id)
                ? prev[key].filter((x) => x !== id)
                : [...prev[key], id],
        }));
    };

    const buildBody = () => {
        const sender = contactById(contacts, Number(form.senderId));
        if (!sender) throw new Error("Sender is required");
        return {
            title: form.title.trim(),
            path: form.path.trim(),
            sender,
            recipientsTo: form.toIds
                .map((id) => contactById(contacts, id))
                .filter((c): c is ContactSchema => Boolean(c)),
            recipientsCc: form.ccIds
                .map((id) => contactById(contacts, id))
                .filter((c): c is ContactSchema => Boolean(c)),
            recipientsBcc: [] as ContactSchema[],
        };
    };

    const save = async () => {
        setSaving(true);
        try {
            const body = buildBody();
            if (editing) {
                await $messageUpdate.mutate({ id: editing.id, body });
            } else {
                await $messageCreate.mutate({ body });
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
            await $messageDelete.mutate({ id: deleting.id });
            setDeleting(null);
            setFormOpen(false);
        } finally {
            setSaving(false);
        }
    };

    if (loading && data === undefined) return <LoadingState />;
    if (error && data === undefined) return <ErrorState error={error} />;

    const messages = data ?? [];

    return (
        <Box className="relative flex min-h-0 flex-1 flex-col">
            {messages.length === 0 ? (
                <EmptyState label="No messages yet" />
            ) : (
                <List disablePadding className="overflow-y-auto">
                    {messages.map((message) => (
                        <ListItemButton
                            key={message.id}
                            divider
                            onClick={() => openEdit(message)}
                        >
                            <ListItemText
                                primary={
                                    <Box className="flex items-center gap-2">
                                        <span>{message.title}</span>
                                        {message.sent && (
                                            <Chip label="Sent" size="small" variant="outlined" />
                                        )}
                                    </Box>
                                }
                                secondary={
                                    <Box>
                                        <Typography variant="body2">
                                            From {message.sender?.name ?? "—"}
                                        </Typography>
                                        <Typography variant="body2" color="text.secondary">
                                            To {recipientLabel(message.recipientsTo)}
                                        </Typography>
                                    </Box>
                                }
                            />
                        </ListItemButton>
                    ))}
                </List>
            )}

            <Fab
                color="primary"
                size="medium"
                aria-label="Add message"
                onClick={openCreate}
                className="absolute bottom-4 right-4"
            >
                <AddIcon />
            </Fab>

            <Dialog open={formOpen} onClose={closeForm} fullWidth maxWidth="sm">
                <DialogTitle>{editing ? "Edit message" : "New message"}</DialogTitle>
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
                        helperText="Body file path (SeaweedFS later)"
                    />
                    <FormControl fullWidth margin="dense" required>
                        <InputLabel id="sender-label">Sender</InputLabel>
                        <Select
                            labelId="sender-label"
                            label="Sender"
                            value={form.senderId === "" ? "" : String(form.senderId)}
                            onChange={(e) => {
                                const value = e.target.value;
                                setForm({
                                    ...form,
                                    senderId: value === "" ? "" : Number(value),
                                });
                            }}
                        >
                            {contacts.map((contact) => (
                                <MenuItem key={contact.id} value={String(contact.id)}>
                                    {contact.name} ({contact.email})
                                </MenuItem>
                            ))}
                        </Select>
                    </FormControl>

                    <RecipientPicker
                        label="To"
                        contacts={contacts}
                        selected={form.toIds}
                        onToggle={(id) => toggleId("toIds", id)}
                    />
                    <RecipientPicker
                        label="Cc"
                        contacts={contacts}
                        selected={form.ccIds}
                        onToggle={(id) => toggleId("ccIds", id)}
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
                            disabled={
                                saving ||
                                !form.title.trim() ||
                                !form.path.trim() ||
                                form.senderId === "" ||
                                form.toIds.length === 0
                            }
                        >
                            Save
                        </Button>
                    </Box>
                </DialogActions>
            </Dialog>

            <ConfirmDialog
                open={Boolean(deleting)}
                title="Delete message"
                message={`Delete ${deleting?.title ?? "this message"}?`}
                loading={saving}
                onCancel={() => setDeleting(null)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}

function RecipientPicker({
    label,
    contacts,
    selected,
    onToggle,
}: {
    label: string;
    contacts: ContactSchema[];
    selected: number[];
    onToggle: (id: number) => void;
}) {
    return (
        <FormControl component="fieldset" margin="dense">
            <FormLabel component="legend">{label}</FormLabel>
            {contacts.length === 0 ? (
                <Typography variant="body2" color="text.secondary" className="mt-1">
                    Add contacts first.
                </Typography>
            ) : (
                <FormGroup>
                    {contacts.map((contact) => (
                        <FormControlLabel
                            key={contact.id}
                            control={
                                <Checkbox
                                    size="small"
                                    checked={selected.includes(contact.id)}
                                    onChange={() => onToggle(contact.id)}
                                />
                            }
                            label={
                                <Box>
                                    <Typography variant="body2">{contact.name}</Typography>
                                    <Typography variant="caption" color="text.secondary">
                                        {contact.email}
                                    </Typography>
                                </Box>
                            }
                        />
                    ))}
                </FormGroup>
            )}
        </FormControl>
    );
}
