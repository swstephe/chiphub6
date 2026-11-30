# chiphub: a microservice architecture example

A small "office" web app (contacts, docs, events, messages, todos) that shows one way to
structure microservices in Python: an HTTP backend that does no domain work itself, and one
worker per service that receives its jobs over a Redis queue.

> **The services are deliberately silly.** Each one only reads and writes a few database rows.
> In a real application each microservice would wrap some unrelated external code (a library,
> a tool, a model) and expose it through the same three things used here: **schemas**, a
> **contract** and **tasks**. What the example is meant to show is the plumbing around them.

- [Architecture](#architecture)
- [Repository map](#repository-map)
- [Running it](#running-it)
- [Tests](#tests)
- [Maintainer guide](#maintainer-guide): [change a model](#change-a-model),
  [add or change a task](#add-or-change-a-task), [add or change a route](#add-or-change-a-route),
  [add a service](#add-a-service)
- [Python file reference](#python-file-reference)
- [Limits of the example](#limits-of-the-example)

## Architecture

```text
  browser (React)
     │  HTTP  /api/...                    ▲  websocket  /ws/task-updates
     ▼                                    │
  backend (Django, Ninja, Channels)       │
     │  contract: enqueue a task          │  status events (Redis pub/sub)
     ▼                                    │
  Redis: one RQ queue per service ────────┤
     │                                    │
     ▼                                    │
  ms-contact   ms-doc   ms-event   ms-message   ms-todo      (RQ workers)
     │
     ▼
  shared resources: PostgreSQL, SeaweedFS object store
```

| Piece | Where | What it does |
|---|---|---|
| Frontend | [`frontend/`](frontend/) | React UI. Talks to the backend only. |
| Backend | [`backend/`](backend/) | HTTP API, websocket, admin. Validates requests, stores uploads, calls contracts. |
| Contracts | [`shared/shared/contracts/`](shared/shared/contracts/) | One function per task. Enqueues the task by name and returns the job. |
| Schemas | [`shared/shared/schemas/`](shared/shared/schemas/) | Pydantic classes: the only data that crosses the API or a queue. |
| Tasks | `ms-<service>/ms_<service>/tasks.py` | The service's code. Runs in that service's worker. |
| Models | `shared/shared/<service>/models.py` | Database tables, one Django app per service. |

### The rules

1. **The backend never imports worker code.** No `ms_*` import and no model query appears in a
   route. A route reaches a service only through its contract.
2. **A contract enqueues by name.** `service("doc")` returns a `call` that puts
   `ms_doc.tasks.<function>` on the `doc` queue, so the caller needs none of the worker's
   dependencies installed.
3. **Only schemas cross a queue.** Arguments and results are schema objects or plain values,
   never model instances or request objects. Both sides import them from `shared`.
4. **A task has access to RQ queues and shared resources only**: the database, the object
   store, a file system. It knows nothing about HTTP. A task that needs another service calls
   that service's contract, exactly as the backend does; it does not import another worker.
5. **`shared` is the only code both sides import.** Each worker image contains its own package
   and `shared`, nothing else, so every service keeps its own dependencies.

### Life of a request

`POST /api/contact/` with `{"name": "Ada", "email": "ada@example.com"}`:

1. [`backend/api/routers/contact.py`](backend/api/routers/contact.py): Ninja validates the body
   into a `ContactCreateSchema` and the route runs `wait_for(contact.contact_create(body))`.
2. [`shared/shared/contracts/contact.py`](shared/shared/contracts/contact.py): `contact_create`
   enqueues `ms_contact.tasks.contact_create` on the `contact` queue and returns the job.
3. [`shared/shared/task.py`](shared/shared/task.py): `enqueue` publishes a "queued" status event
   and attaches callbacks that publish the outcome.
4. [`ms-contact/ms_contact/tasks.py`](ms-contact/ms_contact/tasks.py): the `ms-contact` worker
   runs the task, which writes the row and returns a `ContactSchema`.
5. [`shared/shared/contracts/base.py`](shared/shared/contracts/base.py): `wait_for` returns the
   task's result to the route, which answers with it as JSON (camelCase keys).

### Background jobs and status events

A route does not have to wait. `POST /api/message/{id}/send/` enqueues the task and returns the
job id at once. The outcome reaches the browser as a status event on the websocket
`/ws/task-updates`, or can be polled at `GET /api/task/{job_id}`.

```json
{"task_id": "…", "status": "success", "updated_at": "…", "message": "ms_message.tasks.message_send completed",
 "progress": 100.0, "queue": "message", "task": "ms_message.tasks.message_send"}
```

`status` is one of `queued`, `running`, `success`, `failure`, `stopped`. Every job enqueued
through a contract publishes these events unless the contract passes `notify=False`. A task
reports progress by calling `broadcast_task_status(message=..., progress=...)`.

### Errors

| Situation | HTTP answer |
|---|---|
| Request does not match the schema | 422, from Ninja; the task is never enqueued |
| Task raised an exception or was stopped | 502 with the last line of the worker's traceback (`TaskError`) |
| Task still running after 60 s | 504 naming the job id, which can then be polled (`TaskTimeout`) |

### Files

Uploads are stored by the backend ([`backend/api/files.py`](backend/api/files.py)) under
`<doc|message>/<random id>/<file name>` and only the path is passed to the task. Both sides get
the store from `shared.dependencies.get_store()`, which returns the adapter named by
`STORE_ADAPTER`; [`shared/shared/interfaces.py`](shared/shared/interfaces.py) defines what an
adapter must offer.

## Repository map

| Path | Contents |
|---|---|
| [`docker-compose.yml`](docker-compose.yml) | The whole stack: postgres, redis, seaweedfs, backend, frontend, five workers. |
| [`docker/worker.Dockerfile`](docker/worker.Dockerfile) | One image definition for every worker, selected by the `SERVICE` build argument. |
| [`docker/postgres/init/`](docker/postgres/init/) | Database initialisation (creates the `chiphub` schema). |
| [`backend/`](backend/) | Django project. [`Dockerfile`](backend/Dockerfile), [`entrypoint.sh`](backend/entrypoint.sh) (migrate, create bucket, start server), [`pyproject.toml`](backend/pyproject.toml). |
| [`backend/backend/`](backend/backend/) | Project configuration: settings, URLs, ASGI, the API object. |
| [`backend/api/`](backend/api/) | The app: [`routers/`](backend/api/routers/), upload storage, websocket consumer, admin. |
| [`backend/tests/`](backend/tests/) | [`unit/`](backend/tests/unit/) and [`integration/`](backend/tests/integration/) tests. |
| [`shared/`](shared/) | The `shared` package, installed into the backend and every worker. |
| [`shared/shared/settings.py`](shared/shared/settings.py) | Settings common to all: database, Redis, queues, the `SERVICES` list, object store. |
| [`shared/shared/contracts/`](shared/shared/contracts/) | Contracts, plus `service()` and `wait_for()` in [`base.py`](shared/shared/contracts/base.py). |
| [`shared/shared/schemas/`](shared/shared/schemas/) | Schemas, on the common base in [`base.py`](shared/shared/schemas/base.py). |
| `shared/shared/<service>/` | Models and migrations: [`contact`](shared/shared/contact/), [`doc`](shared/shared/doc/), [`event`](shared/shared/event/), [`message`](shared/shared/message/), [`todo`](shared/shared/todo/). |
| [`shared/shared/task.py`](shared/shared/task.py) | Enqueueing and status events. |
| [`shared/shared/adapters/`](shared/shared/adapters/) | Implementations of shared resources (the SeaweedFS store). |
| `ms-<service>/` | A worker: [`ms-contact`](ms-contact/), [`ms-doc`](ms-doc/), [`ms-event`](ms-event/), [`ms-message`](ms-message/), [`ms-todo`](ms-todo/). Each has its own `pyproject.toml`, lock file and `ms_<service>/tasks.py`. |
| [`frontend/`](frontend/) | React, Vite, TypeScript. See [`frontend/README.md`](frontend/README.md). |

## Running it

Requirements: Docker with Compose. For the tests, [uv](https://docs.astral.sh/uv/); for frontend
work outside Docker, Node 22.

1. Create `.env` in the repository root (it is git-ignored):

   ```ini
   DB_HOST=postgres
   DB_PORT=5432
   DB_NAME=chiphub
   DB_USERNAME=chiphub
   DB_PASSWORD=change-me
   DJANGO_DEBUG=1
   DJANGO_SECRET_KEY=change-me
   REDIS_HOST=redis
   REDIS_PORT=6379
   REDIS_DB=0
   ```

   `DB_HOST_PORT` and `REDIS_HOST_PORT` may be added to publish postgres and redis on different
   host ports. Keep `DB_NAME=chiphub`: the init script names that database.

2. Start everything:

   ```bash
   docker compose up --build
   ```

   The backend migrates the database and creates the storage bucket when it starts.

| URL | What |
|---|---|
| http://localhost:5173 | The app |
| http://localhost:8000/api/docs | Interactive API documentation, generated from the routes |
| http://localhost:8000/admin/ | Django admin, listing every model |
| http://localhost:8000/django-rq/ | Queues, workers and jobs |
| http://localhost:8888 | SeaweedFS file browser |

The admin and the queue pages need a login:
`docker compose exec backend python manage.py createsuperuser`.

Source directories are mounted into the containers. The backend reloads when `backend/` or
`shared/` changes, each worker restarts when its own directory or `shared/` changes, and the
frontend hot-reloads. A change of dependencies needs a rebuild of that image.

## Tests

```bash
cd backend
uv run pytest
```

No containers are needed: the tests use an in-memory SQLite database, an in-memory Redis
(fakeredis) and an in-memory S3 (moto) in place of SeaweedFS, and RQ runs each job in the test
process ([`backend/tests/settings.py`](backend/tests/settings.py),
[`backend/tests/conftest.py`](backend/tests/conftest.py)).

- [`backend/tests/unit/`](backend/tests/unit/): one piece at a time, with the worker replaced
  by a stub.
- [`backend/tests/integration/`](backend/tests/integration/): a request through the route, the
  contract and the real task.

Frontend checks: `cd frontend && npm ci && npm run lint && npm run format:check && npm test && npm run build`.

Python lint and format: `uv run ruff check` and `uv run ruff format` inside any of the Python
projects. Ruff is a dev dependency of every project and reads the shared [`ruff.toml`](ruff.toml).

## Maintainer guide

A service is four files with the same name in four places. For `doc`:

| What | File |
|---|---|
| Models | [`shared/shared/doc/models.py`](shared/shared/doc/models.py) |
| Schemas | [`shared/shared/schemas/doc.py`](shared/shared/schemas/doc.py) |
| Contract | [`shared/shared/contracts/doc.py`](shared/shared/contracts/doc.py) |
| Tasks | [`ms-doc/ms_doc/tasks.py`](ms-doc/ms_doc/tasks.py) |

and the backend adds the routes in [`backend/api/routers/doc.py`](backend/api/routers/doc.py).
Functions keep one name through all the layers: the route `doc_create` calls the contract
`doc_create`, which enqueues the task `doc_create`.

### Change a model

1. Edit `shared/shared/<service>/models.py`.
2. Create the migration. This needs no containers and writes into
   `shared/shared/<service>/migrations/`:

   ```bash
   cd backend
   uv run python manage.py makemigrations <service> --settings=tests.settings
   ```

3. Apply it: restart the backend (`docker compose restart backend`), which migrates on start,
   or run `docker compose exec backend python manage.py migrate`.
4. Add the field to the schemas in `shared/shared/schemas/<service>.py`: to the response schema
   so that it is returned, and to the create/update schemas so that it is accepted. Schemas
   reject unknown fields, so a client cannot send the field before the schema has it.
5. Check the tasks. Those that copy the schema onto the model (`**body.model_dump()`) need no
   change; those that assign fields one by one do.
6. Add a test, and mirror the field in `frontend/src/store/schemas/<service>.ts`.

A model may refer to another service's model (events and messages refer to contacts), because
all services share one database and all models live in `shared`.

### Add or change a task

Example: count the words in a doc's file. The task uses both shared resources, the database and
the object store.

1. The task, in [`ms-doc/ms_doc/tasks.py`](ms-doc/ms_doc/tasks.py):

   ```python
   from shared.dependencies import get_store


   def doc_word_count(id: int) -> int:
       """Count the words in a doc's file."""
       doc = DocModel.objects.get(pk=id)
       return len(get_store().get_str(doc.path).split())
   ```

2. Its contract, in [`shared/shared/contracts/doc.py`](shared/shared/contracts/doc.py):

   ```python
   def doc_word_count(id: int) -> Job:
       """Count the words in a doc's file. Job result: ``int``."""
       return call("doc_word_count", id)
   ```

3. A route, if it is to be reachable over HTTP: see [the next section](#add-or-change-a-route).

Conventions for tasks:

- Take and return schemas or plain values. A task that takes a schema is decorated with
  `@validate_call`, which checks the arguments when they arrive.
- Wrap writes in `@transaction.atomic`.
- To fail, raise. The caller gets a `TaskError` carrying the last line of the traceback.
- When a signature changes, change the task, the contract and its callers together; the
  contract passes its arguments on positionally.
- For work that takes long, report progress, and let the route return without waiting:

  ```python
  from shared.task import broadcast_task_status


  def doc_word_counts() -> dict[str, int]:
      """Count the words in every doc's file, reporting progress."""
      docs = list(DocModel.objects.all())
      counts = {}
      for done, doc in enumerate(docs, start=1):
          counts[doc.title] = len(get_store().get_str(doc.path).split())
          broadcast_task_status(message=f"Counted {doc.title}", progress=100 * done / len(docs))
      return counts
  ```

- A contract whose result the caller always waits for can pass `notify=False` to keep its
  status events off the websocket: `call("doc_word_count", id, notify=False)`.

The worker restarts by itself when the file is saved. A new dependency goes into that worker's
`pyproject.toml` only: run `uv lock` in its directory and rebuild its image
(`docker compose up --build ms-doc`).

### Add or change a route

Routes live in `backend/api/routers/<service>.py`. A route that waits for the result:

```python
@router.get("/{int:id}/words/", response=int)
def doc_word_count(request, id: int):
    """Return the number of words in a doc's file."""
    return wait_for(doc.doc_word_count(id))
```

A route that starts the job and returns its id, for the client to follow on the websocket:

```python
@router.post("/words/", response=str)
def doc_word_counts(request):
    """Start counting every doc in the background and return the job id."""
    return doc.doc_word_counts().id
```

Conventions for routes:

- A route validates, calls the contract and returns. It contains no domain logic and no
  database access.
- Declare the response: `response=DocSchema`, or `response={204: None}` for a delete.
- Take the request body as a schema argument and a search as `Query[SearchSchema]`.
- A route that accepts an upload takes `file: File[UploadedFile]` and stores it with
  `with stored("doc", file) as path:`, which removes the file again if the task fails. Such a
  route must be called with a multipart request: the JSON in a field named `body` and the file
  in a field named `file`. This holds even when the file is optional.
- The docstring becomes the description shown at `/api/docs`.
- Test it in `backend/tests/integration/test_<service>.py`:

  ```python
  def test_word_count(api):
      doc = create(api, file=("design.md", b"# Design notes"))

      response = api.get(f"/doc/{doc['id']}/words/")

      assert response.json() == 3
  ```

On the frontend, the matching types are in `frontend/src/store/schemas/<service>.ts`, the
requests in `frontend/src/store/api/<service>.ts` and the screen in
`frontend/src/components/tabs/`.

### Add a service

For a service called `sim`:

1. **Register it.** Add `"sim"` to `SERVICES` in
   [`shared/shared/settings.py`](shared/shared/settings.py). This creates the `sim` queue,
   installs the Django app `shared.sim` and registers its models with the admin.
2. **Models.** Create `shared/shared/sim/` with `__init__.py`, `models.py` and
   `migrations/__init__.py`, then [create the migration](#change-a-model). The package must
   exist even for a service without tables.
3. **Schemas.** Create `shared/shared/schemas/sim.py` with classes derived from `Contract`.
4. **Contract.** Create `shared/shared/contracts/sim.py`, starting with `call = service("sim")`.
5. **Worker.** Copy [`ms-contact/`](ms-contact/) to `ms-sim/`, rename the package to `ms_sim`,
   change the names in `pyproject.toml`, add the service's own dependencies there, and run
   `uv lock` in `ms-sim/`. Write the tasks in `ms-sim/ms_sim/tasks.py`.
6. **Container.** Copy one of the `ms-*` blocks in [`docker-compose.yml`](docker-compose.yml)
   and change the service name throughout it.
7. **Routes.** Create `backend/api/routers/sim.py` and mount it in
   [`backend/backend/api.py`](backend/backend/api.py) with `api.add_router("/sim", sim_router)`.
8. **Tests.** Add `"../ms-sim"` to `pythonpath` in
   [`backend/pyproject.toml`](backend/pyproject.toml) so the tests can run the tasks, and add
   `backend/tests/integration/test_sim.py`. If the worker's dependencies are too heavy to
   install for the backend's tests, replace the contract with a stub instead, as
   [`backend/tests/unit/test_routes.py`](backend/tests/unit/test_routes.py) does.
   `test_admin.py` expects every service to have at least one model.
9. **Frontend**, if the service has a screen: schemas, API store and a tab, as above.

The external code a real service wraps belongs in step 5 and nowhere else: it is imported by
`ms_sim` only, installed in the `ms-sim` image only, and the rest of the system sees it as the
schemas and contract of steps 3 and 4.

## Python file reference

Every module, class and function has a short docstring; this is the index. Test functions are
documented by their names. Migrations are generated and not listed.

### `shared`

| File | Purpose |
|---|---|
| [`settings.py`](shared/shared/settings.py) | Django settings used by the workers and extended by the backend. |
| [`task.py`](shared/shared/task.py) | `enqueue`, the status event format, `broadcast_task_status` and the RQ callbacks. |
| [`dependencies.py`](shared/shared/dependencies.py) | `get_store()`: the configured object store. |
| [`interfaces.py`](shared/shared/interfaces.py) | `Store`: what an object store adapter offers. |
| [`adapters/store/seaweed.py`](shared/shared/adapters/store/seaweed.py) | `SeaweedAdapter` and `ensure_bucket`, over the S3 API of SeaweedFS. |
| [`contracts/base.py`](shared/shared/contracts/base.py) | `service()` builds a service's `call`; `wait_for()` blocks for a job's result. |
| [`contracts/errors.py`](shared/shared/contracts/errors.py) | `TaskError` (502) and `TaskTimeout` (504). |
| [`contracts/contact.py`](shared/shared/contracts/contact.py), [`doc.py`](shared/shared/contracts/doc.py), [`event.py`](shared/shared/contracts/event.py), [`message.py`](shared/shared/contracts/message.py), [`todo.py`](shared/shared/contracts/todo.py) | The contract of each service. |
| [`schemas/base.py`](shared/shared/schemas/base.py) | `Contract`: base schema (camelCase JSON, unknown fields rejected, built from model instances). |
| [`schemas/contact.py`](shared/shared/schemas/contact.py), [`doc.py`](shared/shared/schemas/doc.py), [`event.py`](shared/shared/schemas/event.py), [`message.py`](shared/shared/schemas/message.py), [`todo.py`](shared/shared/schemas/todo.py) | The schemas of each service: stored, create, search, update. |
| [`contact/models.py`](shared/shared/contact/models.py) | `ContactModel`. |
| [`doc/models.py`](shared/shared/doc/models.py) | `DocModel`. |
| [`event/models.py`](shared/shared/event/models.py) | `EventModel`, `EventAttendeeModel`. |
| [`message/models.py`](shared/shared/message/models.py) | `MessageModel`, `MessageRecipientModel`. |
| [`todo/models.py`](shared/shared/todo/models.py) | `ItemModel`. |

### Workers

| File | Tasks |
|---|---|
| [`ms-contact/ms_contact/tasks.py`](ms-contact/ms_contact/tasks.py) | `contact_create`, `contact_get`, `contact_list`, `contact_update`, `contact_delete` |
| [`ms-doc/ms_doc/tasks.py`](ms-doc/ms_doc/tasks.py) | `doc_create`, `doc_get`, `doc_list`, `doc_update`, `doc_delete` |
| [`ms-event/ms_event/tasks.py`](ms-event/ms_event/tasks.py) | `event_create`, `event_get`, `event_list`, `event_respond`, `event_update`, `event_delete` |
| [`ms-message/ms_message/tasks.py`](ms-message/ms_message/tasks.py) | `message_create`, `message_get`, `message_list`, `message_send`, `message_update`, `message_delete` |
| [`ms-todo/ms_todo/tasks.py`](ms-todo/ms_todo/tasks.py) | `todo_create`, `todo_get`, `todo_list`, `todo_update`, `todo_complete`, `todo_delete` |

A worker has no `manage.py`. Its container runs `python -m django rqworker <service>` with
`DJANGO_SETTINGS_MODULE=shared.settings`.

### `backend`

| File | Purpose |
|---|---|
| [`manage.py`](backend/manage.py) | Django command line. |
| [`backend/settings.py`](backend/backend/settings.py) | Backend settings, on top of `shared.settings`. |
| [`backend/urls.py`](backend/backend/urls.py) | URL roots: `/admin/`, `/django-rq/`, `/api/`. |
| [`backend/asgi.py`](backend/backend/asgi.py) | ASGI application: HTTP and the websocket. |
| [`backend/api.py`](backend/backend/api.py) | The `NinjaAPI` object: mounts the routers, maps `TaskError` to an HTTP answer. |
| [`api/routers/api.py`](backend/api/routers/api.py) | `GET /api/hello/` and `GET /api/task/{job_id}`. |
| [`api/routers/contact.py`](backend/api/routers/contact.py), [`doc.py`](backend/api/routers/doc.py), [`event.py`](backend/api/routers/event.py), [`message.py`](backend/api/routers/message.py), [`todo.py`](backend/api/routers/todo.py) | The routes of each service. |
| [`api/files.py`](backend/api/files.py) | `stored()`: save an upload, remove it again if the task fails. |
| [`api/tasks.py`](backend/api/tasks.py) | `TaskStatusConsumer`: the websocket that forwards status events. |
| [`api/routing.py`](backend/api/routing.py) | Websocket URL routes. |
| [`api/schemas.py`](backend/api/schemas.py) | `TaskStatus`: the answer of the job status route. |
| [`api/admin.py`](backend/api/admin.py) | Registers every service's models with the admin. |

### Tests

| File | Covers |
|---|---|
| [`tests/settings.py`](backend/tests/settings.py) | Settings that replace every external service. |
| [`tests/conftest.py`](backend/tests/conftest.py) | Fixtures: `fake_redis`, `task_events`, `stored_files`, `api`. |
| [`unit/test_routes.py`](backend/tests/unit/test_routes.py) | What a route does with the request and with each worker outcome. |
| [`unit/test_wait_for.py`](backend/tests/unit/test_wait_for.py) | `wait_for`. |
| [`unit/test_task_broadcast.py`](backend/tests/unit/test_task_broadcast.py) | `enqueue`, the callbacks, `broadcast_task_status`. |
| [`unit/test_files.py`](backend/tests/unit/test_files.py) | `stored`. |
| [`integration/test_contact.py`](backend/tests/integration/test_contact.py), [`test_doc.py`](backend/tests/integration/test_doc.py), [`test_event.py`](backend/tests/integration/test_event.py), [`test_message.py`](backend/tests/integration/test_message.py), [`test_todo.py`](backend/tests/integration/test_todo.py) | Each service's API end to end. |
| [`integration/test_task_status.py`](backend/tests/integration/test_task_status.py) | The health check and job status routes. |
| [`integration/test_websocket.py`](backend/tests/integration/test_websocket.py) | Status events reaching a websocket client. |
| [`integration/test_admin.py`](backend/tests/integration/test_admin.py) | Admin registration and login. |

## Limits of the example

- The API and the websocket have no authentication, and CORS is open while `DJANGO_DEBUG` is on.
- The containers run development servers with auto-reload; none of this is a production setup.
- A route that waits holds its request open until the task ends, for up to 60 seconds.
- `message_send` marks a message as sent and delivers nothing.
- The file content routes assume text files.
- The frontend's websocket does not reconnect, and its API address is fixed in
  [`frontend/src/config.ts`](frontend/src/config.ts).
