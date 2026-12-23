
from typing import Any


class MemoryStorage:
    def __init__(self):
        self.users: dict[int, dict[str, Any]] = {}
        self.bookmarks: dict[int, list[dict[str, Any]]] = {}
        self.progress: dict[int, dict[str, Any]] = {}

    def get_user(self, user_id: int) -> dict[str, Any]:
        if user_id not in self.users:
            self.users[user_id] = {
                "user_id": user_id,
                "language": "fa",
                "joined_at": None,
            }

        return self.users[user_id]

    def save_bookmark(
        self,
        user_id: int,
        surah: int,
        ayah: int,
    ) -> None:
        self.bookmarks.setdefault(user_id, [])

        item = {
            "surah": surah,
            "ayah": ayah,
        }

        if item not in self.bookmarks[user_id]:
            self.bookmarks[user_id].append(item)

    def get_bookmarks(self, user_id: int) -> list[dict[str, Any]]:
        return self.bookmarks.get(user_id, [])

    def save_progress(
        self,
        user_id: int,
        surah: int,
        ayah: int,
    ) -> None:
        self.progress[user_id] = {
            "surah": surah,
            "ayah": ayah,
        }

    def get_progress(self, user_id: int) -> dict[str, Any] | None:
        return self.progress.get(user_id)


storage = MemoryStorage()
