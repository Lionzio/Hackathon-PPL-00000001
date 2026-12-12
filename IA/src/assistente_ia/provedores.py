"""Adaptadores do Groq e do Gemini: uma tentativa, com limite de tempo total."""

import logging
import threading
from collections.abc import Iterator
from typing import Any

import httpx
import httpx2
from groq import APITimeoutError
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langsmith import tracing_context

from assistente_ia.contrato import (
    ConfiguracaoDaIA,
    Consumo,
    FalhaDoProvedor,
    Gatilho,
    Origem,
    ProvedorDeTexto,
    TextoGerado,
)

# Em modo de depuração, estas bibliotecas escrevem a pergunta no log (RN33).
for _biblioteca in (
    "groq",
    "httpx",
    "httpcore",
    "google_genai",
    "langchain_google_genai",
    "httpx2",
    "httpcore2",
):
    logging.getLogger(_biblioteca).setLevel(logging.WARNING)

# O Groq usa `httpx`, e o Google, `httpx2`. Os erros têm o mesmo nome, mas são distintos.
_ERROS_DE_TEMPO = (
    TimeoutError,
    APITimeoutError,
    httpx.TimeoutException,
    httpx2.TimeoutException,
)
_ERROS_DE_REDE = (httpx.TransportError, httpx2.TransportError)

# Suficiente para 800 caracteres e para o raciocínio interno do modelo.
_LIMITE_DE_TOKENS = 2_000

# A biblioteca do Google repete ao servidor o limite local. O valor enviado fica
# separado porque o servidor pode recusar prazos curtos.
_PRAZO_NO_SERVIDOR_DO_GOOGLE = "10"

