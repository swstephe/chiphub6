"""The API object: mounts every router under ``/api/`` and turns task errors into HTTP errors."""

from ninja import NinjaAPI

from shared.contracts.errors import TaskError

from api.routers.api import router as api_router
from api.routers.contact import router as contact_router
from api.routers.doc import router as doc_router
from api.routers.event import router as event_router
from api.routers.message import router as message_router
from api.routers.todo import router as todo_router

api = NinjaAPI()

@api.exception_handler(TaskError)
def task_error(request, exc):
    """Answer a failed or timed-out task with its status (502 or 504) and the error text."""
    return api.create_response(request, {"detail": str(exc)}, status=exc.status)


api.add_router("/", api_router)
api.add_router("/contact", contact_router)
api.add_router("/doc", doc_router)
api.add_router("/event", event_router)
api.add_router("/message", message_router)
api.add_router("/todo", todo_router)
