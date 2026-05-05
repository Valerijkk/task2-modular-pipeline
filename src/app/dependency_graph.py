"""Топологическая сортировка модулей по их зависимостям.

Используется алгоритм Кана — он сам по себе ловит цикл (после прохода
остаются вершины с indegree > 0) и не требует рекурсии.

Соседей сортируем по имени: при равных правах (никто ни от кого не
зависит) порядок должен быть одинаковым от запуска к запуску, иначе
тесты на порядок становятся флаки.
"""
from __future__ import annotations

from collections import deque
from typing import Dict, List, Sequence

from .contract import Module


class DependencyResolutionError(Exception):
    """Дубликат имени, отсутствующая зависимость или цикл в графе."""


def order_modules(modules: Sequence[Module]) -> List[Module]:
    by_name = _index_by_name(modules)
    _ensure_all_deps_present(modules, by_name)

    indegree, edges = _build_graph(modules)
    ordered = _kahn_sort(indegree, edges)

    if len(ordered) != len(by_name):
        # Вершины, оставшиеся с indegree > 0, и есть участники цикла.
        cycle_nodes = sorted(name for name, deg in indegree.items() if deg > 0)
        raise DependencyResolutionError(
            "Обнаружен цикл зависимостей среди модулей: " + ", ".join(cycle_nodes)
        )

    return [by_name[name] for name in ordered]


def _index_by_name(modules: Sequence[Module]) -> Dict[str, Module]:
    by_name: Dict[str, Module] = {}
    for module in modules:
        if module.name in by_name:
            raise DependencyResolutionError(
                f"Модуль '{module.name}' зарегистрирован дважды — имена должны быть уникальны"
            )
        by_name[module.name] = module
    return by_name


def _ensure_all_deps_present(modules: Sequence[Module], by_name: Dict[str, Module]) -> None:
    missing: List[str] = []
    for module in modules:
        for dep in module.depends_on:
            if dep not in by_name:
                missing.append(f"модулю '{module.name}' требуется '{dep}', но его нет среди загруженных")
    if missing:
        # Сортируем для воспроизводимости вывода между запусками.
        ordered = sorted(set(missing))
        raise DependencyResolutionError("Не найдены зависимости:\n  - " + "\n  - ".join(ordered))


def _build_graph(modules: Sequence[Module]):
    indegree: Dict[str, int] = {m.name: 0 for m in modules}
    edges: Dict[str, List[str]] = {m.name: [] for m in modules}
    for module in modules:
        for dep in module.depends_on:
            edges[dep].append(module.name)
            indegree[module.name] += 1
    return indegree, edges


def _kahn_sort(indegree: Dict[str, int], edges: Dict[str, List[str]]) -> List[str]:
    queue = deque(sorted(name for name, deg in indegree.items() if deg == 0))
    ordered: List[str] = []
    while queue:
        node = queue.popleft()
        ordered.append(node)
        for neighbour in sorted(edges[node]):
            indegree[neighbour] -= 1
            if indegree[neighbour] == 0:
                queue.append(neighbour)
    return ordered
