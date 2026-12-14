from typing import Annotated

from dependency_injector.wiring import Provide, inject
from fastapi import APIRouter, Depends, status

from app.domain.entities.book import Book
from app.domain.use_cases.book import BookUseCases
from app.infrastructure.container.container import Container
from app.infrastructure.schemas.book import BookCopiesInput, BookInput, BookOutput

router = APIRouter(prefix="/books", tags=["books"])

# O handler pede a porta (BookUseCases); o container entrega a implementação.
BookUseCasesDep = Annotated[BookUseCases, Depends(Provide[Container.book_use_cases])]


@router.post("", response_model=BookOutput, status_code=status.HTTP_201_CREATED)
@inject
def register_book(body: BookInput, use_cases: BookUseCasesDep) -> Book:
    return use_cases.register_book(body.title, body.author, body.isbn, body.total_copies)


@router.get("", response_model=list[BookOutput])
@inject
def list_books(use_cases: BookUseCasesDep) -> list[Book]:
    return use_cases.list_books()


@router.get("/{book_id}", response_model=BookOutput)
@inject
def get_book(book_id: str, use_cases: BookUseCasesDep) -> Book:
    return use_cases.get_book(book_id)


@router.patch("/{book_id}", response_model=BookOutput)
@inject
def update_total_copies(
    book_id: str, body: BookCopiesInput, use_cases: BookUseCasesDep
) -> Book:
    return use_cases.update_total_copies(book_id, body.total_copies)
