"""Plano da organização: missão, visão, objetivos e metas."""

from dataclasses import dataclass
from datetime import date

from planejamento.dominio.tarefa import Tarefa


@dataclass(frozen=True)
class Meta:
    """Resultado verificável de um objetivo. `id` é `None` até a meta ser salva."""

    objetivo_id: int
    descricao: str
    medida: str | None = None
    prazo: date | None = None
    responsavel: str | None = None
    resultado: str | None = None
    id: int | None = None


@dataclass(frozen=True)
class Objetivo:
    id: int
    titulo: str
    metas: tuple[Meta, ...] = ()
    tarefas: tuple[Tarefa, ...] = ()


@dataclass(frozen=True)
class Plano:
    """`perguntas_puladas` guarda os `id` respondidos com "Ainda não sei" (RN4)."""

    missao: str | None = None
    visao: str | None = None
    perguntas_puladas: frozenset[str] = frozenset()
    objetivos: tuple[Objetivo, ...] = ()
