"""Casos de uso do plano de ação e das tarefas da semana."""

from dataclasses import replace
from datetime import date

from planejamento.aplicacao.portas import AbrirRepositorios, CatalogoDeModelos
from planejamento.dominio.erros import Conflito, ErroDeNegocio, NaoEncontrado
from planejamento.dominio.plano import Objetivo
from planejamento.dominio.plano_de_acao import atualizar_tarefa, planejar_tarefas
from planejamento.dominio.semana import Semana, agrupar_semana
from planejamento.dominio.tarefa import Situacao, Tarefa


def gerar_plano(
    abrir: AbrirRepositorios,
    catalogo: CatalogoDeModelos,
    objetivo_id: int,
    modelo_id: str,
    data_evento: date,
    hoje: date,
) -> Objetivo:
    with abrir() as repositorios:
        # `obter_objetivo` reserva o objetivo: dois pedidos juntos não geram dois planos (RN12).
        objetivo = repositorios.plano.obter_objetivo(objetivo_id)
        if objetivo is None:
            raise NaoEncontrado("nao_encontrado", "Esse objetivo não existe.")
        if objetivo.tarefas:
            raise Conflito("plano_ja_gerado", "Esse objetivo já tem um plano de ação.")
        modelo = next((m for m in catalogo.listar() if m.id == modelo_id), None)
        if modelo is None:
            raise ErroDeNegocio("valor_invalido", "Escolha um dos modelos da lista.", "modelo_id")
        tarefas = planejar_tarefas(objetivo_id, modelo, data_evento, hoje)
        return replace(objetivo, tarefas=tuple(repositorios.plano.incluir_tarefas(tarefas)))


def ler_semana(abrir: AbrirRepositorios, hoje: date, inicio: date | None = None) -> Semana:
    """Semana que contém `inicio`, ou a atual, com as tarefas de todos os objetivos."""
    with abrir() as repositorios:
        plano = repositorios.plano.ler()
    tarefas = [tarefa for objetivo in plano.objetivos for tarefa in objetivo.tarefas]
    return agrupar_semana(tarefas, hoje, inicio or hoje)


def alterar_tarefa(
    abrir: AbrirRepositorios,
    tarefa_id: int,
    hoje: date,
    situacao: Situacao | None = None,
    prazo: date | None = None,
) -> Tarefa:
    if situacao is None and prazo is None:
        raise ErroDeNegocio("valor_invalido", "Informe a situação ou a nova data da tarefa.")
    with abrir() as repositorios:
        tarefa = repositorios.plano.obter_tarefa(tarefa_id)
        if tarefa is None:
            raise NaoEncontrado("nao_encontrado", "Essa tarefa não existe.")
        # Reserva o objetivo e lê a tarefa de novo, para que dois pedidos juntos
        # (situação em um, data no outro) não desfaçam um ao outro.
        repositorios.plano.obter_objetivo(tarefa.objetivo_id)
        tarefa = repositorios.plano.obter_tarefa(tarefa_id)
        alterada = atualizar_tarefa(tarefa, hoje, situacao, prazo)
        repositorios.plano.alterar_tarefa(alterada)
        return alterada
