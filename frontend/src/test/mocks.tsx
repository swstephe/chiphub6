/**
 * Stand-ins for widgets that need a real browser layout. Use with
 * `vi.mock("<path to MarkdownEditor>", () => import("<path>/test/mocks"))` etc.
 */

/** MarkdownEditor as a plain textarea labelled "Body". */
export function MarkdownEditor({
    markdown,
    onChange,
    readOnly,
}: {
    markdown: string;
    onChange: (markdown: string) => void;
    readOnly?: boolean;
}) {
    return (
        <textarea
            aria-label="Body"
            defaultValue={markdown}
            readOnly={readOnly}
            onChange={(e) => onChange(e.target.value)}
        />
    );
}

/** The day FullCalendar reports for a click on the "Pick day" button. */
export const PICKED_DAY = new Date(2026, 4, 6);

/** FullCalendar as one button per event plus a button that clicks a day. */
export default function FullCalendar({
    events,
    dateClick,
    eventClick,
}: {
    events: { id: string; title: string; start: string; end: string }[];
    dateClick: (info: { date: Date }) => void;
    eventClick: (info: { event: { id: string } }) => void;
}) {
    return (
        <div>
            {events.map((event) => (
                <button
                    key={event.id}
                    type="button"
                    onClick={() => eventClick({ event: { id: event.id } })}
                >
                    {event.title}
                </button>
            ))}
            <button type="button" onClick={() => dateClick({ date: PICKED_DAY })}>
                Pick day
            </button>
        </div>
    );
}
