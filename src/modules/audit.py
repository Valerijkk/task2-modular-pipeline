"""Модуль журнала событий: регистрирует AuditLog и эндпоинт чтения."""
from __future__ import annotations

from typing import List

from fastapi import FastAPI

from app.container import Container
from app.services import AuditLog


class AuditModule:
    name = "audit"
    depends_on: List[str] = []

    def register(self, container: Container) -> None:
        container.register_instance(AuditLog, AuditLog())

    def initialize(self, container: Container) -> None:
        app = container.resolve(FastAPI)
        log = container.resolve(AuditLog)

        @app.get("/audit")
        def audit_entries() -> dict:
            return {"entries": log.entries}
