"""Contexto do assistente: o que a pergunta pede e a permissão deixa ler (MS-3).

Provisório: os grupos da semana e as lacunas são calculados aqui, pelas regras da
especificação, porque os casos de uso das telas (BE-03 a BE-05) ainda não existem.
Quando existirem, este módulo deve usá-los, para o assistente e as telas não divergirem.
"""

import re
from collections.abc import Collection, Iterable, Iterator
from datetime import date, timedelta

from assistente_ia.contrato import (
    LIMITE_DE_ITENS,
    LIMITE_DO_CONTEXTO,
    Intencao,
    ItemDeContexto,
    TipoDeItem,
)

from planejamento.aplicacao.portas import Relogio, Repositorios
from planejamento.dominio.busca import extrair_termos, radicais
from planejamento.dominio.plano import Meta, Objetivo, Plano
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Situacao, Tarefa, calcular_avanco

LER_REGISTROS = "registros:ler"
_LIMITE_DO_TITULO = 120
_LIMITE_DO_TEXTO = 800
_MAXIMO_DE_REGISTROS = 3


def montar_contexto(
    relogio: Relogio,
    repositorios: Repositorios,
    pergunta: str,
    intencao: Intencao,
    permissoes: Collection[str],
) -> tuple[ItemDeContexto, ...]:
    """Devolve até 8 itens e 4.000 caracteres, do mais ao menos importante."""
    termos = extrair_termos(pergunta)
    pode_ler = LER_REGISTROS in permissoes
    match intencao:
        case Intencao.SEMANA:
            itens = _semana(repositorios.plano.ler(), relogio.hoje())
        case Intencao.LACUNAS:
            itens = _lacunas(repositorios.plano.ler())
        case Intencao.AVANCO:
            itens = map(_objetivo, repositorios.plano.ler().objetivos)
        case Intencao.ATENDIMENTOS:
            itens = _atendimentos(repositorios, pode_ler)
        case Intencao.REGISTROS:
            itens = _registros(repositorios, termos) if pode_ler else ()
        case Intencao.NENHUMA:
            itens = _por_termos(repositorios, termos, pode_ler)
        case _:
            itens = ()
    return _limitar(itens)


# --- Itens por intenção


def _semana(plano: Plano, hoje: date) -> Iterator[ItemDeContexto]:
    """Mesma separação da tela Semana (RN13 e RN14)."""
    inicio = hoje - timedelta(days=hoje.weekday())
    fim = inicio + timedelta(days=6)
    atrasadas, da_semana, sem_data = [], [], []
    for tarefa in _tarefas(plano):
        aberta = tarefa.situacao is Situacao.A_FAZER
        if tarefa.prazo is None:
            if aberta:
                sem_data.append(tarefa)
        elif aberta and tarefa.prazo < hoje:
            atrasadas.append(tarefa)
        elif inicio <= tarefa.prazo <= fim:
            da_semana.append(tarefa)

    if not (atrasadas or da_semana or sem_data):
        for objetivo in plano.objetivos:
            yield _objetivo(objetivo, "Nenhuma tarefa nesta semana. ")
        return
    for tarefa in sorted(atrasadas, key=lambda t: t.prazo):
        yield _tarefa(tarefa, "Atrasada. ")
    for tarefa in sorted(
        da_semana, key=lambda t: (t.situacao is Situacao.CONCLUIDA, t.prazo)
    ):
        yield _tarefa(tarefa, "Desta semana. ")
    for tarefa in sem_data:
        yield _tarefa(tarefa)


def _lacunas(plano: Plano) -> Iterator[ItemDeContexto]:
    metas = _metas(plano)
    # `sorted` mantém a ordem de inclusão dentro de cada grupo.
    return map(_meta, sorted(metas, key=lambda meta: not _o_que_falta(meta)))


def _atendimentos(repositorios: Repositorios, pode_ler: bool) -> Iterator[ItemDeContexto]:
    total = repositorios.registros.somar_atendimentos()
    yield ItemDeContexto(
        f"{TipoDeItem.PAINEL}:0",
        TipoDeItem.PAINEL,
        "Total de atendimentos",
        f"{total} atendimentos registrados no total.",
    )
    if pode_ler:
        relatorios = [
            registro
            for registro in repositorios.registros.listar()
            if registro.tipo is TipoDeRegistro.ATENDIMENTO
        ]
        yield from map(_registro, relatorios[:_MAXIMO_DE_REGISTROS])


def _registros(repositorios: Repositorios, termos: list[str]) -> Iterator[ItemDeContexto]:
    if termos:
        registros = repositorios.registros.buscar(termos, _MAXIMO_DE_REGISTROS)
    else:
        registros = repositorios.registros.listar()[:_MAXIMO_DE_REGISTROS]
    return (_registro(registro, termos) for registro in registros)


