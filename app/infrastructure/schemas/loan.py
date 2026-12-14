from datetime import date

from pydantic import BaseModel, ConfigDict


class LoanInput(BaseModel):
    book_id: str
    member_id: str


class LoanOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    book_id: str
    member_id: str
    loan_date: date
    due_date: date
    return_date: date | None
