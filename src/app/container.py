"""DI-контейнер на два жизненных цикла.

Singleton — один объект на весь процесс, лениво создаётся при первом resolve.
Transient — каждый resolve строит новый объект.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Dict, Type, TypeVar

T = TypeVar("T")


class LifeCycle(str, Enum):
    SINGLETON = "singleton"
    TRANSIENT = "transient"


class DependencyError(Exception):
    pass


@dataclass
class _Registration:
    factory: Callable[["Container"], Any]
    lifecycle: LifeCycle


class Container:
    def __init__(self) -> None:
        self._registry: Dict[Type[Any], _Registration] = {}
        self._singletons: Dict[Type[Any], Any] = {}

    def register_singleton(self, key: Type[T], factory: Callable[["Container"], T]) -> None:
        self._registry[key] = _Registration(factory, LifeCycle.SINGLETON)

    def register_transient(self, key: Type[T], factory: Callable[["Container"], T]) -> None:
        self._registry[key] = _Registration(factory, LifeCycle.TRANSIENT)

    def register_instance(self, key: Type[T], instance: T) -> None:
        # Когда объект уже готов — кладём как singleton сразу в кэш.
        self._registry[key] = _Registration(lambda _c: instance, LifeCycle.SINGLETON)
        self._singletons[key] = instance

    def resolve(self, key: Type[T]) -> T:
        reg = self._registry.get(key)
        if reg is None:
            raise DependencyError(f"Зависимость не зарегистрирована: {key.__name__}")
        if reg.lifecycle is LifeCycle.SINGLETON:
            cached = self._singletons.get(key)
            if cached is None:
                cached = reg.factory(self)
                self._singletons[key] = cached
            return cached
        return reg.factory(self)

    def has(self, key: Type[Any]) -> bool:
        return key in self._registry
