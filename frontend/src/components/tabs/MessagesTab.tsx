import { useRef, useState } from "react";
import { useStore } from "@nanostores/react";
import EditOutlinedIcon from "@mui/icons-material/EditOutlined";
import SendIcon from "@mui/icons-material/Send";
import {
    Alert,
    Box,
    Button,
    Chip,
    List,
    ListItemButton,
    ListItemText,
    MenuItem,
    TextField,
    Typography,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { ContactPicker } from "../ContactPicker";
import { MarkdownEditor } from "../MarkdownEditor";
import { EmptyState, ErrorState, ListBody, LoadingState } from "../PanelState";
import { SearchBox } from "../SearchBox";
import { formatDateTime } from "../../lib/datetime";
import { useContent, useList } from "../../lib/hooks";
import { $allContacts } from "../../store/api/contact";
import {
    $messageCreate,
    $messageDelete,
    $messageQuery,
    $messages,
    $messageUpdate,
    sendMessage,
} from "../../store/api/message";
import type { ContactSchema } from "../../store/schemas/contact";
import type { MessageSchema } from "../../store/schemas/message";

function names(contacts: ContactSchema[]) {
    return contacts.map((c) => c.name).join(", ") || "nobody";
}

export function MessagesTab() {
    const { rows, error } = useList($messages);
    // "new" while composing a message that has not been saved yet.
    const [open, setOpen] = useState<MessageSchema | "new" | null>(null);
    const message = open === "new" ? null : open;

    return (
        <Box className="flex min-h-0 flex-1">
            <Box className="flex w-80 shrink-0 flex-col border-r border-slate-200">
                <Box className="flex flex-col gap-2 border-b border-slate-200 p-2">
                    <Button
                        variant="contained"
                        startIcon={<EditOutlinedIcon />}
                        onClick={() => setOpen("new")}
                    >
                        Compose
                    </Button>
                    <SearchBox $query={$messageQuery} label="Search messages" />
                </Box>
                <ListBody rows={rows} error={error} empty="No messages">
                    {(messages) => (
                        <List disablePadding className="overflow-y-auto">
                            {messages.map((row) => (
                                <ListItemButton
                                    key={row.id}
                                    divider
                                    selected={row.id === message?.id}
                                    onClick={() => setOpen(row)}
                                >
                                    <ListItemText
                                        primary={row.title}
                                        secondary={`${row.sender.name} to ${names(row.recipientsTo)}`}
                                        slotProps={{
                                            primary: { noWrap: true },
                                            secondary: { noWrap: true },
                                        }}
                                    />
                                    <Chip
                                        label={row.sent ? "Sent" : "Draft"}
                                        size="small"
                                        variant="outlined"
                                        color={row.sent ? "success" : "default"}
                                    />
                                </ListItemButton>
                            ))}
                        </List>
                    )}
                </ListBody>
            </Box>

            {open === "new" ? (
                <MessageForm
                    key="new"
                    content=""
                    onSaved={setOpen}
                    onDeleted={() => setOpen(null)}
                />
            ) : message ? (
                <MessagePane
                    key={message.id}
                    message={message}
                    onSaved={setOpen}
                    onDeleted={() => setOpen(null)}
                />
            ) : (
                <EmptyState label="Select a message, or compose a new one" />
            )}
        </Box>
    );
}

interface MessagePaneProps {
    message: MessageSchema;
    onSaved: (message: MessageSchema) => void;
    onDeleted: () => void;
}

function MessagePane(props: MessagePaneProps) {
    const { content, error } = useContent("message", props.message.id);
    if (error) return <ErrorState error={error} />;
    if (content === undefined) return <LoadingState />;
    return <MessageForm {...props} content={content} />;
}

/** Compose form. Without `message` it creates a draft; a sent message is read-only. */
function MessageForm({
    message,
    content,
    onSaved,
    onDeleted,
}: Partial<MessagePaneProps> &
    Pick<MessagePaneProps, "onSaved" | "onDeleted"> & { content: string }) {
    const contacts = useStore($allContacts).data ?? [];
    const [title, setTitle] = useState(message?.title ?? "");
    const [senderId, setSenderId] = useState<number | "">(message?.sender.id ?? "");
    const [to, setTo] = useState(message?.recipientsTo ?? []);
    const [cc, setCc] = useState(message?.recipientsCc ?? []);
    const [markdown, setMarkdown] = useState(content);
    const savedMarkdown = useRef(content);
    const [busy, setBusy] = useState(false);
    const [failure, setFailure] = useState<string | null>(null);
    const [confirming, setConfirming] = useState(false);

    const sent = message?.sent ?? false;
    const sender = contacts.find((c) => c.id === senderId);
    const complete = Boolean(title.trim() && sender && to.length > 0);
    // A contact can be on a message once, so To and Cc exclude each other.
    const without = (taken: ContactSchema[]) =>
        contacts.filter((c) => !taken.some((t) => t.id === c.id));

    const run = async (action: () => Promise<void>) => {
        setBusy(true);
        setFailure(null);
        try {
            await action();
        } catch (error) {
            setFailure(error instanceof Error ? error.message : "Something went wrong");
        } finally {
            setBusy(false);
        }
    };

    const save = async () => {
        if (!sender) throw new Error("Choose a sender");
        const saved = message
            ? await $messageUpdate.mutate({
                  id: message.id,
                  body: {
                      title: title.trim(),
                      sender,
                      recipientsTo: to,
                      recipientsCc: cc,
                      recipientsBcc: message.recipientsBcc,
                  },
                  // Only upload the body when it has changed.
                  markdown: markdown === savedMarkdown.current ? undefined : markdown,
              })
            : await $messageCreate.mutate({
                  body: {
                      title: title.trim(),
                      sender: String(sender.id),
                      recipientsTo: to.map((c) => c.email),
                      recipientsCc: cc.map((c) => c.email),
                      recipientsBcc: [],
                  },
                  markdown,
              });
        savedMarkdown.current = markdown;
        return saved;
    };

    const saveDraft = () => run(async () => onSaved(await save()));

    const send = () =>
        run(async () => {
            const saved = await save();
            onSaved(await sendMessage(saved.id));
        });

    const confirmDelete = () =>
        run(async () => {
            if (message) await $messageDelete.mutate({ id: message.id });
            onDeleted();
        });

    return (
        <Box className="flex min-h-0 min-w-0 flex-1 flex-col">
            <Box className="flex flex-col gap-3 border-b border-slate-200 p-4">
                {failure && <Alert severity="error">{failure}</Alert>}
                {sent && (
                    <Typography variant="body2" color="text.secondary">
                        Sent {formatDateTime(message?.sentAt)}
                    </Typography>
                )}
                <TextField
                    select
                    size="small"
                    label="From"
                    disabled={sent}
                    value={sender ? String(sender.id) : ""}
                    onChange={(e) => setSenderId(Number(e.target.value))}
                >
                    {contacts.map((contact) => (
                        <MenuItem key={contact.id} value={String(contact.id)}>
                            {contact.name} &lt;{contact.email}&gt;
                        </MenuItem>
                    ))}
                </TextField>
                <ContactPicker
                    label="To"
                    contacts={without(cc)}
                    value={to}
                    onChange={setTo}
                    disabled={sent}
                />
                <ContactPicker
                    label="Cc"
                    contacts={without(to)}
                    value={cc}
                    onChange={setCc}
                    disabled={sent}
                />
                <TextField
                    size="small"
                    label="Subject"
                    disabled={sent}
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                />
            </Box>

            <Box className="flex min-h-0 flex-1 flex-col overflow-y-auto">
                <MarkdownEditor
                    markdown={content}
                    onChange={setMarkdown}
                    readOnly={sent}
                    placeholder="Write your message…"
                />
            </Box>

            <Box className="flex justify-between border-t border-slate-200 p-2">
                <Button color="error" disabled={busy} onClick={() => setConfirming(true)}>
                    {message ? "Delete" : "Discard"}
                </Button>
                {!sent && (
                    <Box className="flex gap-1">
                        <Button disabled={busy || !complete} onClick={saveDraft}>
                            Save draft
                        </Button>
                        <Button
                            variant="contained"
                            endIcon={<SendIcon />}
                            disabled={busy || !complete}
                            onClick={send}
                        >
                            Send
                        </Button>
                    </Box>
                )}
            </Box>

            <ConfirmDialog
                open={confirming}
                title={message ? "Delete message" : "Discard draft"}
                message={`Delete ${title || "this message"}?`}
                loading={busy}
                onCancel={() => setConfirming(false)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}
