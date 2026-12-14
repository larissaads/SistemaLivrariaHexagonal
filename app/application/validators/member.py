import re

from app.domain.exceptions.member import InvalidMemberDataError

MAX_NAME_LENGTH = 120
MAX_EMAIL_LENGTH = 254


class MemberValidator:
    """Confere e normaliza a entrada. Cada método devolve o valor limpo."""

    @staticmethod
    def validate_name(name: str) -> str:
        cleaned = name.strip()
        if not 1 <= len(cleaned) <= MAX_NAME_LENGTH:
            raise InvalidMemberDataError(
                f"O campo nome deve ter entre 1 e {MAX_NAME_LENGTH} caracteres"
            )
        return cleaned

    @staticmethod
    def validate_email(email: str) -> str:
        """Checa só o formato básico (algo@dominio.algo)."""
        cleaned = email.strip()
        if len(cleaned) > MAX_EMAIL_LENGTH or not re.fullmatch(
            r"[^@\s]+@[^@\s.]+(\.[^@\s.]+)+", cleaned
        ):
            raise InvalidMemberDataError(f"E-mail inválido: '{email}'")
        return cleaned
