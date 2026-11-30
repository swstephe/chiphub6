import { useRef, useState } from "react";
import AddIcon from "@mui/icons-material/Add";
import DeleteOutlinedIcon from "@mui/icons-material/DeleteOutlined";
import {
    Box,
    Button,
    IconButton,
    InputBase,
    List,
    ListItemButton,
    ListItemText,
    Tooltip,
    Typography,
} from "@mui/material";

import { ConfirmDialog } from "../ConfirmDialog";
import { MarkdownEditor } from "../MarkdownEditor";
import { EmptyState, ErrorState, ListBody, LoadingState } from "../PanelState";
import { SearchBox } from "../SearchBox";
import { formatDateTime } from "../../lib/datetime";
import { useAutosave, useContent, useList, type SaveStatus } from "../../lib/hooks";
import { $docCreate, $docDelete, $docQuery, $docs, $docUpdate } from "../../store/api/doc";
import type { DocSchema } from "../../store/schemas/doc";

const statusLabel: Record<SaveStatus, string> = {
    saved: "Saved",
    unsaved: "Unsaved changes",
    saving: "Saving…",
    error: "Save failed",
};

export function DocsTab() {
    const { rows, error } = useList($docs);
    const [openDoc, setOpenDoc] = useState<DocSchema | null>(null);
    const [creating, setCreating] = useState(false);

    const create = async () => {
        setCreating(true);
        try {
            setOpenDoc(await $docCreate.mutate({ body: { title: "Untitled" }, markdown: "" }));
        } finally {
            setCreating(false);
        }
    };

    return (
        <Box className="flex min-h-0 flex-1">
            <Box className="flex w-72 shrink-0 flex-col border-r border-slate-200">
                <Box className="flex flex-col gap-2 border-b border-slate-200 p-2">
                    <Button
                        variant="contained"
                        startIcon={<AddIcon />}
                        onClick={create}
                        disabled={creating}
                    >
                        New document
                    </Button>
                    <SearchBox $query={$docQuery} label="Search documents" />
                </Box>
                <ListBody rows={rows} error={error} empty="No documents">
                    {(docs) => (
                        <List disablePadding className="overflow-y-auto">
                            {docs.map((doc) => (
                                <ListItemButton
                                    key={doc.id}
                                    divider
                                    selected={doc.id === openDoc?.id}
                                    onClick={() => setOpenDoc(doc)}
                                >
                                    <ListItemText
                                        primary={doc.title}
                                        secondary={formatDateTime(doc.updatedAt)}
                                        slotProps={{ primary: { noWrap: true } }}
                                    />
                                </ListItemButton>
                            ))}
                        </List>
                    )}
                </ListBody>
            </Box>

            {openDoc ? (
                <DocPane key={openDoc.id} doc={openDoc} onDeleted={() => setOpenDoc(null)} />
            ) : (
                <EmptyState label="Select a document, or create a new one" />
            )}
        </Box>
    );
}

interface DocPaneProps {
    doc: DocSchema;
    onDeleted: () => void;
}

function DocPane({ doc, onDeleted }: DocPaneProps) {
    const { content, error } = useContent("doc", doc.id);
    if (error) return <ErrorState error={error} />;
    if (content === undefined) return <LoadingState />;
    return <DocEditor doc={doc} content={content} onDeleted={onDeleted} />;
}

function DocEditor({ doc, content, onDeleted }: DocPaneProps & { content: string }) {
    const [title, setTitle] = useState(doc.title);
    const [markdown, setMarkdown] = useState(content);
    const [confirming, setConfirming] = useState(false);
    const [deleting, setDeleting] = useState(false);
    const deleted = useRef(false);

    const status = useAutosave({ title, markdown }, async (value, saved) => {
        if (deleted.current) return;
        await $docUpdate.mutate({
            id: doc.id,
            body: { title: value.title.trim() || "Untitled" },
            // Only upload the text when it has changed.
            markdown: value.markdown === saved.markdown ? undefined : value.markdown,
        });
    });

    const confirmDelete = async () => {
        setDeleting(true);
        try {
            await $docDelete.mutate({ id: doc.id });
            deleted.current = true;
            onDeleted();
        } finally {
            setDeleting(false);
        }
    };

    return (
        <Box className="flex min-h-0 min-w-0 flex-1 flex-col">
            <Box className="flex items-center gap-2 border-b border-slate-200 px-4 py-2">
                <InputBase
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    placeholder="Untitled"
                    className="flex-1 text-xl! font-semibold!"
                    slotProps={{ input: { "aria-label": "Title" } }}
                />
                <Typography variant="caption" color="text.secondary" role="status">
                    {statusLabel[status]}
                </Typography>
                <Tooltip title="Delete document">
                    <IconButton aria-label="Delete document" onClick={() => setConfirming(true)}>
                        <DeleteOutlinedIcon />
                    </IconButton>
                </Tooltip>
            </Box>

            <Box className="flex min-h-0 flex-1 flex-col overflow-y-auto">
                <MarkdownEditor
                    markdown={content}
                    onChange={setMarkdown}
                    placeholder="Start writing…"
                />
            </Box>

            <ConfirmDialog
                open={confirming}
                title="Delete document"
                message={`Delete ${title || "this document"}?`}
                loading={deleting}
                onCancel={() => setConfirming(false)}
                onConfirm={confirmDelete}
            />
        </Box>
    );
}
