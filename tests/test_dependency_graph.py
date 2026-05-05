"""Топологическая сортировка модулей: позитивные и негативные сценарии."""
from __future__ import annotations

from typing import List

import pytest

from app.dependency_graph import DependencyResolutionError, order_modules


class _Mod:
    """Заглушка модуля — для этих тестов важен только name + depends_on."""

    def __init__(self, name: str, deps: List[str]) -> None:
        self.name = name
        self.depends_on = deps

    def register(self, container) -> None:  # pragma: no cover
        pass

    def initialize(self, container) -> None:  # pragma: no cover
        pass


def test_порядок_учитывает_зависимости() -> None:
    # b зависит от a, c — от b, ждём строгий порядок a, b, c.
    a, b, c = _Mod("a", []), _Mod("b", ["a"]), _Mod("c", ["b"])
    assert [m.name for m in order_modules([c, b, a])] == ["a", "b", "c"]


def test_независимые_модули_сортируются_по_имени_детерминированно() -> None:
    # Никто ни от кого не зависит — выходит алфавитный порядок.
    x, y = _Mod("y", []), _Mod("x", [])
    assert [m.name for m in order_modules([x, y])] == ["x", "y"]


def test_отсутствующая_зависимость_даёт_понятную_ошибку() -> None:
    a = _Mod("a", ["nonexistent"])
    with pytest.raises(DependencyResolutionError) as err:
        order_modules([a])
    # В сообщении должны быть упомянуты и виновный, и недостающий.
    assert "nonexistent" in str(err.value)
    assert "a" in str(err.value)


def test_цикл_зависимостей_обнаруживается() -> None:
    a = _Mod("a", ["b"])
    b = _Mod("b", ["a"])
    with pytest.raises(DependencyResolutionError) as err:
        order_modules([a, b])
    assert "цикл" in str(err.value).lower()


def test_дубликат_имени_не_допускается() -> None:
    a1, a2 = _Mod("a", []), _Mod("a", [])
    with pytest.raises(DependencyResolutionError):
        order_modules([a1, a2])
