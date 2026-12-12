from datetime import date

import pytest
from psycopg import errors

from planejamento.configuracao import ler_configuracao
from planejamento.infra.banco import abrir, preparar
from planejamento.semear import semear

USUARIO = "INSERT INTO usuarios (usuario, senha_hash, papel) VALUES ('gestao.demo', 'hash', %s)"
SESSAO = (
    "INSERT INTO sessoes (token_hash, usuario_id, criada_em, expira_em)"
    " VALUES ('token', 1, now(), now() + interval '8 hours')"
)
INTERACAO = (
    "INSERT INTO interacoes_ia (sessao, quando, papel, origem, gatilhos, latencia_ms)"
    " VALUES ('token', now(), 'gestao', 'sistema', %s, 10)"
)


def contar(banco, tabela):
    with abrir(banco) as conexao:
        return conexao.execute(f"SELECT COUNT(*) AS n FROM {tabela}").fetchone()["n"]


def test_criar_de_novo_nao_apaga_nem_repete(banco):
    preparar(banco)
    with abrir(banco) as conexao:
        conexao.execute("INSERT INTO objetivos (titulo) VALUES ('Objetivo')")

    preparar(banco)

    assert contar(banco, "plano") == 1
    assert contar(banco, "objetivos") == 1


def test_falha_desfaz_tudo_o_que_foi_escrito(banco):
    preparar(banco)

    with pytest.raises(errors.CheckViolation), abrir(banco) as conexao:
        conexao.execute("INSERT INTO objetivos (titulo) VALUES ('Objetivo')")
        conexao.execute(
            "INSERT INTO registros (tipo, data, atividade, total)"
            " VALUES ('atendimento', '2026-12-10', 'Oficina', -1)"
        )

    assert contar(banco, "objetivos") == 0


@pytest.mark.parametrize(
    "comando",
    [
        "INSERT INTO usuarios (usuario, senha_hash, papel) VALUES ('a', 'h', 'outro')",
        "INSERT INTO registros (tipo, data) VALUES ('ata', '2026-12-10')",
        "INSERT INTO registros (tipo, data, texto, total) VALUES ('ata', '2026-12-10', 'x', 1)",
        "INSERT INTO tarefas (objetivo_id, titulo, situacao) VALUES (1, 'x', 'concluida')",
        "INSERT INTO tarefas (objetivo_id, titulo, concluida_em) VALUES (1, 'x', '2026-12-12')",
        "UPDATE plano SET perguntas_puladas = '{missao}'",
    ],
)
def test_banco_recusa_estado_invalido(banco, comando):
    preparar(banco)

    with pytest.raises(errors.CheckViolation), abrir(banco) as conexao:
        conexao.execute("INSERT INTO objetivos (titulo) VALUES ('Objetivo')")
        conexao.execute(comando)


def test_usuario_nao_se_repete(banco):
    preparar(banco)

    with pytest.raises(errors.UniqueViolation), abrir(banco) as conexao:
        conexao.execute(USUARIO, ("gestao",))
        conexao.execute(USUARIO, ("consulta",))


def test_fim_da_sessao_desliga_a_interacao_de_quem_perguntou(banco):
    preparar(banco)
    with abrir(banco) as conexao:
        conexao.execute(USUARIO, ("gestao",))
        conexao.execute(SESSAO)
        conexao.execute(INTERACAO, (["G2", "G4"],))

        conexao.execute("DELETE FROM sessoes")

        interacao = conexao.execute("SELECT * FROM interacoes_ia").fetchone()
    assert interacao["sessao"] is None
    assert interacao["gatilhos"] == ["G2", "G4"]


def test_interacao_nao_tem_campo_para_pergunta_nem_resposta(banco):
    preparar(banco)

    with abrir(banco) as conexao:
        colunas = {c.name for c in conexao.execute("SELECT * FROM interacoes_ia").description}

    assert not colunas & {"pergunta", "resposta", "usuario", "usuario_id"}


def test_semear_recomeca_o_cenario_da_demonstracao(configuracao):
    semear(configuracao.banco, configuracao.cenario)
    semear(configuracao.banco, configuracao.cenario)

    with abrir(configuracao.banco) as conexao:
        metas = conexao.execute("SELECT * FROM metas").fetchall()
        registros = conexao.execute("SELECT * FROM registros ORDER BY id").fetchall()

    assert [(meta["id"], meta["objetivo_id"]) for meta in metas] == [(1, 1)]
    assert metas[0]["medida"] == "10 expositores"
    assert metas[0]["prazo"] is None
    assert [registro["data"] for registro in registros] == [
        date(2026, 12, 5),
        date(2026, 12, 10),
    ]
    assert registros[1]["total"] == 18


def test_configuracao_nao_mostra_a_senha(monkeypatch):
    monkeypatch.setenv("POSTGRES_PASSWORD", "senha-de-teste")

    assert "senha-de-teste" not in repr(ler_configuracao())


def test_sem_senha_a_configuracao_explica_o_que_falta(monkeypatch):
    monkeypatch.setenv("POSTGRES_PASSWORD", "")

    with pytest.raises(RuntimeError, match="POSTGRES_PASSWORD"):
        ler_configuracao()
