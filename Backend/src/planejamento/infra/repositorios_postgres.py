"""Repositórios no PostgreSQL. Só leem e gravam: as regras ficam no domínio."""

from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime

from psycopg import Connection, Cursor, errors
from psycopg.rows import DictRow

from planejamento.aplicacao.portas import Repositorios
from planejamento.dominio.busca import normalizar
from planejamento.dominio.conta import Acao, Conta, EventoDeAuditoria, Papel, Sessao
from planejamento.dominio.erros import Conflito
from planejamento.dominio.interacao import ORIGENS, Interacao, Metricas
from planejamento.dominio.plano import Meta, Objetivo, Plano
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Situacao, Tarefa
from planejamento.infra.banco import abrir

Conexao = Connection[DictRow]


def _exigir_alteracao(cursor: Cursor[DictRow]) -> None:
    if cursor.rowcount == 0:
        raise LookupError("O item a alterar não existe.")


def _tarefa(linha: DictRow) -> Tarefa:
    return Tarefa(**{**linha, "situacao": Situacao(linha["situacao"])})


def _registro(linha: DictRow) -> Registro:
    return Registro(**{**linha, "tipo": TipoDeRegistro(linha["tipo"])})


def _conta(linha: DictRow) -> Conta:
    return Conta(**{**linha, "papel": Papel(linha["papel"])})


class PlanoPostgres:
    def __init__(self, conexao: Conexao) -> None:
        self._conexao = conexao

    def ler(self) -> Plano:
        plano = self._conexao.execute("SELECT * FROM plano").fetchone()
        objetivos = self._conexao.execute("SELECT * FROM objetivos ORDER BY id").fetchall()
        metas = [
            Meta(**linha)
            for linha in self._conexao.execute("SELECT * FROM metas ORDER BY id")
        ]
        tarefas = [
            _tarefa(linha)
            for linha in self._conexao.execute("SELECT * FROM tarefas ORDER BY id")
        ]
        return Plano(
            missao=plano["missao"],
            visao=plano["visao"],
            perguntas_puladas=frozenset(plano["perguntas_puladas"]),
            objetivos=tuple(
                Objetivo(
                    id=objetivo["id"],
                    titulo=objetivo["titulo"],
                    metas=tuple(m for m in metas if m.objetivo_id == objetivo["id"]),
                    tarefas=tuple(t for t in tarefas if t.objetivo_id == objetivo["id"]),
                )
                for objetivo in objetivos
            ),
        )

    def salvar_textos(
        self, missao: str | None, visao: str | None, perguntas_puladas: Iterable[str]
    ) -> None:
        self._conexao.execute(
            "UPDATE plano SET missao = %s, visao = %s, perguntas_puladas = %s",
            (missao, visao, sorted(perguntas_puladas)),
        )

    def incluir_objetivo(self, titulo: str) -> Objetivo:
        linha = self._conexao.execute(
            "INSERT INTO objetivos (titulo) VALUES (%s) RETURNING *", (titulo,)
        ).fetchone()
        return Objetivo(**linha)

    def obter_objetivo(self, id: int) -> Objetivo | None:
        linha = self._conexao.execute(
            "SELECT * FROM objetivos WHERE id = %s FOR UPDATE", (id,)
        ).fetchone()
        if linha is None:
            return None
        metas = self._conexao.execute(
            "SELECT * FROM metas WHERE objetivo_id = %s ORDER BY id", (id,)
        ).fetchall()
        tarefas = self._conexao.execute(
            "SELECT * FROM tarefas WHERE objetivo_id = %s ORDER BY id", (id,)
        ).fetchall()
        return Objetivo(
            **linha,
            metas=tuple(Meta(**meta) for meta in metas),
            tarefas=tuple(_tarefa(tarefa) for tarefa in tarefas),
        )

    def renomear_objetivo(self, id: int, titulo: str) -> None:
        _exigir_alteracao(
            self._conexao.execute(
                "UPDATE objetivos SET titulo = %s WHERE id = %s", (titulo, id)
            )
        )

    def incluir_meta(self, meta: Meta) -> Meta:
        linha = self._conexao.execute(
            "INSERT INTO metas (objetivo_id, descricao, medida, prazo, responsavel, resultado)"
            " VALUES (%s, %s, %s, %s, %s, %s) RETURNING *",
            (
                meta.objetivo_id,
                meta.descricao,
                meta.medida,
                meta.prazo,
                meta.responsavel,
                meta.resultado,
            ),
        ).fetchone()
        return Meta(**linha)

    def obter_meta(self, id: int) -> Meta | None:
        linha = self._conexao.execute(
            "SELECT * FROM metas WHERE id = %s", (id,)
        ).fetchone()
        return Meta(**linha) if linha else None

    def alterar_meta(self, meta: Meta) -> None:
        _exigir_alteracao(
            self._conexao.execute(
                "UPDATE metas SET descricao = %s, medida = %s, prazo = %s,"
                " responsavel = %s, resultado = %s WHERE id = %s",
                (
                    meta.descricao,
                    meta.medida,
                    meta.prazo,
                    meta.responsavel,
                    meta.resultado,
                    meta.id,
                ),
            )
        )

    def incluir_tarefas(self, tarefas: Iterable[Tarefa]) -> list[Tarefa]:
        return [
            _tarefa(
                self._conexao.execute(
                    "INSERT INTO tarefas (objetivo_id, titulo, prazo, situacao, concluida_em)"
                    " VALUES (%s, %s, %s, %s, %s) RETURNING *",
                    (
                        tarefa.objetivo_id,
                        tarefa.titulo,
                        tarefa.prazo,
                        tarefa.situacao,
                        tarefa.concluida_em,
                    ),
                ).fetchone()
            )
            for tarefa in tarefas
        ]

    def obter_tarefa(self, id: int) -> Tarefa | None:
        linha = self._conexao.execute(
            "SELECT * FROM tarefas WHERE id = %s", (id,)
        ).fetchone()
        return _tarefa(linha) if linha else None

    def alterar_tarefa(self, tarefa: Tarefa) -> None:
        _exigir_alteracao(
            self._conexao.execute(
                "UPDATE tarefas SET titulo = %s, prazo = %s, situacao = %s,"
                " concluida_em = %s WHERE id = %s",
                (
                    tarefa.titulo,
                    tarefa.prazo,
                    tarefa.situacao,
                    tarefa.concluida_em,
                    tarefa.id,
                ),
            )
        )


