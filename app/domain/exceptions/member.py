from app.domain.exceptions.base import BusinessRuleError, InvalidDataError, NotFoundError


class MemberNotFoundError(NotFoundError):
    def __init__(self, member_id: str) -> None:
        super().__init__(f"Membro '{member_id}' não encontrado")


class InactiveMemberError(BusinessRuleError):
    def __init__(self, name: str) -> None:
        super().__init__(f"O membro '{name}' está inativo")


class InvalidMemberDataError(InvalidDataError):
    pass
