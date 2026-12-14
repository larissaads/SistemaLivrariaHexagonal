"""Categorias de erro do domínio.

O domínio não sabe o que é HTTP. Ele só diz *que tipo* de problema aconteceu;
quem traduz cada categoria para um status code é a infraestrutura
(ver app/infrastructure/handlers/errors.py).
"""


class DomainError(Exception):
    """Raiz de todos os erros previstos pelo domínio."""


class NotFoundError(DomainError):
    """O recurso pedido não existe."""


class BusinessRuleError(DomainError):
    """O pedido é válido, mas uma regra de negócio impede a operação."""


class InvalidDataError(DomainError):
    """Os dados informados são inválidos."""
