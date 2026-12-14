"""A regra de dependência (domain <- application <- infrastructure) como teste.

Lê os imports de cada arquivo sem executá-lo. Se alguém importar SQLAlchemy no
domínio, por exemplo, o teste falha apontando o arquivo.
"""

import ast
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def python_files(folder: str) -> list[Path]:
    return sorted((ROOT / folder).rglob("*.py"))


def imported_modules(source: str) -> Iterator[str]:
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "use imports absolutos (app.camada.modulo)"
            # "from app import infrastructure" também precisa ser percebido
            yield from (f"{node.module}.{alias.name}" for alias in node.names)


def violations(folder: str, allowed_layers: tuple[str, ...]) -> list[str]:
    """Imports que não são nem da biblioteca padrão nem das camadas permitidas."""
    files = python_files(folder)
    assert files, f"nenhum arquivo em {folder}"
    return [
        f"{path.relative_to(ROOT).as_posix()} importa {module}"
        for path in files
        for module in imported_modules(path.read_text(encoding="utf-8"))
        if module.split(".")[0] not in sys.stdlib_module_names
        and not module.startswith(tuple(f"{layer}." for layer in allowed_layers))
    ]


@pytest.mark.parametrize(
    ("folder", "allowed_layers"),
    [
        ("app/domain", ("app.domain",)),
        ("app/application", ("app.domain", "app.application")),
    ],
)
def test_core_layers_only_depend_inwards(folder: str, allowed_layers: tuple[str, ...]) -> None:
    assert violations(folder, allowed_layers) == []


def test_handlers_never_touch_repositories() -> None:
    offenders = [
        f"{path.name} importa {module}"
        for path in python_files("app/infrastructure/handlers")
        for module in imported_modules(path.read_text(encoding="utf-8"))
        if "repositories" in module or module.startswith("sqlalchemy")
    ]

    assert offenders == []
