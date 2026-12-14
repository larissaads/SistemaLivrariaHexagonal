"""Tabelas. São classes separadas das entidades para que o domínio não conheça o banco."""

from datetime import date

from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class BookModel(Base):
    __tablename__ = "books"

    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    author: Mapped[str]
    isbn: Mapped[str] = mapped_column(unique=True)
    total_copies: Mapped[int]
    available_copies: Mapped[int]


class MemberModel(Base):
    __tablename__ = "members"

    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]
    active: Mapped[bool]


class LoanModel(Base):
    __tablename__ = "loans"

    id: Mapped[str] = mapped_column(primary_key=True)
    book_id: Mapped[str] = mapped_column(ForeignKey("books.id"))
    member_id: Mapped[str] = mapped_column(ForeignKey("members.id"), index=True)
    loan_date: Mapped[date]
    due_date: Mapped[date]
    return_date: Mapped[date | None]
