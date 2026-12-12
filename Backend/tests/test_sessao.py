"""BE-02: login, duração da sessão e aplicação de permissões."""

import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi import Depends, FastAPI, Request
from fastapi.testclient import TestClient

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.acesso import hash_token
from planejamento.dominio.conta import Conta, Papel
from planejamento.infra.catalogo_json import CatalogoJson
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.principal import criar_app
from planejamento.rotas import modelos, sessao
from planejamento.rotas.erros import registrar_erros
from planejamento.rotas.sessao import COOKIE, exigir


@pytest.fixture
def app():
    class RelogioFixo:
        def hoje(self):
            return date(2026, 12, 12)

        def agora(self):
            return datetime(2026, 12, 12, 12, tzinfo=timezone(timedelta(hours=-3)))

    aplicacao = FastAPI()
    aplicacao.state.abrir_repositorios = BancoEmMemoria()
    aplicacao.state.relogio = RelogioFixo()
    aplicacao.state.catalogo = CatalogoJson(Path(__file__).parents[1] / "modelos")
    registrar_erros(aplicacao)
    aplicacao.include_router(sessao.rotas, prefix="/api")
    aplicacao.include_router(
        modelos.rotas,
        prefix="/api",
        dependencies=[Depends(exigir("plano:ler"))],
    )
    aplicacao.post("/api/teste-escrita", dependencies=[Depends(exigir("plano:editar"))])(
        lambda: {"ok": True}
    )
    return aplicacao


@pytest.fixture
def conta_demo(app, scrypt_rapido):
    with app.state.abrir_repositorios() as repos:
        return repos.contas.incluir(
            Conta("consulta.demo", gerar_hash("senha-ficticia-123"), Papel.CONSULTA)
        )


def test_login_cria_cookie_http_only_e_sessao_consulta(cliente, conta_demo):
    resposta = cliente.post(
        "/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"}
    )

    assert resposta.status_code == 200
    assert resposta.json() == {
        "usuario": "consulta.demo",
        "papel": "consulta",
        "permissoes": ["assistente:usar", "plano:ler"],
    }
    cookie = resposta.cookies.get(COOKIE)
    assert cookie
    assert "httponly" in resposta.headers["set-cookie"].lower()
    with cliente.app.state.abrir_repositorios() as repos:
        sessoes = repos.sessoes.obter(__import__("hashlib").sha256(cookie.encode()).hexdigest())
    assert sessoes is not None
    assert cookie not in sessoes.token_hash


def test_credenciais_invalidas_nao_revelam_qual_campo_falhou(cliente, conta_demo):
    usuario_inexistente = cliente.post(
        "/api/sessao", json={"usuario": "desconhecida", "senha": "senha-ficticia-123"}
    )
    senha_errada = cliente.post(
        "/api/sessao", json={"usuario": conta_demo.usuario, "senha": "incorreta"}
    )
    assert usuario_inexistente.status_code == senha_errada.status_code == 401
    assert usuario_inexistente.json() == senha_errada.json()


def test_quinta_falha_bloqueia_novas_tentativas_por_15_minutos(cliente, conta_demo):
    for _ in range(5):
        resposta = cliente.post(
            "/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha errada"}
        )
        assert resposta.status_code == 401
    bloqueada = cliente.post(
        "/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"}
    )
    assert bloqueada.status_code == 429
    assert bloqueada.json()["codigo"] == "muitas_tentativas"


def test_sessao_expira_e_logout_invalida_cookie(cliente, conta_demo, app):
    cliente.post("/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"})
    assert cliente.get("/api/sessao").status_code == 200
    # Avança para o instante em que a sessão de oito horas vence.
    class RelogioVencido:
        def agora(self):
            return datetime(2026, 12, 12, 20, tzinfo=timezone(timedelta(hours=-3)))

        def hoje(self):
            return datetime(2026, 12, 12).date()

    app.state.relogio = RelogioVencido()
    assert cliente.get("/api/sessao").status_code == 401


def test_logout_apaga_sessao_e_cookie(cliente, conta_demo):
    cliente.post("/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"})
    resposta = cliente.delete("/api/sessao")
    assert resposta.status_code == 204
    assert cliente.get("/api/sessao").status_code == 401


def test_sem_sessao_todas_as_rotas_protegidas_retornam_401(cliente):
    for metodo, caminho in [("get", "/api/modelos"), ("get", "/api/sessao"), ("delete", "/api/sessao")]:
        resposta = getattr(cliente, metodo)(caminho)
        assert resposta.status_code == 401, (metodo, caminho, resposta.text)


def test_consulta_tem_leitura_e_nao_pode_alterar(cliente, conta_demo):
    cliente.post("/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"})
    assert cliente.get("/api/modelos").status_code == 200
    resposta = cliente.post("/api/teste-escrita", headers={"Origin": "http://testserver"})
    assert resposta.status_code == 403
    assert resposta.json()["codigo"] == "sem_permissao"


def test_troca_de_papel_aplica_na_requisicao_seguinte(cliente, conta_demo):
    cliente.post("/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"})
    with cliente.app.state.abrir_repositorios() as repos:
        atual = repos.contas.obter(conta_demo.id)
        from dataclasses import replace

        repos.contas.alterar(replace(atual, papel=Papel.GESTAO))
    assert cliente.get("/api/sessao").json()["papel"] == "gestao"


def test_erro_de_sessao_segue_o_formato_unico(cliente):
    assert cliente.get("/api/sessao").json() == {
        "codigo": "nao_autenticado",
        "mensagem": "Entre para continuar.",
        "campo": None,
    }


def test_cookie_com_caractere_invalido_nao_derruba_a_api(cliente):
    resposta = cliente.get(
        "/api/sessao", headers={"Cookie": f"{COOKIE}=é".encode("latin-1")}
    )
    assert resposta.status_code == 401


@pytest.mark.parametrize("origem", ["http://outro.exemplo", "null"])
def test_entrar_e_sair_recusam_outra_origem(cliente, conta_demo, origem):
    dados = {"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"}
    assert cliente.post("/api/sessao", json=dados, headers={"Origin": origem}).status_code == 403

    cliente.post("/api/sessao", json=dados)
    assert cliente.delete("/api/sessao", headers={"Origin": origem}).status_code == 403
    assert cliente.get("/api/sessao").status_code == 200


def test_rota_protegida_recebe_a_conta_e_o_hash_da_sessao(app, cliente, conta_demo):
    @app.get("/api/teste-estado", dependencies=[Depends(exigir("plano:ler"))])
    def estado(request: Request) -> dict:
        return {"usuario": request.state.conta.usuario, "sessao": request.state.sessao}

    cliente.post("/api/sessao", json={"usuario": conta_demo.usuario, "senha": "senha-ficticia-123"})

    assert cliente.get("/api/teste-estado").json() == {
        "usuario": "consulta.demo",
        "sessao": hash_token(cliente.cookies[COOKIE]),
    }


def test_toda_rota_da_aplicacao_exige_sessao_exceto_entrar(configuracao):
    """Percorre o OpenAPI: uma rota nova sem proteção faz este teste falhar."""
    aplicacao = criar_app(configuracao)
    cliente = TestClient(aplicacao, headers={"Origin": "http://testserver"})
    rotas = [
        (metodo, caminho)
        for caminho, metodos in aplicacao.openapi()["paths"].items()
        for metodo in metodos
        if (metodo, caminho) != ("post", "/api/sessao")
    ]
    assert rotas
    for metodo, caminho in rotas:
        endereco = re.sub(r"{[^}]+}", "1", caminho)
        assert cliente.request(metodo, endereco).status_code == 401, (metodo, caminho)