class RegistrosPostgres:
    # A parte interna repete `normalizar`, de `dominio/busca.py`. Cada termo conta um
    # ponto, e `plainto_tsquery` trata o termo como texto, sem interpretar operadores.
    _BUSCA = r"""
        SELECT registros.*
        FROM registros
        CROSS JOIN LATERAL (
            SELECT lower(regexp_replace(
                normalize(coalesce(texto, atividade), NFD), '[\u0300-\u036f]', '', 'g'
            )) AS sem_acento
        ) AS passo1
        CROSS JOIN LATERAL (
            SELECT regexp_replace(regexp_replace(regexp_replace(
                sem_acento, '[^a-z0-9]+', ' ', 'g'
            ), '(oes|aos)\M', 'ao', 'g'), 'aes\M', 'ae', 'g') AS normalizado
        ) AS passo2
        CROSS JOIN LATERAL (
            SELECT count(*) AS pontos
            FROM unnest(%s::text[]) AS termo
            WHERE to_tsvector('portuguese', normalizado) @@ plainto_tsquery('portuguese', termo)
        ) AS contagem
        WHERE pontos > 0
        ORDER BY pontos DESC, data DESC, id DESC
        LIMIT %s
    """

    def __init__(self, conexao: Conexao) -> None:
        self._conexao = conexao

    def incluir(self, registro: Registro) -> Registro:
        linha = self._conexao.execute(
            "INSERT INTO registros (tipo, data, texto, atividade, total)"
            " VALUES (%s, %s, %s, %s, %s) RETURNING *",
            (
                registro.tipo,
                registro.data,
                registro.texto,
                registro.atividade,
                registro.total,
            ),
        ).fetchone()
        return _registro(linha)

    def listar(self) -> list[Registro]:
        linhas = self._conexao.execute(
            "SELECT * FROM registros ORDER BY data DESC, id DESC"
        )
        return [_registro(linha) for linha in linhas]

    def somar_atendimentos(self) -> int:
        return self._conexao.execute(
            "SELECT coalesce(sum(total), 0)::bigint AS soma FROM registros"
        ).fetchone()["soma"]

    def buscar(self, termos: Iterable[str], limite: int = 3) -> list[Registro]:
        normalizados = [normalizar(termo) for termo in termos]
        linhas = self._conexao.execute(self._BUSCA, (normalizados, limite))
        return [_registro(linha) for linha in linhas]


