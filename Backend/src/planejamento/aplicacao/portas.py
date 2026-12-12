"""Portas: o que a aplicação precisa do mundo externo."""

from collections.abc import Callable, Iterable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

from planejamento.dominio.conta import Conta, EventoDeAuditoria, Sessao
from planejamento.dominio.interacao import Interacao, Metricas
from planejamento.dominio.modelo import Modelo
from planejamento.dominio.plano import Meta, Objetivo, Plano
from planejamento.dominio.registro import Registro
from planejamento.dominio.tarefa import Tarefa


class Relogio(Protocol):
    """Informa a data e a hora atuais. Nos testes, são fixas."""

    def hoje(self) -> date: ...

    def agora(self) -> datetime:
        """Data e hora com fuso."""
        ...


class CatalogoDeModelos(Protocol):
    """Fornece os modelos de plano de ação."""

    def listar(self) -> list[Modelo]: ...


# Nos repositórios, `incluir` devolve o item com `id`, `obter` devolve `None`
# quando ele não existe e `alterar` substitui o item inteiro. Alterar um item
# que não existe é erro de programação e levanta `LookupError`.


class RepositorioDoPlano(Protocol):
    def ler(self) -> Plano:
        """Plano completo, com objetivos, metas e tarefas na ordem de inclusão."""
        ...

    def salvar_textos(
        self, missao: str | None, visao: str | None, perguntas_puladas: Iterable[str]
    ) -> None:
        """Salva o que pertence ao plano, sem mexer nos objetivos."""
        ...

    def incluir_objetivo(self, titulo: str) -> Objetivo: ...

    def obter_objetivo(self, id: int) -> Objetivo | None:
        """Reserva o objetivo até o fim da operação, para não gerar dois planos (RN12)."""
        ...

    def renomear_objetivo(self, id: int, titulo: str) -> None: ...

    def incluir_meta(self, meta: Meta) -> Meta: ...

    def obter_meta(self, id: int) -> Meta | None: ...

    def alterar_meta(self, meta: Meta) -> None: ...

    def incluir_tarefas(self, tarefas: Iterable[Tarefa]) -> list[Tarefa]: ...

    def obter_tarefa(self, id: int) -> Tarefa | None: ...

    def alterar_tarefa(self, tarefa: Tarefa) -> None: ...


class RepositorioDeRegistros(Protocol):
    def incluir(self, registro: Registro) -> Registro: ...

    def listar(self) -> list[Registro]:
        """Do mais recente ao mais antigo, na ordem da RN20."""
        ...

    def somar_atendimentos(self) -> int:
        """Total geral (RN20). Não traz atividade nem texto: todo papel pode ver (RN24)."""
        ...

    def buscar(self, termos: Iterable[str], limite: int = 3) -> list[Registro]:
        """Registros com qualquer um dos termos, no texto da ata ou na atividade.

        Vêm primeiro os que têm mais termos e, no empate, a ordem da RN20. Os termos
        saem de `extrair_termos`; sem nenhum, devolve vazio. Não confere permissão:
        só chame para quem tem `registros:ler` (CA8.6).
        """
        ...


class RepositorioDeContas(Protocol):
    def incluir(self, conta: Conta) -> Conta:
        """Levanta `Conflito` com `usuario_existente` se o nome já estiver em uso."""
        ...

    def listar(self) -> list[Conta]: ...

    def obter(self, id: int) -> Conta | None: ...

    def obter_por_usuario(self, usuario: str) -> Conta | None:
        """Reserva a conta até o fim da operação, para contar todas as falhas (RN27)."""
        ...

    def alterar(self, conta: Conta) -> None:
        """Salva senha, papel, situação e tentativas. O nome de usuário não muda."""
        ...

    def contar_administracoes_ativas(self) -> int:
        """Reserva essas contas até o fim da operação, para proteger a última (RN28)."""
        ...


class RepositorioDeSessoes(Protocol):
    def incluir(self, sessao: Sessao) -> None: ...

    def obter(self, token_hash: str) -> Sessao | None:
        """Devolve também sessão vencida: quem chama compara com o relógio."""
        ...

    def excluir(self, token_hash: str) -> None: ...

    def excluir_da_conta(self, conta_id: int) -> None: ...

    def excluir_vencidas(self, agora: datetime) -> None: ...


class RepositorioDeAuditoria(Protocol):
    def incluir(self, evento: EventoDeAuditoria) -> None: ...

    def listar(self, limite: int = 100) -> list[EventoDeAuditoria]:
        """Do mais recente ao mais antigo."""
        ...


class RepositorioDeInteracoes(Protocol):
    def incluir(self, interacao: Interacao) -> Interacao:
        """Se a sessão já terminou, grava sem ela."""
        ...

    def avaliar(self, id: int, sessao: str, util: bool) -> bool:
        """Marca só se for uma pergunta dessa sessão. Devolve se marcou."""
        ...

    def medir(self) -> Metricas:
        """Conta só as perguntas, e não as sugestões de redação."""
        ...


@dataclass(frozen=True)
class Repositorios:
    """Repositórios que participam da mesma transação."""

    plano: RepositorioDoPlano
    registros: RepositorioDeRegistros
    contas: RepositorioDeContas
    sessoes: RepositorioDeSessoes
    auditoria: RepositorioDeAuditoria
    interacoes: RepositorioDeInteracoes


# Uso: `with abrir_repositorios() as repositorios: ...`, uma vez por caso de uso.
# Tudo é salvo no fim do bloco; se houver erro, nada é salvo (RN22, RN29).
AbrirRepositorios = Callable[[], AbstractContextManager[Repositorios]]
