"""Контракт модуля расширения.

Берём Protocol, а не наследование от ABC: модулям не нужно тащить наш
базовый класс, достаточно совпасть по форме (name, depends_on, два метода).

Жизненный цикл состоит из двух фаз:
    register   — модуль кладёт свои службы в DI-контейнер;
    initialize — модуль использует уже зарегистрированные службы (свои и чужие).

Разделение нужно для случая, когда один модуль читает службы другого:
к моменту initialize все register уже отработали — порядок не важен.
"""
from __future__ import annotations

from typing import List, Protocol, runtime_checkable

from .container import Container


@runtime_checkable
class Module(Protocol):
    name: str
    depends_on: List[str]

    def register(self, container: Container) -> None: ...
    def initialize(self, container: Container) -> None: ...
