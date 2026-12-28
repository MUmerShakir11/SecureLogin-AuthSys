"""JSON File Handling service for persistent storage (no database).

OOP Concepts Used:
- Encapsulation: Internal file paths (_users_file, _logs_file) and low-level I/O helpers (_read_json_list, _write_json_list) are hidden behind clean public methods.
- Single Responsibility / File Handling: All JSON reading, writing, and auto-creation logic lives inside StorageService.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"


class StorageService:
    """Encapsulates safe JSON file read/write operations."""

    def __init__(self, storage_dir: Path | str | None = None) -> None:
        self._storage_dir = Path(storage_dir) if storage_dir else DEFAULT_STORAGE_DIR
        self._storage_dir.mkdir(parents=True, exist_ok=True)
        self._users_file = self._storage_dir / "users.json"
        self._logs_file = self._storage_dir / "auth_logs.json"
        self._ensure_file(self._users_file)
        self._ensure_file(self._logs_file)

    @staticmethod
    def _ensure_file(path: Path) -> None:
        if not path.exists():
            path.write_text("[]\n", encoding="utf-8")

    @staticmethod
    def _read_json_list(path: Path) -> list[dict[str, Any]]:
        try:
            content = path.read_text(encoding="utf-8").strip()
            if not content:
                return []
            data = json.loads(content)
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    @staticmethod
    def _write_json_list(path: Path, data: list[dict[str, Any]]) -> None:
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def load_users(self) -> list[dict[str, Any]]:
        return self._read_json_list(self._users_file)

    def save_users(self, users: list[dict[str, Any]]) -> None:
        self._write_json_list(self._users_file, users)

    def load_logs(self) -> list[dict[str, Any]]:
        return self._read_json_list(self._logs_file)

    def append_log(self, entry: dict[str, Any]) -> None:
        logs = self.load_logs()
        logs.append(entry)
        self._write_json_list(self._logs_file, logs)
