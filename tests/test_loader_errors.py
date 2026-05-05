"""Проверки ошибок загрузки модулей и конфигурации."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.loader import ModuleLoadError, load_config, load_modules


def test_отсутствующий_конфиг_даёт_понятную_ошибку(tmp_path: Path) -> None:
    with pytest.raises(ModuleLoadError) as err:
        load_config(tmp_path / "no.json")
    assert "не найден" in str(err.value)


def test_неверный_формат_записи_модуля(tmp_path: Path) -> None:
    cfg = tmp_path / "m.json"
    cfg.write_text(json.dumps({"enabled_modules": ["badformat"]}), encoding="utf-8")
    with pytest.raises(ModuleLoadError) as err:
        load_modules(load_config(cfg))
    assert "формат" in str(err.value)


def test_класс_не_найден(tmp_path: Path) -> None:
    cfg = tmp_path / "m.json"
    cfg.write_text(
        json.dumps({"enabled_modules": ["modules.storage:NoSuchClass"]}), encoding="utf-8"
    )
    with pytest.raises(ModuleLoadError):
        load_modules(load_config(cfg))


def test_класс_не_реализует_контракт(tmp_path: Path) -> None:
    pkg = tmp_path / "fake_pkg"
    pkg.mkdir()
    (pkg / "__init__.py").write_text("")
    (pkg / "broken.py").write_text("class Broken:\n    pass\n", encoding="utf-8")

    import sys

    sys.path.insert(0, str(tmp_path))
    try:
        cfg = tmp_path / "m.json"
        cfg.write_text(json.dumps({"enabled_modules": ["fake_pkg.broken:Broken"]}), encoding="utf-8")
        with pytest.raises(ModuleLoadError) as err:
            load_modules(load_config(cfg))
        assert "контракт" in str(err.value)
    finally:
        sys.path.remove(str(tmp_path))
        # Чистим закэшированные импорты, чтобы повторный запуск не подсунул их из памяти.
        sys.modules.pop("fake_pkg.broken", None)
        sys.modules.pop("fake_pkg", None)
