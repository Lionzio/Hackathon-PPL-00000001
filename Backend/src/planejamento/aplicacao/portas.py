"""Portas: o que a aplicação precisa do mundo externo."""

from datetime import date
from typing import Protocol

from planejamento.dominio.modelo import Modelo


class Relogio(Protocol):
    """Informa a data de hoje. Nos testes, a data é fixa."""

    def hoje(self) -> date: ...


class CatalogoDeModelos(Protocol):
    """Fornece os modelos de plano de ação."""

    def listar(self) -> list[Modelo]: ...
