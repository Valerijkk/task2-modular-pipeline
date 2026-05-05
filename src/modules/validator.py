"""Валидатор входящих записей. Зависит от storage (хранение) и audit (логирование)."""
from __future__ import annotations

from typing import List

from fastapi import FastAPI, HTTPException

from app.container import Container
from app.services import AuditLog, DataStore


class ValidatorModule:
    name = "validator"
    depends_on: List[str] = ["storage", "audit"]

    def register(self, container: Container) -> None:
        pass

    def initialize(self, container: Container) -> None:
        app = container.resolve(FastAPI)
        store = container.resolve(DataStore)
        log = container.resolve(AuditLog)

        @app.post("/items/validated")
        def add_validated(item: dict) -> dict:
            if "name" not in item or not isinstance(item["name"], str) or not item["name"].strip():
                log.write(f"validator: отклонено — пустое имя ({item!r})")
                raise HTTPException(
                    status_code=422,
                    detail="Поле 'name' обязательно и не может быть пустым",
                )
            store.add(item)
            log.write(f"validator: принято {item!r}")
            return {"ok": True, "count": len(store.all())}
