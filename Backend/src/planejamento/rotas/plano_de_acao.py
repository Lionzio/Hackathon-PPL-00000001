"""Rotas do plano de ação e das tarefas da semana."""

import re
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from pydantic import field_validator

from planejamento.aplicacao import plano_de_acao as casos
from planejamento.aplicacao.portas import AbrirRepositorios, CatalogoDeModelos, Relogio
from planejamento.dominio.erros import ErroDeNegocio
from planejamento.dominio.semana import Semana
from planejamento.dominio.tarefa import Situacao, Tarefa
from planejamento.rotas.contrato import AtualizarTarefa, CriarPlanoAcao, SemanaResposta
from planejamento.rotas.erros import Erro
from planejamento.rotas.modelos import obter_catalogo
from planejamento.rotas.plano import ObjetivoMatriz, TarefaMatriz, _objetivo
from planejamento.rotas.sessao import exigir, obter_relogio, obter_repositorios

rotas = APIRouter(tags=["plano de ação"])


def _ler_data(valor: object, campo: str) -> date:
    """Aceita só `AAAA-MM-DD`. Sozinho, o Pydantic também aceitaria número e data com hora."""
    if isinstance(valor, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", valor):
        try:
            return date.fromisoformat(valor)
        except ValueError:
            pass
    raise ErroDeNegocio("data_invalida", "Informe uma data válida.", campo)


# Os validadores rodam só para o campo enviado. `ErroDeNegocio` atravessa o Pydantic
# e chega à resposta com o código da especificação, em vez de `valor_invalido`.


class GerarPlano(CriarPlanoAcao):
    @field_validator("data_evento", mode="before")
    @classmethod
    def _conferir_data(cls, valor: object) -> date:
        return _ler_data(valor, "data_evento")


class AlterarTarefa(AtualizarTarefa):
    @field_validator("prazo", mode="before")
    @classmethod
    def _conferir_prazo(cls, valor: object) -> date:
        return _ler_data(valor, "prazo")

    @field_validator("situacao", mode="before")
    @classmethod
    def _recusar_situacao_nula(cls, valor: object) -> object:
        if valor is None:
            raise ErroDeNegocio("valor_invalido", "Informe a situação da tarefa.", "situacao")
        return valor


def _tarefa(tarefa: Tarefa) -> dict:
    return {
        "id": tarefa.id,
        "objetivo_id": tarefa.objetivo_id,
        "titulo": tarefa.titulo,
        "prazo": tarefa.prazo,
        "situacao": tarefa.situacao.value,
    }


def _semana(semana: Semana) -> dict:
    return {
        "inicio": semana.inicio,
        "fim": semana.fim,
        "da_semana": [_tarefa(t) for t in semana.da_semana],
        "atrasadas": [_tarefa(t) for t in semana.atrasadas],
        "reprogramar": [_tarefa(t) for t in semana.reprogramar],
    }


@rotas.post(
    "/objetivos/{objetivo_id}/plano-de-acao",
    status_code=status.HTTP_201_CREATED,
    response_model=ObjetivoMatriz,
    dependencies=[Depends(exigir("plano:editar"))],
    responses={404: {"model": Erro}, 409: {"model": Erro}},
)
def gerar_plano(
    objetivo_id: int,
    entrada: GerarPlano,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    catalogo: Annotated[CatalogoDeModelos, Depends(obter_catalogo)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
) -> dict:
    return _objetivo(
        casos.gerar_plano(
            abrir, catalogo, objetivo_id, entrada.modelo_id, entrada.data_evento, relogio.hoje()
        )
    )


@rotas.get(
    "/semana",
    response_model=SemanaResposta,
    dependencies=[Depends(exigir("plano:ler"))],
)
def ler_semana(
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
    inicio: Annotated[
        str | None,
        Query(description="Qualquer dia da semana, em AAAA-MM-DD. Sem ele, a semana atual."),
    ] = None,
) -> dict:
    dia = _ler_data(inicio, "inicio") if inicio is not None else None
    return _semana(casos.ler_semana(abrir, relogio.hoje(), dia))


@rotas.patch(
    "/tarefas/{tarefa_id}",
    response_model=TarefaMatriz,
    dependencies=[Depends(exigir("tarefas:editar"))],
    responses={404: {"model": Erro}},
)
def alterar_tarefa(
    tarefa_id: int,
    entrada: AlterarTarefa,
    abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
    relogio: Annotated[Relogio, Depends(obter_relogio)],
) -> dict:
    situacao = Situacao(entrada.situacao) if entrada.situacao else None
    return _tarefa(
        casos.alterar_tarefa(abrir, tarefa_id, relogio.hoje(), situacao, entrada.prazo)
    )
