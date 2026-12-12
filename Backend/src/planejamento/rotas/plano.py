"""Rotas da entrevista e da matriz de metas."""

from dataclasses import asdict
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel, BeforeValidator, ConfigDict

from planejamento.aplicacao import plano as casos
from planejamento.aplicacao.portas import AbrirRepositorios, Relogio
from planejamento.dominio.plano import Meta, Objetivo, Plano, lacunas, proxima_pergunta
from planejamento.rotas.erros import Erro
from planejamento.rotas.contrato import CriarObjetivo, MetaEntrada, RespostaTexto
from planejamento.rotas.sessao import exigir

rotas = APIRouter(tags=["plano"])
exigir_leitura = exigir("plano:ler")
exigir_edicao = exigir("plano:editar")


def _conferir_prazo(valor: object) -> date | None:
    if valor is None:
        return None
    # O erro de negócio atravessa o Pydantic e chega à tela como `data_invalida`.
    return casos.ler_data(valor.strip() if isinstance(valor, str) else "", "prazo")


class MetaRecebida(MetaEntrada):
    """Entrada do contrato, com o prazo só em `AAAA-MM-DD`."""

    prazo: Annotated[date | None, BeforeValidator(_conferir_prazo)] = None


class MetaMatriz(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    descricao: str
    medida: str | None
    prazo: date | None
    responsavel: str | None
    resultado: str | None
    situacao: str
    lacunas: list[str]


class TarefaMatriz(BaseModel):
    id: int
    objetivo_id: int
    titulo: str
    prazo: date | None
    situacao: str


class AvancoMatriz(BaseModel):
    concluidas: int
    total: int


class ObjetivoMatriz(BaseModel):
    id: int
    titulo: str
    metas: list[MetaMatriz]
    tarefas: list[TarefaMatriz]
    avanco: AvancoMatriz


class PlanoMatriz(BaseModel):
    missao: str | None
    visao: str | None
    objetivos: list[ObjetivoMatriz]
    proxima_pergunta: str | None


class MetaCriada(MetaEntrada):
    id: int
    situacao: str
    lacunas: list[str]


def obter_repositorios(request: Request) -> AbrirRepositorios:
    return request.app.state.abrir_repositorios


def obter_relogio(request: Request) -> Relogio:
    return request.app.state.relogio


def _meta(meta: Meta) -> dict:
    faltam = lacunas(meta)
    dados = asdict(meta)
    dados.pop("objetivo_id")
    return {**dados, "situacao": "incompleta" if faltam else "completa", "lacunas": faltam}


def _objetivo(objetivo: Objetivo) -> dict:
    tarefas = [
        {"id": t.id, "objetivo_id": t.objetivo_id, "titulo": t.titulo, "prazo": t.prazo,
         "situacao": t.situacao.value}
        for t in objetivo.tarefas
    ]
    concluidas = sum(t["situacao"] == "concluida" for t in tarefas)
    return {"id": objetivo.id, "titulo": objetivo.titulo, "metas": [_meta(m) for m in objetivo.metas],
            "tarefas": tarefas, "avanco": {"concluidas": concluidas, "total": len(tarefas)}}


def _plano(plano: Plano) -> dict:
    return {"missao": plano.missao, "visao": plano.visao,
            "objetivos": [_objetivo(o) for o in plano.objetivos],
            "proxima_pergunta": proxima_pergunta(plano)}


@rotas.get(
    "/plano",
    response_model=PlanoMatriz,
    dependencies=[Depends(exigir_leitura)],
    responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
)
def ler(
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
) -> dict:
    return _plano(casos.ler_plano(abrir))


@rotas.put(
    "/entrevista/{pergunta}",
    response_model=PlanoMatriz,
    dependencies=[Depends(exigir_edicao)],
    responses={401: {"model": Erro}, 403: {"model": Erro}, 404: {"model": Erro}, 409: {"model": Erro}, 422: {"model": Erro}},
)
def responder(
    pergunta: str,
    entrada: RespostaTexto,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
) -> dict:
    return _plano(casos.responder(abrir, pergunta, entrada.resposta, relogio.hoje()))


@rotas.post(
    "/objetivos",
    status_code=status.HTTP_201_CREATED,
    response_model=ObjetivoMatriz,
    dependencies=[Depends(exigir_edicao)],
    responses={401: {"model": Erro}, 403: {"model": Erro}, 409: {"model": Erro}, 422: {"model": Erro}},
)
def criar_objetivo(
    entrada: CriarObjetivo,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
) -> Objetivo:
    return _objetivo(casos.incluir_objetivo(abrir, entrada.titulo))


@rotas.post(
    "/objetivos/{objetivo_id}/metas",
    status_code=status.HTTP_201_CREATED,
    response_model=MetaCriada,
    dependencies=[Depends(exigir_edicao)],
    responses={401: {"model": Erro}, 403: {"model": Erro}, 404: {"model": Erro}, 409: {"model": Erro}, 422: {"model": Erro}},
)
def criar_meta(
    objetivo_id: int,
    entrada: MetaRecebida,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
) -> dict:
    meta = casos.incluir_meta(abrir, objetivo_id, entrada.model_dump(), relogio.hoje())
    return _meta(meta)


@rotas.put(
    "/metas/{meta_id}",
    response_model=MetaCriada,
    dependencies=[Depends(exigir_edicao)],
    responses={401: {"model": Erro}, 403: {"model": Erro}, 404: {"model": Erro}, 422: {"model": Erro}},
)
def atualizar_meta(
    meta_id: int,
    entrada: MetaRecebida,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
) -> dict:
    meta = casos.atualizar_meta(abrir, meta_id, entrada.model_dump(), relogio.hoje())
    return _meta(meta)


