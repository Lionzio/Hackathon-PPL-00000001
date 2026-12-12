"""Contas de acesso, sessões e auditoria."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


class Papel(StrEnum):
    ADMINISTRACAO = "administracao"
    GESTAO = "gestao"
    CONSULTA = "consulta"


@dataclass(frozen=True)
class Conta:
    """`falhas` e `bloqueado_ate` controlam as tentativas de entrada (RN27)."""

    usuario: str
    senha_hash: str = field(repr=False)
    papel: Papel
    ativo: bool = True
    falhas: int = 0
    bloqueado_ate: datetime | None = None
    id: int | None = None


@dataclass(frozen=True)
class Sessao:
    """Guarda só o hash do token, nunca o token."""

    token_hash: str = field(repr=False)
    conta_id: int
    criada_em: datetime
    expira_em: datetime


class Acao(StrEnum):
    CRIAR_CONTA = "criar_conta"
    TROCAR_PAPEL = "trocar_papel"
    REDEFINIR_SENHA = "redefinir_senha"
    DESATIVAR = "desativar"
    REATIVAR = "reativar"


@dataclass(frozen=True)
class EventoDeAuditoria:
    """`autor` e `alvo` são nomes de usuário, que não mudam (RN25, RN28)."""

    quando: datetime
    autor: str
    acao: Acao
    alvo: str
    antes: str | None = None
    depois: str | None = None
