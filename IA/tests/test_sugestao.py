"""Sugestão de redação da meta (H7 e MS-7), sem internet."""

import json
import logging

import pytest

from assistente_ia.contrato import Consumo, FalhaDoProvedor, Gatilho, Origem
from assistente_ia.provedores import criar_gemini, criar_groq
from assistente_ia.sugestao import INSTRUCOES, criar_sugestor
from conftest import ServidorFalso
from test_fluxo import ProvedorFalso

META = "Fazer feira com 10 expositores ate 02/01/2027"
OBJETIVO = "Fortalecer a renda de 25 familias"
SUGESTAO = "Realizar uma feira artesanal com 10 expositores até 02/01/2027."


def em_json(texto: str) -> str:
    return json.dumps({"resposta": texto, "fontes": []})


BOA = em_json(SUGESTAO)
FALHAS = {
    Gatilho.CHAVE_AUSENTE: FalhaDoProvedor(Gatilho.CHAVE_AUSENTE),
    Gatilho.TEMPO_ESGOTADO: FalhaDoProvedor(Gatilho.TEMPO_ESGOTADO),
    Gatilho.FALHA_DE_REDE_OU_SERVIDOR: FalhaDoProvedor(Gatilho.FALHA_DE_REDE_OU_SERVIDOR),
    Gatilho.LIMITE_ATINGIDO: FalhaDoProvedor(Gatilho.LIMITE_ATINGIDO),
    Gatilho.CHAVE_RECUSADA: FalhaDoProvedor(Gatilho.CHAVE_RECUSADA, alerta=True),
    Gatilho.FORA_DO_FORMATO: "isto não é JSON",
    Gatilho.REPROVADA_NA_VALIDACAO: em_json("Realizar uma feira com 50 expositores."),
}


def sugerir(no_groq, no_gemini=BOA, meta=META, objetivo=OBJETIVO):
    groq = ProvedorFalso(Origem.GROQ, no_groq)
    gemini = ProvedorFalso(Origem.GEMINI, no_gemini)
    return criar_sugestor((groq, gemini))(meta, objetivo), groq, gemini


def test_groq_sugere_e_o_gemini_nao_e_chamado():
    sugestao, groq, gemini = sugerir(BOA)

    assert sugestao.texto == SUGESTAO
    assert sugestao.origem is Origem.GROQ
    assert sugestao.gatilhos == ()
    assert sugestao.consumos == (Consumo(Origem.GROQ, "modelo-falso", 100, 20),)
    assert (len(groq.conteudos), len(gemini.conteudos)) == (1, 0)


@pytest.mark.parametrize("gatilho", FALHAS, ids=lambda g: g.value)
def test_cada_falha_do_groq_leva_ao_gemini(gatilho):
    sugestao, _, _ = sugerir(FALHAS[gatilho])

    assert sugestao.texto == SUGESTAO
    assert sugestao.origem is Origem.GEMINI
    assert sugestao.gatilhos == (gatilho,)


@pytest.mark.parametrize("gatilho", FALHAS, ids=lambda g: g.value)
def test_se_os_dois_falham_o_original_permanece(gatilho):
    sugestao, groq, gemini = sugerir(FALHAS[gatilho], FALHAS[gatilho])

    assert sugestao.texto is None
    assert sugestao.origem is Origem.SISTEMA
    assert sugestao.gatilhos == (gatilho, gatilho)
    assert (len(groq.conteudos), len(gemini.conteudos)) == (1, 1)


@pytest.mark.parametrize(
    "texto",
    [
        "Realizar 2 feiras com 10 expositores até 02/01/2027.",
        "Realizar duas feiras com 10 expositores.",
        "Realizar uma feira com 10 expositores para 25 famílias.",
        "Realizar uma feira com 10 expositores até 03/01/2027.",
        "Realizar uma feira com 10 expositores até 2 de janeiro de 2028.",
        "1. Realizar uma feira com 10 expositores.",
        "Realizar uma feira com 10 expositores e 0 metas.",
        "Realizar uma feira e escrever para pessoa@exemplo.org.",
        "Realizar uma feira " + "muito " * 100 + "bonita.",
    ],
    ids=[
        "numero", "extenso", "do-objetivo", "data", "ano",
        "lista", "contagem", "dado-pessoal", "longa",
    ],
)  # fmt: skip
def test_sugestao_reprovada_e_descartada(texto):
    sugestao, _, _ = sugerir(em_json(texto), em_json(texto))

    assert sugestao.texto is None
    assert sugestao.gatilhos == (Gatilho.REPROVADA_NA_VALIDACAO,) * 2


