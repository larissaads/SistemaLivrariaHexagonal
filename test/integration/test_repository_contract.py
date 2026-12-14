"""Os mesmos testes para os dois adaptadores.

Os testes unitários confiam nos repositórios InMemory. Isso só vale se eles se
comportarem como os de produção, e é o que este arquivo garante.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import pytest

from app.domain.entities.book import Book
from app.domain.entities.loan import Loan
from app.domain.entities.member import Member
from app.domain.exceptions.book import DuplicateIsbnError
from app.domain.ports.unit_of_work import UnitOfWork
from app.domain.repositories.book import BookRepository
from app.domain.repositories.loan import LoanRepository
from app.domain.repositories.member import MemberRepository
from app.infrastructure.repositories.in_memory.book import InMemoryBookRepository
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase
from app.infrastructure.repositories.in_memory.loan import InMemoryLoanRepository
from app.infrastructure.repositories.in_memory.member import InMemoryMemberRepository
from app.infrastructure.repositories.in_memory.unit_of_work import InMemoryUnitOfWork
from app.infrastructure.repositories.sqlalchemy.book import SqlAlchemyBookRepository
from app.infrastructure.repositories.sqlalchemy.database import (
    create_database_engine,
    create_session_registry,
    create_tables,
)
from app.infrastructure.repositories.sqlalchemy.loan import SqlAlchemyLoanRepository
from app.infrastructure.repositories.sqlalchemy.member import SqlAlchemyMemberRepository
from app.infrastructure.repositories.sqlalchemy.unit_of_work import SqlAlchemyUnitOfWork


@dataclass
class Adapters:
    books: BookRepository
    members: MemberRepository
    loans: LoanRepository
    unit_of_work: UnitOfWork


def in_memory_adapters() -> Adapters:
    database = InMemoryDatabase()
    return Adapters(
        InMemoryBookRepository(database),
        InMemoryMemberRepository(database),
        InMemoryLoanRepository(database),
        InMemoryUnitOfWork(database),
    )


@pytest.fixture
def sqlalchemy_adapters(tmp_path: Path) -> Iterator[Adapters]:
    engine = create_database_engine(f"sqlite:///{tmp_path / 'contract.db'}")
    create_tables(engine)
    session = create_session_registry(engine)
    yield Adapters(
        SqlAlchemyBookRepository(session),
        SqlAlchemyMemberRepository(session),
        SqlAlchemyLoanRepository(session),
        SqlAlchemyUnitOfWork(session),
    )
    engine.dispose()


@pytest.fixture(params=["in_memory", "sqlalchemy"])
def adapters(request: pytest.FixtureRequest) -> Adapters:
    if request.param == "in_memory":
        return in_memory_adapters()
    sqlalchemy: Adapters = request.getfixturevalue("sqlalchemy_adapters")
    return sqlalchemy


def make_book(title: str = "Dom Casmurro", isbn: str = "9788535910667") -> Book:
    return Book.create(title, "Machado de Assis", isbn, 3)


def test_books(adapters: Adapters) -> None:
    second, first = make_book("B", "222"), make_book("A", "111")
    with adapters.unit_of_work:
        adapters.books.add(second)
        adapters.books.add(first)

    with adapters.unit_of_work:
        assert adapters.books.get_by_id(first.id) == first
        assert adapters.books.get_by_isbn("222") == second
        assert adapters.books.get_by_id("nao-existe") is None
        assert adapters.books.get_by_isbn("nao-existe") is None
        assert adapters.books.list_all() == [first, second]


def test_changing_an_entity_only_persists_after_update(adapters: Adapters) -> None:
    book = make_book()
    with adapters.unit_of_work:
        adapters.books.add(book)

    book.lend()
    with adapters.unit_of_work:
        stored = adapters.books.get_by_id(book.id)
        assert stored is not None and stored.available_copies == 3
        adapters.books.update(book)

    with adapters.unit_of_work:
        assert adapters.books.get_by_id(book.id) == book


def test_members(adapters: Adapters) -> None:
    bia, ana = Member.create("Bia", "bia@x.com"), Member.create("Ana", "ana@x.com")
    with adapters.unit_of_work:
        adapters.members.add(bia)
        adapters.members.add(ana)
        ana.deactivate()
        adapters.members.update(ana)

    with adapters.unit_of_work:
        assert adapters.members.get_by_id(ana.id) == ana
        assert adapters.members.get_by_id("nao-existe") is None
        assert adapters.members.list_all() == [ana, bia]


def test_loans(adapters: Adapters) -> None:
    book = make_book()
    ana, bia = Member.create("Ana", "ana@x.com"), Member.create("Bia", "bia@x.com")
    newer = Loan.create(book.id, ana.id, date(2026, 1, 20))
    older = Loan.create(book.id, bia.id, date(2026, 1, 10))
    returned = Loan.create(book.id, ana.id, date(2026, 1, 1))
    with adapters.unit_of_work:
        adapters.books.add(book)
        adapters.members.add(ana)
        adapters.members.add(bia)
        for loan in (newer, older, returned):
            adapters.loans.add(loan)
        returned.mark_returned(date(2026, 1, 5))
        adapters.loans.update(returned)

    with adapters.unit_of_work:
        assert adapters.loans.get_by_id(returned.id) == returned
        assert adapters.loans.get_by_id("nao-existe") is None
        assert adapters.loans.list_active() == [older, newer]
        assert adapters.loans.list_active_by_member(ana.id) == [newer]


def test_unit_of_work_discards_everything_on_error(adapters: Adapters) -> None:
    book, member = make_book(), Member.create("Ana", "ana@x.com")
    with adapters.unit_of_work:
        adapters.books.add(book)

    with pytest.raises(RuntimeError):
        with adapters.unit_of_work:
            changed = adapters.books.get_by_id(book.id)
            assert changed is not None
            changed.lend()
            adapters.books.update(changed)
            adapters.members.add(member)
            raise RuntimeError

    with adapters.unit_of_work:
        assert adapters.books.get_by_id(book.id) == book
        assert adapters.members.list_all() == []


def test_database_constraint_backs_up_rule_8(sqlalchemy_adapters: Adapters) -> None:
    """Só no SQLAlchemy: mesmo sem passar pelo service, o banco recusa o ISBN repetido."""
    with pytest.raises(DuplicateIsbnError):
        with sqlalchemy_adapters.unit_of_work:
            sqlalchemy_adapters.books.add(make_book("A"))
            sqlalchemy_adapters.books.add(make_book("B"))
