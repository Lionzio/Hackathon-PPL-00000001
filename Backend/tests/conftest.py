"""Aplicação de teste: esquema temporário no banco e hoje fixo em 12/12/2026."""

import hashlib
from collections.abc import Iterator
from dataclasses import replace
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

import pytest
from assistente_ia.contrato import ConfiguracaoDaIA
from fastapi import FastAPI
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from planejamento.configuracao import Configuracao, ler_configuracao
from planejamento.infra.banco import abrir
from planejamento.principal import criar_app


class RelogioFixo:
    def hoje(self) -> date:
        return date(2026, 12, 12)

    def agora(self) -> datetime:
        return datetime(2026, 12, 12, 12, tzinfo=timezone(timedelta(hours=-3)))


@pytest.fixture
def banco() -> Iterator[str]:
    """Cada teste usa um esquema próprio, sem tocar nos dados da demonstração."""
    principal = ler_configuracao().banco
    esquema = f"teste_{uuid4().hex}"
    with abrir(principal) as conexao:
        conexao.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(esquema)))
    try:
        yield make_conninfo(principal, options=f"-c search_path={esquema}")
    finally:
        with abrir(principal) as conexao:
            conexao.execute(
                sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(esquema))
            )


@pytest.fixture
def configuracao(banco: str, tmp_path: Path) -> Configuracao:
    # Sem chaves: nenhum teste chama um provedor de verdade.
    return replace(
        ler_configuracao(), banco=banco, web=tmp_path / "sem-web", ia=ConfiguracaoDaIA()
    )


@pytest.fixture
def app(configuracao: Configuracao) -> FastAPI:
    return criar_app(configuracao, RelogioFixo())


@pytest.fixture
def cliente(app: FastAPI) -> TestClient:
    # Como no navegador, toda requisição de escrita leva a origem da própria aplicação.
    return TestClient(app, headers={"Origin": "http://testserver"})


@pytest.fixture
def scrypt_rapido(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reduz o custo do hash de senha. Com o custo real, cada senha leva cerca de 1 s."""
    original = hashlib.scrypt
    monkeypatch.setattr(
        hashlib,
        "scrypt",
        lambda senha, **parametros: original(senha, **{**parametros, "n": 2, "p": 1}),
    )