_FORMATO = {
    "type": "object",
    "properties": {
        "resposta": {"type": "string"},
        "fontes": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["resposta", "fontes"],
    "additionalProperties": False,
}


def criar_provedores(configuracao: ConfiguracaoDaIA) -> tuple[ProvedorDeTexto, ...]:
    """Provedores na ordem de atendimento (RN30)."""
    limite = configuracao.limite_segundos
    return (
        criar_groq(configuracao.chave_groq, configuracao.modelo_groq, limite),
        criar_gemini(configuracao.chave_gemini, configuracao.modelo_gemini, limite),
    )


def criar_groq(
    chave: str | None, modelo: str, limite_segundos: float, url: str | None = None
) -> ProvedorDeTexto:
    chat = None
    if chave := _limpar(chave):
        opcoes: dict[str, Any] = {}
        formato: dict[str, Any] = {"type": "json_object"}
        if modelo.startswith("openai/gpt-oss"):
            # Só estes modelos aceitam o nível de raciocínio e o formato garantido.
            opcoes["reasoning_effort"] = "low"
            formato = {
                "type": "json_schema",
                "json_schema": {"name": "resposta", "strict": True, "schema": _FORMATO},
            }
        chat = ChatGroq(
            model=modelo,
            api_key=chave,
            base_url=url,
            temperature=0,
            max_tokens=_LIMITE_DE_TOKENS,
            timeout=limite_segundos,
            max_retries=0,
            model_kwargs={"response_format": formato},
            **opcoes,
        )
    return _Provedor(Origem.GROQ, modelo, chat, limite_segundos)


def criar_gemini(
    chave: str | None, modelo: str, limite_segundos: float, url: str | None = None
) -> ProvedorDeTexto:
    chat = None
    if chave := _limpar(chave):
        chat = ChatGoogleGenerativeAI(
            model=modelo,
            api_key=chave,
            base_url=url,
            vertexai=False,
            max_output_tokens=_LIMITE_DE_TOKENS,
            timeout=limite_segundos,
            # Uma tentativa. Com 0, a biblioteca usa as 5 tentativas padrão do Google.
            max_retries=1,
            additional_headers={"X-Server-Timeout": _PRAZO_NO_SERVIDOR_DO_GOOGLE},
            response_mime_type="application/json",
            response_schema=_FORMATO,
        )
    return _Provedor(Origem.GEMINI, modelo, chat, limite_segundos)


def _limpar(chave: str | None) -> str | None:
    return (chave or "").strip() or None


class _Provedor:
    def __init__(
        self,
        origem: Origem,
        modelo: str,
        chat: BaseChatModel | None,
        limite_segundos: float,
    ) -> None:
        self._origem = origem
        self._modelo = modelo
        self._chat = chat
        self._limite_segundos = limite_segundos

    @property
    def origem(self) -> Origem:
        return self._origem

    def gerar(self, instrucoes: str, conteudo: str) -> TextoGerado:
        if self._chat is None:
            raise FalhaDoProvedor(Gatilho.CHAVE_AUSENTE)

        mensagens = [SystemMessage(instrucoes), HumanMessage(conteudo)]
        try:
            mensagem = _chamar_com_limite(self._chat, mensagens, self._limite_segundos)
        except Exception as erro:
            # `from None` descarta o erro original, que pode trazer a pergunta.
            raise _traduzir(erro) from None

        tokens = mensagem.usage_metadata or {}
        consumo = Consumo(
            origem=self._origem,
            modelo=self._modelo,
            tokens_entrada=tokens.get("input_tokens", 0),
            tokens_saida=tokens.get("output_tokens", 0),
        )
        if not mensagem.text.strip():
            raise FalhaDoProvedor(Gatilho.FORA_DO_FORMATO, consumo)
        return TextoGerado(str(mensagem.text), consumo)


def _chamar_com_limite(chat: BaseChatModel, mensagens: list, limite_segundos: float) -> Any:
    """Limita a chamada inteira.

    O limite das bibliotecas vale para cada parte recebida. Um servidor que envia
    a resposta aos poucos passaria dele.
    """
    resultado: dict[str, Any] = {}

    def chamar() -> None:
        try:
            # Sem envio ao LangSmith, mesmo que o computador tenha isso ligado.
            with tracing_context(enabled=False):
                resultado["mensagem"] = chat.invoke(mensagens)
        except Exception as erro:
            resultado["erro"] = erro

    # `daemon`: uma chamada abandonada não impede a API de encerrar.
    linha = threading.Thread(target=chamar, daemon=True)
    linha.start()
    linha.join(limite_segundos)
    if linha.is_alive():
        raise TimeoutError
    if "erro" in resultado:
        raise resultado["erro"]
    return resultado["mensagem"]


def _traduzir(erro: Exception) -> FalhaDoProvedor:
    """Converte o erro da biblioteca em gatilho, conforme a H8 e a MS-1."""
    causas = list(_causas(erro))
    status = next((s for causa in causas if (s := _status(causa))), None)

    if status is None:
        if any(isinstance(causa, _ERROS_DE_TEMPO) for causa in causas):
            return FalhaDoProvedor(Gatilho.TEMPO_ESGOTADO)
        falha_de_rede = any(isinstance(causa, _ERROS_DE_REDE) for causa in causas)
        return FalhaDoProvedor(
            Gatilho.FALHA_DE_REDE_OU_SERVIDOR,
            detalhe=type(erro).__name__,
            alerta=not falha_de_rede,
        )

    codigo = f"HTTP {status}"
    textos = " ".join(str(causa) for causa in causas)
    if status in (401, 403) or (status == 400 and "API_KEY_INVALID" in textos):
        return FalhaDoProvedor(Gatilho.CHAVE_RECUSADA, detalhe=codigo, alerta=True)
    if status == 429:
        return FalhaDoProvedor(Gatilho.LIMITE_ATINGIDO, detalhe=codigo)
    if status == 400 and "json_validate_failed" in textos:
        return FalhaDoProvedor(Gatilho.FORA_DO_FORMATO, detalhe=codigo)
    return FalhaDoProvedor(
        Gatilho.FALHA_DE_REDE_OU_SERVIDOR, detalhe=codigo, alerta=status < 500
    )


def _causas(erro: BaseException | None) -> Iterator[BaseException]:
    while erro is not None:
        yield erro
        erro = erro.__cause__ or erro.__context__


def _status(erro: BaseException) -> int | None:
    """O Groq informa o código HTTP em `status_code`, e o Google, em `code`."""
    for campo in ("status_code", "code"):
        valor = getattr(erro, campo, None)
        if isinstance(valor, int):
            return valor
    return None
