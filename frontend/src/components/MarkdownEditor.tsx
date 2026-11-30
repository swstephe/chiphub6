import {
    BlockTypeSelect,
    BoldItalicUnderlineToggles,
    CreateLink,
    headingsPlugin,
    linkDialogPlugin,
    linkPlugin,
    listsPlugin,
    ListsToggle,
    markdownShortcutPlugin,
    MDXEditor,
    quotePlugin,
    thematicBreakPlugin,
    toolbarPlugin,
    UndoRedo,
} from "@mdxeditor/editor";
import "@mdxeditor/editor/style.css";

const plugins = [
    headingsPlugin(),
    listsPlugin(),
    quotePlugin(),
    thematicBreakPlugin(),
    linkPlugin(),
    linkDialogPlugin(),
    markdownShortcutPlugin(),
    toolbarPlugin({
        toolbarContents: () => (
            <>
                <UndoRedo />
                <BlockTypeSelect />
                <BoldItalicUnderlineToggles options={["Bold", "Italic"]} />
                <ListsToggle options={["bullet", "number"]} />
                <CreateLink />
            </>
        ),
    }),
];

/**
 * WYSIWYG editor that reads and writes markdown. `markdown` is only the
 * starting text: remount with a new `key` to load a different document.
 */
export function MarkdownEditor({
    markdown,
    onChange,
    readOnly,
    placeholder,
}: {
    markdown: string;
    onChange: (markdown: string) => void;
    readOnly?: boolean;
    placeholder?: string;
}) {
    return (
        <MDXEditor
            markdown={markdown}
            // The editor reports its own tidying of the starting text as a change; skip it.
            onChange={(text, isTidyingStart) => isTidyingStart || onChange(text)}
            readOnly={readOnly}
            placeholder={placeholder}
            plugins={plugins}
            className="flex min-h-0 flex-1 flex-col"
            contentEditableClassName="prose max-w-none min-h-48"
        />
    );
}