class ContasPostgres:
    def __init__(self, conexao: Conexao) -> None:
        self._conexao = conexao

    def incluir(self, conta: Conta) -> Conta:
        try:
            linha = self._conexao.execute(
                "INSERT INTO usuarios"
                " (usuario, senha_hash, papel, ativo, falhas, bloqueado_ate)"
                " VALUES (%s, %s, %s, %s, %s, %s) RETURNING *",
                (
                    conta.usuario,
                    conta.senha_hash,
                    conta.papel,
                    conta.ativo,
                    conta.falhas,
                    conta.bloqueado_ate,
                ),
            ).fetchone()
        except errors.UniqueViolation:
            raise Conflito(
                "usuario_existente", "Já existe uma conta com esse usuário.", "usuario"
            ) from None
        return _conta(linha)

    def listar(self) -> list[Conta]:
        linhas = self._conexao.execute("SELECT * FROM usuarios ORDER BY id")
        return [_conta(linha) for linha in linhas]

    def obter(self, id: int) -> Conta | None:
        linha = self._conexao.execute(
            "SELECT * FROM usuarios WHERE id = %s", (id,)
        ).fetchone()
        return _conta(linha) if linha else None

    def obter_por_usuario(self, usuario: str) -> Conta | None:
        linha = self._conexao.execute(
            "SELECT * FROM usuarios WHERE usuario = %s FOR UPDATE", (usuario,)
        ).fetchone()
        return _conta(linha) if linha else None

    def alterar(self, conta: Conta) -> None:
        _exigir_alteracao(
            self._conexao.execute(
                "UPDATE usuarios SET senha_hash = %s, papel = %s, ativo = %s,"
                " falhas = %s, bloqueado_ate = %s WHERE id = %s",
                (
                    conta.senha_hash,
                    conta.papel,
                    conta.ativo,
                    conta.falhas,
                    conta.bloqueado_ate,
                    conta.id,
                ),
            )
        )

    def contar_administracoes_ativas(self) -> int:
        return len(
            self._conexao.execute(
                "SELECT id FROM usuarios WHERE papel = %s AND ativo ORDER BY id FOR UPDATE",
                (Papel.ADMINISTRACAO,),
            ).fetchall()
        )


class SessoesPostgres:
    def __init__(self, conexao: Conexao) -> None:
        self._conexao = conexao

    def incluir(self, sessao: Sessao) -> None:
        self._conexao.execute(
            "INSERT INTO sessoes (token_hash, usuario_id, criada_em, expira_em)"
            " VALUES (%s, %s, %s, %s)",
            (sessao.token_hash, sessao.conta_id, sessao.criada_em, sessao.expira_em),
        )

    def obter(self, token_hash: str) -> Sessao | None:
        linha = self._conexao.execute(
            "SELECT token_hash, usuario_id AS conta_id, criada_em, expira_em"
            " FROM sessoes WHERE token_hash = %s",
            (token_hash,),
        ).fetchone()
        return Sessao(**linha) if linha else None

    def excluir(self, token_hash: str) -> None:
        self._conexao.execute("DELETE FROM sessoes WHERE token_hash = %s", (token_hash,))

    def excluir_da_conta(self, conta_id: int) -> None:
        self._conexao.execute("DELETE FROM sessoes WHERE usuario_id = %s", (conta_id,))

    def excluir_vencidas(self, agora: datetime) -> None:
        self._conexao.execute("DELETE FROM sessoes WHERE expira_em <= %s", (agora,))


