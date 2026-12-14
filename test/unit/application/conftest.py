"""Monta os services à mão com adaptadores em memória.

Nada de container, FastAPI ou banco: o núcleo roda sozinho, e essa é a prova
prática de que a arquitetura hexagonal está funcionando.
"""

from datetime import date

import pytest

from app.application.services.book import BookService
from app.application.services.loan import LoanService
from app.application.services.member import MemberService
from app.infrastructure.clock.fixed import FixedClock
from app.infrastructure.repositories.in_memory.book import InMemoryBookRepository
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase
from app.infrastructure.repositories.in_memory.loan import InMemoryLoanRepository
from app.infrastructure.repositories.in_memory.member import InMemoryMemberRepository
from app.infrastructure.repositories.in_memory.unit_of_work import InMemoryUnitOfWork


@pytest.fixture
def clock() -> FixedClock:
    return FixedClock(date(2026, 1, 20))


@pytest.fixture
def database() -> InMemoryDatabase:
    return InMemoryDatabase()


@pytest.fixture
def book_service(database: InMemoryDatabase) -> BookService:
    return BookService(InMemoryBookRepository(database), InMemoryUnitOfWork(database))


@pytest.fixture
def member_service(database: InMemoryDatabase) -> MemberService:
    return MemberService(InMemoryMemberRepository(database), InMemoryUnitOfWork(database))


@pytest.fixture
def loan_service(database: InMemoryDatabase, clock: FixedClock) -> LoanService:
    return LoanService(
        InMemoryBookRepository(database),
        InMemoryMemberRepository(database),
        InMemoryLoanRepository(database),
        InMemoryUnitOfWork(database),
        clock,
    )
