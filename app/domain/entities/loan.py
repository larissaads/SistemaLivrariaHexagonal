from dataclasses import dataclass
from datetime import date, timedelta
from uuid import uuid4

from app.domain.exceptions.loan import LoanAlreadyReturnedError

LOAN_PERIOD = timedelta(days=14)


@dataclass
class Loan:
    id: str
    book_id: str
    member_id: str
    loan_date: date
    due_date: date
    return_date: date | None = None

    @classmethod
    def create(cls, book_id: str, member_id: str, loan_date: date) -> "Loan":
        """Regra 5: o prazo é de 14 dias após a data do empréstimo."""
        return cls(
            id=str(uuid4()),
            book_id=book_id,
            member_id=member_id,
            loan_date=loan_date,
            due_date=loan_date + LOAN_PERIOD,
        )

    @property
    def is_active(self) -> bool:
        return self.return_date is None

    def is_overdue(self, today: date) -> bool:
        """Devolver no próprio dia do vencimento ainda está no prazo."""
        return self.is_active and today > self.due_date

    def mark_returned(self, today: date) -> None:
        """Regras 6 e 7: registra a devolução, uma única vez."""
        if not self.is_active:
            raise LoanAlreadyReturnedError(self.id)
        self.return_date = today
