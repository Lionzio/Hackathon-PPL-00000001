"""Tarefas de uma semana, cada uma em um só grupo."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta

from planejamento.dominio.erros import ErroDeNegocio
from planejamento.dominio.tarefa import Situacao, Tarefa


@dataclass(frozen=True)
class Semana:
    """De segunda a domingo. Cada grupo vem por data e, no empate, por `id`."""

    inicio: date
    fim: date
    da_semana: tuple[Tarefa, ...] = ()
    atrasadas: tuple[Tarefa, ...] = ()
    reprogramar: tuple[Tarefa, ...] = ()


def agrupar_semana(tarefas: Iterable[Tarefa], hoje: date, inicio: date) -> Semana:
    """Agrupa as tarefas da semana que contém `inicio` (RN13 a RN15).

    Para a semana atual, passe `hoje` nos dois parâmetros.
    """
    try:
        segunda = inicio - timedelta(days=inicio.weekday())
        domingo = segunda + timedelta(days=6)
    except OverflowError:
        raise ErroDeNegocio(
            "data_invalida", "Escolha uma semana mais próxima.", "inicio"
        ) from None

    da_semana, atrasadas, reprogramar = [], [], []
    for tarefa in sorted(tarefas, key=lambda t: (t.prazo or date.min, t.id or 0)):
        aberta = tarefa.situacao is not Situacao.CONCLUIDA
        if aberta and tarefa.prazo is None:
            reprogramar.append(tarefa)
        elif aberta and tarefa.prazo < hoje:
            atrasadas.append(tarefa)
        elif tarefa.prazo is not None and segunda <= tarefa.prazo <= domingo:
            da_semana.append(tarefa)
    return Semana(segunda, domingo, tuple(da_semana), tuple(atrasadas), tuple(reprogramar))
