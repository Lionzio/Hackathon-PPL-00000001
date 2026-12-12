"""Rotas de administração de contas e auditoria (CA11, CA13.3)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel, ConfigDict, Field, model_validator

from planejamento.aplicacao import contas as casos
from planejamento.aplicacao.portas import AbrirRepositorios, Relogio
from planejamento.dominio.conta import Papel
from planejamento.rotas.contrato import ContaResposta, EventoAuditoria
from planejamento.rotas.erros import Erro
from planejamento.rotas.sessao import exigir, obter_relogio, obter_repositorios


class CriarConta(BaseModel):
    model_config = ConfigDict(extra="forbid")
    usuario: str = Field(min_length=1, max_length=120)
    senha: str = Field(min_length=10, max_length=128)
    papel: Papel


class AtualizarConta(BaseModel):
    model_config = ConfigDict(extra="forbid")
    papel: Papel | None = None
    ativo: bool | None = None
    senha: str | None = Field(default=None, min_length=10, max_length=128)

    @model_validator(mode="after")
    def exigir_alteracao(self):
        if self.papel is None and self.ativo is None and self.senha is None:
            raise ValueError("Informe ao menos um campo para atualizar.")
        return self


rotas = APIRouter(
    tags=["contas"],
    dependencies=[Depends(exigir("usuarios:gerir"))],
)


@rotas.get("/usuarios", response_model=list[ContaResposta])
def listar(abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)]):
    return casos.listar_contas(abrir)


@rotas.post(
    "/usuarios", response_model=ContaResposta, status_code=status.HTTP_201_CREATED,
    responses={409: {"model": Erro}, 422: {"model": Erro}},
)
def criar(
    entrada: CriarConta,
    request: Request,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
):
    return casos.criar_conta(
        abrir, relogio, request.state.conta.usuario,
        entrada.usuario, entrada.senha, entrada.papel,
    )


@rotas.patch(
    "/usuarios/{id}", response_model=ContaResposta,
    responses={404: {"model": Erro}, 409: {"model": Erro}, 422: {"model": Erro}},
)
def atualizar(
    id: int,
    entrada: AtualizarConta,
    request: Request,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
):
    return casos.atualizar_conta(
        abrir, relogio, request.state.conta.usuario, id,
        papel=entrada.papel, ativo=entrada.ativo, senha=entrada.senha,
    )


@rotas.get("/auditoria", response_model=list[EventoAuditoria])
def auditoria(abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)]):
    return casos.listar_auditoria(abrir)
