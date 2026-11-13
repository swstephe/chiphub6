import { useMemo, useState, type ChangeEvent, type FormEvent } from "react";
import { useStore } from "@nanostores/react";
import AddIcon from "@mui/icons-material/Add";
import {
    Alert,
    Box,
    Button,
    Checkbox,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    Fab,
    FormControl,
    FormControlLabel,
    FormGroup,
    FormLabel,
    List,
    ListItemButton,
    ListItemText,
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

function createEmptyForm(): EventForm {
    return {
        title: "",
        description: "",
        start: "",
        end: "",
        attendees: [],
    };
}

export function EventsTab() {
    const { data, loading, error } = useStore($events);
    const contactsState = useStore($contacts);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<EventSchema | null>(null);
    const [form, setForm] = useState<EventForm>(createEmptyForm);
    const [saving, setSaving] = useState(false);
    const [formError, setFormError] = useState<string | null>(null);
    const [deleting, setDeleting] = useState<EventSchema | null>(null);

    const contacts = contactsState.data ?? [];

    const sorted = useMemo(
        () =>
            [...(data ?? [])].sort(
                (a, b) => new Date(a.start).getTime() - new Date(b.start).getTime(),
            ),
        [data],
    );

    const setField =
        (key: keyof Omit<EventForm, "attendees">) =>
        (event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
            const { value } = event.target;
            setForm((prev) => ({ ...prev, [key]: value }));
            setFormError(null);
        };

    const openCreate = () => {
        setEditing(null);
        setForm(createEmptyForm());
        setFormError(null);
        setSaving(false);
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
        setFormError(null);
        setSaving(false);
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

    const save = async (event?: FormEvent) => {
        event?.preventDefault();
        const title = form.title.trim();
        if (!title || !form.start || !form.end) {
            setFormError("Title, start, and end are required.");
            return;
        }

        setSaving(true);
        setFormError(null);
        try {
            const body = {
                title,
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
        } catch (err) {
            setFormError(err instanceof Error ? err.message : "Failed to save event");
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

    if (loading && data === undefined) return <LoadingState />;
    if (error && data === undefined) return <ErrorState error={error} />;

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
                <form onSubmit={save}>
                    <DialogTitle>{editing ? "Edit event" : "New event"}</DialogTitle>
                    <DialogContent className="flex flex-col gap-3 pt-2!">
                        {formError && (
                            <Alert severity="error" className="mt-1">
                                {formError}
                            </Alert>
                        )}
                        <TextField
                            label="Title"
                            value={form.title}
                            onChange={setField("title")}
                            fullWidth
                            required
                            autoFocus
                            margin="dense"
                        />
                        <TextField
                            label="Description"
                            value={form.description}
                            onChange={setField("description")}
                            fullWidth
                            multiline
                            minRows={2}
                            margin="dense"
                        />
                        <TextField
                            label="Start"
                            type="datetime-local"
                            value={form.start}
                            onChange={setField("start")}
                            fullWidth
                            required
                            margin="dense"
                            slotProps={{ inputLabel: { shrink: true } }}
                        />
                        <TextField
                            label="End"
                            type="datetime-local"
                            value={form.end}
                            onChange={setField("end")}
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
                                        <FormControlLabel
                                            key={contact.id}
                                            control={
                                                <Checkbox
                                                    size="small"
                                                    checked={form.attendees.includes(contact.email)}
                                                    onChange={() => toggleAttendee(contact.email)}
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
                            <Button type="submit" variant="contained" disabled={saving}>
                                Save
                            </Button>
                        </Box>
                    </DialogActions>
                </form>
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
