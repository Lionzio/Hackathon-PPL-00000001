"""Rotas dos registros e do painel."""

from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, ConfigDict, Discriminator, Field, Tag, WithJsonSchema

from planejamento.aplicacao import painel as casos
from planejamento.aplicacao.portas import AbrirRepositorios, Relogio
from planejamento.dominio.acesso import tem_permissao
from planejamento.dominio.conta import Conta
from planejamento.dominio.erros import ErroDeNegocio
from planejamento.dominio.registro import (
    LIMITE_DA_ATA,
    LIMITE_DO_CAMPO,
    MAIOR_TOTAL,
    Registro,
    TipoDeRegistro,
    criar_ata,
    criar_atendimento,
)
from planejamento.rotas.contrato import AtaResposta, AtendimentoResposta
from planejamento.rotas.erros import Erro
from planejamento.rotas.plano import ObjetivoMatriz, _objetivo
from planejamento.rotas.sessao import exigir, obter_relogio, obter_repositorios

rotas = APIRouter(tags=["painel"])


def _exigir_todos_os_campos(esquema: dict[str, Any]) -> None:
    """No OpenAPI, todo campo é obrigatório e nenhum aparece com valor padrão."""
    esquema["required"] = list(esquema["properties"])
    for campo in esquema["properties"].values():
        campo.pop("default", None)


# Os campos aceitam qualquer valor, para que o domínio recuse com o código da
# especificação e nada seja convertido: o Pydantic trocaria 12.0 por 12 (RN19).
def _texto(limite: int) -> WithJsonSchema:
    return WithJsonSchema({"type": "string", "minLength": 1, "maxLength": limite})


Data = Annotated[Any, WithJsonSchema({"type": "string", "format": "date"})]
Total = Annotated[
    Any, WithJsonSchema({"type": "integer", "minimum": 0, "maximum": MAIOR_TOTAL})
]


class EntradaDeAta(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra=_exigir_todos_os_campos)
    tipo: Literal["ata"]
    data: Data = None
    texto: Annotated[Any, _texto(LIMITE_DA_ATA)] = None


class EntradaDeAtendimento(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra=_exigir_todos_os_campos)
    tipo: Literal["atendimento"]
    data: Data = None
    atividade: Annotated[Any, _texto(LIMITE_DO_CAMPO)] = None
    total: Total = None


def _tipo(valor: Any) -> str:
    """Escolhe a entrada. Feita à mão para o erro de tipo desconhecido indicar o campo."""
    tipo = valor.get("tipo") if isinstance(valor, dict) else getattr(valor, "tipo", None)
    if tipo not in list(TipoDeRegistro):
        raise ErroDeNegocio("valor_invalido", "Escolha ata ou atendimento.", "tipo")
    return tipo


EntradaDeRegistro = Annotated[
    Annotated[EntradaDeAta, Tag("ata")] | Annotated[EntradaDeAtendimento, Tag("atendimento")],
    Discriminator(_tipo),
]
RegistroResposta = Annotated[
    AtaResposta | AtendimentoResposta, Field(discriminator="tipo")
]


class PainelMatriz(BaseModel):
    objetivos: list[ObjetivoMatriz]
    registros: list[RegistroResposta]
    total_atendimentos: int


def _registro(registro: Registro) -> dict[str, Any]:
    comum = {"id": registro.id, "tipo": registro.tipo.value, "data": registro.data}
    if registro.tipo is TipoDeRegistro.ATA:
        return {**comum, "texto": registro.texto}
    return {**comum, "atividade": registro.atividade, "total": registro.total}


@rotas.post(
    "/registros",
    status_code=status.HTTP_201_CREATED,
    response_model=RegistroResposta,
    dependencies=[Depends(exigir("registros:criar"))],
    responses={422: {"model": Erro}},
)
def registrar(
    entrada: EntradaDeRegistro,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
) -> dict[str, Any]:
    hoje = relogio.hoje()
    if isinstance(entrada, EntradaDeAta):
        registro = criar_ata(entrada.data, entrada.texto, hoje)
    else:
        registro = criar_atendimento(entrada.data, entrada.atividade, entrada.total, hoje)
    return _registro(casos.registrar(abrir, registro))


@rotas.get("/painel", response_model=PainelMatriz)
def ler(
    conta: Annotated[Conta, Depends(exigir("plano:ler"))],
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
) -> dict[str, Any]:
    painel = casos.ler_painel(abrir, tem_permissao(conta.papel, "registros:ler"))
    return {
        "objetivos": [_objetivo(objetivo) for objetivo in painel.objetivos],
        "registros": [_registro(registro) for registro in painel.registros],
        "total_atendimentos": painel.total_atendimentos,
    }
