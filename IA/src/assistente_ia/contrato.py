"""Contrato do assistente: tipos trocados entre o fluxo, as regras e o Backend."""

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol

LIMITE_DA_PERGUNTA = 500
LIMITE_DA_META = 500
LIMITE_DA_RESPOSTA = 800
LIMITE_DE_ITENS = 8
LIMITE_DO_CONTEXTO = 4_000


class Origem(StrEnum):
    """Quem escreveu a resposta."""

    GROQ = "groq"
    GEMINI = "gemini"
    SISTEMA = "sistema"


class Gatilho(StrEnum):
    """Motivo para passar ao próximo da ordem (H8)."""

    CHAVE_AUSENTE = "G1"
    TEMPO_ESGOTADO = "G2"
    FALHA_DE_REDE_OU_SERVIDOR = "G3"
    LIMITE_ATINGIDO = "G4"
    CHAVE_RECUSADA = "G5"
    FORA_DO_FORMATO = "G6"
    REPROVADA_NA_VALIDACAO = "G7"
    DADO_PESSOAL = "G8"


class Intencao(StrEnum):
    """Assunto da pergunta. Define o que o Backend busca e como a regra responde."""

    SEMANA = "semana"
    LACUNAS = "lacunas"
    AVANCO = "avanco"
    ATENDIMENTOS = "atendimentos"
    REGISTROS = "registros"
    AJUDA = "ajuda"
    NENHUMA = "nenhuma"


class TipoDeItem(StrEnum):
    """De onde vem o item. `painel` é o total geral, que não pertence a um registro."""

    META = "meta"
    TAREFA = "tarefa"
    OBJETIVO = "objetivo"
    REGISTRO = "registro"
    PAINEL = "painel"


@dataclass(frozen=True)
class ItemDeContexto:
    """Um fato que o papel da pessoa permite ler."""

    id: str
    """Tipo e número, como `tarefa:2`. É o que a resposta cita como fonte."""
    tipo: TipoDeItem
    titulo: str
    texto: str
    """Frase pronta para exibir, com datas em DD/MM/AAAA."""


@dataclass(frozen=True)
class Pedido:
    pergunta: str
    intencao: Intencao
    contexto: tuple[ItemDeContexto, ...] = ()


@dataclass(frozen=True)
class RespostaGerada:
    """Resposta de um provedor, ainda não validada, ou da regra do sistema."""

    resposta: str
    fontes: tuple[str, ...] = ()
    """Identificadores de itens do contexto."""


@dataclass(frozen=True)
class Consumo:
    """Tokens de uma chamada, inclusive quando a resposta foi reprovada."""

    origem: Origem
    modelo: str
    tokens_entrada: int
    tokens_saida: int


@dataclass(frozen=True)
class Atendimento:
    """O que o Backend devolve à tela e registra, sem gravar a resposta (RN33)."""

    resposta: str
    fontes: tuple[str, ...]
    origem: Origem
    gatilhos: tuple[Gatilho, ...]
    """Na ordem em que ocorreram: o primeiro é do Groq, e o segundo, do Gemini."""
    latencia_ms: int
    consumos: tuple[Consumo, ...]


@dataclass(frozen=True)
class Sugestao:
    """Nova redação de uma meta (H7). Só substitui a original se a pessoa aceitar."""

    texto: str | None
    """`None` quando não há sugestão válida: o texto original permanece."""
    origem: Origem
    gatilhos: tuple[Gatilho, ...]
    latencia_ms: int
    consumos: tuple[Consumo, ...]


@dataclass(frozen=True)
class TextoGerado:
    """Texto sem tratamento, como o provedor devolveu."""

    texto: str
    consumo: Consumo


class FalhaDoProvedor(Exception):
    """O provedor não respondeu. A mensagem leva só o gatilho, nunca chave ou texto."""

    def __init__(
        self,
        gatilho: Gatilho,
        consumo: Consumo | None = None,
        detalhe: str | None = None,
        alerta: bool = False,
    ) -> None:
        super().__init__(gatilho.value)
        self.gatilho = gatilho
        self.consumo = consumo
        self.detalhe = detalhe
        """Código HTTP ou tipo do erro, para o log."""
        self.alerta = alerta
        """A falha não se resolve sozinha: alguém precisa rever a chave ou o modelo."""


class ProvedorDeTexto(Protocol):
    @property
    def origem(self) -> Origem: ...

    def gerar(self, instrucoes: str, conteudo: str) -> TextoGerado:
        """Faz uma única tentativa. Levanta `FalhaDoProvedor` se não houver texto."""
        ...


@dataclass(frozen=True)
class ConfiguracaoDaIA:
    """Valores lidos pelo Backend. O pacote não lê `.env` nem variáveis de ambiente."""

    # Fora do repr para que as chaves não apareçam em log.
    chave_groq: str | None = field(default=None, repr=False)
    chave_gemini: str | None = field(default=None, repr=False)
    modelo_groq: str = "openai/gpt-oss-20b"
    modelo_gemini: str = "gemini-3.5-flash-lite"
    limite_segundos: float = 8.0


# Funções escritas em IA-03 e recebidas pelo fluxo.
IdentificarIntencao = Callable[[str], Intencao]
TemDadoPessoal = Callable[[str], bool]
Validar = Callable[[RespostaGerada, Pedido], bool]
ResponderPorRegra = Callable[[Pedido], RespostaGerada]

# O que o Backend chama, depois de buscar o contexto.
Atender = Callable[[Pedido], Atendimento]

# Recebe a descrição da meta e o título do objetivo.
Sugerir = Callable[[str, str], Sugestao]
