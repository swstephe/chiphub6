from ninja import NinjaAPI

from api.router import router as api_router
from contact.router import router as contact_router
from doc.router import router as doc_router
from event.router import router as event_router
from message.router import router as message_router
from todo.router import router as todo_router

api = NinjaAPI()

api.add_router("/", api_router)
api.add_router("/contact", contact_router)
api.add_router("/doc", doc_router)
api.add_router("/event", event_router)
api.add_router("/message", message_router)
api.add_router("/todo", todo_router)