@pytest.mark.parametrize(
    "texto",
    [
        "Realizar uma feira com dez expositores até 2 de janeiro de 2027.",
        "Realizar uma feira com 10 expositores até 02/01.",
        "Realizar uma feira com 10 expositores em janeiro de 2027.",
        "Realizar uma feira artesanal.",
    ],
)
def test_numeros_do_original_sao_aceitos_em_outro_formato(texto):
    sugestao, _, _ = sugerir(em_json(texto))

    assert sugestao.texto == texto
    assert sugestao.gatilhos == ()


@pytest.mark.parametrize(
    "campo",
    [
        {"meta": "Fazer feira e ligar para (81) 99999-0000"},
        {"meta": "Fazer feira com pessoa@exemplo.org"},
        {"objetivo": "Renda do CPF 000.000.000-00"},
        # Junto da meta, o começo do número pareceria um intervalo de anos.
        {"meta": "Feira em 2027", "objetivo": "2027 0800 para contato"},
    ],
)
def test_dado_pessoal_na_meta_ou_no_objetivo_nao_sai_do_computador(campo):
    sugestao, groq, gemini = sugerir(BOA, **campo)

    assert sugestao.texto is None
    assert sugestao.gatilhos == (Gatilho.DADO_PESSOAL,)
    assert sugestao.consumos == ()
    assert groq.conteudos == gemini.conteudos == []


def test_texto_igual_ao_original_nao_e_sugestao_nem_falha():
    sugestao, _, gemini = sugerir(em_json(f" {META}\n"))

    assert sugestao.texto is None
    assert sugestao.origem is Origem.GROQ
    assert sugestao.gatilhos == ()
    assert gemini.conteudos == []


def test_quebra_de_linha_vira_espaco():
    sugestao, _, _ = sugerir(em_json("Realizar uma feira\ncom 10 expositores."))

    assert sugestao.texto == "Realizar uma feira com 10 expositores."


def test_provedor_recebe_so_meta_e_objetivo_com_instrucoes_proprias():
    recebido = []

    class Espiao(ProvedorFalso):
        def gerar(self, instrucoes, conteudo):
            recebido.append((instrucoes, json.loads(conteudo)))
            return super().gerar(instrucoes, conteudo)

    criar_sugestor((Espiao(Origem.GROQ, BOA),))(META, OBJETIVO)

    assert recebido == [(INSTRUCOES, {"meta": META, "objetivo": OBJETIVO})]


def test_log_nao_traz_meta_objetivo_nem_sugestao(caplog):
    caplog.set_level(logging.DEBUG)

    sugerir(FALHAS[Gatilho.CHAVE_RECUSADA], FALHAS[Gatilho.REPROVADA_NA_VALIDACAO])

    assert "gatilho=G5" in caplog.text
    for texto in (META, OBJETIVO, "50 expositores"):
        assert texto not in caplog.text


def test_groq_fora_do_ar_leva_ao_gemini_com_os_adaptadores_reais():
    groq, gemini = ServidorFalso(), ServidorFalso()
    groq.status = 503
    groq.corpo = {"error": {"message": "fora do ar"}}
    gemini.corpo = {
        "candidates": [
            {"finishReason": "STOP", "content": {"role": "model", "parts": [{"text": BOA}]}}
        ],
        "usageMetadata": {"promptTokenCount": 90, "candidatesTokenCount": 15},
    }
    try:
        sugestao = criar_sugestor(
            (
                criar_groq("ficticia", "openai/gpt-oss-20b", 5, url=groq.url),
                criar_gemini("ficticia", "gemini-3.5-flash-lite", 5, url=gemini.url),
            )
        )(META, OBJETIVO)
    finally:
        groq.fechar()
        gemini.fechar()

    assert sugestao.texto == SUGESTAO
    assert sugestao.origem is Origem.GEMINI
    assert sugestao.gatilhos == (Gatilho.FALHA_DE_REDE_OU_SERVIDOR,)
    assert (len(groq.requisicoes), len(gemini.requisicoes)) == (1, 1)
