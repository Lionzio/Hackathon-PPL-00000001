"""MS-2: carga do cenário e das contas de demonstração."""

import secrets
from dataclasses import replace
from datetime import date

import pytest

from planejamento import semear as carga
from planejamento.aplicacao.senha import conferir
from planejamento.configuracao import ler_configuracao
from planejamento.dominio.erros import ErroDeNegocio
from planejamento.infra.banco import abrir
from planejamento.semear import semear

pytestmark = pytest.mark.usefixtures("scrypt_rapido")

TABELAS = [
    "plano",
    "objetivos",
    "metas",
    "tarefas",
    "registros",
    "usuarios",
    "sessoes",
    "auditoria",
    "interacoes_ia",
]


@pytest.fixture
def senha():
    return f"Aa{secrets.token_hex(8)}"


@pytest.fixture
def local(configuracao, monkeypatch, senha):
    """O comando usa o esquema temporário, nunca o banco da demonstração."""
    configuracao = replace(configuracao, senha_demo=senha)
    monkeypatch.setattr(carga, "ler_configuracao", lambda: configuracao)
    return configuracao


def ler_tudo(banco):
    with abrir(banco) as conexao:
        return {
            tabela: conexao.execute(f"SELECT * FROM {tabela} ORDER BY 1").fetchall()
            for tabela in TABELAS
        }


def usar_o_sistema(banco):
    """Deixa sobras de uso em todas as tabelas que a carga deve limpar."""
    with abrir(banco) as conexao:
        for comando in [
            "UPDATE plano SET missao = 'Outra', perguntas_puladas = '{prazo}'",
            "UPDATE usuarios SET falhas = 5, bloqueado_ate = now(), ativo = FALSE",
            "INSERT INTO tarefas (objetivo_id, titulo) VALUES (1, 'Tarefa')",
            "INSERT INTO registros (tipo, data, atividade, total)"
            " VALUES ('atendimento', '2026-12-11', 'Oficina', 12)",
            "INSERT INTO sessoes VALUES ('token', 1, now(), now() + interval '8 hours')",
            "INSERT INTO auditoria (quando, autor_id, acao, alvo_id)"
            " VALUES (now(), 1, 'desativar', 2)",
            "INSERT INTO interacoes_ia (sessao, quando, papel, origem, latencia_ms)"
            " VALUES ('token', now(), 'gestao', 'sistema', 10)",
        ]:
            conexao.execute(comando)


def sem_hash(dados):
    contas = [{**conta, "senha_hash": None} for conta in dados["usuarios"]]
    return {**dados, "usuarios": contas}


def test_ms2_6_carregar_de_novo_da_o_mesmo_estado(local, senha):
    semear(local.banco, local.cenario, senha)
    primeira = ler_tudo(local.banco)
    usar_o_sistema(local.banco)

    semear(local.banco, local.cenario, senha)

    segunda = ler_tudo(local.banco)
    assert sem_hash(segunda) == sem_hash(primeira)
    assert sum(r["total"] or 0 for r in segunda["registros"]) == 18
    assert [r["data"] for r in segunda["registros"]] == [
        date(2026, 12, 5),
        date(2026, 12, 10),
    ]
    [meta] = segunda["metas"]
    assert (meta["id"], meta["medida"], meta["prazo"]) == (1, "10 expositores", None)
    assert all(conta["ativo"] and conta["falhas"] == 0 for conta in segunda["usuarios"])
    assert segunda["sessoes"] == segunda["auditoria"] == segunda["interacoes_ia"] == []


def test_ms2_7_cada_papel_tem_uma_conta_que_entra_com_a_senha(local, senha):
    semear(local.banco, local.cenario, senha)

    contas = ler_tudo(local.banco)["usuarios"]
    assert [(conta["id"], conta["usuario"], conta["papel"]) for conta in contas] == [
        (1, "administracao.demo", "administracao"),
        (2, "gestao.demo", "gestao"),
        (3, "consulta.demo", "consulta"),
    ]
    assert all(conferir(senha, conta["senha_hash"]) for conta in contas)
    assert len({conta["senha_hash"] for conta in contas}) == 3


@pytest.mark.parametrize("recusada", [None, "curta-123"])
def test_ms2_5_senha_ausente_ou_curta_nao_apaga_nada(local, senha, monkeypatch, recusada):
    semear(local.banco, local.cenario, senha)
    usar_o_sistema(local.banco)
    antes = ler_tudo(local.banco)
    monkeypatch.setattr(
        carga, "ler_configuracao", lambda: replace(local, senha_demo=recusada)
    )

    with pytest.raises(SystemExit, match="SENHA_DEMO.*Nada foi apagado") as saida:
        carga.executar()

    assert "curta-123" not in str(saida.value)
    assert ler_tudo(local.banco) == antes


def test_ms2_5_a_senha_e_conferida_antes_de_abrir_o_banco(local):
    with pytest.raises(ErroDeNegocio):
        semear("host=banco.invalido", local.cenario, "curta-123")


def test_ms2_8_o_comando_nao_mostra_a_senha(local, senha, capsys):
    carga.executar()

    saida = capsys.readouterr()
    assert "carregados" in saida.out
    assert senha not in saida.out + saida.err


def test_ms2_8_a_configuracao_le_a_senha_sem_mostrar(monkeypatch, senha):
    monkeypatch.setenv("SENHA_DEMO", senha)

    configuracao = ler_configuracao()

    assert configuracao.senha_demo == senha
    assert senha not in repr(configuracao)


def test_sem_senha_de_demonstracao_a_configuracao_continua_valida(monkeypatch):
    monkeypatch.setenv("SENHA_DEMO", "")

    assert ler_configuracao().senha_demo is None
