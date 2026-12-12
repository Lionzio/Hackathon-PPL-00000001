"""Atas e relatórios de atendimento."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class TipoDeRegistro(StrEnum):
    ATA = "ata"
    ATENDIMENTO = "atendimento"


@dataclass(frozen=True)
class Registro:
    """Ata tem `texto`; atendimento tem `atividade` e `total` (RN18)."""

    tipo: TipoDeRegistro
    data: date
    texto: str | None = None
    atividade: str | None = None
    total: int | None = None
    id: int | None = None
