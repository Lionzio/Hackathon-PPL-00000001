"""Plano da organização: missão, visão, objetivos e metas."""

from dataclasses import dataclass
from datetime import date

from planejamento.dominio.tarefa import Tarefa

PERGUNTAS = ("missao", "visao", "objetivo", "meta", "medida", "prazo", "responsavel")
PERGUNTAS_PULAVEIS = frozenset(("medida", "prazo", "responsavel"))


def _vazio(valor: object) -> bool:
    return valor is None or (isinstance(valor, str) and not valor.strip())


def proxima_pergunta(plano: "Plano") -> str | None:
    respondidas = {"missao": plano.missao, "visao": plano.visao}
    primeiro_objetivo = plano.objetivos[0] if plano.objetivos else None
    respondidas["objetivo"] = primeiro_objetivo.titulo if primeiro_objetivo else None
    primeira_meta = primeiro_objetivo.metas[0] if primeiro_objetivo and primeiro_objetivo.metas else None
    respondidas.update({
        "meta": primeira_meta.descricao if primeira_meta else None,
        "medida": primeira_meta.medida if primeira_meta else None,
        "prazo": primeira_meta.prazo if primeira_meta else None,
        "responsavel": primeira_meta.responsavel if primeira_meta else None,
    })
    for pergunta in PERGUNTAS:
        if pergunta in plano.perguntas_puladas:
            continue
        if _vazio(respondidas[pergunta]):
            return pergunta
    return None


def lacunas(meta: "Meta") -> list[str]:
    return [campo for campo, valor in (("medida", meta.medida), ("prazo", meta.prazo), ("responsavel", meta.responsavel)) if _vazio(valor)]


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
