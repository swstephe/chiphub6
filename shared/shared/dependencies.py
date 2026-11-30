"""Factories for the shared resources chosen in settings (currently the object store)."""

import importlib

from django.conf import settings

from shared.interfaces import Store


def load_adapter(adapter: str) -> type:
    """Import the class at a dotted path like ``shared.adapters.store.seaweed.SeaweedAdapter``."""
    try:
        module_name, class_name = adapter.rsplit(".", 1)
        module = importlib.import_module(module_name)
        return getattr(module, class_name)
    except (ImportError, ValueError) as err:
        raise ValueError(f"Invalid adapter: {adapter}") from err


def get_store() -> Store:
    """Return the object store named by ``settings.STORE_ADAPTER``."""
    adapter_class = load_adapter(settings.STORE_ADAPTER)
    return adapter_class()
