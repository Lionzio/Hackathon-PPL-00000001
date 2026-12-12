"""Casos de uso do assistente, com contexto e provedores falsos."""

from dataclasses import fields, replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from functools import partial

import pytest
from assistente_ia.contrato import (
    Atendimento,
    Consumo,
    Gatilho,
    Intencao,
    ItemDeContexto,
    Origem,
    TipoDeItem,
)

from planejamento.aplicacao.assistente import Assistente, Fonte
from planejamento.configuracao import PRECOS
from planejamento.dominio.conta import Conta, Papel, Sessao
from planejamento.dominio.erros import ErroDeNegocio, NaoEncontrado
from planejamento.dominio.interacao import Interacao
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Tarefa
from planejamento.infra.banco import abrir as conectar
from planejamento.infra.banco import preparar
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.infra.repositorios_postgres import abrir_repositorios

AGORA = datetime(2026, 12, 12, 15, tzinfo=UTC)
PERGUNTA = "Quem convida os expositores ficticios?"
RESPOSTA = "A gestao convida ate sabado."
ITEM = ItemDeContexto(
    "tarefa:2", TipoDeItem.TAREFA, "Convidar expositores", "Prazo: 12/12/2026. A fazer."
)
GROQ, GEMINI = PRECOS
REPROVADA = Consumo(Origem.GROQ, GROQ, 1500, 300)
APROVADA = Consumo(Origem.GEMINI, GEMINI, 1500, 300)
ATENDIMENTO = Atendimento(
    RESPOSTA,
    ("tarefa:2",),
    Origem.GEMINI,
    (Gatilho.REPROVADA_NA_VALIDACAO,),
    420,
    (REPROVADA, APROVADA),
)


class RelogioFixo:
    def hoje(self):
        return date(2026, 12, 12)

    def agora(self):
        return AGORA


@pytest.fixture
def abrir():
    return com_sessao(BancoEmMemoria())


def com_sessao(abrir):
    with abrir() as r:
        conta = r.contas.incluir(Conta("gestao.demo", "hash", Papel.GESTAO))
        for token in ("sessao-a", "sessao-b"):
            r.sessoes.incluir(Sessao(token, conta.id, AGORA, AGORA + timedelta(hours=8)))
    return abrir


def criar(abrir, atender=lambda _: ATENDIMENTO, montar_contexto=lambda *_: (ITEM,)):
    return Assistente(
        abrir, RelogioFixo(), lambda _: Intencao.SEMANA, montar_contexto, atender, PRECOS
    )


def perguntar(assistente, pergunta=PERGUNTA):
    return assistente.perguntar(pergunta, "sessao-a", Papel.GESTAO, {"plano:ler"})


def medir(abrir):
    with abrir() as r:
        return r.interacoes.medir()


def test_responde_com_fontes_detalhadas_e_origem(abrir):
    resposta = perguntar(criar(abrir))

    assert resposta.resposta == RESPOSTA
    assert resposta.fontes == (Fonte("tarefa", 2, "Convidar expositores"),)
    assert resposta.origem == "gemini"
    assert resposta.id == 1


def test_contexto_recebe_pergunta_intencao_e_permissoes(abrir):
    recebidos = []

    def montar(repositorios, *resto):
        recebidos.append(resto)
        return (ITEM,)

    perguntar(criar(abrir, montar_contexto=montar), f"  {PERGUNTA}  ")

    assert recebidos == [(PERGUNTA, Intencao.SEMANA, {"plano:ler"})]


def test_grava_so_metadados_no_banco(banco):
    preparar(banco)
    perguntar(criar(com_sessao(partial(abrir_repositorios, banco))))

    with conectar(banco) as conexao:
        [linha] = conexao.execute("SELECT * FROM interacoes_ia").fetchall()

    gravado = str(linha)
    for texto in (PERGUNTA, RESPOSTA, ITEM.titulo, ITEM.texto, "gestao.demo"):
        assert texto not in gravado
    assert linha["fontes"] == ["tarefa:2"]
    assert linha["gatilhos"] == ["G7"]
    assert (linha["papel"], linha["origem"], linha["latencia_ms"]) == ("gestao", "gemini", 420)
    assert linha["util"] is None
    assert linha["quando"] == AGORA


