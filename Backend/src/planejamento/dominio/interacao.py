"""Uso do assistente: só metadados, sem a pergunta nem a resposta (RN33)."""

from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from planejamento.dominio.conta import Papel

ORIGENS = ("groq", "gemini", "sistema")


@dataclass(frozen=True)
class Preco:
    """Dólares por milhão de tokens."""

    entrada: Decimal
    saida: Decimal

    def calcular(self, tokens_entrada: int, tokens_saida: int) -> Decimal:
        return (tokens_entrada * self.entrada + tokens_saida * self.saida) / 1_000_000


class TipoDeInteracao(StrEnum):
    PERGUNTA = "pergunta"
    SUGESTAO = "sugestao"
    """Sugestão de redação de uma meta (H7)."""


@dataclass(frozen=True)
class Interacao:
    """`sessao` liga à pessoa só enquanto a sessão existe. `util` é `None` até a avaliação."""

    sessao: str | None = field(repr=False)
    quando: datetime
    papel: Papel
    origem: str
    gatilhos: tuple[str, ...]
    latencia_ms: int
    tokens_entrada: int = 0
    tokens_saida: int = 0
    custo_usd: Decimal = Decimal(0)
    fontes: tuple[str, ...] = ()
    util: bool | None = None
    tipo: TipoDeInteracao = TipoDeInteracao.PERGUNTA
    id: int | None = None


@dataclass(frozen=True)
class Metricas:
    """Conta só as perguntas. As sugestões mudariam os indicadores do assistente."""

    interacoes: int
    por_origem: dict[str, int]
    """Traz sempre as três origens, mesmo com zero."""
    por_gatilho: dict[str, int]
    """Conta cada ocorrência: Groq e Gemini sem chave somam 2 em G1."""
    avaliadas: int
    uteis: int
    custo_total_usd: Decimal
    """Estimativa pelo preço do plano pago."""
    latencia_p95_ms: int | None
    """Menor tempo que cobre 95% das interações. `None` se não houver nenhuma."""


def medir(interacoes: Iterable[Interacao]) -> Metricas:
    interacoes = [i for i in interacoes if i.tipo is TipoDeInteracao.PERGUNTA]
    por_origem = Counter(i.origem for i in interacoes)
    latencias = sorted(i.latencia_ms for i in interacoes)
    return Metricas(
        interacoes=len(interacoes),
        por_origem={origem: por_origem[origem] for origem in ORIGENS},
        por_gatilho=dict(Counter(g for i in interacoes for g in i.gatilhos)),
        avaliadas=sum(i.util is not None for i in interacoes),
        uteis=sum(i.util is True for i in interacoes),
        custo_total_usd=sum((i.custo_usd for i in interacoes), Decimal(0)),
        latencia_p95_ms=(
            latencias[(95 * len(latencias) + 99) // 100 - 1] if latencias else None
        ),
    )
