"""IA-02: o que entra no contexto do assistente, por intenção e por permissão."""

from datetime import date, datetime

import pytest
from assistente_ia.contrato import Intencao

from planejamento.aplicacao.contexto import montar_contexto
from planejamento.dominio.acesso import permissoes
from planejamento.dominio.conta import Papel
from planejamento.dominio.plano import Meta
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Situacao, Tarefa
from planejamento.infra.banco import preparar
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.infra.repositorios_postgres import abrir_repositorios

GESTAO = permissoes(Papel.GESTAO)
CONSULTA = permissoes(Papel.CONSULTA)


class Sabado:
    """12/12/2026: a semana vai de 07/12 a 13/12."""

    def hoje(self):
        return date(2026, 12, 12)

    def agora(self):
        return datetime(2026, 12, 12, 12)


@pytest.fixture(params=["memoria", "postgres"])
def repos(request):
    if request.param == "memoria":
        abrir = BancoEmMemoria()
    else:
        banco = request.getfixturevalue("banco")
        preparar(banco)
        abrir = lambda: abrir_repositorios(banco)  # noqa: E731
    with abrir() as repositorios:
        yield repositorios


@pytest.fixture
def objetivo(repos):
    return repos.plano.incluir_objetivo("Fortalecer a renda solidária").id


def montar(repos, intencao, pergunta="", permitido=GESTAO):
    return montar_contexto(Sabado(), repos, pergunta, intencao, permitido)


def textos(itens):
    return [(item.titulo, item.texto) for item in itens]


def test_semana_segue_os_grupos_da_tela(repos, objetivo):
    feita = {"situacao": Situacao.CONCLUIDA, "concluida_em": date(2026, 12, 8)}
    repos.plano.incluir_tarefas(
        [
            Tarefa(objetivo, "Sem data", None),
            Tarefa(objetivo, "Sem data e feita", None, **feita),
            Tarefa(objetivo, "Feita na segunda", date(2026, 12, 7), **feita),
            Tarefa(objetivo, "Para domingo", date(2026, 12, 13)),
            Tarefa(objetivo, "Para hoje", date(2026, 12, 12)),
            Tarefa(objetivo, "Era para ontem", date(2026, 12, 11)),
            Tarefa(objetivo, "Outra semana", date(2026, 12, 14)),
            Tarefa(objetivo, "Feita antes", date(2026, 12, 6), **feita),
        ]
    )
    assert textos(montar(repos, Intencao.SEMANA)) == [
        ("Era para ontem", "Atrasada. Prazo: 11/12/2026. A fazer."),
        ("Para hoje", "Desta semana. Prazo: 12/12/2026. A fazer."),
        ("Para domingo", "Desta semana. Prazo: 13/12/2026. A fazer."),
        ("Feita na segunda", "Desta semana. Prazo: 07/12/2026. Concluída."),
        ("Sem data", "Sem data. A fazer."),
    ]


def test_semana_vazia_mostra_os_objetivos(repos, objetivo):
    (item,) = montar(repos, Intencao.SEMANA)
    assert item.id == f"objetivo:{objetivo}"
    assert item.texto == "Nenhuma tarefa nesta semana. Sem plano de ação."


def test_lacunas_primeiro_e_na_ordem_da_regra(repos, objetivo):
    repos.plano.incluir_meta(
        Meta(objetivo, "Completa", "10 expositores", date(2027, 1, 2), "coordenação de eventos")
    )
    repos.plano.incluir_meta(Meta(objetivo, "Sem nada"))
    assert textos(montar(repos, Intencao.LACUNAS)) == [
        ("Sem nada", "Incompleta. Falta: medida, prazo, responsável."),
        (
            "Completa",
            "Completa: nada falta. Prazo: 02/01/2027. Responsável: coordenação de eventos."
            " Medida: 10 expositores.",
        ),
    ]


