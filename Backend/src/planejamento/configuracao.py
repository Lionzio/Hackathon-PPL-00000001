"""Configuração da aplicação: banco e caminhos."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import dotenv_values
from psycopg.conninfo import make_conninfo

PASTA_DA_API = Path(__file__).resolve().parents[2]
RAIZ = PASTA_DA_API.parent
ESQUEMA = RAIZ / "Database" / "esquema.sql"


@dataclass(frozen=True)
class Configuracao:
    # Fora do repr porque contém a senha.
    banco: str = field(repr=False)
    modelos: Path = PASTA_DA_API / "modelos"
    web: Path = RAIZ / "Frontend" / "dist"
    cenario: Path = RAIZ / "Database" / "sinteticos" / "cenario.json"
    # Só a carga do cenário exige; a API inicia sem ela.
    senha_demo: str | None = field(default=None, repr=False)


def ler_configuracao() -> Configuracao:
    """Lê `Backend/.env`. Variáveis do ambiente têm preferência."""
    variaveis = {**dotenv_values(PASTA_DA_API / ".env"), **os.environ}
    senha = variaveis.get("POSTGRES_PASSWORD")
    if not senha:
        raise RuntimeError(
            "Defina POSTGRES_PASSWORD em Backend/.env. Veja o README."
        )
    return Configuracao(
        banco=make_conninfo(
            host="127.0.0.1",
            port=variaveis.get("POSTGRES_PORTA") or "15432",
            dbname="planejamento",
            user="planejamento",
            password=senha,
        ),
        senha_demo=variaveis.get("SENHA_DEMO") or None,
    )
