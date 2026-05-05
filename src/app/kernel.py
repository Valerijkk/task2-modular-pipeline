"""Ядро. Знает только контракт модуля — ничего не знает про их внутренности.

Поэтому добавление нового модуля сводится к двум действиям: написать класс
по контракту и дописать его в config/modules.json. Ядро при этом не правится.
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI

from .container import Container
from .contract import Module
from .dependency_graph import order_modules
from .loader import load_config, load_modules

log = logging.getLogger("kernel")


class Kernel:
    """Двухфазная загрузка: сначала все register, затем все initialize.

    Если модулю A в initialize нужна служба, которую регистрирует B —
    она уже будет в контейнере, потому что фаза register у B прошла раньше.
    """

    def __init__(self, container: Container) -> None:
        self._container = container
        self._initialized: List[str] = []

    def boot(self, modules: List[Module]) -> None:
        ordered = order_modules(modules)
        log.info("Порядок инициализации: %s", [m.name for m in ordered])

        for module in ordered:
            module.register(self._container)
        for module in ordered:
            module.initialize(self._container)
            self._initialized.append(module.name)

    @property
    def initialized(self) -> List[str]:
        return list(self._initialized)


def create_app(config_path: Optional[Path] = None) -> FastAPI:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s :: %(message)s")

    cfg_path = config_path or Path("config/modules.json")
    cfg = load_config(cfg_path)
    modules = load_modules(cfg)

    app = FastAPI(title="Modular Pipeline")
    container = Container()
    # Сам FastAPI кладём в контейнер — модули достают его, чтобы повесить роуты.
    container.register_instance(FastAPI, app)

    kernel = Kernel(container)
    kernel.boot(modules)

    @app.get("/_modules")
    def _modules_list() -> dict:
        return {"initialized": kernel.initialized}

    return app
