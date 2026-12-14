from datetime import date, timedelta

import pytest

from app.domain.entities.loan import Loan
from app.domain.entities.member import Member
from app.domain.exceptions.loan import LoanLimitExceededError, OverdueLoanError
from app.domain.exceptions.member import InactiveMemberError

TODAY = date(2026, 1, 20)


def make_member() -> Member:
    return Member.create("Ana", "ana@example.com")


def make_loans(count: int, loan_date: date = TODAY) -> list[Loan]:
    return [Loan.create(f"book-{n}", "member-1", loan_date) for n in range(count)]


def test_new_member_is_active_and_can_borrow() -> None:
    member = make_member()

    assert member.active
    member.ensure_can_borrow([], TODAY)


def test_rule_2_inactive_member_cannot_borrow() -> None:
    member = make_member()
    member.deactivate()

    with pytest.raises(InactiveMemberError):
        member.ensure_can_borrow([], TODAY)


def test_rule_3_limit_is_three_active_loans() -> None:
    member = make_member()

    member.ensure_can_borrow(make_loans(2), TODAY)

    with pytest.raises(LoanLimitExceededError):
        member.ensure_can_borrow(make_loans(3), TODAY)


def test_rule_3_returned_loans_do_not_count() -> None:
    loans = make_loans(3)
    loans[0].mark_returned(TODAY)

    make_member().ensure_can_borrow(loans, TODAY)


def test_rule_4_member_with_overdue_loan_cannot_borrow() -> None:
    loans = make_loans(1, loan_date=TODAY - timedelta(days=15))

    with pytest.raises(OverdueLoanError):
        make_member().ensure_can_borrow(loans, TODAY)


def test_rule_4_loan_due_today_does_not_block() -> None:
    loans = make_loans(1, loan_date=TODAY - timedelta(days=14))

    make_member().ensure_can_borrow(loans, TODAY)
