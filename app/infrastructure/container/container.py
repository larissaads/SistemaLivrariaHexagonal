"""O único lugar que decide qual adaptador atende cada porta."""

from dependency_injector import containers, providers

from app.application.services.book import BookService
from app.application.services.loan import LoanService
from app.application.services.member import MemberService
from app.infrastructure.clock.system import SystemClock
from app.infrastructure.repositories.sqlalchemy.book import SqlAlchemyBookRepository
from app.infrastructure.repositories.sqlalchemy.database import (
    create_database_engine,
    create_session_registry,
)
from app.infrastructure.repositories.sqlalchemy.loan import SqlAlchemyLoanRepository
from app.infrastructure.repositories.sqlalchemy.member import SqlAlchemyMemberRepository
from app.infrastructure.repositories.sqlalchemy.unit_of_work import SqlAlchemyUnitOfWork


class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    # Banco
    engine = providers.Singleton(create_database_engine, config.database_url)
    session = providers.Singleton(create_session_registry, engine)

    # Portas de saída -> adaptadores
    book_repository = providers.Singleton(SqlAlchemyBookRepository, session)
    member_repository = providers.Singleton(SqlAlchemyMemberRepository, session)
    loan_repository = providers.Singleton(SqlAlchemyLoanRepository, session)
    unit_of_work = providers.Singleton(SqlAlchemyUnitOfWork, session)
    clock = providers.Singleton(SystemClock)

    # Portas de entrada -> services
    book_use_cases = providers.Factory(BookService, book_repository, unit_of_work)
    member_use_cases = providers.Factory(MemberService, member_repository, unit_of_work)
    loan_use_cases = providers.Factory(
        LoanService,
        book_repository,
        member_repository,
        loan_repository,
        unit_of_work,
        clock,
    )
