# chiphub frontend

The React UI of the example described in the [repository README](../README.md). It talks to the
backend only: HTTP for data, one websocket for task status events.

Built with React, TypeScript, Vite, MUI, Tailwind and nanostores.

```bash
npm ci
npm run dev      # http://localhost:5173, expects the backend on http://localhost:8000
npm run lint
npm run format   # Prettier; npm run format:check only reports
npm test         # unit tests (Vitest, jsdom); npm run test:watch to rerun on change
npm run build
```

Under `docker compose` the same dev server runs in the `frontend` container, and
[`scripts/entrypoint.sh`](scripts/entrypoint.sh) reinstalls the packages when `package-lock.json`
has changed.

## Layout

| Path                                                                                             | Contents                                                                                                                                   |
| ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| [`src/main.tsx`](src/main.tsx)                                                                   | Entry point: theme, CSS layers, opens the task websocket.                                                                                  |
| [`src/App.tsx`](src/App.tsx)                                                                     | The tab bar and the active tab.                                                                                                            |
| [`src/config.ts`](src/config.ts)                                                                 | Backend addresses.                                                                                                                         |
| [`src/components/tabs/`](src/components/tabs/)                                                   | One screen per service: contacts, docs, events, messages, todos.                                                                           |
| [`src/components/`](src/components/)                                                             | Shared pieces: search box, markdown editor, contact picker, confirm dialog, list states, task snackbar.                                    |
| [`src/store/schemas/`](src/store/schemas/)                                                       | TypeScript types mirroring `shared/shared/schemas/` (camelCase, as the API sends them).                                                    |
| [`src/store/api/`](src/store/api/)                                                               | Per service: the list store, its search text and the create/update/delete requests.                                                        |
| [`src/store/client.ts`](src/store/client.ts)                                                     | `apiFetch`, the list and mutation store factories, multipart bodies for uploads.                                                           |
| [`src/store/tasks.ts`](src/store/tasks.ts), [`src/store/taskSocket.ts`](src/store/taskSocket.ts) | Task status events received over the websocket.                                                                                            |
| [`src/lib/`](src/lib/)                                                                           | Hooks (list loading, file content, autosave) and date helpers.                                                                             |
| `src/**/*.test.ts(x)`                                                                            | Unit tests, next to the code they test.                                                                                                    |
| [`src/test/`](src/test/)                                                                         | Test helpers: a fake backend over `fetch`, fixtures, and stand-ins for the calendar and markdown editor, which need a real browser layout. |

## When the backend changes

A new or changed field goes into `src/store/schemas/<service>.ts`; a new route gets a request
in `src/store/api/<service>.ts`; the screen that uses it is in `src/components/tabs/`.
