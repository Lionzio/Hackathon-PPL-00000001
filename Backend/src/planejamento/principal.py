"""Composição da aplicação: liga as rotas às implementações das portas."""

from functools import partial

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from planejamento.aplicacao.portas import Relogio
from planejamento.configuracao import Configuracao, ler_configuracao
from planejamento.infra.banco import preparar
from planejamento.infra.catalogo_json import CatalogoJson
from planejamento.infra.relogio import RelogioDoSistema
from planejamento.infra.repositorios_postgres import abrir_repositorios
from planejamento.rotas import modelos, plano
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

    registrar_erros(app)
    app.include_router(modelos.rotas, prefix="/api", responses={422: {"model": Erro}})
    app.include_router(plano.rotas, prefix="/api", responses={422: {"model": Erro}})

    # A web compilada só existe depois de `npm run build`. Fica por último para
    # não encobrir as rotas da API.
    if configuracao.web.is_dir():
        app.mount("/", StaticFiles(directory=configuracao.web, html=True), name="web")

    return app
