import importlib
import os

from chiphub_shared.interfaces import (
    Store,
)

STORE_ADAPTER = os.environ.get("STORE_ADAPTER", "chiphub_shared.adapters.seaweed.SeaweedAdapter")


def load_adapter(adapter_path: str) -> type:
    try:
        module_path, class_name = adapter_path.rsplit(".", 1)
        module = importlib.import_module(module_path)
        return getattr(module, class_name)
    except (ImportError, ValueError):
        raise ValueError(f"Invalid adapter path: {adapter_path}")


def get_store() -> Store:
    adapter_class = load_adapter(STORE_ADAPTER)
    return adapter_class()
