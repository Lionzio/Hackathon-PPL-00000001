"""Caminhos usados pela aplicação."""

import os
from dataclasses import dataclass
from pathlib import Path

PASTA_DA_API = Path(__file__).resolve().parents[2]
RAIZ = PASTA_DA_API.parents[1]


@dataclass(frozen=True)
class Configuracao:
    banco: Path = PASTA_DA_API / "planejamento.db"
    modelos: Path = PASTA_DA_API / "modelos"
    web: Path = RAIZ / "apps" / "web" / "dist"
    cenario: Path = RAIZ / "dados" / "sinteticos" / "cenario.json"


def ler_configuracao() -> Configuracao:
    """Usa os caminhos padrão. `PLANEJAMENTO_BANCO` troca o arquivo do banco."""
    banco = os.environ.get("PLANEJAMENTO_BANCO")
    return Configuracao(banco=Path(banco)) if banco else Configuracao()
