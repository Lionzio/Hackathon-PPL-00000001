"""Plano de ação: prazos a partir de um modelo e atualização das tarefas."""

from dataclasses import replace
from datetime import date, timedelta

from planejamento.dominio.erros import ErroDeNegocio
from planejamento.dominio.modelo import Modelo
from planejamento.dominio.tarefa import Situacao, Tarefa


def planejar_tarefas(
    objetivo_id: int, modelo: Modelo, data_evento: date, hoje: date
) -> list[Tarefa]:
    """Aplica o modelo à data do evento (RN9 a RN11).

    Devolve as tarefas por data, com as sem data no início. No empate, vale a
    ordem das etapas no modelo.
    """
    if data_evento < hoje:
        raise ErroDeNegocio(
            "data_passada", "A data do evento deve ser hoje ou uma data futura.", "data_evento"
        )
    tarefas = []
    for etapa in modelo.etapas:
        try:
            prazo = data_evento - timedelta(weeks=etapa.semanas_antes)
        except OverflowError:
            raise ErroDeNegocio(
                "data_invalida", "Escolha uma data de evento mais próxima.", "data_evento"
            ) from None
        tarefas.append(Tarefa(objetivo_id, etapa.titulo, prazo if prazo >= hoje else None))
    return sorted(tarefas, key=lambda tarefa: tarefa.prazo or date.min)


def atualizar_tarefa(
    tarefa: Tarefa, hoje: date, situacao: Situacao | None = None, prazo: date | None = None
) -> Tarefa:
    """Conclui, reabre ou dá nova data à tarefa (RN17). `None` mantém o valor atual."""
    if prazo is not None:
        if prazo < hoje:
            raise ErroDeNegocio(
                "data_passada", "A nova data deve ser hoje ou uma data futura.", "prazo"
            )
        tarefa = replace(tarefa, prazo=prazo)
    if situacao is not None and situacao != tarefa.situacao:
        concluida_em = hoje if situacao is Situacao.CONCLUIDA else None
        tarefa = replace(tarefa, situacao=situacao, concluida_em=concluida_em)
    return tarefa
