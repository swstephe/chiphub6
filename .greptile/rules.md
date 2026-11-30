# chiphub review guidelines

## Architecture

The README's "The rules" section is the source of truth. In short:

1. The backend never imports worker code. No `ms_*` import and no model query in a route.
2. A contract enqueues a task by name (`service("doc")` puts `ms_doc.tasks.<function>` on the
   `doc` queue), so the caller does not need the worker's dependencies.
3. Only schemas or plain values cross a queue.
4. A task uses only RQ queues and shared resources and knows nothing about HTTP.
5. `shared` is the only code both sides import.

## Adding or changing things

- A new task needs three pieces kept in step: the schema in `shared/shared/schemas/`, the
  contract function in `shared/shared/contracts/`, and the task in `ms-<service>/ms_<service>/tasks.py`.
  Check that names, argument types and return types match across all three.
- A new route goes in `backend/api/routers/<service>.py`, validates with a schema, and calls the
  contract. Check that it is registered in `backend/api/routing.py` / `backend/backend/api.py`.
- A new service also needs a queue, a worker entry in `docker-compose.yml` and a Django app
  under `shared/shared/<service>/` with migrations.

## Errors

Routes map task failures the same way everywhere: schema mismatch -> 422 (never enqueued),
task exception -> 502 via `TaskError`, still running after 60 s -> 504 via `TaskTimeout`.
Flag routes that swallow these errors or invent a different mapping.

## Files

Uploads are stored by the backend in the object store under `<doc|message>/<random id>/<file name>`
and only that path is passed to a task. Flag file contents or file handles being put on a queue.

## Tests

Backend tests live in `backend/tests/unit` and `backend/tests/integration`; frontend tests sit
beside their components as `*.test.tsx`. New routes, tasks and components should come with tests.
