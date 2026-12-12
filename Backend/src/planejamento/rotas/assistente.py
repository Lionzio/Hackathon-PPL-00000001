"""Assistente: perguntar, avaliar a resposta e consultar as métricas (H8 e H13)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from planejamento.aplicacao.assistente import Assistente
from planejamento.dominio.acesso import permissoes
from planejamento.dominio.conta import Conta
from planejamento.rotas.contrato import (
    AssistenteEntrada,
    AssistenteResposta,
    AvaliacaoEntrada,
    FonteResposta,
    MetricasResposta,
)
from planejamento.rotas.erros import Erro
from planejamento.rotas.sessao import exigir


def obter_assistente(request: Request) -> Assistente:
    return request.app.state.assistente


Caso = Annotated[Assistente, Depends(obter_assistente)]
QuemUsa = Annotated[Conta, Depends(exigir("assistente:usar"))]

rotas = APIRouter(tags=["assistente"])


# Sem `async`: a espera pelos provedores não trava as outras requisições.
@rotas.post("/assistente", response_model=AssistenteResposta)
def perguntar(
    entrada: AssistenteEntrada, request: Request, conta: QuemUsa, assistente: Caso
) -> AssistenteResposta:
    resposta = assistente.perguntar(
        entrada.pergunta, request.state.sessao, conta.papel, permissoes(conta.papel)
    )
    return AssistenteResposta(
        id=resposta.id,
        resposta=resposta.resposta,
        fontes=[
            FonteResposta(tipo=fonte.tipo, id=fonte.id, titulo=fonte.titulo)
            for fonte in resposta.fontes
        ],
        origem=resposta.origem,
    )


@rotas.post(
    "/assistente/{id}/avaliacao", status_code=204, responses={404: {"model": Erro}}
)
def avaliar(
    id: int, entrada: AvaliacaoEntrada, request: Request, _: QuemUsa, assistente: Caso
) -> None:
    assistente.avaliar(id, request.state.sessao, entrada.util)


@rotas.get(
    "/ia/metricas",
    response_model=MetricasResposta,
    dependencies=[Depends(exigir("auditoria:ler"))],
)
def medir(assistente: Caso) -> MetricasResposta:
    return MetricasResposta.model_validate(assistente.medir(), from_attributes=True)