class AuditoriaPostgres:
    def __init__(self, conexao: Conexao) -> None:
        self._conexao = conexao

    def incluir(self, evento: EventoDeAuditoria) -> None:
        cursor = self._conexao.execute(
            "INSERT INTO auditoria (quando, autor_id, acao, alvo_id, antes, depois)"
            " SELECT %s, autor.id, %s, alvo.id, %s, %s"
            " FROM usuarios autor, usuarios alvo"
            " WHERE autor.usuario = %s AND alvo.usuario = %s",
            (
                evento.quando,
                evento.acao,
                evento.antes,
                evento.depois,
                evento.autor,
                evento.alvo,
            ),
        )
        if cursor.rowcount == 0:
            raise LookupError("Autor ou alvo da auditoria não existe.")

    def listar(self, limite: int = 100) -> list[EventoDeAuditoria]:
        linhas = self._conexao.execute(
            "SELECT quando, autor.usuario AS autor, acao, alvo.usuario AS alvo, antes, depois"
            " FROM auditoria"
            " JOIN usuarios autor ON autor.id = autor_id"
            " JOIN usuarios alvo ON alvo.id = alvo_id"
            " ORDER BY quando DESC, auditoria.id DESC LIMIT %s",
            (limite,),
        )
        return [EventoDeAuditoria(**{**linha, "acao": Acao(linha["acao"])}) for linha in linhas]


class InteracoesPostgres:
    def __init__(self, conexao: Conexao) -> None:
        self._conexao = conexao

    def incluir(self, interacao: Interacao) -> Interacao:
        # A sessão pode terminar durante a resposta. Se terminou, a consulta devolve
        # nulo; se ainda existe, ela fica reservada até o fim da gravação.
        linha = self._conexao.execute(
            "INSERT INTO interacoes_ia (sessao, quando, papel, origem, gatilhos, latencia_ms,"
            " tokens_entrada, tokens_saida, custo_usd, fontes, util, tipo)"
            " VALUES ((SELECT token_hash FROM sessoes WHERE token_hash = %s FOR KEY SHARE),"
            " %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id, sessao",
            (
                interacao.sessao,
                interacao.quando,
                interacao.papel,
                interacao.origem,
                list(interacao.gatilhos),
                interacao.latencia_ms,
                interacao.tokens_entrada,
                interacao.tokens_saida,
                interacao.custo_usd,
                list(interacao.fontes),
                interacao.util,
                interacao.tipo,
            ),
        ).fetchone()
        return replace(interacao, **linha)

    def avaliar(self, id: int, sessao: str, util: bool) -> bool:
        cursor = self._conexao.execute(
            "UPDATE interacoes_ia SET util = %s"
            " WHERE id = %s AND sessao = %s AND tipo = 'pergunta'",
            (util, id, sessao),
        )
        return cursor.rowcount == 1

    def medir(self) -> Metricas:
        totais = self._conexao.execute(
            "SELECT COUNT(*) AS interacoes, COUNT(util) AS avaliadas,"
            " COUNT(*) FILTER (WHERE util) AS uteis,"
            " COALESCE(SUM(custo_usd), 0) AS custo_total_usd,"
            " percentile_disc(0.95) WITHIN GROUP (ORDER BY latencia_ms) AS latencia_p95_ms"
            " FROM interacoes_ia WHERE tipo = 'pergunta'"
        ).fetchone()
        por_origem = self._contar("origem")
        return Metricas(
            **totais,
            por_origem={origem: por_origem.get(origem, 0) for origem in ORIGENS},
            por_gatilho=self._contar("unnest(gatilhos)"),
        )

    def _contar(self, nome: str) -> dict[str, int]:
        """`nome` é sempre um trecho fixo do código, nunca um valor recebido."""
        linhas = self._conexao.execute(
            "SELECT nome, COUNT(*) AS n"
            f" FROM (SELECT {nome} AS nome FROM interacoes_ia WHERE tipo = 'pergunta') AS nomes"
            " GROUP BY nome ORDER BY nome"
        )
        return {linha["nome"]: linha["n"] for linha in linhas}


@contextmanager
def abrir_repositorios(banco: str) -> Iterator[Repositorios]:
    """Abre os repositórios em uma só transação."""
    with abrir(banco) as conexao:
        yield Repositorios(
            plano=PlanoPostgres(conexao),
            registros=RegistrosPostgres(conexao),
            contas=ContasPostgres(conexao),
            sessoes=SessoesPostgres(conexao),
            auditoria=AuditoriaPostgres(conexao),
            interacoes=InteracoesPostgres(conexao),
        )
