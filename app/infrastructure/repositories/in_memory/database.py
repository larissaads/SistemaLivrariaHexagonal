from dataclasses import dataclass, field

from app.domain.entities.book import Book
from app.domain.entities.loan import Loan
from app.domain.entities.member import Member


@dataclass
class InMemoryDatabase:
    """As "tabelas" compartilhadas pelos repositórios em memória."""

    books: dict[str, Book] = field(default_factory=dict)
    members: dict[str, Member] = field(default_factory=dict)
    loans: dict[str, Loan] = field(default_factory=dict)
