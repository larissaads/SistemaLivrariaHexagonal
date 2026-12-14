"""Conexão com o banco. Tudo que é específico do SQLite está neste arquivo."""

from typing import Any

from sqlalchemy import Connection, Engine, create_engine, event
from sqlalchemy.orm import Session, scoped_session, sessionmaker

from app.infrastructure.repositories.sqlalchemy.models import Base


def create_database_engine(database_url: str) -> Engine:
    engine = create_engine(database_url)
    if engine.dialect.name == "sqlite":
        _configure_sqlite(engine)
    return engine


def create_session_registry(engine: Engine) -> scoped_session[Session]:
    """Uma sessão por thread.

    Cada requisição roda em uma única thread, então os repositórios e o
    UnitOfWork usados por um service enxergam a mesma sessão, e portanto a mesma
    transação, sem precisar passá-la de mão em mão.
    """
    return scoped_session(sessionmaker(engine, expire_on_commit=False))


def create_tables(engine: Engine) -> None:
    Base.metadata.create_all(engine)


def _configure_sqlite(engine: Engine) -> None:
    @event.listens_for(engine, "connect")
    def on_connect(dbapi_connection: Any, _record: Any) -> None:
        dbapi_connection.isolation_level = None  # quem abre a transação somos nós, abaixo
        dbapi_connection.execute("PRAGMA foreign_keys = ON")

    @event.listens_for(engine, "begin")
    def on_begin(connection: Connection) -> None:
        # Reserva a escrita já no início. Sem isso, duas requisições simultâneas
        # poderiam ler "1 cópia disponível" e emprestar a mesma cópia.
        connection.exec_driver_sql("BEGIN IMMEDIATE")
