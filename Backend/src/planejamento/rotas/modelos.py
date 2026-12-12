"""Modelos de plano de ação."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import BaseModel, ConfigDict

from planejamento.rotas.erros import Erro

from planejamento.aplicacao.portas import CatalogoDeModelos
from planejamento.dominio.modelo import Modelo


class EtapaResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    titulo: str
    semanas_antes: int


class ModeloResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    nome: str
    etapas: list[EtapaResposta]


def obter_catalogo(request: Request) -> CatalogoDeModelos:
    return request.app.state.catalogo


rotas = APIRouter(tags=["modelos"])


@rotas.get(
    "/modelos",
    response_model=list[ModeloResposta],
    responses={422: {"model": Erro}},
)
def listar_modelos(
    catalogo: Annotated[CatalogoDeModelos, Depends(obter_catalogo)],
) -> list[Modelo]:
    return catalogo.listar()
