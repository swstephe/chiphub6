import { useState, type ChangeEvent, type FormEvent } from "react";
import { useStore } from "@nanostores/react";
import FullCalendar from "@fullcalendar/react";
import dayGridPlugin from "@fullcalendar/react/daygrid";
import interactionPlugin from "@fullcalendar/react/interaction";
import themePlugin from "@fullcalendar/react/themes/monarch";
import "@fullcalendar/react/skeleton.css";
import "@fullcalendar/react/themes/monarch/theme.css";
import "@fullcalendar/react/themes/monarch/palettes/blue.css";
import {
    Alert,
    Box,
    Button,
    Dialog,
    DialogActions,
    DialogContent,
    DialogTitle,
    TextField,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { ContactPicker } from "../ContactPicker";
import { ErrorState } from "../PanelState";
import { SearchBox } from "../SearchBox";
import { fromDateTimeLocal, toDateTimeLocal } from "../../lib/datetime";
import { useList } from "../../lib/hooks";
import { $allContacts } from "../../store/api/contact";
import {
    $eventCreate,
    $eventDelete,
    $eventQuery,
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

/** A blank one-hour event at 9:00 on the given day. */
function createEmptyForm(day = new Date()): EventForm {
    const at = (hour: number) =>
        toDateTimeLocal(
            new Date(day.getFullYear(), day.getMonth(), day.getDate(), hour).toISOString(),
        );
    return {
        title: "",
        description: "",
        start: at(9),
        end: at(10),
        attendees: [],
    };
}

export function EventsTab() {
    const { rows, error } = useList($events);
    const contactsState = useStore($allContacts);
    const [formOpen, setFormOpen] = useState(false);
    const [editing, setEditing] = useState<EventSchema | null>(null);
    const [form, setForm] = useState<EventForm>(createEmptyForm);
    const [saving, setSaving] = useState(false);
    const [formError, setFormError] = useState<string | null>(null);
    const [deleting, setDeleting] = useState<EventSchema | null>(null);

    const contacts = contactsState.data ?? [];

    const setField =
        (key: keyof Omit<EventForm, "attendees">) =>
        (event: ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) => {
            const { value } = event.target;
            setForm((prev) => ({ ...prev, [key]: value }));
            setFormError(null);
        };

    const openCreate = (day: Date) => {
        setEditing(null);
        setForm(createEmptyForm(day));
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

    if (error && rows === undefined) return <ErrorState error={error} />;

    return (
        <Box className="flex min-h-0 flex-1 flex-col">
            <Box className="border-b border-slate-200 p-2">
                <SearchBox $query={$eventQuery} label="Search events" />
            </Box>
            <Box className="min-h-0 flex-1 p-2">
                <FullCalendar
                    plugins={[dayGridPlugin, interactionPlugin, themePlugin]}
                    initialView="dayGridMonth"
                    headerToolbar={{ start: "title", end: "today prev,next" }}
                    height="100%"
                    events={(rows ?? []).map((event) => ({
                        id: String(event.id),
                        title: event.title,
                        start: event.start,
                        end: event.end,
                    }))}
                    dateClick={(info) => openCreate(info.date)}
                    eventClick={(info) => {
                        const event = rows?.find((row) => String(row.id) === info.event.id);
                        if (event) openEdit(event);
                    }}
                />
            </Box>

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
                        <ContactPicker
                            label="Attendees"
                            contacts={contacts}
                            value={contacts.filter((c) => form.attendees.includes(c.email))}
                            onChange={(selected) =>
                                setForm((prev) => ({
                                    ...prev,
                                    attendees: selected.map((c) => c.email),
                                }))
                            }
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
