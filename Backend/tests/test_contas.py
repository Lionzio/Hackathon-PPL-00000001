"""BE-06: gestão de contas, autorização e trilha de auditoria."""

from datetime import datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.conta import Conta, Papel
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.rotas import sessao, usuarios
from planejamento.rotas.erros import registrar_erros

SENHA = "senha-ficticia-123"


@pytest.fixture
def cliente(scrypt_rapido):
    class RelogioFixo:
        def agora(self):
            return datetime(2026, 12, 12, 12, tzinfo=timezone(timedelta(hours=-3)))

    app = FastAPI()
    app.state.abrir_repositorios = BancoEmMemoria()
    app.state.relogio = RelogioFixo()
    with app.state.abrir_repositorios() as repos:
        repos.contas.incluir(Conta("admin.demo", gerar_hash(SENHA), Papel.ADMINISTRACAO))
        repos.contas.incluir(Conta("gestao.demo", gerar_hash(SENHA), Papel.GESTAO))
    registrar_erros(app)
    app.include_router(sessao.rotas, prefix="/api")
    app.include_router(usuarios.rotas, prefix="/api")
    return TestClient(app, headers={"Origin": "http://testserver"})


def entrar(cliente, usuario="admin.demo"):
    resposta = cliente.post("/api/sessao", json={"usuario": usuario, "senha": SENHA})
    assert resposta.status_code == 200


def test_criar_conta_lista_sem_hash_e_audita(cliente):
    entrar(cliente)

    resposta = cliente.post(
        "/api/usuarios", json={"usuario": "consulta.demo", "senha": SENHA, "papel": "consulta"}
    )

    assert resposta.status_code == 201
    assert resposta.json() == {
        "id": 3, "usuario": "consulta.demo", "papel": "consulta", "ativo": True
    }
    assert "senha_hash" not in resposta.text
    assert cliente.get("/api/usuarios").json()[-1] == resposta.json()
    duplicada = cliente.post(
        "/api/usuarios", json={"usuario": "consulta.demo", "senha": SENHA, "papel": "consulta"}
    )
    assert (duplicada.status_code, duplicada.json()["codigo"]) == (409, "usuario_existente")
    evento = cliente.get("/api/auditoria").json()[0]
    assert (evento["autor"], evento["alvo"], evento["acao"], evento["depois"]) == (
        "admin.demo", "consulta.demo", "criar_conta", "consulta"
    )
    assert "senha" not in str(evento).lower()
    consulta = TestClient(cliente.app, headers={"Origin": "http://testserver"})
    entrar(consulta, "consulta.demo")
    assert consulta.get("/api/usuarios").status_code == 403
    assert consulta.get("/api/auditoria").status_code == 403


def test_trocar_papel_aplica_permissoes_na_requisicao_seguinte(cliente):
    entrar(cliente)
    criada = cliente.post(
        "/api/usuarios", json={"usuario": "consulta.demo", "senha": SENHA, "papel": "consulta"}
    ).json()
    cliente.patch(f"/api/usuarios/{criada['id']}", json={"papel": "gestao"})

    outro = TestClient(cliente.app, headers={"Origin": "http://testserver"})
    entrar(outro, "consulta.demo")
    sessao = outro.get("/api/sessao").json()
    assert sessao["papel"] == "gestao"
    assert "registros:ler" in sessao["permissoes"]
    assert "usuarios:gerir" not in sessao["permissoes"]
    assert outro.get("/api/usuarios").status_code == 403
    evento = cliente.get("/api/auditoria").json()[0]
    assert (evento["acao"], evento["antes"], evento["depois"]) == (
        "trocar_papel", "consulta", "gestao"
    )


def test_desativar_remove_sessao_aberta(cliente):
    entrar(cliente)
    criada = cliente.post(
        "/api/usuarios", json={"usuario": "consulta.demo", "senha": SENHA, "papel": "consulta"}
    ).json()
    outro = TestClient(cliente.app, headers={"Origin": "http://testserver"})
    entrar(outro, "consulta.demo")

    assert cliente.patch(f"/api/usuarios/{criada['id']}", json={"ativo": False}).status_code == 200
    assert outro.get("/api/sessao").status_code == 401
    assert cliente.get("/api/usuarios").json()[-1]["ativo"] is False
    assert cliente.get("/api/auditoria").json()[0]["acao"] == "desativar"


@pytest.mark.parametrize("alteracao", [{"papel": "gestao"}, {"ativo": False}])
def test_nao_pode_rebaixar_ou_desativar_ultima_administracao(cliente, alteracao):
    entrar(cliente)
    resposta = cliente.patch("/api/usuarios/1", json=alteracao)

    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "ultima_administracao"
    assert cliente.get("/api/usuarios").json()[0]["papel"] == "administracao"
    assert cliente.get("/api/auditoria").json() == []


def test_gestao_recebe_403_e_senha_redefinida_encerra_sessoes(cliente):
    entrar(cliente, "gestao.demo")
    assert cliente.get("/api/usuarios").status_code == 403
    assert cliente.get("/api/auditoria").status_code == 403

    admin = TestClient(cliente.app, headers={"Origin": "http://testserver"})
    entrar(admin)
    conta = admin.post(
        "/api/usuarios", json={"usuario": "consulta.demo", "senha": SENHA, "papel": "consulta"}
    ).json()
    consulta = TestClient(cliente.app, headers={"Origin": "http://testserver"})
    entrar(consulta, "consulta.demo")
    resposta = admin.patch(
        f"/api/usuarios/{conta['id']}", json={"senha": "senha-nova-ficticia-456"}
    )
    assert resposta.status_code == 200
    assert consulta.get("/api/sessao").status_code == 401
    assert admin.get("/api/auditoria").json()[0]["acao"] == "redefinir_senha"
