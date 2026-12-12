"""Atas e relatórios de atendimento."""

import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from planejamento.dominio.erros import ErroDeNegocio

LIMITE_DA_ATA = 5000
LIMITE_DO_CAMPO = 500
MAIOR_TOTAL = 2_147_483_647  # Maior inteiro que a coluna `total` guarda.

_DATA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# O PostgreSQL não guarda o caractere nulo nem metades soltas de um par UTF-16.
_NAO_GRAVAVEL = re.compile("[\x00\ud800-\udfff]")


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


def criar_ata(data: object, texto: object, hoje: date) -> Registro:
    """Confere os valores como chegaram, sem converter nada."""
    return Registro(
        tipo=TipoDeRegistro.ATA,
        data=_validar_data(data, hoje),
        texto=_validar_texto(texto, "texto", LIMITE_DA_ATA),
    )


def criar_atendimento(data: object, atividade: object, total: object, hoje: date) -> Registro:
    """Confere os valores como chegaram, sem converter nada."""
    return Registro(
        tipo=TipoDeRegistro.ATENDIMENTO,
        data=_validar_data(data, hoje),
        atividade=_validar_texto(atividade, "atividade", LIMITE_DO_CAMPO),
        total=_validar_total(total),
    )


def total_de_atendimentos(registros: Iterable[Registro]) -> int:
    """Soma dos relatórios de atendimento (RN20). Ata não tem total."""
    return sum(registro.total or 0 for registro in registros)


def _validar_data(valor: object, hoje: date) -> date:
    try:
        # `fromisoformat` aceita outros formatos, como 20261212.
        if not isinstance(valor, str) or not _DATA.fullmatch(valor):
            raise ValueError
        data = date.fromisoformat(valor)
    except ValueError:
        raise ErroDeNegocio("data_invalida", "Informe uma data válida.", "data") from None
    if data > hoje:
        raise ErroDeNegocio("data_futura", "A data não pode ser futura.", "data")
    return data


def _validar_texto(valor: object, campo: str, limite: int) -> str:
    if valor is None:
        valor = ""
    if not isinstance(valor, str) or _NAO_GRAVAVEL.search(valor):
        raise ErroDeNegocio(
            "valor_invalido", "Confira o valor informado e tente de novo.", campo
        )
    valor = valor.strip()
    if not valor:
        raise ErroDeNegocio("texto_obrigatorio", "Preencha este campo.", campo)
    if len(valor) > limite:
        raise ErroDeNegocio("texto_longo", f"Use até {limite} caracteres.", campo)
    return valor


def _validar_total(valor: object) -> int:
    # `type` em vez de `isinstance`: em Python, `True` também é um `int` (RN19).
    if type(valor) is not int or not 0 <= valor <= MAIOR_TOTAL:
        raise ErroDeNegocio(
            "total_invalido", "Informe um número inteiro, de zero em diante.", "total"
        )
    return valor
