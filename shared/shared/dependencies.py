import importlib

from django.conf import settings

from shared.interfaces import Store


def load_adapter(adapter: str) -> type:
    try:
        module_name, class_name = adapter.rsplit(".", 1)
        module = importlib.import_module(module_name)
        return getattr(module, class_name)
    except (ImportError, ValueError):
        raise ValueError(f"Invalid adapter: {adapter}")


def get_store() -> Store:
    adapter_class = load_adapter(settings.STORE_ADAPTER)
    return adapter_class()
