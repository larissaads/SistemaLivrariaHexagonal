"""Regras 1 a 7 vistas pelo caso de uso completo. A regra 8 está em test_book_service."""

from datetime import date

import pytest

from app.application.services.book import BookService
from app.application.services.loan import LoanService
from app.application.services.member import MemberService
from app.domain.entities.loan import Loan
from app.domain.exceptions.book import BookNotFoundError, BookUnavailableError
from app.domain.exceptions.loan import (
    LoanAlreadyReturnedError,
    LoanLimitExceededError,
    LoanNotFoundError,
    OverdueLoanError,
)
from app.domain.exceptions.member import InactiveMemberError, MemberNotFoundError
from app.infrastructure.clock.fixed import FixedClock
from app.infrastructure.repositories.in_memory.book import InMemoryBookRepository
from app.infrastructure.repositories.in_memory.database import InMemoryDatabase
from app.infrastructure.repositories.in_memory.loan import InMemoryLoanRepository
from app.infrastructure.repositories.in_memory.member import InMemoryMemberRepository
from app.infrastructure.repositories.in_memory.unit_of_work import InMemoryUnitOfWork


@pytest.fixture
def book_id(book_service: BookService) -> str:
    return book_service.register_book("Dom Casmurro", "Machado de Assis", "9788535910667", 10).id


@pytest.fixture
def member_id(member_service: MemberService) -> str:
    return member_service.register_member("Ana", "ana@example.com").id


def test_rule_1_last_copy_cannot_be_lent_twice(
    book_service: BookService, loan_service: LoanService, book_id: str, member_id: str
) -> None:
    book_service.update_total_copies(book_id, 1)
    loan_service.lend_book(book_id, member_id)

    with pytest.raises(BookUnavailableError):
        loan_service.lend_book(book_id, member_id)

    assert len(loan_service.list_member_active_loans(member_id)) == 1


def test_rule_2_inactive_member_cannot_borrow_but_can_return(
    book_service: BookService,
    member_service: MemberService,
    loan_service: LoanService,
    book_id: str,
    member_id: str,
) -> None:
    loan = loan_service.lend_book(book_id, member_id)
    member_service.deactivate_member(member_id)

    with pytest.raises(InactiveMemberError):
        loan_service.lend_book(book_id, member_id)
    assert book_service.get_book(book_id).available_copies == 9

    loan_service.return_book(loan.id)
    assert book_service.get_book(book_id).available_copies == 10


def test_rule_3_fourth_active_loan_is_refused_until_one_is_returned(
    loan_service: LoanService, book_id: str, member_id: str
) -> None:
    loans = [loan_service.lend_book(book_id, member_id) for _ in range(3)]

    with pytest.raises(LoanLimitExceededError):
        loan_service.lend_book(book_id, member_id)

    loan_service.return_book(loans[0].id)
    loan_service.lend_book(book_id, member_id)


def test_rule_4_overdue_loan_blocks_new_ones_until_returned(
    loan_service: LoanService, clock: FixedClock, book_id: str, member_id: str
) -> None:
    loan = loan_service.lend_book(book_id, member_id)
    clock.advance(days=15)

    with pytest.raises(OverdueLoanError):
        loan_service.lend_book(book_id, member_id)

    loan_service.return_book(loan.id)
    loan_service.lend_book(book_id, member_id)


def test_rule_4_one_member_being_late_does_not_block_another(
    member_service: MemberService,
    loan_service: LoanService,
    clock: FixedClock,
    book_id: str,
    member_id: str,
) -> None:
    loan_service.lend_book(book_id, member_id)
    clock.advance(days=15)
    other = member_service.register_member("Bia", "bia@example.com")

    loan_service.lend_book(book_id, other.id)


def test_rule_5_due_date_comes_from_the_injected_clock(
    loan_service: LoanService, book_id: str, member_id: str
) -> None:
    loan = loan_service.lend_book(book_id, member_id)

    assert loan.loan_date == date(2026, 1, 20)
    assert loan.due_date == date(2026, 2, 3)


def test_rule_6_copies_and_return_date_follow_the_loan(
    book_service: BookService,
    loan_service: LoanService,
    clock: FixedClock,
    book_id: str,
    member_id: str,
) -> None:
    loan = loan_service.lend_book(book_id, member_id)
    assert book_service.get_book(book_id).available_copies == 9

    clock.advance(days=3)
    returned = loan_service.return_book(loan.id)

    assert book_service.get_book(book_id).available_copies == 10
    assert returned.return_date == date(2026, 1, 23)


def test_rule_7_second_return_is_refused_and_changes_nothing(
    book_service: BookService, loan_service: LoanService, book_id: str, member_id: str
) -> None:
    loan = loan_service.lend_book(book_id, member_id)
    loan_service.return_book(loan.id)

    with pytest.raises(LoanAlreadyReturnedError):
        loan_service.return_book(loan.id)

    assert book_service.get_book(book_id).available_copies == 10


def test_overdue_list_only_has_late_and_open_loans(
    loan_service: LoanService, clock: FixedClock, book_id: str, member_id: str
) -> None:
    late = loan_service.lend_book(book_id, member_id)
    returned = loan_service.lend_book(book_id, member_id)
    loan_service.return_book(returned.id)
    clock.advance(days=1)
    loan_service.lend_book(book_id, member_id)  # vence um dia depois

    clock.advance(days=13)
    assert loan_service.list_overdue_loans() == []

    clock.advance(days=1)
    assert loan_service.list_overdue_loans() == [late]


def test_unknown_ids(loan_service: LoanService, book_id: str, member_id: str) -> None:
    with pytest.raises(BookNotFoundError):
        loan_service.lend_book("nao-existe", member_id)
    with pytest.raises(MemberNotFoundError):
        loan_service.lend_book(book_id, "nao-existe")
    with pytest.raises(LoanNotFoundError):
        loan_service.return_book("nao-existe")
    with pytest.raises(MemberNotFoundError):
        loan_service.list_member_active_loans("nao-existe")


class BrokenLoanRepository(InMemoryLoanRepository):
    def add(self, loan: Loan) -> None:
        raise RuntimeError("falha ao gravar o empréstimo")


def test_failure_halfway_does_not_lose_a_copy(
    book_service: BookService,
    database: InMemoryDatabase,
    clock: FixedClock,
    book_id: str,
    member_id: str,
) -> None:
    """O livro já foi atualizado quando o empréstimo falha: tudo deve ser desfeito."""
    service = LoanService(
        InMemoryBookRepository(database),
        InMemoryMemberRepository(database),
        BrokenLoanRepository(database),
        InMemoryUnitOfWork(database),
        clock,
    )

    with pytest.raises(RuntimeError):
        service.lend_book(book_id, member_id)

    assert book_service.get_book(book_id).available_copies == 10
