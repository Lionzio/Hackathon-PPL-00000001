"""O mesmo conjunto vale para a versão em memória e para a do PostgreSQL."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from functools import partial

import pytest
from psycopg import errors
from psycopg.conninfo import conninfo_to_dict, make_conninfo

from planejamento.dominio.conta import Acao, Conta, EventoDeAuditoria, Papel, Sessao
from planejamento.dominio.erros import Conflito
from planejamento.dominio.plano import Meta, Plano
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Situacao, Tarefa
from planejamento.infra.banco import preparar
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.infra.repositorios_postgres import abrir_repositorios

AGORA = datetime(2026, 12, 12, 15, tzinfo=UTC)
ADMINISTRACAO = Conta("administracao.demo", "hash-a", Papel.ADMINISTRACAO)
GESTAO = Conta("gestao.demo", "hash-g", Papel.GESTAO)


@pytest.fixture(params=["memoria", "postgres"])
def abrir(request):
    if request.param == "memoria":
        return BancoEmMemoria()
    banco = request.getfixturevalue("banco")
    preparar(banco)
    return partial(abrir_repositorios, banco)


def sessao(conta, token, vence_em):
    return Sessao(token, conta.id, AGORA - timedelta(hours=8), vence_em)


def test_plano_comeca_vazio(abrir):
    with abrir() as r:
        assert r.plano.ler() == Plano()


def test_plano_volta_completo_em_outra_transacao(abrir):
    with abrir() as r:
        r.plano.salvar_textos("Missão", "Visão", {"prazo", "responsavel"})
        renda = r.plano.incluir_objetivo("Renda")
        equipe = r.plano.incluir_objetivo("Equipe")
        meta = r.plano.incluir_meta(Meta(renda.id, "Feira", prazo=date(2027, 1, 2)))
        tarefas = r.plano.incluir_tarefas(
            [Tarefa(renda.id, "Confirmar local", None), Tarefa(renda.id, "Convidar", date(2026, 12, 12))]
        )

    with abrir() as r:
        plano = r.plano.ler()
        assert r.plano.obter_objetivo(renda.id) == plano.objetivos[0]

    assert (plano.missao, plano.visao) == ("Missão", "Visão")
    assert plano.perguntas_puladas == {"prazo", "responsavel"}
    assert plano.objetivos == (replace(renda, metas=(meta,), tarefas=tuple(tarefas)), equipe)


def test_altera_objetivo_meta_e_tarefa(abrir):
    with abrir() as r:
        objetivo = r.plano.incluir_objetivo("Renda")
        meta = r.plano.incluir_meta(Meta(objetivo.id, "Feira", medida="10 expositores"))
        [tarefa] = r.plano.incluir_tarefas([Tarefa(objetivo.id, "Convidar", None)])

    nova_meta = replace(meta, medida=None, prazo=date(2027, 1, 2), resultado="12 expositores")
    concluida = replace(tarefa, situacao=Situacao.CONCLUIDA, concluida_em=date(2026, 12, 12))
    with abrir() as r:
        r.plano.renomear_objetivo(objetivo.id, "Renda solidária")
        r.plano.alterar_meta(nova_meta)
        r.plano.alterar_tarefa(concluida)

    with abrir() as r:
        salvo = r.plano.obter_objetivo(objetivo.id)
        assert r.plano.obter_meta(meta.id) == nova_meta
        assert r.plano.obter_tarefa(tarefa.id) == concluida
    assert salvo == replace(
        objetivo, titulo="Renda solidária", metas=(nova_meta,), tarefas=(concluida,)
    )
    assert salvo.tarefas[0].situacao is Situacao.CONCLUIDA


def test_erro_no_meio_da_operacao_nao_salva_nada(abrir):
    with pytest.raises(RuntimeError), abrir() as r:
        r.plano.salvar_textos("Missão", None, [])
        r.plano.incluir_objetivo("Renda")
        conta = r.contas.incluir(GESTAO)
        r.sessoes.incluir(sessao(conta, "token", AGORA))
        raise RuntimeError

    with abrir() as r:
        assert r.plano.ler() == Plano()
        assert r.contas.listar() == []
        assert r.sessoes.obter("token") is None


def test_item_inexistente(abrir):
    with abrir() as r:
        assert r.plano.obter_objetivo(99) is None
        assert r.plano.obter_meta(99) is None
        assert r.plano.obter_tarefa(99) is None
        assert r.contas.obter(99) is None
        assert r.contas.obter_por_usuario("ninguem") is None


@pytest.mark.parametrize(
    "alterar",
    [
        lambda r: r.plano.renomear_objetivo(99, "x"),
        lambda r: r.plano.alterar_meta(Meta(1, "x", id=99)),
        lambda r: r.plano.alterar_tarefa(Tarefa(1, "x", None, id=99)),
        lambda r: r.contas.alterar(replace(GESTAO, id=99)),
        lambda r: r.auditoria.incluir(
            EventoDeAuditoria(AGORA, "ninguem", Acao.DESATIVAR, "ninguem")
        ),
    ],
)
def test_alterar_item_inexistente_e_erro(abrir, alterar):
    with pytest.raises(LookupError), abrir() as r:
        alterar(r)


def test_registros_do_mais_recente_ao_mais_antigo(abrir):
    ata = Registro(TipoDeRegistro.ATA, date(2026, 12, 5), texto="Reunião")
    oficina = Registro(TipoDeRegistro.ATENDIMENTO, date(2026, 12, 10), atividade="Oficina", total=18)
    visita = replace(oficina, atividade="Visita", total=0)

    with abrir() as r:
        salvos = [r.registros.incluir(registro) for registro in (oficina, ata, visita)]

    with abrir() as r:
        assert r.registros.listar() == [salvos[2], salvos[0], salvos[1]]


def test_conta_guarda_papel_e_tentativas(abrir):
    with abrir() as r:
        conta = r.contas.incluir(GESTAO)
    alterada = replace(
        conta, senha_hash="outro", papel=Papel.CONSULTA, ativo=False, falhas=5, bloqueado_ate=AGORA
    )
    with abrir() as r:
        r.contas.alterar(replace(alterada, usuario="outro.nome"))

    with abrir() as r:
        assert r.contas.obter(conta.id) == alterada
        assert r.contas.obter_por_usuario("gestao.demo") == alterada
        assert r.contas.listar() == [alterada]
    assert "outro" not in repr(alterada)


def test_usuario_repetido_e_conflito(abrir):
    with abrir() as r:
        r.contas.incluir(GESTAO)

    with pytest.raises(Conflito) as erro, abrir() as r:
        r.contas.incluir(replace(GESTAO, papel=Papel.CONSULTA))

    assert erro.value.codigo == "usuario_existente"


def test_conta_so_administracoes_ativas(abrir):
    with abrir() as r:
        r.contas.incluir(ADMINISTRACAO)
        r.contas.incluir(replace(ADMINISTRACAO, usuario="antiga.demo", ativo=False))
        r.contas.incluir(GESTAO)

        assert r.contas.contar_administracoes_ativas() == 1


def test_sessoes_terminam_por_saida_conta_ou_vencimento(abrir):
    futuro = AGORA + timedelta(hours=1)
    with abrir() as r:
        a, b = r.contas.incluir(ADMINISTRACAO), r.contas.incluir(GESTAO)
        valida = sessao(b, "b-valida", futuro)
        for item in (
            sessao(a, "a-1", futuro),
            sessao(a, "a-2", futuro),
            sessao(b, "b-sair", futuro),
            sessao(b, "b-vencida", AGORA),
            valida,
        ):
            r.sessoes.incluir(item)

    with abrir() as r:
        r.sessoes.excluir("b-sair")
        r.sessoes.excluir("nao-existe")
        r.sessoes.excluir_da_conta(a.id)
        r.sessoes.excluir_vencidas(AGORA)

    with abrir() as r:
        assert r.sessoes.obter("b-valida") == valida
        for token in ("a-1", "a-2", "b-sair", "b-vencida"):
            assert r.sessoes.obter(token) is None


def test_auditoria_do_mais_recente_ao_mais_antigo(abrir):
    criar = EventoDeAuditoria(
        AGORA, "administracao.demo", Acao.CRIAR_CONTA, "gestao.demo", None, "gestao"
    )
    trocar = replace(criar, acao=Acao.TROCAR_PAPEL, antes="gestao", depois="consulta")
    depois = replace(criar, acao=Acao.DESATIVAR, quando=AGORA + timedelta(minutes=1))

    with abrir() as r:
        r.contas.incluir(ADMINISTRACAO)
        r.contas.incluir(GESTAO)
        for evento in (depois, criar, trocar):
            r.auditoria.incluir(evento)

    with abrir() as r:
        assert r.auditoria.listar() == [depois, trocar, criar]
        assert r.auditoria.listar(limite=1) == [depois]


@pytest.mark.parametrize(
    "reservar",
    [
        lambda r: r.plano.obter_objetivo(1),
        lambda r: r.contas.obter_por_usuario("administracao.demo"),
        lambda r: r.contas.contar_administracoes_ativas(),
    ],
)
def test_postgres_faz_operacoes_concorrentes_esperarem(banco, reservar):
    preparar(banco)
    with abrir_repositorios(banco) as r:
        r.plano.incluir_objetivo("Renda")
        r.contas.incluir(ADMINISTRACAO)
    opcoes = conninfo_to_dict(banco)["options"]
    impaciente = make_conninfo(banco, options=f"{opcoes} -c lock_timeout=200ms")

    with abrir_repositorios(banco) as primeira:
        reservar(primeira)
        with pytest.raises(errors.LockNotAvailable), abrir_repositorios(impaciente) as segunda:
            reservar(segunda)
