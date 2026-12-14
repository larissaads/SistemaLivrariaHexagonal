from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from uuid import uuid4

from app.domain.entities.loan import Loan
from app.domain.exceptions.loan import LoanLimitExceededError, OverdueLoanError
from app.domain.exceptions.member import InactiveMemberError

MAX_ACTIVE_LOANS = 3


@dataclass
class Member:
    id: str
    name: str
    email: str
    active: bool = True

    @classmethod
    def create(cls, name: str, email: str) -> "Member":
        return cls(id=str(uuid4()), name=name, email=email)

    def deactivate(self) -> None:
        self.active = False

    def ensure_can_borrow(self, loans: Sequence[Loan], today: date) -> None:
        """Regras 2, 3 e 4. Recebe os empréstimos deste membro e a data de hoje."""
        if not self.active:
            raise InactiveMemberError(self.name)
        if any(loan.is_overdue(today) for loan in loans):
            raise OverdueLoanError()
        if sum(loan.is_active for loan in loans) >= MAX_ACTIVE_LOANS:
            raise LoanLimitExceededError(MAX_ACTIVE_LOANS)
