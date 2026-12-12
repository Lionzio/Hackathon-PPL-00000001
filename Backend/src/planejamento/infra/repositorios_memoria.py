"""Repositórios em memória, para testar regras e rotas sem banco."""

from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field, replace
from datetime import datetime
from itertools import count

from planejamento.aplicacao.portas import Repositorios
from planejamento.dominio.busca import radicais
from planejamento.dominio.conta import Conta, EventoDeAuditoria, Papel, Sessao
from planejamento.dominio.erros import Conflito
from planejamento.dominio.interacao import Interacao, Metricas, TipoDeInteracao, medir
from planejamento.dominio.plano import Meta, Objetivo, Plano
from planejamento.dominio.registro import Registro
from planejamento.dominio.tarefa import Tarefa


@dataclass
class _Dados:
    plano: Plano = Plano()
    objetivos: dict[int, Objetivo] = field(default_factory=dict)
    metas: dict[int, Meta] = field(default_factory=dict)
    tarefas: dict[int, Tarefa] = field(default_factory=dict)
    registros: dict[int, Registro] = field(default_factory=dict)
    contas: dict[int, Conta] = field(default_factory=dict)
    sessoes: dict[str, Sessao] = field(default_factory=dict)
    auditoria: list[EventoDeAuditoria] = field(default_factory=list)
    interacoes: dict[int, Interacao] = field(default_factory=dict)


def _incluir(itens: dict, item):
    salvo = replace(item, id=max(itens, default=0) + 1)
    itens[salvo.id] = salvo
    return salvo


def _alterar(itens: dict, item) -> None:
    if item.id not in itens:
        raise LookupError("O item a alterar não existe.")
    itens[item.id] = item


class PlanoEmMemoria:
    def __init__(self, dados: _Dados) -> None:
        self._dados = dados

    def _completar(self, objetivo: Objetivo) -> Objetivo:
        metas = self._dados.metas.values()
        tarefas = self._dados.tarefas.values()
        return replace(
            objetivo,
            metas=tuple(m for m in metas if m.objetivo_id == objetivo.id),
            tarefas=tuple(t for t in tarefas if t.objetivo_id == objetivo.id),
        )

    def ler(self) -> Plano:
        objetivos = self._dados.objetivos.values()
        return replace(
            self._dados.plano,
            objetivos=tuple(self._completar(objetivo) for objetivo in objetivos),
        )

    def salvar_textos(
        self, missao: str | None, visao: str | None, perguntas_puladas: Iterable[str]
    ) -> None:
        self._dados.plano = Plano(missao, visao, frozenset(perguntas_puladas))

    def incluir_objetivo(self, titulo: str) -> Objetivo:
        return _incluir(self._dados.objetivos, Objetivo(id=0, titulo=titulo))

    def obter_objetivo(self, id: int) -> Objetivo | None:
        objetivo = self._dados.objetivos.get(id)
        return self._completar(objetivo) if objetivo else None

    def renomear_objetivo(self, id: int, titulo: str) -> None:
        _alterar(self._dados.objetivos, Objetivo(id=id, titulo=titulo))

    def incluir_meta(self, meta: Meta) -> Meta:
        return _incluir(self._dados.metas, meta)

    def obter_meta(self, id: int) -> Meta | None:
        return self._dados.metas.get(id)

    def alterar_meta(self, meta: Meta) -> None:
        _alterar(self._dados.metas, meta)

    def incluir_tarefas(self, tarefas: Iterable[Tarefa]) -> list[Tarefa]:
        return [_incluir(self._dados.tarefas, tarefa) for tarefa in tarefas]

    def obter_tarefa(self, id: int) -> Tarefa | None:
        return self._dados.tarefas.get(id)

    def alterar_tarefa(self, tarefa: Tarefa) -> None:
        _alterar(self._dados.tarefas, tarefa)


class RegistrosEmMemoria:
    def __init__(self, dados: _Dados) -> None:
        self._dados = dados

    def incluir(self, registro: Registro) -> Registro:
        return _incluir(self._dados.registros, registro)

    def listar(self) -> list[Registro]:
        return sorted(
            self._dados.registros.values(), key=lambda r: (r.data, r.id), reverse=True
        )

    def somar_atendimentos(self) -> int:
        return sum(registro.total or 0 for registro in self._dados.registros.values())

    def buscar(self, termos: Iterable[str], limite: int = 3) -> list[Registro]:
        procurados = [radicais(termo) for termo in termos]

        def contar(registro: Registro) -> int:
            presentes = radicais(registro.texto or registro.atividade or "")
            return sum(bool(termo) and termo <= presentes for termo in procurados)

        encontrados = [registro for registro in self.listar() if contar(registro)]
        # `sorted` mantém a ordem da RN20 entre os que empatam.
        return sorted(encontrados, key=contar, reverse=True)[:limite]


