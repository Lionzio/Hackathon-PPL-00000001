"""Adaptadores do Groq e do Gemini contra um servidor local falso, sem internet."""

import logging
import socket
import time

import pytest

from assistente_ia.contrato import ConfiguracaoDaIA, FalhaDoProvedor, Gatilho, Origem
from assistente_ia.provedores import criar_gemini, criar_groq, criar_provedores

CHAVE = "chave-ficticia-do-teste"
PERGUNTA = "pergunta ficticia sobre a feira"
RESPOSTA = '{"resposta": "A feira e em 02/01/2027.", "fontes": ["meta:1"]}'
CRIAR = {Origem.GROQ: criar_groq, Origem.GEMINI: criar_gemini}
MODELO = {Origem.GROQ: "openai/gpt-oss-20b", Origem.GEMINI: "gemini-3.5-flash-lite"}

pytestmark = pytest.mark.parametrize("origem", [Origem.GROQ, Origem.GEMINI])


def corpo_de_sucesso(origem: Origem, texto: str = RESPOSTA) -> dict:
    if origem is Origem.GROQ:
        return {
            "id": "1",
            "object": "chat.completion",
            "created": 1,
            "model": MODELO[origem],
            "choices": [
                {
                    "index": 0,
                    "finish_reason": "stop",
                    "message": {"role": "assistant", "content": texto},
                }
            ],
            "usage": {"prompt_tokens": 120, "completion_tokens": 30, "total_tokens": 150},
        }
    return {
        "candidates": [
            {
                "index": 0,
                "finishReason": "STOP",
                "content": {"role": "model", "parts": [{"text": texto}]},
            }
        ],
        "usageMetadata": {
            "promptTokenCount": 120,
            "candidatesTokenCount": 30,
            "totalTokenCount": 150,
        },
    }


def corpo_de_erro(origem: Origem, status: int, motivo: str = "") -> dict:
    if origem is Origem.GROQ:
        return {"error": {"message": PERGUNTA, "type": "erro", "code": motivo}}
    return {
        "error": {
            "code": status,
            "message": PERGUNTA,
            "status": "ERRO",
            "details": [{"reason": motivo}],
        }
    }


def criar(origem: Origem, servidor, limite: float = 5):
    return CRIAR[origem](CHAVE, MODELO[origem], limite, url=servidor.url)


def falhar(origem: Origem, servidor, limite: float = 5) -> FalhaDoProvedor:
    with pytest.raises(FalhaDoProvedor) as falha:
        criar(origem, servidor, limite).gerar("instrucoes", PERGUNTA)
    return falha.value


def test_devolve_texto_e_tokens_em_uma_requisicao(origem, servidor):
    servidor.corpo = corpo_de_sucesso(origem)

    gerado = criar(origem, servidor).gerar("instrucoes", PERGUNTA)

    assert gerado.texto == RESPOSTA
    assert gerado.consumo.origem is origem
    assert gerado.consumo.modelo == MODELO[origem]
    assert (gerado.consumo.tokens_entrada, gerado.consumo.tokens_saida) == (120, 30)
    assert len(servidor.requisicoes) == 1


def test_pede_json_e_separa_o_prazo_do_servidor(origem, servidor):
    servidor.corpo = corpo_de_sucesso(origem)

    criar(origem, servidor).gerar("instrucoes", PERGUNTA)

    requisicao = servidor.requisicoes[0]
    if origem is Origem.GROQ:
        formato = requisicao["corpo"]["response_format"]
        assert formato["json_schema"]["strict"] is True
    else:
        assert requisicao["corpo"]["generationConfig"]["responseMimeType"] == "application/json"
        assert requisicao["cabecalhos"]["x-server-timeout"] == "10"


