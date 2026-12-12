from datetime import date

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.rotas.erros import registrar_erros
from planejamento.rotas.plano import exigir_edicao, exigir_leitura, rotas


class _RelogioFixo:
    data = date(2026, 12, 12)

    def hoje(self):
        return self.data


@pytest.fixture
def cliente_memoria():
    app = FastAPI()
    app.state.abrir_repositorios = BancoEmMemoria()
    app.state.relogio = _RelogioFixo()
    # Estes testes isolam regras/rotas do plano; BE-02 tem testes próprios de sessão.
    app.dependency_overrides[exigir_leitura] = lambda: None
    app.dependency_overrides[exigir_edicao] = lambda: None
    registrar_erros(app)
    app.include_router(rotas, prefix="/api")
    with TestClient(app) as cliente:
        yield cliente


def test_entrevista_salva_resposta_e_avanca(cliente_memoria):
    cliente = cliente_memoria
    resposta = cliente.put("/api/entrevista/missao", json={"resposta": "  Acolher pessoas.  "})
    assert resposta.status_code == 200
    assert resposta.json()["missao"] == "Acolher pessoas."
    assert resposta.json()["proxima_pergunta"] == "visao"


def test_entrevista_recusa_obrigatoria_vazia(cliente_memoria):
    cliente = cliente_memoria
    resposta = cliente.put("/api/entrevista/missao", json={"resposta": "   "})
    assert resposta.status_code == 422
    assert resposta.json()["campo"] == "resposta"


def test_entrevista_recusa_resposta_fora_de_ordem(cliente_memoria):
    resposta = cliente_memoria.put("/api/entrevista/visao", json={"resposta": "Visão"})
    assert resposta.status_code == 409
    assert resposta.json()["codigo"] == "pergunta_fora_de_ordem"


def test_entrevista_recusa_prazo_passado(cliente_memoria):
    cliente = cliente_memoria
    for pergunta, resposta in (("missao", "M"), ("visao", "V"), ("objetivo", "O"), ("meta", "M")):
        cliente.put(f"/api/entrevista/{pergunta}", json={"resposta": resposta})
    cliente.put("/api/entrevista/medida", json={"resposta": "10 pessoas"})
    resposta = cliente.put("/api/entrevista/prazo", json={"resposta": "2026-12-11"})
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "prazo_no_passado"


def test_entrevista_retoma_na_primeira_pergunta_pendente(cliente_memoria):
    cliente = cliente_memoria
    cliente.put("/api/entrevista/missao", json={"resposta": "Missão"})
    cliente.put("/api/entrevista/visao", json={"resposta": "Visão"})
    cliente.put("/api/entrevista/objetivo", json={"resposta": "Objetivo"})
    cliente.put("/api/entrevista/meta", json={"resposta": "Meta"})
    resultado = cliente.get("/api/plano").json()
    assert resultado["proxima_pergunta"] == "medida"
    assert cliente.get("/api/plano").json()["objetivos"][0]["metas"][0]["descricao"] == "Meta"


def test_entrevista_pular_prazo_registra_lacuna(cliente_memoria):
    cliente = cliente_memoria
    for pergunta, resposta in (("missao", "M"), ("visao", "V"), ("objetivo", "O"), ("meta", "M"), ("medida", "10 pessoas")):
        cliente.put(f"/api/entrevista/{pergunta}", json={"resposta": resposta})
    resposta = cliente.put("/api/entrevista/prazo", json={"resposta": None})
    assert resposta.json()["proxima_pergunta"] == "responsavel"
    meta = resposta.json()["objetivos"][0]["metas"][0]
    assert meta["situacao"] == "incompleta"
    assert meta["lacunas"] == ["prazo", "responsavel"]


def test_matriz_vazia_convida_a_iniciar_entrevista(cliente_memoria):
    cliente = cliente_memoria
    assert cliente.get("/api/plano").json() == {
        "missao": None, "visao": None, "objetivos": [], "proxima_pergunta": "missao"
    }


def test_matriz_reune_objetivo_e_meta(cliente_memoria):
    cliente = cliente_memoria
    objetivo = cliente.post("/api/objetivos", json={"titulo": " Feira "}).json()
    meta = cliente.post(f"/api/objetivos/{objetivo['id']}/metas", json={
        "descricao": " Realizar feira ", "medida": "10 expositores",
        "prazo": "2027-01-02", "responsavel": "coordenação de eventos",
        "resultado": "12 expositores",
    }).json()
    plano = cliente.get("/api/plano").json()
    assert plano["objetivos"][0]["metas"][0]["id"] == meta["id"]
    assert plano["objetivos"][0]["metas"][0]["situacao"] == "completa"


def test_meta_sem_prazo_fica_incompleta_e_pode_ser_completada(cliente_memoria):
    cliente = cliente_memoria
    objetivo = cliente.post("/api/objetivos", json={"titulo": "Feira"}).json()
    entrada = {"descricao": "Realizar feira", "medida": "10", "prazo": None,
               "responsavel": "coordenação", "resultado": None}
    meta = cliente.post(f"/api/objetivos/{objetivo['id']}/metas", json=entrada).json()
    assert meta["situacao"] == "incompleta" and meta["lacunas"] == ["prazo"]
    entrada["prazo"] = "2027-01-02"
    atualizada = cliente.put(f"/api/metas/{meta['id']}", json=entrada).json()
    assert atualizada["situacao"] == "completa" and atualizada["lacunas"] == []


def test_resultado_nao_altera_situacao_ou_lacunas(cliente_memoria):
    cliente = cliente_memoria
    objetivo = cliente.post("/api/objetivos", json={"titulo": "Feira"}).json()
    entrada = {"descricao": "Realizar feira", "medida": "10", "prazo": "2027-01-02",
               "responsavel": "coordenação", "resultado": None}
    meta = cliente.post(f"/api/objetivos/{objetivo['id']}/metas", json=entrada).json()
    cliente.app.state.relogio.data = date(2027, 1, 3)
    entrada["resultado"] = "12 expositores"
    alterada = cliente.put(f"/api/metas/{meta['id']}", json=entrada).json()
    assert alterada["resultado"] == "12 expositores"
    assert alterada["situacao"] == meta["situacao"]
    assert alterada["lacunas"] == meta["lacunas"]
