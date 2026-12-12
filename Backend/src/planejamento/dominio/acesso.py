"""Regras centrais de sessão e permissões por papel."""

from datetime import datetime, timedelta
import hashlib
import secrets

from planejamento.dominio.conta import Papel, Sessao

DURACAO_SESSAO = timedelta(hours=8)
DURACAO_BLOQUEIO = timedelta(minutes=15)
LIMITE_FALHAS = 5

_PERMISSOES = {
    Papel.ADMINISTRACAO: frozenset({
        "plano:ler", "plano:editar", "tarefas:editar", "registros:ler",
        "registros:criar", "assistente:usar", "usuarios:gerir", "auditoria:ler",
    }),
    Papel.GESTAO: frozenset({
        "plano:ler", "plano:editar", "tarefas:editar", "registros:ler",
        "registros:criar", "assistente:usar",
    }),
    Papel.CONSULTA: frozenset({"plano:ler", "assistente:usar"}),
}


def permissoes(papel: Papel) -> frozenset[str]:
    return _PERMISSOES[papel]


def tem_permissao(papel: Papel, permissao: str) -> bool:
    return permissao in permissoes(papel)


def novo_token() -> str:
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("ascii")).hexdigest()


def criar_sessao(token: str, conta_id: int, agora: datetime) -> Sessao:
    return Sessao(hash_token(token), conta_id, agora, agora + DURACAO_SESSAO)


def sessao_valida(sessao: Sessao, agora: datetime) -> bool:
    return agora < sessao.expira_em


def usuario_bloqueado(bloqueado_ate: datetime | None, agora: datetime) -> bool:
    return bloqueado_ate is not None and agora < bloqueado_ate


def proxima_falha(falhas: int, agora: datetime) -> tuple[int, datetime | None]:
    total = falhas + 1
    return (0, agora + DURACAO_BLOQUEIO) if total >= LIMITE_FALHAS else (total, None)


