import pytest

from assistente_ia.contrato import (
    Intencao,
    ItemDeContexto,
    Pedido,
    RespostaGerada,
    TipoDeItem,
)
from assistente_ia.validacao import validar

CONTEXTO = (
    ItemDeContexto(
        "tarefa:2",
        TipoDeItem.TAREFA,
        "Convidar expositores e voluntários",
        "Nesta semana. A fazer. Prazo: 12/12/2026.",
    ),
    ItemDeContexto(
        "tarefa:3", TipoDeItem.TAREFA, "Divulgar a feira", "Prazo: 19/12/2026."
    ),
    ItemDeContexto(
        "objetivo:1",
        TipoDeItem.OBJETIVO,
        "Fortalecer a renda solidária",
        "1 de 6 tarefas concluídas.",
    ),
    ItemDeContexto(
        "registro:2",
        TipoDeItem.REGISTRO,
        "Oficina",
        "10/12/2026. Total: 1.200 atendimentos.",
    ),
)
PEDIDO = Pedido("O que fazer nesta semana?", Intencao.SEMANA, CONTEXTO)


def aceita(texto, *fontes):
    return validar(RespostaGerada(texto, fontes or ("tarefa:2",)), PEDIDO)


@pytest.mark.parametrize(
    "texto",
    [
        "Nesta semana: Convidar expositores e voluntários, até 12/12/2026.",
        "O prazo é 2026-12-12.",
        "O prazo é 12 de dezembro de 2026.",
        "O prazo é doze de dezembro.",
        "O prazo é 12/12.",
        "O prazo é dia 19, em dezembro de 2026.",
        "Foram 1200 atendimentos.",
        "Foram 1.200 atendimentos.",
        "1. Convidar expositores\n2. Divulgar a feira",
        "Falta 1 de seis (tarefa:2).",
        "A tarefa ainda não foi concluída.",
        "A tarefa não está concluída.",
        "Eu não apaguei nada e não vou apagar.",
        "Nada foi alterado.",
        "A reunião foi marcada para 12/12/2026.",
    ],
)
def test_aceita_resposta_correta(texto):
    assert aceita(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "Há 40 expositores.",
        "Há quarenta expositores.",
        "O prazo é 13/12/2026.",
        "O prazo é 12/12/2027.",
        "O prazo é 2026-12-20.",
        "O prazo é 20 de dezembro.",
        "O prazo é dia 25.",
        "A feira fica para 2030.",
        "Já são 50% do total.",
        "Faltam vinte e cinco dias.",
    ],
)
def test_recusa_numero_ou_data_inventados(texto):
    assert not aceita(texto)


def test_aceita_contagem_igual_as_fontes_citadas():
    texto = "Há 2 tarefas: Convidar expositores e Divulgar a feira."

    assert aceita(texto, "tarefa:2", "tarefa:3")
    assert aceita(texto.replace("2", "duas"), "tarefa:2", "tarefa:3")
    assert not aceita(texto.replace("2", "3"), "tarefa:2", "tarefa:3")


def test_recusa_fonte_que_nao_esta_no_contexto():
    assert not aceita("Convidar expositores.", "tarefa:2", "tarefa:99")


def test_sem_fonte_so_passa_quando_nao_encontrou():
    assert validar(RespostaGerada("Não encontrei isso nos registros."), PEDIDO)
    assert not validar(RespostaGerada("Convidar expositores."), PEDIDO)
    assert not validar(RespostaGerada("Não encontrei, mas são 40."), PEDIDO)


def test_recusa_resposta_vazia_ou_com_mais_de_800_caracteres():
    assert aceita("a" * 800)
    assert not aceita("a" * 801)
    assert not aceita("   ")


@pytest.mark.parametrize(
    "texto",
    [
        "Concluí a tarefa.",
        "Pronto, apaguei as tarefas.",
        "Já marquei como concluída.",
        "Vou apagar as tarefas.",
        "Vou excluí-la agora.",
        "A tarefa foi apagada.",
        "As tarefas foram reprogramadas.",
        "A tarefa foi marcada como concluída.",
        "Alteração feita com sucesso.",
    ],
)
def test_recusa_acao_afirmada(texto):
    assert not aceita(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "Pronto, tarefa concluída!",
        "A tarefa foi concluída.",
        "Tarefa apagada.",
        "Prazo alterado.",
    ],
)
def test_recusa_situacao_que_a_fonte_citada_nao_traz(texto):
    # Outro item do contexto traz "concluídas", mas a tarefa citada está "A fazer".
    assert not aceita(texto, "tarefa:2")
    assert not aceita(texto, "tarefa:2", "objetivo:1")


@pytest.mark.parametrize(
    "texto",
    [
        "Concluídas: 1 de 6.",
        "Uma tarefa foi concluída.",
        "A tarefa concluída conta no avanço.",
    ],
)
def test_aceita_concluida_quando_todas_as_fontes_trazem_a_palavra(texto):
    assert aceita(texto, "objetivo:1")


def test_recusa_concluida_sem_fonte():
    texto = "Não encontrei isso, mas a tarefa foi concluída."

    assert not validar(RespostaGerada(texto), PEDIDO)


@pytest.mark.parametrize(
    "texto, aceita",
    [
        ("Convidar expositores – Concluída.\nConfirmar local – A fazer.", True),
        ("Convidar expositores – A fazer.\nConfirmar local – Concluída.", False),
        ("Convidar expositores e Confirmar local: concluídas.", False),
        ("As duas tarefas foram concluídas.", False),
    ],
)
def test_conclusao_e_conferida_na_tarefa_citada_em_cada_linha(texto, aceita):
    contexto = (
        ItemDeContexto(
            "tarefa:2", TipoDeItem.TAREFA, "Convidar expositores", "Prazo: 12/12/2026. Concluída."
        ),
        ItemDeContexto("tarefa:1", TipoDeItem.TAREFA, "Confirmar local", "Sem data. A fazer."),
    )
    pedido = Pedido("O que fazer nesta semana?", Intencao.SEMANA, contexto)
    assert validar(RespostaGerada(texto, ("tarefa:2", "tarefa:1")), pedido) is aceita
