from typing import Protocol


class Store(Protocol):
    def get(self, path: str, local_path: str):
        ...

    def list_files(self, path: str) -> list[str]:
        ...

    def put(self, local_path: str, path: str):
        ...

    def put_str(self, data: str, path: str):
        ...
