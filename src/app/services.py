"""Общие in-memory службы, которые модули достают через контейнер."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class DataStore:
    """Простое хранилище записей в памяти процесса."""

    items: List[Dict[str, object]] = field(default_factory=list)

    def add(self, item: Dict[str, object]) -> None:
        self.items.append(item)

    def all(self) -> List[Dict[str, object]]:
        # Возвращаем копию, чтобы внешний код не правил внутреннее состояние.
        return list(self.items)


@dataclass
class AuditLog:
    """Простой журнал событий, тоже в памяти."""

    entries: List[str] = field(default_factory=list)

    def write(self, event: str) -> None:
        self.entries.append(event)
