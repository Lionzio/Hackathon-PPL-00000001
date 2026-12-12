"""Conexão e tabelas do SQLite."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

# As restrições repetem as regras básicas para que nenhum caminho de escrita
# deixe o banco em estado inválido.
TABELAS = """
CREATE TABLE IF NOT EXISTS plano (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    missao TEXT,
    visao TEXT,
    perguntas_puladas TEXT NOT NULL DEFAULT '[]'
);
CREATE TABLE IF NOT EXISTS objetivos (
    id INTEGER PRIMARY KEY,
    titulo TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS metas (
    id INTEGER PRIMARY KEY,
    objetivo_id INTEGER NOT NULL REFERENCES objetivos (id) ON DELETE CASCADE,
    descricao TEXT NOT NULL,
    medida TEXT,
    prazo TEXT,
    responsavel TEXT
);
CREATE TABLE IF NOT EXISTS tarefas (
    id INTEGER PRIMARY KEY,
    objetivo_id INTEGER NOT NULL REFERENCES objetivos (id) ON DELETE CASCADE,
    titulo TEXT NOT NULL,
    prazo TEXT,
    situacao TEXT NOT NULL DEFAULT 'a_fazer'
        CHECK (situacao IN ('a_fazer', 'concluida'))
);
CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY,
    tipo TEXT NOT NULL CHECK (tipo IN ('ata', 'atendimento')),
    data TEXT NOT NULL,
    texto TEXT,
    atividade TEXT,
    total INTEGER CHECK (total >= 0)
);
INSERT OR IGNORE INTO plano (id) VALUES (1);
"""


@contextmanager
def abrir(caminho: Path) -> Iterator[sqlite3.Connection]:
    """Abre uma transação: confirma no fim e desfaz tudo se houver erro (RN22)."""
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    try:
        with conexao:
            yield conexao
    finally:
        conexao.close()


def preparar(caminho: Path) -> None:
    """Cria as tabelas que ainda não existem, sem apagar dados."""
    with abrir(caminho) as conexao:
        conexao.executescript(TABELAS)
