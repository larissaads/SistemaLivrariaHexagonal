"""Formato do JSON. Só tipos: tamanhos, ISBN etc. são papel dos validators."""

from pydantic import BaseModel, ConfigDict


class BookInput(BaseModel):
    title: str
    author: str
    isbn: str
    total_copies: int


class BookCopiesInput(BaseModel):
    total_copies: int


class BookOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    author: str
    isbn: str
    total_copies: int
    available_copies: int
