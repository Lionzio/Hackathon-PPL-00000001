"""Configuração da aplicação: banco, caminhos e assistente."""

import logging
import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from pathlib import Path

from assistente_ia.contrato import ConfiguracaoDaIA
from dotenv import dotenv_values
from psycopg.conninfo import make_conninfo

from planejamento.dominio.interacao import Preco

PASTA_DA_API = Path(__file__).resolve().parents[2]
RAIZ = PASTA_DA_API.parent
ESQUEMA = RAIZ / "Database" / "esquema.sql"

# Plano pago, consultado em 12/12/2026. Serve só para estimar: no plano gratuito, o
# gasto é zero. Os preços mudam; confira nas páginas do Groq e da API do Gemini.
PRECOS = {
    "openai/gpt-oss-20b": Preco(entrada=Decimal("0.17"), saida=Decimal("0.36")),
    "gemini-3.5-flash-lite": Preco(entrada=Decimal("0.30"), saida=Decimal("2.50")),
}

_log = logging.getLogger(__name__)


@dataclass(frozen=True)
class Configuracao:
    # Fora do repr porque contém a senha.
    banco: str = field(repr=False)
    ia: ConfiguracaoDaIA = ConfiguracaoDaIA()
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
        ia=_ler_ia(variaveis),
        banco=make_conninfo(
            host="127.0.0.1",
            port=variaveis.get("POSTGRES_PORTA") or "15432",
            dbname="planejamento",
            user="planejamento",
            password=senha,
        ),
        senha_demo=variaveis.get("SENHA_DEMO") or None,
    )


def _ler_ia(variaveis: Mapping[str, str | None]) -> ConfiguracaoDaIA:
    """Tudo é opcional. Sem chave, o assistente responde por regra."""
    padrao = ConfiguracaoDaIA()
    limite = variaveis.get("IA_LIMITE_SEGUNDOS") or str(padrao.limite_segundos)
    try:
        limite_segundos = float(limite)
    except ValueError:
        limite_segundos = 0
    if not 0 < limite_segundos <= 60:
        raise RuntimeError("IA_LIMITE_SEGUNDOS deve ser um número de segundos, até 60.")

    ia = ConfiguracaoDaIA(
        chave_groq=variaveis.get("GROQ_API_KEY") or None,
        chave_gemini=variaveis.get("GEMINI_API_KEY") or None,
        modelo_groq=variaveis.get("IA_MODELO_GROQ") or padrao.modelo_groq,
        modelo_gemini=variaveis.get("IA_MODELO_GEMINI") or padrao.modelo_gemini,
        limite_segundos=limite_segundos,
    )
    for modelo in (ia.modelo_groq, ia.modelo_gemini):
        if modelo not in PRECOS:
            _log.warning("Modelo %s sem preço cadastrado: o custo dele contará como zero.", modelo)
    return ia
