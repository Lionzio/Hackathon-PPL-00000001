"""Ordem de atendimento, trocas e metadados, com provedores falsos."""

import json
import logging

import pytest

from assistente_ia.contrato import (
    Consumo,
    FalhaDoProvedor,
    Gatilho,
    Intencao,
    ItemDeContexto,
    Origem,
    Pedido,
    RespostaGerada,
    TextoGerado,
    TipoDeItem,
)
from assistente_ia.fluxo import criar_atendente

ITEM = ItemDeContexto("meta:1", TipoDeItem.META, "Feira artesanal", "Prazo: 02/01/2027.")
PEDIDO = Pedido("Quando é a feira fictícia?", Intencao.NENHUMA, (ITEM,))
BOA = '{"resposta": "A feira é em 02/01/2027.", "fontes": ["meta:1"]}'
RUIM = '{"resposta": "A feira é em 31/12/2099.", "fontes": ["meta:1"]}'
DA_REGRA = RespostaGerada("Feira artesanal: Prazo: 02/01/2027.", ("meta:1",))
REFAZER = RespostaGerada("Refaça a pergunta sem dados pessoais.")


class ProvedorFalso:
    """Devolve o texto combinado ou levanta a falha combinada."""

    def __init__(self, origem: Origem, resultado: str | FalhaDoProvedor) -> None:
        self.origem = origem
        self.resultado = resultado
        self.conteudos: list[str] = []

    def gerar(self, instrucoes: str, conteudo: str) -> TextoGerado:
        self.conteudos.append(conteudo)
        if isinstance(self.resultado, FalhaDoProvedor):
            raise self.resultado
        return TextoGerado(self.resultado, Consumo(self.origem, "modelo-falso", 100, 20))


def atender(no_groq, no_gemini, pedido=PEDIDO, validar=None):
    groq = ProvedorFalso(Origem.GROQ, no_groq)
    gemini = ProvedorFalso(Origem.GEMINI, no_gemini)
    funcao = criar_atendente(
        (groq, gemini),
        tem_dado_pessoal=lambda texto: "@" in texto,
        resposta_para_dado_pessoal=REFAZER,
        validar=validar or (lambda gerada, _: "2099" not in gerada.resposta),
        responder_por_regra=lambda _: DA_REGRA,
    )
    return funcao(pedido), groq, gemini


FALHAS = {
    Gatilho.CHAVE_AUSENTE: FalhaDoProvedor(Gatilho.CHAVE_AUSENTE),
    Gatilho.TEMPO_ESGOTADO: FalhaDoProvedor(Gatilho.TEMPO_ESGOTADO),
    Gatilho.FALHA_DE_REDE_OU_SERVIDOR: FalhaDoProvedor(Gatilho.FALHA_DE_REDE_OU_SERVIDOR),
    Gatilho.LIMITE_ATINGIDO: FalhaDoProvedor(Gatilho.LIMITE_ATINGIDO),
    Gatilho.CHAVE_RECUSADA: FalhaDoProvedor(Gatilho.CHAVE_RECUSADA, alerta=True),
    Gatilho.FORA_DO_FORMATO: "isto não é JSON",
    Gatilho.REPROVADA_NA_VALIDACAO: RUIM,
}


def test_groq_responde_e_o_gemini_nao_e_chamado():
    atendimento, groq, gemini = atender(BOA, BOA)

    assert atendimento.origem is Origem.GROQ
    assert atendimento.resposta == "A feira é em 02/01/2027."
    assert atendimento.fontes == ("meta:1",)
    assert atendimento.gatilhos == ()
    assert atendimento.latencia_ms >= 0
    assert (len(groq.conteudos), len(gemini.conteudos)) == (1, 0)


@pytest.mark.parametrize("gatilho", FALHAS, ids=lambda g: g.value)
def test_cada_gatilho_no_groq_leva_ao_gemini(gatilho):
    atendimento, groq, gemini = atender(FALHAS[gatilho], BOA)

    assert atendimento.origem is Origem.GEMINI
    assert atendimento.gatilhos == (gatilho,)
    assert (len(groq.conteudos), len(gemini.conteudos)) == (1, 1)


@pytest.mark.parametrize("gatilho", FALHAS, ids=lambda g: g.value)
def test_cada_gatilho_no_gemini_leva_a_regra(gatilho):
    atendimento, groq, gemini = atender(FALHAS[Gatilho.LIMITE_ATINGIDO], FALHAS[gatilho])

    assert atendimento.origem is Origem.SISTEMA
    assert atendimento.resposta == DA_REGRA.resposta
    assert atendimento.fontes == DA_REGRA.fontes
    assert atendimento.gatilhos == (Gatilho.LIMITE_ATINGIDO, gatilho)
    assert (len(groq.conteudos), len(gemini.conteudos)) == (1, 1)


@pytest.mark.parametrize(
    "texto",
    [
        '{"resposta": "", "fontes": []}',
        '{"resposta": "Sem o campo de fontes."}',
        '{"resposta": "Fonte com tipo errado.", "fontes": [1]}',
        '["lista"]',
        '{"resposta": "cortada',
    ],
)
def test_g6_formatos_recusados(texto):
    atendimento, _, _ = atender(texto, BOA)

    assert atendimento.gatilhos == (Gatilho.FORA_DO_FORMATO,)