def test_avanco_conta_as_tarefas_do_objetivo(repos, objetivo):
    repos.plano.incluir_tarefas(
        [
            Tarefa(objetivo, "A", None, Situacao.CONCLUIDA, date(2026, 12, 12)),
            Tarefa(objetivo, "B", None),
        ]
    )
    (item,) = montar(repos, Intencao.AVANCO)
    assert item.texto == "1 de 2 tarefas concluídas."


@pytest.fixture
def registros(repos):
    for registro in (
        Registro(TipoDeRegistro.ATA, date(2026, 12, 5), texto="Reunião da feira: SEGREDO."),
        Registro(TipoDeRegistro.ATENDIMENTO, date(2026, 12, 10), atividade="Oficina", total=18),
        Registro(TipoDeRegistro.ATENDIMENTO, date(2026, 12, 12), atividade="Roda", total=12),
    ):
        repos.registros.incluir(registro)


def test_atendimentos_trazem_o_total_e_os_relatorios(repos, registros):
    assert textos(montar(repos, Intencao.ATENDIMENTOS)) == [
        ("Total de atendimentos", "30 atendimentos registrados no total."),
        ("Atendimento de 12/12/2026", "12 atendimentos. Roda."),
        ("Atendimento de 10/12/2026", "18 atendimentos. Oficina."),
    ]


def test_registros_por_termo_ou_os_mais_recentes(repos, registros):
    achados = montar(repos, Intencao.REGISTROS, "O que foi decidido nas reuniões?")
    assert [item.titulo for item in achados] == ["Ata de 05/12/2026"]
    assert len(montar(repos, Intencao.REGISTROS, "Mostre as atas")) == 3


def test_sem_intencao_procura_pelos_termos(repos, objetivo, registros):
    repos.plano.incluir_meta(Meta(objetivo, "Realizar uma feira artesanal"))
    repos.plano.incluir_tarefas([Tarefa(objetivo, "Divulgar a feira", None)])
    itens = montar(repos, Intencao.NENHUMA, "Fale da feira")
    assert [item.tipo.value for item in itens] == ["meta", "tarefa", "registro"]
    assert montar(repos, Intencao.NENHUMA, "Quanto dinheiro temos em caixa?") == ()


@pytest.mark.parametrize("intencao", list(Intencao))
def test_consulta_nunca_le_atas_nem_relatorios(repos, objetivo, registros, intencao, monkeypatch):
    def proibido(*_):
        raise AssertionError("Consulta não pode ler registros")

    monkeypatch.setattr(type(repos.registros), "listar", proibido)
    monkeypatch.setattr(type(repos.registros), "buscar", proibido)
    itens = montar(repos, intencao, "reunião da feira e oficina", CONSULTA)
    assert "SEGREDO" not in str(itens)
    assert "Oficina" not in str(itens)
    if intencao is Intencao.ATENDIMENTOS:
        assert [item.id for item in itens] == ["painel:0"]


def test_limita_a_oito_itens(repos, objetivo):
    repos.plano.incluir_tarefas([Tarefa(objetivo, f"T{n}", None) for n in range(9)])
    assert len(montar(repos, Intencao.SEMANA)) == 8


def test_textos_longos_cabem_sem_perder_prazo_nem_lacunas(repos, objetivo):
    for _ in range(8):
        repos.plano.incluir_meta(Meta(objetivo, "d" * 500, "m" * 500, None, "r" * 500))
    itens = montar(repos, Intencao.LACUNAS)
    assert itens
    assert sum(len(i.id) + len(i.titulo) + len(i.texto) for i in itens) <= 4_000
    assert all(i.texto.startswith("Incompleta. Falta: prazo.") for i in itens)
    assert all(i.titulo.endswith("…") and i.texto.endswith("…") for i in itens)


def test_ata_longa_comeca_perto_do_termo(repos):
    texto = "abertura " * 200 + "a barraca azul foi escolhida " + "encerramento " * 200
    repos.registros.incluir(Registro(TipoDeRegistro.ATA, date(2026, 12, 5), texto=texto))
    (item,) = montar(repos, Intencao.REGISTROS, "ata da barraca")
    assert "barraca azul" in item.texto
    assert len(item.texto) <= 800
