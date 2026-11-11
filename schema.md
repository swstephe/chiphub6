# Hello-World Microservices: Operations & Schema

Nov 9, 2026 · @Scott Stephens

## Conventions

Every service exposes named operations of the form `<service>_<verb>` and exchanges plain JSON envelopes, so any transport (HTTP POST, queue, RPC) can carry them unchanged.

- **Op names:** lowercase snake case, service prefix first: `todo_create`, `contact_list`, `event_update`. Standard verbs are `create`, `get`, `list`, `update`, `delete`; service-specific verbs (`email_send`, `todo_complete`) are added only when a state change has side effects.
- **IDs:** opaque strings with a type prefix (`todo_…`, `con_…`, `evt_…`, `doc_…`, `msg_…`, `file_…`). Server-generated.
- **Timestamps:** RFC 3339 strings in UTC (`2026-11-09T14:52:00Z`). All-day dates use `YYYY-MM-DD`.
- **Common fields** on every entity: `id`, `created_at`, `updated_at`, `version` (integer, incremented on each write).
- **Updates:** `*_update` takes `id`, an optional `if_version` for optimistic concurrency, and a `patch` object with only the fields to change. `null` in a patch clears a field.
- **Lists:** `*_list` takes `filter` (op-specific), `limit` (default 50, max 200) and `cursor`; returns `items` and `next_cursor` (`null` at the end).
- **Deletes:** soft by default; `hard: true` removes permanently.

Request and response envelopes:

```json
{
  "op": "todo_create",
  "request_id": "req_01HF...",
  "params": { "title": "Buy milk" }
}
```

```json
{
  "request_id": "req_01HF...",
  "ok": true,
  "result": { "id": "todo_8f2k", "title": "Buy milk", "done": false, "version": 1 }
}
```

Errors return `ok: false` with `error: { code, message, details? }`. Codes: `invalid_params`, `not_found`, `conflict` (version mismatch), `unauthorized`, `forbidden`, `payload_too_large`, `internal`.

## Files and bodies

Email and doc bodies are never inlined in JSON; they point to a file through a shared `FileRef`, which keeps envelopes small and lets bodies be streamed, cached and versioned separately.

```json
{
  "file_id": "file_3k9q",
  "name": "body.md",
  "content_type": "text/markdown",
  "size": 1824,
  "sha256": "9f86d081884c7d65..."
}
```

A small file service owns the bytes. Bodies are uploaded first, then referenced by ID:

| Operation | Parameters | Returns |
| --- | --- | --- |
| `file_upload` | `name`, `content_type`, `content` (base64) or `upload_url` flow | `FileRef` |
| `file_get` | `file_id` | `FileRef` + `download_url` (short-lived) |
| `file_delete` | `file_id` | `{ deleted: true }` |

Suggested body types: `text/plain`, `text/markdown`, `text/html`. Attachments use the same `FileRef`, so an email's body and its attachments are handled identically.

## Todo

| Operation | Parameters | Returns |
| --- | --- | --- |
| `todo_create` | `title`, `notes?`, `due?` (date or datetime), `priority?` (`low`/`normal`/`high`), `tags?[]`, `list_id?` | `Todo` |
| `todo_get` | `id` | `Todo` |
| `todo_list` | `filter?: { done?, list_id?, tag?, due_before?, due_after? }`, `limit?`, `cursor?` | `{ items: Todo[], next_cursor }` |
| `todo_update` | `id`, `if_version?`, `patch` | `Todo` |
| `todo_complete` | `id`, `done` (bool, default `true`) | `Todo` |
| `todo_delete` | `id`, `hard?` | `{ deleted: true }` |

## Contacts

| Operation | Parameters | Returns |
| --- | --- | --- |
| `contact_create` | `name: { given, family? }`, `emails?[]: { address, label? }`, `phones?[]: { number, label? }`, `company?`, `notes?`, `tags?[]` | `Contact` |
| `contact_get` | `id` | `Contact` |
| `contact_list` | `filter?: { tag?, company? }`, `limit?`, `cursor?` | `{ items: Contact[], next_cursor }` |
| `contact_search` | `query` (matches name, email, phone), `limit?` | `{ items: Contact[] }` |
| `contact_update` | `id`, `if_version?`, `patch` | `Contact` |
| `contact_delete` | `id`, `hard?` | `{ deleted: true }` |

Email and calendar can store `contact_id` alongside an address so names resolve without a hard dependency on this service.

## Calendar

| Operation | Parameters | Returns |
| --- | --- | --- |
| `event_create` | `title`, `start`, `end`, `all_day?`, `timezone?` (IANA), `location?`, `description?`, `attendees?[]: { email, contact_id?, status? }`, `recurrence?` (RFC 5545 RRULE string), `reminders?[]: { minutes_before }` | `Event` |
| `event_get` | `id` | `Event` |
| `event_list` | `range: { start, end }` (required), `filter?: { attendee?, query? }`, `expand_recurring?` (default `true`), `limit?`, `cursor?` | `{ items: Event[], next_cursor }` |
| `event_update` | `id`, `if_version?`, `patch`, `scope?` (`this`/`following`/`all` for recurring) | `Event` |
| `event_respond` | `id`, `attendee_email`, `status` (`accepted`/`declined`/`tentative`) | `Event` |
| `event_delete` | `id`, `scope?`, `hard?` | `{ deleted: true }` |