def test_g8_dado_pessoal_nao_sai_do_computador():
    pedido = Pedido("Fale com pessoa@exemplo.org", Intencao.NENHUMA, (ITEM,))

    atendimento, groq, gemini = atender(BOA, BOA, pedido)

    assert atendimento.resposta == REFAZER.resposta
    assert atendimento.origem is Origem.SISTEMA
    assert atendimento.gatilhos == (Gatilho.DADO_PESSOAL,)
    assert groq.conteudos == gemini.conteudos == []


COM_CONTATO = {
    "titulo": ItemDeContexto("tarefa:2", TipoDeItem.TAREFA, "Ligar a x@exemplo.org", "Sem data."),
    "texto": ItemDeContexto("registro:3", TipoDeItem.REGISTRO, "Ata", "Contato: x@exemplo.org"),
}


@pytest.mark.parametrize("onde", COM_CONTATO)
def test_item_com_dado_pessoal_nao_vai_a_provedor_nem_ao_validador(onde):
    vistos = []

    def validar(_, pedido):
        vistos.append(pedido.contexto)
        return False

    pedido = Pedido("O que há sobre a feira?", Intencao.REGISTROS, (COM_CONTATO[onde], ITEM))
    atendimento, groq, gemini = atender(BOA, BOA, pedido, validar)

    for conteudo in groq.conteudos + gemini.conteudos:
        assert [item["id"] for item in json.loads(conteudo)["contexto"]] == ["meta:1"]
        assert "exemplo.org" not in conteudo
    assert vistos == [(ITEM,), (ITEM,)]
    assert atendimento.origem is Origem.SISTEMA


@pytest.mark.parametrize("onde", COM_CONTATO)
def test_so_itens_com_dado_pessoal_vao_direto_a_regra_com_o_contexto_completo(onde):
    recebidos = []

    def regra(pedido):
        recebidos.append(pedido)
        return DA_REGRA

    groq = ProvedorFalso(Origem.GROQ, BOA)
    pedido = Pedido("O que há sobre a feira?", Intencao.REGISTROS, (COM_CONTATO[onde],))
    atendimento = criar_atendente(
        (groq,), lambda texto: "@" in texto, REFAZER, lambda *_: True, regra
    )(pedido)

    assert groq.conteudos == []
    assert recebidos == [pedido]
    assert atendimento.origem is Origem.SISTEMA
    assert atendimento.gatilhos == ()


def test_contexto_vazio_vai_direto_a_regra():
    atendimento, groq, gemini = atender(BOA, BOA, Pedido("Como começo?", Intencao.AJUDA))

    assert atendimento.origem is Origem.SISTEMA
    assert atendimento.gatilhos == ()
    assert groq.conteudos == gemini.conteudos == []


def test_resposta_reprovada_entra_no_consumo():
    atendimento, _, _ = atender(RUIM, BOA)

    assert [c.origem for c in atendimento.consumos] == [Origem.GROQ, Origem.GEMINI]
    assert sum(c.tokens_entrada for c in atendimento.consumos) == 200


def test_consumo_informado_na_falha_tambem_conta():
    consumo = Consumo(Origem.GROQ, "modelo-falso", 100, 0)

    atendimento, _, _ = atender(FalhaDoProvedor(Gatilho.FORA_DO_FORMATO, consumo), BOA)

    assert atendimento.consumos[0] == consumo


def test_erro_no_validador_reprova_a_resposta():
    def com_defeito(*_):
        raise KeyError("defeito")

    atendimento, _, _ = atender(BOA, BOA, validar=com_defeito)

    assert atendimento.origem is Origem.SISTEMA
    assert atendimento.gatilhos == (Gatilho.REPROVADA_NA_VALIDACAO,) * 2


def test_provedor_recebe_so_pergunta_e_contexto():
    _, groq, _ = atender(BOA, BOA)

    assert json.loads(groq.conteudos[0]) == {
        "pergunta": PEDIDO.pergunta,
        "contexto": [
            {"id": "meta:1", "titulo": "Feira artesanal", "texto": "Prazo: 02/01/2027."}
        ],
    }


def test_log_traz_so_metadados_e_alerta_na_chave_recusada(caplog):
    caplog.set_level(logging.DEBUG)

    atender(FALHAS[Gatilho.CHAVE_RECUSADA], RUIM)

    do_fluxo = [r for r in caplog.records if r.name == "assistente_ia.fluxo"]
    assert [(r.levelname, r.getMessage()) for r in do_fluxo] == [
        ("ERROR", "assistente: origem=groq gatilho=G5 detalhe=-"),
        ("INFO", "assistente: origem=gemini gatilho=G7 detalhe=-"),
    ]
    for texto in (PEDIDO.pergunta, "2099", "Prazo"):
        assert texto not in caplog.text


def test_atendimentos_seguidos_nao_se_misturam():
    respostas = iter([False, True])
    funcao = criar_atendente(
        (ProvedorFalso(Origem.GROQ, BOA),),
        tem_dado_pessoal=lambda _: False,
        resposta_para_dado_pessoal=REFAZER,
        validar=lambda *_: next(respostas),
        responder_por_regra=lambda _: DA_REGRA,
    )

    primeiro, segundo = funcao(PEDIDO), funcao(PEDIDO)

    assert primeiro.gatilhos == (Gatilho.REPROVADA_NA_VALIDACAO,)
    assert segundo.gatilhos == ()
    assert len(segundo.consumos) == 1
