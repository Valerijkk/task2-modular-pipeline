"""Загрузка модулей по списку из конфигурации.

Запись модуля — строкой 'package.module:ClassName'. Так оператор видит,
что именно поднимется, и не нужно гадать, какие классы где лежат.
"""
from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any, Dict, List

from .contract import Module


class ModuleLoadError(Exception):
    """Ошибка чтения конфига или импорта/проверки модуля."""


def load_config(config_path: Path) -> Dict[str, Any]:
    if not config_path.exists():
        raise ModuleLoadError(f"Файл настроек не найден: {config_path}")
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ModuleLoadError(f"Файл настроек '{config_path}' содержит некорректный JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ModuleLoadError(f"Корневой элемент '{config_path}' должен быть JSON-объектом")
    return data


def load_modules(config: Dict[str, Any]) -> List[Module]:
    enabled = config.get("enabled_modules", [])
    if not isinstance(enabled, list):
        raise ModuleLoadError("Поле enabled_modules должно быть списком строк")
    return [_load_one(entry) for entry in enabled]


def _load_one(entry: str) -> Module:
    if ":" not in entry:
        raise ModuleLoadError(
            f"Некорректная запись модуля '{entry}', ожидается формат 'pkg.mod:Class'"
        )
    module_path, class_name = entry.split(":", 1)
    if not module_path or not class_name:
        raise ModuleLoadError(f"Пустой путь или имя класса в записи модуля '{entry}'")

    try:
        py_module = importlib.import_module(module_path)
    except Exception as exc:  # ловим в т.ч. SyntaxError и ошибки __init__.py
        raise ModuleLoadError(f"Не удалось загрузить модуль '{module_path}': {exc}") from exc

    cls = getattr(py_module, class_name, None)
    if cls is None:
        raise ModuleLoadError(f"Класс '{class_name}' не найден в модуле '{module_path}'")

    try:
        instance = cls()
    except Exception as exc:
        raise ModuleLoadError(f"Не удалось создать экземпляр '{class_name}': {exc}") from exc

    # runtime_checkable Protocol: проверка наличия нужных атрибутов и методов.
    if not isinstance(instance, Module):
        raise ModuleLoadError(
            f"Класс '{class_name}' не реализует контракт Module "
            f"(нужны атрибуты name, depends_on и методы register, initialize)"
        )
    return instance
