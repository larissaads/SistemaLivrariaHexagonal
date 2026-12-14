from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.infrastructure.container.container import Container
from app.infrastructure.handlers import books, loans, members
from app.infrastructure.handlers.errors import register_error_handlers
from app.infrastructure.repositories.sqlalchemy.database import create_tables

HANDLERS = (books, members, loans)


def create_app(container: Container) -> FastAPI:
    """Monta a API em torno de um container já configurado."""

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        engine = container.engine()
        create_tables(engine)
        yield
        engine.dispose()

    app = FastAPI(title="Livraria Hexagonal", lifespan=lifespan)
    container.wire(modules=HANDLERS)
    for handler in HANDLERS:
        app.include_router(handler.router)
    register_error_handlers(app)
    return app
