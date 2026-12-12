"""Conexão com o PostgreSQL. As tabelas ficam em `Database/esquema.sql`."""

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import DictRow, dict_row

from planejamento.configuracao import ESQUEMA


@contextmanager
def abrir(banco: str) -> Iterator[psycopg.Connection[DictRow]]:
    """Abre uma transação: confirma no fim e desfaz tudo se houver erro (RN22)."""
    with psycopg.connect(banco, row_factory=dict_row, connect_timeout=5) as conexao:
        yield conexao


def preparar(banco: str) -> None:
    """Cria as tabelas que ainda não existem, sem apagar dados."""
    with abrir(banco) as conexao:
        conexao.execute(ESQUEMA.read_text(encoding="utf-8"))
