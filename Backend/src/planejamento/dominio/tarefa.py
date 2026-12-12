"""Tarefa de um plano de ação e avanço do objetivo."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class Situacao(StrEnum):
    A_FAZER = "a_fazer"
    CONCLUIDA = "concluida"


@dataclass(frozen=True)
class Tarefa:
    """Etapa de um modelo aplicada a um objetivo.

    `id` é `None` até a tarefa ser salva. `prazo` é `None` quando a tarefa
    precisa ser reprogramada (RN11). `concluida_em` só existe na tarefa
    concluída (RN17).
    """

    objetivo_id: int
    titulo: str
    prazo: date | None
    situacao: Situacao = Situacao.A_FAZER
    concluida_em: date | None = None
    id: int | None = None


@dataclass(frozen=True)
class Avanco:
    concluidas: int
    total: int


def calcular_avanco(tarefas: Iterable[Tarefa]) -> Avanco:
    """Conta as tarefas concluídas sobre o total do objetivo (RN16)."""
    situacoes = [tarefa.situacao for tarefa in tarefas]
    return Avanco(concluidas=situacoes.count(Situacao.CONCLUIDA), total=len(situacoes))
