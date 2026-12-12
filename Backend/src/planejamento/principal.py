"""Composição da aplicação: liga as rotas às implementações das portas."""

from functools import partial

from assistente_ia.dados_pessoais import RESPOSTA_PARA_DADO_PESSOAL, tem_dado_pessoal
from assistente_ia.fluxo import criar_atendente
from assistente_ia.intencoes import identificar_intencao
from assistente_ia.provedores import criar_provedores
from assistente_ia.regra import responder_por_regra
from assistente_ia.validacao import validar
from fastapi import Depends, FastAPI
from fastapi.staticfiles import StaticFiles

from planejamento.aplicacao.assistente import Assistente
from planejamento.aplicacao.contexto import montar_contexto
from planejamento.aplicacao.portas import Relogio
from planejamento.configuracao import PRECOS, Configuracao, ler_configuracao
from planejamento.infra.banco import preparar
from planejamento.infra.catalogo_json import CatalogoJson
from planejamento.infra.relogio import RelogioDoSistema
from planejamento.infra.repositorios_postgres import abrir_repositorios
from planejamento.rotas import assistente, modelos, painel, plano, plano_de_acao, sessao, usuarios
from planejamento.rotas.sessao import exigir
from planejamento.rotas.erros import Erro, registrar_erros


def criar_app(
    configuracao: Configuracao | None = None, relogio: Relogio | None = None
) -> FastAPI:
    configuracao = configuracao or ler_configuracao()
    preparar(configuracao.banco)

    app = FastAPI(title="Planejamento da ONG", version="0.1.0")
    app.state.abrir_repositorios = partial(abrir_repositorios, configuracao.banco)
    app.state.relogio = relogio or RelogioDoSistema()
    app.state.catalogo = CatalogoJson(configuracao.modelos)
    app.state.assistente = Assistente(
        app.state.abrir_repositorios,
        app.state.relogio,
        identificar_intencao,
        partial(montar_contexto, app.state.relogio),
        criar_atendente(
            criar_provedores(configuracao.ia),
            tem_dado_pessoal,
            RESPOSTA_PARA_DADO_PESSOAL,
            validar,
            responder_por_regra,
        ),
        PRECOS,
    )

    registrar_erros(app)
    app.include_router(sessao.rotas, prefix="/api", responses={422: {"model": Erro}})
    app.include_router(
        usuarios.rotas,
        prefix="/api",
        responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
    )
    app.include_router(
        modelos.rotas,
        prefix="/api",
        dependencies=[Depends(exigir("plano:ler"))],
        responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
    )
    # Cada rota do plano e do assistente exige a própria permissão.
    app.include_router(
        plano.rotas,
        prefix="/api",
        responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
    )
    app.include_router(
        painel.rotas,
        prefix="/api",
        responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
    )
    app.include_router(
        plano_de_acao.rotas,
        prefix="/api",
        responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
    )
    app.include_router(
        assistente.rotas,
        prefix="/api",
        responses={401: {"model": Erro}, 403: {"model": Erro}, 422: {"model": Erro}},
    )

    # A web compilada só existe depois de `npm run build`. Fica por último para
    # não encobrir as rotas da API.
    if configuracao.web.is_dir():
        app.mount("/", StaticFiles(directory=configuracao.web, html=True), name="web")

    return app