Ops are prefixed `event_` rather than `calendar_` because events are the entity; add `calendar_list` later if you support multiple calendars.

## Docs

A doc is metadata plus a `body` FileRef; changing content means uploading a new file and pointing the doc at it, which gives version history for free.

| Operation | Parameters | Returns |
| --- | --- | --- |
| `doc_create` | `title`, `body_file_id`, `folder?`, `tags?[]` | `Doc` |
| `doc_get` | `id`, `version?` | `Doc` (with `body` FileRef) |
| `doc_list` | `filter?: { folder?, tag?, query? }`, `limit?`, `cursor?` | `{ items: Doc[], next_cursor }` |
| `doc_update` | `id`, `if_version?`, `patch` (`title`, `body_file_id`, `folder`, `tags`) | `Doc` |
| `doc_versions` | `id`, `limit?`, `cursor?` | `{ items: { version, body: FileRef, updated_at }[] }` |
| `doc_delete` | `id`, `hard?` | `{ deleted: true }` |

Typical flow: `file_upload` → `doc_create { body_file_id }` → `file_get` to read the body.

## Email

Messages carry their body and attachments as FileRefs; drafts are just messages with `status: "draft"` until `email_send` moves them to `sent`.

| Operation | Parameters | Returns |
| --- | --- | --- |
| `email_draft` | `to[]`, `cc?[]`, `bcc?[]`, `subject`, `body_file_id`, `attachment_file_ids?[]`, `in_reply_to?` (message id) | `Message` (`status: draft`) |
| `email_send` | `id` (a draft) **or** the same fields as `email_draft` to send in one step | `Message` (`status: sent`) |
| `email_get` | `id` | `Message` |
| `email_list` | `filter?: { folder? (inbox/sent/drafts/archive/trash), from?, unread?, thread_id?, query?, after?, before? }`, `limit?`, `cursor?` | `{ items: Message[], next_cursor }` |
| `email_update` | `id`, `if_version?`, `patch` (`read`, `folder`, `labels`; drafts may also change content fields) | `Message` |
| `email_delete` | `id`, `hard?` (default moves to trash) | `{ deleted: true }` |

Addresses are `{ email, name?, contact_id? }`. `thread_id` is assigned by the service from `in_reply_to`.

## Entity schemas

One example of each entity as it comes back from a `*_get`; these double as fixtures and can be turned into JSON Schema directly.

```json
{
  "Todo": {
    "id": "todo_8f2k", "title": "Buy milk", "notes": null,
    "done": false, "completed_at": null, "due": "2026-11-10",
    "priority": "normal", "tags": ["errands"], "list_id": null,
    "created_at": "2026-11-09T14:52:00Z", "updated_at": "2026-11-09T14:52:00Z", "version": 1
  },
  "Contact": {
    "id": "con_2m7a", "name": { "given": "Ada", "family": "Lovelace" },
    "emails": [{ "address": "ada@example.com", "label": "work" }],
    "phones": [{ "number": "+1-707-555-0100", "label": "mobile" }],
    "company": "Analytical Engines", "notes": null, "tags": [],
    "created_at": "2026-11-09T14:52:00Z", "updated_at": "2026-11-09T14:52:00Z", "version": 1
  },
  "Event": {
    "id": "evt_5p1x", "title": "Standup",
    "start": "2026-11-10T17:00:00Z", "end": "2026-11-10T17:15:00Z",
    "all_day": false, "timezone": "America/Los_Angeles", "location": null,
    "description": null,
    "attendees": [{ "email": "ada@example.com", "contact_id": "con_2m7a", "status": "accepted" }],
    "recurrence": "FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR",
    "reminders": [{ "minutes_before": 10 }],
    "created_at": "2026-11-09T14:52:00Z", "updated_at": "2026-11-09T14:52:00Z", "version": 1
  },
  "Doc": {
    "id": "doc_9r4t", "title": "Design notes", "folder": "/projects", "tags": [],
    "body": { "file_id": "file_3k9q", "name": "body.md", "content_type": "text/markdown", "size": 1824, "sha256": "9f86d081..." },
    "created_at": "2026-11-09T14:52:00Z", "updated_at": "2026-11-09T14:52:00Z", "version": 1
  },
  "Message": {
    "id": "msg_7h3c", "thread_id": "thr_1a2b", "status": "sent", "folder": "sent",
    "from": { "email": "me@example.com", "name": "Me" },
    "to": [{ "email": "ada@example.com", "name": "Ada Lovelace", "contact_id": "con_2m7a" }],
    "cc": [], "bcc": [], "subject": "Notes from today",
    "body": { "file_id": "file_6d8e", "name": "body.html", "content_type": "text/html", "size": 3210, "sha256": "2c26b46b..." },
    "attachments": [{ "file_id": "file_0z5y", "name": "slides.pdf", "content_type": "application/pdf", "size": 482113, "sha256": "fcde2b2e..." }],
    "in_reply_to": null, "read": true, "labels": [], "sent_at": "2026-11-09T15:10:00Z",
    "created_at": "2026-11-09T15:05:00Z", "updated_at": "2026-11-09T15:10:00Z", "version": 2
  }
}
```
