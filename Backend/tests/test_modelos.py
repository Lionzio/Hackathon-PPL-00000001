import pytest

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.conta import Conta, Papel

SENHA = "senha-ficticia-123"


@pytest.fixture(autouse=True)
def entrar(app, cliente, scrypt_rapido):
    """Consultar os modelos exige sessão."""
    with app.state.abrir_repositorios() as repos:
        repos.contas.incluir(Conta("consulta.demo", gerar_hash(SENHA), Papel.CONSULTA))
    resposta = cliente.post("/api/sessao", json={"usuario": "consulta.demo", "senha": SENHA})
    assert resposta.status_code == 200


def test_lista_os_tres_modelos_da_especificacao(cliente):
    resposta = cliente.get("/api/modelos")

    assert resposta.status_code == 200
    assert {modelo["id"] for modelo in resposta.json()} == {
        "feira",
        "palestra",
        "campanha",
    }


def test_feira_tem_as_etapas_do_exemplo_de_referencia(cliente):
    modelos = {modelo["id"]: modelo for modelo in cliente.get("/api/modelos").json()}

    etapas = modelos["feira"]["etapas"]

    assert [etapa["semanas_antes"] for etapa in etapas] == [4, 3, 2, 1, 0, -1]
    assert etapas[1]["titulo"] == "Convidar expositores e voluntários"
