"""Casos de uso dos registros e do painel."""

from dataclasses import dataclass

from planejamento.aplicacao.portas import AbrirRepositorios
from planejamento.dominio.plano import Objetivo
from planejamento.dominio.registro import Registro, total_de_atendimentos


@dataclass(frozen=True)
class Painel:
    objetivos: tuple[Objetivo, ...]
    registros: tuple[Registro, ...]
    total_atendimentos: int


def registrar(abrir: AbrirRepositorios, registro: Registro) -> Registro:
    """Recebe o registro já conferido por `criar_ata` ou `criar_atendimento`."""
    with abrir() as repositorios:
        return repositorios.registros.incluir(registro)


def ler_painel(abrir: AbrirRepositorios, pode_ler_registros: bool) -> Painel:
    """Sem `registros:ler`, só o total sai daqui; o conteúdo é descartado (V13)."""
    with abrir() as repositorios:
        objetivos = repositorios.plano.ler().objetivos
        registros = tuple(repositorios.registros.listar())
    return Painel(
        objetivos=objetivos,
        registros=registros if pode_ler_registros else (),
        total_atendimentos=total_de_atendimentos(registros),
    )
