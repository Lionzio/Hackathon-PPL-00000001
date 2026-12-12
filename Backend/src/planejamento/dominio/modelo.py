"""Modelos de plano de ação."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Etapa:
    """Etapa de um modelo.

    `semanas_antes` é contado a partir do evento: 0 é o dia do evento e -1 é
    uma semana depois (RN10).
    """

    titulo: str
    semanas_antes: int


@dataclass(frozen=True)
class Modelo:
    id: str
    nome: str
    etapas: tuple[Etapa, ...]
