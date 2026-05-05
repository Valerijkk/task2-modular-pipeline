"""Модуль сводки по содержимому хранилища. Зависит от storage."""
from __future__ import annotations

from typing import List

from fastapi import FastAPI

from app.container import Container
from app.services import DataStore


class ReportModule:
    name = "report"
    depends_on: List[str] = ["storage"]

    def register(self, container: Container) -> None:
        pass

    def initialize(self, container: Container) -> None:
        app = container.resolve(FastAPI)
        store = container.resolve(DataStore)

        @app.get("/report")
        def report() -> dict:
            items = store.all()
            return {
                "total": len(items),
                "with_name": sum(1 for i in items if isinstance(i.get("name"), str)),
            }
