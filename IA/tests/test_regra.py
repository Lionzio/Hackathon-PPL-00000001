import pytest

from assistente_ia.contrato import (
    Intencao,
    ItemDeContexto,
    Pedido,
    TipoDeItem,
)
from assistente_ia.regra import (
    AJUDA,
    AVISO_DE_CORTE,
    NAO_ENCONTREI,
    responder_por_regra,
)
from assistente_ia.validacao import validar

COM_ITENS = (
    Intencao.SEMANA,
    Intencao.LACUNAS,
    Intencao.AVANCO,
    Intencao.ATENDIMENTOS,
    Intencao.REGISTROS,
)


def item(numero, texto="Prazo: 12/12/2026."):
    return ItemDeContexto(
        f"tarefa:{numero}", TipoDeItem.TAREFA, f"Etapa {numero}", texto
    )


@pytest.mark.parametrize("intencao", COM_ITENS)
def test_cada_intencao_mostra_o_contexto_e_cita_as_fontes(intencao):
    pedido = Pedido("?", intencao, (item(1), item(2)))

    resposta = responder_por_regra(pedido)

    assert "- Etapa 1: Prazo: 12/12/2026." in resposta.resposta
    assert resposta.fontes == ("tarefa:1", "tarefa:2")
    assert validar(resposta, pedido)


def test_ajuda_e_texto_fixo_mesmo_sem_contexto():
    resposta = responder_por_regra(Pedido("ajuda", Intencao.AJUDA))

    assert (resposta.resposta, resposta.fontes) == (AJUDA, ())
    assert len(AJUDA) <= 800


@pytest.mark.parametrize(
    "pedido",
    [
        Pedido("quanto há em caixa?", Intencao.NENHUMA, (item(1),)),
        Pedido("o que fazer?", Intencao.SEMANA),
    ],
)
def test_sem_correspondencia_ou_sem_dados_nao_encontra(pedido):
    resposta = responder_por_regra(pedido)

    assert (resposta.resposta, resposta.fontes) == (NAO_ENCONTREI, ())


def test_corta_em_linhas_inteiras_e_so_cita_o_que_apareceu():
    itens = tuple(item(n, "palavra " * 30) for n in range(1, 9))

    resposta = responder_por_regra(Pedido("?", Intencao.SEMANA, itens))

    assert len(resposta.resposta) <= 800
    assert resposta.resposta.endswith(AVISO_DE_CORTE)
    assert 0 < len(resposta.fontes) < 8
    assert resposta.resposta.count("\n- Etapa") == len(resposta.fontes)


@pytest.mark.parametrize("quantos", [1, 2])
def test_corta_a_primeira_linha_quando_ela_nao_cabe(quantos):
    itens = tuple(item(n, "palavra " * 200) for n in range(1, quantos + 1))

    resposta = responder_por_regra(Pedido("?", Intencao.SEMANA, itens))

    assert len(resposta.resposta) <= 800
    assert "palavra…" in resposta.resposta
    assert resposta.fontes == ("tarefa:1",)


def test_mostra_no_maximo_tres_registros():
    itens = tuple(item(n) for n in range(1, 6))

    resposta = responder_por_regra(Pedido("atas", Intencao.REGISTROS, itens))

    assert len(resposta.fontes) == 3
    assert resposta.resposta.endswith(AVISO_DE_CORTE)
