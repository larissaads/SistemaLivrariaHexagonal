from pydantic import BaseModel, ConfigDict


class MemberInput(BaseModel):
    name: str
    email: str


class MemberOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    email: str
    active: bool
