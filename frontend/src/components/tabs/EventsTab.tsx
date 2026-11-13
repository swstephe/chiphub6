import { useMemo, useState } from "react";
import { useStore } from "@nanostores/react";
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
    FormControl,
    FormGroup,
    FormLabel,
    List,
    ListItemButton,
    ListItemText,
    MenuItem,
    TextField,
    Typography,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { EmptyState, ErrorState, LoadingState } from "../PanelState";
import { formatDateTime, fromDateTimeLocal, toDateTimeLocal } from "../../lib/datetime";
import { $contacts } from "../../store/api/contact";
import {
    $eventCreate,
    $eventDelete,
    $events,
    $eventUpdate,
} from "../../store/api/event";
import type { EventSchema } from "../../store/schemas/event";

interface EventForm {
    title: string;
    description: string;
    start: string;
    end: string;
    attendees: string[];
}

const emptyForm: EventForm = {
    title: "",
    description: "",
    start: "",
    end: "",
    attendees: [],
};

export function EventsTab() {
    const { data, loading, error } = useStore($events);
    const contactsState = useStore($contacts);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<EventSchema | null>(null);
    const [form, setForm] = useState<EventForm>(emptyForm);
    const [saving, setSaving] = useState(false);
    const [deleting, setDeleting] = useState<EventSchema | null>(null);

    const contacts = contactsState.data ?? [];

    const sorted = useMemo(
        () =>
            [...(data ?? [])].sort(
                (a, b) => new Date(a.start).getTime() - new Date(b.start).getTime(),
            ),
        [data],
    );

    const openCreate = () => {
        setEditing(null);
        setForm(emptyForm);
        setFormOpen(true);
    };

    const openEdit = (event: EventSchema) => {
        setEditing(event);
        setForm({
            title: event.title,
            description: event.description ?? "",
            start: toDateTimeLocal(event.start),
            end: toDateTimeLocal(event.end),
            attendees: event.attendees.map((c) => c.email),
        });
        setFormOpen(true);
    };

    const closeForm = () => {
        if (saving) return;
        setFormOpen(false);
    };

    const toggleAttendee = (email: string) => {
        setForm((prev) => ({
            ...prev,
            attendees: prev.attendees.includes(email)
                ? prev.attendees.filter((e) => e !== email)
                : [...prev.attendees, email],
        }));
    };

    const save = async () => {
        setSaving(true);
        try {
            const body = {
                title: form.title.trim(),
                description: form.description.trim() || null,
                start: fromDateTimeLocal(form.start),
                end: fromDateTimeLocal(form.end),
                attendees: form.attendees,
            };
            if (editing) {
                await $eventUpdate.mutate({ id: editing.id, body });
            } else {
                await $eventCreate.mutate({ body });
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
            await $eventDelete.mutate({ id: deleting.id });
            setDeleting(null);
            setFormOpen(false);
        } finally {
            setSaving(false);
        }
    };

    if (loading && !data) return <LoadingState />;
    if (error) return <ErrorState error={error} />;

    return (
        <Box className="relative flex min-h-0 flex-1 flex-col">
            {sorted.length === 0 ? (
                <EmptyState label="No events yet" />
            ) : (
                <List disablePadding className="overflow-y-auto">
                    {sorted.map((event) => (
                        <ListItemButton
                            key={event.id}
                            divider
                            onClick={() => openEdit(event)}
                        >
                            <ListItemText
                                primary={event.title}
                                secondary={
                                    <Box>
                                        <Typography variant="body2">
                                            {formatDateTime(event.start)} – {formatDateTime(event.end)}
                                        </Typography>
                                        {event.attendees.length > 0 && (
                                            <Typography variant="body2" color="text.secondary">
                                                {event.attendees.map((a) => a.name).join(", ")}
                                            </Typography>
                                        )}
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
                aria-label="Add event"
                onClick={openCreate}
                className="absolute bottom-4 right-4"
            >
                <AddIcon />
            </Fab>

            <Dialog open={formOpen} onClose={closeForm} fullWidth maxWidth="sm">
                <DialogTitle>{editing ? "Edit event" : "New event"}</DialogTitle>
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
                        label="Description"
                        value={form.description}
                        onChange={(e) => setForm({ ...form, description: e.target.value })}
                        fullWidth
                        multiline
                        minRows={2}
                        margin="dense"
                    />
                    <TextField
                        label="Start"
                        type="datetime-local"
                        value={form.start}
                        onChange={(e) => setForm({ ...form, start: e.target.value })}
                        fullWidth
                        required
                        margin="dense"
                        slotProps={{ inputLabel: { shrink: true } }}
                    />
                    <TextField
                        label="End"
                        type="datetime-local"
                        value={form.end}
                        onChange={(e) => setForm({ ...form, end: e.target.value })}
                        fullWidth
                        required
                        margin="dense"
                        slotProps={{ inputLabel: { shrink: true } }}
                    />
                    <FormControl component="fieldset" margin="dense">
                        <FormLabel component="legend">Attendees</FormLabel>
                        {contacts.length === 0 ? (
                            <Typography variant="body2" color="text.secondary" className="mt-1">
                                Add contacts first to invite attendees.
                            </Typography>
                        ) : (
                            <FormGroup>
                                {contacts.map((contact) => (
                                    <MenuItem
                                        key={contact.id}
                                        dense
                                        onClick={() => toggleAttendee(contact.email)}
                                        className="px-0!"
                                    >
                                        <Checkbox
                                            size="small"
                                            checked={form.attendees.includes(contact.email)}
                                            tabIndex={-1}
                                            disableRipple
                                        />
                                        <ListItemText
                                            primary={contact.name}
                                            secondary={contact.email}
                                        />
                                    </MenuItem>
                                ))}
                            </FormGroup>
                        )}
                    </FormControl>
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
                                !form.start ||
                                !form.end
                            }
                        >
                            Save
                        </Button>
                    </Box>
                </DialogActions>
            </Dialog>

            <ConfirmDialog
                open={Boolean(deleting)}
                title="Delete event"
                message={`Delete ${deleting?.title ?? "this event"}?`}
                loading={saving}
                onCancel={() => setDeleting(null)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}
