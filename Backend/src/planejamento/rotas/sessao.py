"""Rotas de login e dependências de autenticação/autorização."""

from collections.abc import Callable
from dataclasses import replace
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from planejamento.aplicacao import senha as senhas
from planejamento.aplicacao.portas import AbrirRepositorios, Relogio
from planejamento.dominio.acesso import (
    criar_sessao, hash_token, novo_token, permissoes, proxima_falha,
    sessao_valida, usuario_bloqueado,
)
from planejamento.dominio.conta import Conta, Papel
from planejamento.rotas.erros import Erro

COOKIE = "planejamento_sessao"
_MENSAGEM_LOGIN = "Usuário ou senha inválidos. Confira os dados e tente novamente."


class EntradaLogin(BaseModel):
    usuario: str = Field(min_length=1, max_length=120)
    senha: str = Field(min_length=1, max_length=256)


class SessaoResposta(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    usuario: str
    papel: Papel
    permissoes: list[str]


def obter_repositorios(request: Request) -> AbrirRepositorios:
    return request.app.state.abrir_repositorios


def obter_relogio(request: Request) -> Relogio:
    return request.app.state.relogio


def _erro(status: int, codigo: str, mensagem: str) -> HTTPException:
    return HTTPException(status_code=status, detail={"codigo": codigo, "mensagem": mensagem})


def conferir_origem(request: Request) -> None:
    """Recusa a escrita que não vem da própria aplicação. O navegador sempre envia `Origin`."""
    if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
        return
    if request.headers.get("origin") != f"{request.url.scheme}://{request.url.netloc}":
        raise _erro(403, "sem_permissao", "Origem da requisição não permitida.")


def _sessao_da_requisicao(request: Request, abrir: AbrirRepositorios, relogio: Relogio) -> tuple[str, Conta]:
    token = request.cookies.get(COOKIE)
    if not token:
        raise _erro(401, "nao_autenticado", "Entre para continuar.")
    token_hash = hash_token(token)
    erro: HTTPException | None = None
    resultado: tuple[str, Conta] | None = None
    with abrir() as repos:
        sessao = repos.sessoes.obter(token_hash)
        agora = relogio.agora()
        if sessao is None or not sessao_valida(sessao, agora):
            if sessao is not None:
                repos.sessoes.excluir(token_hash)
            erro = _erro(401, "nao_autenticado", "Entre para continuar.")
        else:
            conta = repos.contas.obter(sessao.conta_id)
            if conta is None or not conta.ativo:
                repos.sessoes.excluir(token_hash)
                erro = _erro(401, "nao_autenticado", "Entre para continuar.")
            else:
                resultado = (token_hash, conta)
    if erro is not None:
        raise erro
    assert resultado is not None
    return resultado


def exigir(permissao: str | None = None) -> Callable:
    """Dependência fail-closed; papel e permissões são consultados no banco em cada chamada."""
    def depend(request: Request, abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
               relogio: Annotated[Relogio, Depends(obter_relogio)]):
        conferir_origem(request)
        token_hash, conta = _sessao_da_requisicao(request, abrir, relogio)
        if permissao is not None and permissao not in permissoes(conta.papel):
            raise _erro(403, "sem_permissao", "Você não tem permissão para esta ação.")
        request.state.conta = conta
        # O assistente liga cada resposta à sessão que perguntou (RN33).
        request.state.sessao = token_hash
        return conta
    return depend


rotas = APIRouter(tags=["sessão"], dependencies=[Depends(conferir_origem)])


@rotas.post("/sessao", response_model=SessaoResposta, responses={401: {"model": Erro}, 429: {"model": Erro}})
def entrar(entrada: EntradaLogin, request: Request, response: Response,
           abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
           relogio: Annotated[Relogio, Depends(obter_relogio)]) -> SessaoResposta:
    agora = relogio.agora()
    erro: HTTPException | None = None
    sessao_resposta: SessaoResposta | None = None
    token: str | None = None
    with abrir() as repos:
        conta = repos.contas.obter_por_usuario(entrada.usuario)
        bloqueada = usuario_bloqueado(conta.bloqueado_ate if conta else None, agora)
        hash_senha = conta.senha_hash if conta else None
        correta = senhas.conferir(entrada.senha, hash_senha)
        if bloqueada:
            erro = _erro(429, "muitas_tentativas", "Muitas tentativas. Tente novamente em 15 minutos.")
        elif conta is None or not conta.ativo or not correta:
            if conta is not None and conta.ativo:
                falhas, bloqueado_ate = proxima_falha(conta.falhas, agora)
                repos.contas.alterar(replace(conta, falhas=falhas, bloqueado_ate=bloqueado_ate))
            erro = _erro(401, "credenciais_invalidas", _MENSAGEM_LOGIN)
        else:
            repos.contas.alterar(replace(conta, falhas=0, bloqueado_ate=None))
            token = novo_token()
            repos.sessoes.incluir(criar_sessao(token, conta.id, agora))
            sessao_resposta = SessaoResposta(
                usuario=conta.usuario, papel=conta.papel,
                permissoes=sorted(permissoes(conta.papel)),
            )
    if erro is not None:
        raise erro
    assert token is not None and sessao_resposta is not None
    response.set_cookie(COOKIE, token, max_age=8 * 60 * 60, httponly=True,
                        secure=request.url.scheme == "https", samesite="strict", path="/api")
    return sessao_resposta


@rotas.get("/sessao", response_model=SessaoResposta, responses={401: {"model": Erro}})
def atual(request: Request,
          abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
          relogio: Annotated[Relogio, Depends(obter_relogio)]) -> SessaoResposta:
    autenticada = _sessao_da_requisicao(request, abrir, relogio)
    _, conta = autenticada
    return SessaoResposta(usuario=conta.usuario, papel=conta.papel,
                          permissoes=sorted(permissoes(conta.papel)))


@rotas.delete("/sessao", status_code=204, responses={401: {"model": Erro}})
def sair(request: Request, response: Response,
         abrir: Annotated[AbrirRepositorios, Depends(obter_repositorios)],
         relogio: Annotated[Relogio, Depends(obter_relogio)]) -> Response:
    autenticada = _sessao_da_requisicao(request, abrir, relogio)
    token_hash, _ = autenticada
    with abrir() as repos:
        repos.sessoes.excluir(token_hash)
    response.delete_cookie(COOKIE, path="/api", httponly=True, secure=request.url.scheme == "https", samesite="strict")
    response.status_code = 204
    return response
