from app.domain.entities.loan import Loan
from app.domain.exceptions.book import BookNotFoundError
from app.domain.exceptions.loan import LoanNotFoundError
from app.domain.exceptions.member import MemberNotFoundError
from app.domain.ports.clock import Clock
from app.domain.ports.unit_of_work import UnitOfWork
from app.domain.repositories.book import BookRepository
from app.domain.repositories.loan import LoanRepository
from app.domain.repositories.member import MemberRepository
from app.domain.use_cases.loan import LoanUseCases


class LoanService(LoanUseCases):
    """Orquestra o empréstimo: busca, pede às entidades que decidam e grava."""

    def __init__(
        self,
        book_repository: BookRepository,
        member_repository: MemberRepository,
        loan_repository: LoanRepository,
        unit_of_work: UnitOfWork,
        clock: Clock,
    ) -> None:
        self._books = book_repository
        self._members = member_repository
        self._loans = loan_repository
        self._unit_of_work = unit_of_work
        self._clock = clock

    def lend_book(self, book_id: str, member_id: str) -> Loan:
        today = self._clock.today()
        with self._unit_of_work:
            book = self._books.get_by_id(book_id)
            if book is None:
                raise BookNotFoundError(book_id)
            member = self._members.get_by_id(member_id)
            if member is None:
                raise MemberNotFoundError(member_id)

            member.ensure_can_borrow(self._loans.list_active_by_member(member_id), today)
            book.lend()
            loan = Loan.create(book_id, member_id, today)

            # As duas gravações valem juntas ou nenhuma vale.
            self._books.update(book)
            self._loans.add(loan)
        return loan

    def return_book(self, loan_id: str) -> Loan:
        today = self._clock.today()
        with self._unit_of_work:
            loan = self._loans.get_by_id(loan_id)
            if loan is None:
                raise LoanNotFoundError(loan_id)
            book = self._books.get_by_id(loan.book_id)
            if book is None:
                raise BookNotFoundError(loan.book_id)

            loan.mark_returned(today)
            book.give_back()

            self._loans.update(loan)
            self._books.update(book)
        return loan

    def list_member_active_loans(self, member_id: str) -> list[Loan]:
        with self._unit_of_work:
            if self._members.get_by_id(member_id) is None:
                raise MemberNotFoundError(member_id)
            return self._loans.list_active_by_member(member_id)

    def list_overdue_loans(self) -> list[Loan]:
        today = self._clock.today()
        with self._unit_of_work:
            return [loan for loan in self._loans.list_active() if loan.is_overdue(today)]
