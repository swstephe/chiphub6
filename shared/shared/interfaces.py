"""Interfaces of shared resources. The adapters in ``shared.adapters`` implement them."""

from typing import Protocol


class Store(Protocol):
    """An object store: files addressed by path."""

    def delete(self, path: str):
        """Remove the object at ``path``."""
        ...

    def get(self, path: str, local_path: str):
        """Download the object at ``path`` to the local file ``local_path``."""
        ...

    def get_bytes(self, path: str) -> bytes:
        """Return the content of the object at ``path``."""
        ...

    def get_str(self, path: str) -> str:
        """Return the content of the object at ``path`` as text."""
        ...

    def list_files(self, path: str) -> list[str]:
        """Return the names of the files stored under the prefix ``path``."""
        ...

    def put(self, local_path: str, path: str):
        """Upload the local file ``local_path`` to ``path``."""
        ...

    def put_bytes(self, data: bytes, path: str):
        """Store ``data`` at ``path``."""
        ...

    def put_str(self, data: str, path: str):
        """Store the text ``data`` at ``path``."""
        ...