@pytest.mark.parametrize("chave", [None, "", "  "])
def test_g1_chave_ausente(origem, servidor, chave, monkeypatch):
    # Uma chave solta no computador não pode ser usada sem passar pela configuração.
    for variavel in ("GROQ_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.setenv(variavel, CHAVE)

    with pytest.raises(FalhaDoProvedor) as falha:
        CRIAR[origem](chave, MODELO[origem], 5, url=servidor.url).gerar("i", PERGUNTA)

    assert falha.value.gatilho is Gatilho.CHAVE_AUSENTE
    assert servidor.requisicoes == []


def test_g2_servidor_nao_responde_no_limite(origem, servidor):
    servidor.espera = 10
    inicio = time.perf_counter()

    falha = falhar(origem, servidor, limite=0.5)

    assert falha.gatilho is Gatilho.TEMPO_ESGOTADO
    assert time.perf_counter() - inicio < 2
    assert len(servidor.requisicoes) == 1


def test_g2_servidor_envia_aos_poucos_e_passa_do_limite(origem, servidor):
    servidor.aos_poucos = True
    inicio = time.perf_counter()

    falha = falhar(origem, servidor, limite=0.5)

    assert falha.gatilho is Gatilho.TEMPO_ESGOTADO
    assert time.perf_counter() - inicio < 2


def test_g2_prazo_da_propria_biblioteca(origem, servidor, monkeypatch):
    servidor.espera = 10
    provedor = criar(origem, servidor, limite=0.5)
    # Com folga no limite local, quem desiste primeiro é a biblioteca.
    monkeypatch.setattr(provedor, "_limite_segundos", 5)

    with pytest.raises(FalhaDoProvedor) as falha:
        provedor.gerar("instrucoes", PERGUNTA)

    assert falha.value.gatilho is Gatilho.TEMPO_ESGOTADO
    assert len(servidor.requisicoes) == 1


def test_g3_sem_conexao(origem, servidor):
    with socket.socket() as livre:
        livre.bind(("127.0.0.1", 0))
        porta = livre.getsockname()[1]
    servidor.url = f"http://127.0.0.1:{porta}"

    falha = falhar(origem, servidor)

    assert falha.gatilho is Gatilho.FALHA_DE_REDE_OU_SERVIDOR
    assert not falha.alerta


@pytest.mark.parametrize(
    ("status", "gatilho", "alerta"),
    [
        (500, Gatilho.FALHA_DE_REDE_OU_SERVIDOR, False),
        (503, Gatilho.FALHA_DE_REDE_OU_SERVIDOR, False),
        (504, Gatilho.FALHA_DE_REDE_OU_SERVIDOR, False),
        (429, Gatilho.LIMITE_ATINGIDO, False),
        (401, Gatilho.CHAVE_RECUSADA, True),
        (403, Gatilho.CHAVE_RECUSADA, True),
        (400, Gatilho.FALHA_DE_REDE_OU_SERVIDOR, True),
        (404, Gatilho.FALHA_DE_REDE_OU_SERVIDOR, True),
        (413, Gatilho.FALHA_DE_REDE_OU_SERVIDOR, True),
    ],
)
def test_g3_g4_g5_erro_http_com_uma_so_tentativa(origem, servidor, status, gatilho, alerta):
    servidor.status = status
    servidor.corpo = corpo_de_erro(origem, status)

    falha = falhar(origem, servidor)

    assert (falha.gatilho, falha.alerta, falha.detalhe) == (gatilho, alerta, f"HTTP {status}")
    assert len(servidor.requisicoes) == 1


def test_erro_400_com_motivo_proprio_do_provedor(origem, servidor):
    motivo, gatilho = {
        Origem.GROQ: ("json_validate_failed", Gatilho.FORA_DO_FORMATO),
        Origem.GEMINI: ("API_KEY_INVALID", Gatilho.CHAVE_RECUSADA),
    }[origem]
    servidor.status = 400
    servidor.corpo = corpo_de_erro(origem, 400, motivo)

    assert falhar(origem, servidor).gatilho is gatilho


def test_g6_resposta_vazia_informa_o_consumo(origem, servidor):
    servidor.corpo = corpo_de_sucesso(origem, texto="")

    falha = falhar(origem, servidor)

    assert falha.gatilho is Gatilho.FORA_DO_FORMATO
    assert falha.consumo.tokens_entrada == 120


@pytest.mark.parametrize("status", [200, 401, 500])
def test_log_sem_chave_pergunta_ou_resposta(origem, servidor, status, caplog):
    caplog.set_level(logging.DEBUG)
    servidor.status = status
    servidor.corpo = corpo_de_sucesso(origem) if status == 200 else corpo_de_erro(origem, status)

    if status == 200:
        criar(origem, servidor).gerar("instrucoes", PERGUNTA)
    else:
        falha = falhar(origem, servidor)
        # O erro original, com a pergunta, não acompanha a falha.
        assert falha.__cause__ is None and falha.__suppress_context__

    for texto in (CHAVE, PERGUNTA, "02/01/2027"):
        assert texto not in caplog.text


def test_nada_e_enviado_ao_langsmith(origem, servidor, monkeypatch):
    from langsmith.utils import get_env_var

    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("LANGSMITH_ENDPOINT", servidor.url)
    monkeypatch.setenv("LANGSMITH_API_KEY", "ficticia")
    if hasattr(get_env_var, "cache_clear"):
        get_env_var.cache_clear()
    servidor.corpo = corpo_de_sucesso(origem)

    criar(origem, servidor).gerar("instrucoes", PERGUNTA)
    time.sleep(0.5)

    assert len(servidor.requisicoes) == 1
    monkeypatch.undo()
    if hasattr(get_env_var, "cache_clear"):
        get_env_var.cache_clear()


def test_ordem_e_groq_e_depois_gemini(origem):
    provedores = criar_provedores(ConfiguracaoDaIA())

    assert [p.origem for p in provedores] == [Origem.GROQ, Origem.GEMINI]
