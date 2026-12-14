from collections.abc import Iterator
from datetime import date
from pathlib import Path

import pytest
from dependency_injector import providers
from fastapi.testclient import TestClient

from app.infrastructure.clock.fixed import FixedClock
from app.infrastructure.container.container import Container
from app.infrastructure.fast_api import create_app


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(date(2026, 1, 20))


@pytest.fixture
def container(tmp_path: Path, clock: FixedClock) -> Iterator[Container]:
    """O container de produção, trocando só o relógio e o arquivo do banco."""
    container = Container()
    container.config.database_url.from_value(f"sqlite:///{tmp_path / 'test.db'}")
    container.clock.override(providers.Object(clock))
    yield container
    container.unwire()


@pytest.fixture
def client(container: Container) -> Iterator[TestClient]:
    with TestClient(create_app(container)) as client:
        yield client