def _por_termos(
    repositorios: Repositorios, termos: list[str], pode_ler: bool
) -> Iterator[ItemDeContexto]:
    if not termos:
        return
    procurados = radicais(" ".join(termos))

    def contar(*textos: str | None) -> int:
        return len(procurados & radicais(" ".join(filter(None, textos))))

    def melhores(itens, pontos, quantidade):
        return sorted(filter(pontos, itens), key=pontos, reverse=True)[:quantidade]

    plano = repositorios.plano.ler()
    yield from map(
        _meta,
        melhores(
            _metas(plano), lambda m: contar(m.descricao, m.medida, m.responsavel, m.resultado), 2
        ),
    )
    yield from map(_tarefa, melhores(_tarefas(plano), lambda t: contar(t.titulo), 3))
    if pode_ler:
        yield from _registros(repositorios, termos)


# --- Um item de cada tipo. Situação e prazo vêm antes dos textos livres.


def _tarefa(tarefa: Tarefa, grupo: str = "") -> ItemDeContexto:
    prazo = f"Prazo: {_data(tarefa.prazo)}." if tarefa.prazo else "Sem data."
    # O validador só aceita "concluída" na resposta se a fonte disser isso (MS-4).
    situacao = "Concluída." if tarefa.situacao is Situacao.CONCLUIDA else "A fazer."
    return _item(TipoDeItem.TAREFA, tarefa.id, tarefa.titulo, f"{grupo}{prazo} {situacao}")


def _meta(meta: Meta) -> ItemDeContexto:
    falta = _o_que_falta(meta)
    partes = [f"Incompleta. Falta: {', '.join(falta)}." if falta else "Completa: nada falta."]
    if meta.prazo:
        partes.append(f"Prazo: {_data(meta.prazo)}.")
    for rotulo, valor in (
        ("Responsável", meta.responsavel),
        ("Medida", meta.medida),
        ("Resultado", meta.resultado),
    ):
        if valor:
            partes.append(f"{rotulo}: {valor}.")
    return _item(TipoDeItem.META, meta.id, meta.descricao, " ".join(partes))


def _objetivo(objetivo: Objetivo, antes: str = "") -> ItemDeContexto:
    avanco = calcular_avanco(objetivo.tarefas)
    texto = (
        f"{avanco.concluidas} de {avanco.total} tarefas concluídas."
        if avanco.total
        else "Sem plano de ação."
    )
    return _item(TipoDeItem.OBJETIVO, objetivo.id, objetivo.titulo, antes + texto)


def _registro(registro: Registro, termos: Iterable[str] = ()) -> ItemDeContexto:
    if registro.tipo is TipoDeRegistro.ATA:
        titulo, texto = "Ata", _trecho(registro.texto or "", termos)
    else:
        titulo, texto = "Atendimento", f"{registro.total} atendimentos. {registro.atividade}."
    return _item(
        TipoDeItem.REGISTRO, registro.id, f"{titulo} de {_data(registro.data)}", texto
    )


def _item(tipo: TipoDeItem, id: int | None, titulo: str, texto: str) -> ItemDeContexto:
    return ItemDeContexto(
        f"{tipo}:{id}",
        tipo,
        _encurtar(titulo, _LIMITE_DO_TITULO),
        _encurtar(texto, _LIMITE_DO_TEXTO),
    )


# --- Apoio


def _metas(plano: Plano) -> list[Meta]:
    return [meta for objetivo in plano.objetivos for meta in objetivo.metas]


def _tarefas(plano: Plano) -> list[Tarefa]:
    return [tarefa for objetivo in plano.objetivos for tarefa in objetivo.tarefas]


def _o_que_falta(meta: Meta) -> list[str]:
    """Lacunas na ordem da RN6."""
    campos = (("medida", meta.medida), ("prazo", meta.prazo), ("responsável", meta.responsavel))
    return [nome for nome, valor in campos if not valor]


def _data(data: date) -> str:
    # Como a validação da RN32 lê as datas da resposta.
    return f"{data:%d/%m/%Y}"


def _trecho(texto: str, termos: Iterable[str]) -> str:
    """Em ata longa, começa perto do primeiro termo encontrado."""
    if len(texto) <= _LIMITE_DO_TEXTO:
        return texto
    procurados = radicais(" ".join(termos))
    for palavra in re.finditer(r"\w+", texto):
        if radicais(palavra[0]) & procurados:
            inicio = max(0, palavra.start() - 100)
            if inicio:
                return "…" + texto[texto.find(" ", inicio) + 1 :]
            break
    return texto


def _encurtar(texto: str, limite: int) -> str:
    return texto if len(texto) <= limite else texto[: limite - 1].rstrip() + "…"


def _limitar(itens: Iterable[ItemDeContexto]) -> tuple[ItemDeContexto, ...]:
    """O primeiro item que não couber encerra a lista."""
    escolhidos: list[ItemDeContexto] = []
    ocupado = 0
    for item in itens:
        ocupado += len(item.id) + len(item.titulo) + len(item.texto)
        if len(escolhidos) == LIMITE_DE_ITENS or ocupado > LIMITE_DO_CONTEXTO:
            break
        escolhidos.append(item)
    return tuple(escolhidos)
