"""Registro do uso do assistente, em memória e no PostgreSQL."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from functools import partial

import pytest
from psycopg import errors

from planejamento.dominio.conta import Conta, Papel, Sessao
from planejamento.dominio.interacao import Interacao, Metricas, TipoDeInteracao
from planejamento.infra.banco import abrir as conectar
from planejamento.infra.banco import preparar
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.infra.repositorios_postgres import abrir_repositorios

AGORA = datetime(2026, 12, 12, 15, tzinfo=UTC)


@pytest.fixture(params=["memoria", "postgres"])
def abrir(request):
    if request.param == "memoria":
        abrir = BancoEmMemoria()
    else:
        banco = request.getfixturevalue("banco")
        preparar(banco)
        abrir = partial(abrir_repositorios, banco)
    with abrir() as r:
        conta = r.contas.incluir(Conta("gestao.demo", "hash", Papel.GESTAO))
        for token in ("sessao-a", "sessao-b"):
            r.sessoes.incluir(Sessao(token, conta.id, AGORA, AGORA + timedelta(hours=8)))
    return abrir


def interacao(origem="groq", gatilhos=(), latencia_ms=100, sessao="sessao-a", **campos):
    return Interacao(sessao, AGORA, Papel.GESTAO, origem, gatilhos, latencia_ms, **campos)


def test_so_a_sessao_que_perguntou_avalia(abrir):
    with abrir() as r:
        salva = r.interacoes.incluir(interacao())

    with abrir() as r:
        assert not r.interacoes.avaliar(salva.id, "sessao-b", True)
        assert not r.interacoes.avaliar(salva.id + 1, "sessao-a", True)
        assert r.interacoes.medir().avaliadas == 0

        assert r.interacoes.avaliar(salva.id, "sessao-a", True)
        assert r.interacoes.medir().uteis == 1

        # A pessoa pode mudar de ideia: vale a última marca.
        assert r.interacoes.avaliar(salva.id, "sessao-a", False)
        metricas = r.interacoes.medir()
    assert (metricas.avaliadas, metricas.uteis) == (1, 0)


@pytest.mark.parametrize(
    "encerrar",
    [
        lambda r: r.sessoes.excluir("sessao-a"),
        lambda r: r.sessoes.excluir_da_conta(1),
        lambda r: r.sessoes.excluir_vencidas(AGORA + timedelta(hours=9)),
    ],
    ids=["sair", "desativar", "vencer"],
)
def test_sessao_encerrada_nao_avalia_e_a_interacao_continua_nas_metricas(abrir, encerrar):
    with abrir() as r:
        salva = r.interacoes.incluir(interacao())
    with abrir() as r:
        encerrar(r)

    with abrir() as r:
        assert not r.interacoes.avaliar(salva.id, "sessao-a", True)
        assert r.interacoes.medir().interacoes == 1


def test_sessao_encerrada_durante_a_resposta_grava_sem_sessao(abrir):
    with abrir() as r:
        r.sessoes.excluir("sessao-a")

    with abrir() as r:
        salva = r.interacoes.incluir(interacao())

    assert salva.sessao is None
    assert salva.id is not None


def test_metricas_sem_interacoes(abrir):
    with abrir() as r:
        assert r.interacoes.medir() == Metricas(
            interacoes=0,
            por_origem={"groq": 0, "gemini": 0, "sistema": 0},
            por_gatilho={},
            avaliadas=0,
            uteis=0,
            custo_total_usd=Decimal(0),
            latencia_p95_ms=None,
        )


def test_metricas_com_20_interacoes(abrir):
    custo = Decimal("0.000363")
    with abrir() as r:
        for n in range(1, 21):
            if n <= 12:
                item = interacao(latencia_ms=n * 10, custo_usd=custo, util=n <= 4)
            elif n <= 16:
                item = interacao("gemini", ("G4",), n * 10)
            else:
                item = interacao("sistema", ("G1", "G1"), n * 10)
            r.interacoes.incluir(item)

    with abrir() as r:
        assert r.interacoes.medir() == Metricas(
            interacoes=20,
            por_origem={"groq": 12, "gemini": 4, "sistema": 4},
            por_gatilho={"G1": 8, "G4": 4},
            avaliadas=12,
            uteis=4,
            custo_total_usd=12 * custo,
            latencia_p95_ms=190,
        )


def test_sugestao_fica_fora_das_metricas_e_da_avaliacao(abrir):
    with abrir() as r:
        pergunta = r.interacoes.incluir(interacao(latencia_ms=10))
        antes = r.interacoes.medir()
        sugestao = r.interacoes.incluir(
            interacao(
                "gemini", ("G4",), 9_000, custo_usd=Decimal("0.5"), tipo=TipoDeInteracao.SUGESTAO
            )
        )

    with abrir() as r:
        assert r.interacoes.medir() == antes
        assert not r.interacoes.avaliar(sugestao.id, "sessao-a", True)
        assert r.interacoes.avaliar(pergunta.id, "sessao-a", True)


def test_banco_guarda_o_tipo_e_recusa_outro(banco):
    preparar(banco)
    sugestao = interacao(sessao=None, tipo=TipoDeInteracao.SUGESTAO)
    with abrir_repositorios(banco) as r:
        r.interacoes.incluir(interacao(sessao=None))
        r.interacoes.incluir(sugestao)

    with conectar(banco) as conexao:
        linhas = conexao.execute("SELECT tipo FROM interacoes_ia ORDER BY id").fetchall()
    assert [linha["tipo"] for linha in linhas] == ["pergunta", "sugestao"]
    with pytest.raises(errors.CheckViolation), conectar(banco) as conexao:
        conexao.execute("UPDATE interacoes_ia SET tipo = 'outro'")


def test_banco_antigo_recebe_a_coluna_sem_perder_dados(banco):
    preparar(banco)
    with abrir_repositorios(banco) as r:
        r.interacoes.incluir(interacao(sessao=None))
    with conectar(banco) as conexao:
        conexao.execute("ALTER TABLE interacoes_ia DROP COLUMN tipo")

    preparar(banco)
    preparar(banco)

    with conectar(banco) as conexao:
        [linha] = conexao.execute("SELECT tipo, latencia_ms FROM interacoes_ia").fetchall()
    assert linha == {"tipo": "pergunta", "latencia_ms": 100}
    with pytest.raises(errors.CheckViolation), conectar(banco) as conexao:
        conexao.execute("UPDATE interacoes_ia SET tipo = 'outro'")
