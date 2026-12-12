import sqlite3

import pytest

from planejamento.infra.banco import abrir, preparar
from planejamento.semear import semear


def contar(banco, tabela):
    with abrir(banco) as conexao:
        return conexao.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]


def test_banco_inicia_com_um_plano_vazio(tmp_path):
    banco = tmp_path / "teste.db"

    preparar(banco)
    preparar(banco)

    assert contar(banco, "plano") == 1
    assert contar(banco, "objetivos") == 0


def test_falha_desfaz_tudo_o_que_foi_escrito(tmp_path):
    banco = tmp_path / "teste.db"
    preparar(banco)

    with pytest.raises(sqlite3.IntegrityError), abrir(banco) as conexao:
        conexao.execute("INSERT INTO objetivos (titulo) VALUES ('Objetivo')")
        conexao.execute(
            "INSERT INTO registros (tipo, data, total) VALUES ('atendimento', '2026-12-10', -1)"
        )

    assert contar(banco, "objetivos") == 0


def test_semear_recomeca_o_cenario_da_demonstracao(configuracao):
    semear(configuracao.banco, configuracao.cenario)
    semear(configuracao.banco, configuracao.cenario)

    with abrir(configuracao.banco) as conexao:
        meta = conexao.execute("SELECT * FROM metas").fetchall()
        total = conexao.execute("SELECT SUM(total) FROM registros").fetchone()[0]

    assert len(meta) == 1
    assert meta[0]["medida"] == "10 expositores"
    assert meta[0]["prazo"] is None
    assert total == 18
