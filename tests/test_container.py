"""Проверки DI-контейнера: жизненные циклы, ошибки разрешения."""
from __future__ import annotations

import pytest

from app.container import Container, DependencyError


class _Counter:
    def __init__(self) -> None:
        self.value = 0


def test_singleton_возвращает_один_и_тот_же_экземпляр() -> None:
    c = Container()
    c.register_singleton(_Counter, lambda _c: _Counter())
    a = c.resolve(_Counter)
    b = c.resolve(_Counter)
    assert a is b


def test_transient_возвращает_новые_экземпляры() -> None:
    c = Container()
    c.register_transient(_Counter, lambda _c: _Counter())
    assert c.resolve(_Counter) is not c.resolve(_Counter)


def test_неизвестная_зависимость_бросает_понятную_ошибку() -> None:
    c = Container()
    with pytest.raises(DependencyError) as err:
        c.resolve(_Counter)
    assert "_Counter" in str(err.value)