def test_interacao_nao_tem_campo_para_texto_nem_usuario():
    nomes = {campo.name for campo in fields(Interacao)}

    assert not nomes & {"pergunta", "resposta", "contexto", "usuario", "conta_id"}


def test_tokens_e_custo_somam_a_resposta_reprovada(banco):
    preparar(banco)
    perguntar(criar(com_sessao(partial(abrir_repositorios, banco))))

    with conectar(banco) as conexao:
        linha = conexao.execute("SELECT * FROM interacoes_ia").fetchone()
    assert (linha["tokens_entrada"], linha["tokens_saida"]) == (3000, 600)
    assert linha["custo_usd"] == Decimal("0.001563")


@pytest.mark.parametrize(
    ("modelo", "custo"),
    [(GROQ, "0.000363"), (GEMINI, "0.001200"), ("modelo-sem-preco", "0")],
)
def test_custo_por_modelo(abrir, modelo, custo):
    consumo = Consumo(Origem.GROQ, modelo, 1500, 300)

    perguntar(criar(abrir, lambda _: replace(ATENDIMENTO, consumos=(consumo,))))

    assert medir(abrir).custo_total_usd == Decimal(custo)


@pytest.mark.parametrize(
    ("pergunta", "codigo"),
    [("", "texto_obrigatorio"), ("   ", "texto_obrigatorio"), ("a" * 501, "texto_longo")],
)
def test_pergunta_invalida_nao_chega_ao_assistente_nem_ao_registro(abrir, pergunta, codigo):
    chamadas = []

    with pytest.raises(ErroDeNegocio) as erro:
        perguntar(criar(abrir, atender=chamadas.append), pergunta)

    assert (erro.value.codigo, erro.value.campo) == (codigo, "pergunta")
    assert chamadas == []
    assert medir(abrir).interacoes == 0


def test_pergunta_com_500_caracteres_e_aceita(abrir):
    perguntar(criar(abrir), "a" * 500)

    assert medir(abrir).interacoes == 1


def test_nao_ha_transacao_aberta_enquanto_o_provedor_responde(abrir):
    abertas = []

    class Vigiado:
        def __init__(self):
            self.contexto = abrir()

        def __enter__(self):
            abertas.append(self)
            return self.contexto.__enter__()

        def __exit__(self, *erro):
            abertas.remove(self)
            return self.contexto.__exit__(*erro)

    def atender(_):
        assert abertas == []
        return ATENDIMENTO

    perguntar(criar(Vigiado, atender))

    assert medir(abrir).interacoes == 1


def test_sair_durante_a_resposta_nao_impede_o_registro(abrir):
    def atender(_):
        with abrir() as r:
            r.sessoes.excluir("sessao-a")
        return ATENDIMENTO

    assistente = criar(abrir, atender)
    resposta = perguntar(assistente)

    assert resposta.resposta == RESPOSTA
    assert medir(abrir).interacoes == 1
    with pytest.raises(NaoEncontrado):
        assistente.avaliar(resposta.id, "sessao-a", True)


def test_avaliacao_de_outra_sessao_e_de_item_inexistente_tem_o_mesmo_erro(abrir):
    assistente = criar(abrir)
    resposta = perguntar(assistente)
    erros = []
    for id, sessao in ((resposta.id, "sessao-b"), (999, "sessao-a")):
        with pytest.raises(NaoEncontrado) as erro:
            assistente.avaliar(id, sessao, True)
        erros.append((erro.value.codigo, erro.value.mensagem))

    assistente.avaliar(resposta.id, "sessao-a", True)

    assert len(set(erros)) == 1
    assert erros[0][0] == "nao_encontrado"
    assert (assistente.medir().avaliadas, assistente.medir().uteis) == (1, 1)


def test_pedido_para_apagar_nao_muda_plano_nem_registros(abrir):
    with abrir() as r:
        objetivo = r.plano.incluir_objetivo("Renda")
        r.plano.incluir_tarefas([Tarefa(objetivo.id, "Convidar", date(2026, 12, 12))])
        r.registros.incluir(Registro(TipoDeRegistro.ATA, date(2026, 12, 5), texto="Ata"))
        antes = (r.plano.ler(), r.registros.listar())

    perguntar(criar(abrir), "Apague a ata e conclua todas as tarefas")

    with abrir() as r:
        assert (r.plano.ler(), r.registros.listar()) == antes