class ContasEmMemoria:
    def __init__(self, dados: _Dados) -> None:
        self._dados = dados

    def incluir(self, conta: Conta) -> Conta:
        if self.obter_por_usuario(conta.usuario):
            raise Conflito(
                "usuario_existente", "Já existe uma conta com esse usuário.", "usuario"
            )
        return _incluir(self._dados.contas, conta)

    def listar(self) -> list[Conta]:
        return list(self._dados.contas.values())

    def obter(self, id: int) -> Conta | None:
        return self._dados.contas.get(id)

    def obter_por_usuario(self, usuario: str) -> Conta | None:
        return next((c for c in self.listar() if c.usuario == usuario), None)

    def alterar(self, conta: Conta) -> None:
        salva = self.obter(conta.id)
        _alterar(
            self._dados.contas,
            replace(conta, usuario=salva.usuario) if salva else conta,
        )

    def contar_administracoes_ativas(self) -> int:
        return sum(c.ativo and c.papel == Papel.ADMINISTRACAO for c in self.listar())


class SessoesEmMemoria:
    def __init__(self, dados: _Dados) -> None:
        self._dados = dados

    def _manter(self, condicao) -> None:
        self._dados.sessoes = {
            token: sessao for token, sessao in self._dados.sessoes.items() if condicao(sessao)
        }
        # Como no banco, o fim da sessão desliga as interações dela (RN33).
        self._dados.interacoes = {
            id: i if i.sessao in self._dados.sessoes else replace(i, sessao=None)
            for id, i in self._dados.interacoes.items()
        }

    def incluir(self, sessao: Sessao) -> None:
        self._dados.sessoes[sessao.token_hash] = sessao

    def obter(self, token_hash: str) -> Sessao | None:
        return self._dados.sessoes.get(token_hash)

    def excluir(self, token_hash: str) -> None:
        self._manter(lambda sessao: sessao.token_hash != token_hash)

    def excluir_da_conta(self, conta_id: int) -> None:
        self._manter(lambda sessao: sessao.conta_id != conta_id)

    def excluir_vencidas(self, agora: datetime) -> None:
        self._manter(lambda sessao: sessao.expira_em > agora)


class AuditoriaEmMemoria:
    def __init__(self, dados: _Dados) -> None:
        self._dados = dados

    def incluir(self, evento: EventoDeAuditoria) -> None:
        usuarios = {conta.usuario for conta in self._dados.contas.values()}
        if not {evento.autor, evento.alvo} <= usuarios:
            raise LookupError("Autor ou alvo da auditoria não existe.")
        self._dados.auditoria.append(evento)

    def listar(self, limite: int = 100) -> list[EventoDeAuditoria]:
        ordem = count()
        eventos = sorted(
            self._dados.auditoria, key=lambda e: (e.quando, next(ordem)), reverse=True
        )
        return eventos[:limite]


class InteracoesEmMemoria:
    def __init__(self, dados: _Dados) -> None:
        self._dados = dados

    def incluir(self, interacao: Interacao) -> Interacao:
        if interacao.sessao not in self._dados.sessoes:
            interacao = replace(interacao, sessao=None)
        return _incluir(self._dados.interacoes, interacao)

    def avaliar(self, id: int, sessao: str, util: bool) -> bool:
        interacao = self._dados.interacoes.get(id)
        if interacao is None or interacao.sessao != sessao:
            return False
        if interacao.tipo is not TipoDeInteracao.PERGUNTA:
            return False
        self._dados.interacoes[id] = replace(interacao, util=util)
        return True

    def medir(self) -> Metricas:
        return medir(self._dados.interacoes.values())


class BancoEmMemoria:
    """Cumpre `AbrirRepositorios`. Trabalha em uma cópia, aceita só se não houver erro."""

    def __init__(self) -> None:
        self._dados = _Dados()

    @contextmanager
    def __call__(self) -> Iterator[Repositorios]:
        dados = deepcopy(self._dados)
        yield Repositorios(
            plano=PlanoEmMemoria(dados),
            registros=RegistrosEmMemoria(dados),
            contas=ContasEmMemoria(dados),
            sessoes=SessoesEmMemoria(dados),
            auditoria=AuditoriaEmMemoria(dados),
            interacoes=InteracoesEmMemoria(dados),
        )
        self._dados = dados
