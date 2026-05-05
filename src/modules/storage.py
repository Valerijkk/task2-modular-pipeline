"""Базовый модуль: регистрирует DataStore и эндпоинты добавления/чтения."""
from __future__ import annotations

from typing import List

from fastapi import FastAPI

from app.container import Container
from app.services import DataStore


class StorageModule:
    name = "storage"
    depends_on: List[str] = []

    def register(self, container: Container) -> None:
        container.register_instance(DataStore, DataStore())

    def initialize(self, container: Container) -> None:
        app = container.resolve(FastAPI)
        store = container.resolve(DataStore)

        @app.post("/items")
        def add_item(item: dict) -> dict:
            store.add(item)
            return {"ok": True, "count": len(store.all())}

        @app.get("/items")
        def list_items() -> dict:
            return {"items": store.all()}
