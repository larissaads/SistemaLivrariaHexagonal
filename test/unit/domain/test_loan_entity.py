from datetime import date, timedelta

import pytest

from app.domain.entities.loan import Loan
from app.domain.exceptions.loan import LoanAlreadyReturnedError

LOAN_DATE = date(2026, 1, 20)
DUE_DATE = date(2026, 2, 3)


def make_loan() -> Loan:
    return Loan.create("book-1", "member-1", LOAN_DATE)


def test_rule_5_due_date_is_14_days_after_loan_date() -> None:
    assert make_loan().due_date == DUE_DATE


def test_loan_is_overdue_only_after_the_due_date() -> None:
    loan = make_loan()

    assert not loan.is_overdue(DUE_DATE)
    assert loan.is_overdue(DUE_DATE + timedelta(days=1))


def test_rule_6_returning_fills_return_date_and_closes_the_loan() -> None:
    loan = make_loan()
    returned_late = DUE_DATE + timedelta(days=5)

    loan.mark_returned(returned_late)

    assert loan.return_date == returned_late
    assert not loan.is_active
    assert not loan.is_overdue(returned_late)


def test_rule_7_returned_loan_cannot_be_returned_again() -> None:
    loan = make_loan()
    loan.mark_returned(LOAN_DATE)

    with pytest.raises(LoanAlreadyReturnedError):
        loan.mark_returned(DUE_DATE)

    assert loan.return_date == LOAN_DATE
