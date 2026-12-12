"""Formato único de erro da API."""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from planejamento.dominio.erros import Conflito, ErroDeNegocio, NaoEncontrado


class Erro(BaseModel):
    codigo: str
    mensagem: str
    campo: str | None = None


def _responder(status: int, erro: Erro) -> JSONResponse:
    return JSONResponse(status_code=status, content=erro.model_dump())


def _status(erro: ErroDeNegocio) -> int:
    if isinstance(erro, NaoEncontrado):
        return 404
    if isinstance(erro, Conflito):
        return 409
    return 422


def registrar_erros(app: FastAPI) -> None:
    @app.exception_handler(ErroDeNegocio)
    async def erro_de_negocio(_: Request, erro: ErroDeNegocio) -> JSONResponse:
        return _responder(
            _status(erro),
            Erro(codigo=erro.codigo, mensagem=erro.mensagem, campo=erro.campo),
        )

    @app.exception_handler(RequestValidationError)
    async def erro_de_validacao(_: Request, erro: RequestValidationError) -> JSONResponse:
        # O FastAPI informa o local como ("body", "campo"). Só o campo interessa à tela.
        local = erro.errors()[0]["loc"]
        campo = str(local[-1]) if len(local) > 1 else None
        return _responder(
            422,
            Erro(
                codigo="valor_invalido",
                mensagem="Confira o valor informado e tente de novo.",
                campo=campo,
            ),
        )
