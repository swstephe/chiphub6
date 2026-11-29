from typing import Protocol


class Store(Protocol):
    def delete(self, path: str):
        ...

    def get(self, path: str, local_path: str):
        ...

    def get_bytes(self, path: str) -> bytes:
        ...

    def get_str(self, path: str) -> str:
        ...

    def list_files(self, path: str) -> list[str]:
        ...

    def put(self, local_path: str, path: str):
        ...

    def put_bytes(self, data: bytes, path: str):
        ...

    def put_str(self, data: str, path: str):
        ...
