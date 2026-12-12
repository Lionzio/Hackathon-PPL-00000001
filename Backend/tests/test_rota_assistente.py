"""IA-04: rotas do assistente com login, papéis e sem chaves de IA."""

from datetime import date

import pytest

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.conta import Conta, Papel
from planejamento.dominio.plano import Meta
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Tarefa
from planejamento.infra.banco import abrir

SENHA = "senha-ficticia-123"


@pytest.fixture(autouse=True)
def cenario(app, scrypt_rapido):
    with app.state.abrir_repositorios() as repos:
        for papel in Papel:
            repos.contas.incluir(Conta(papel.value, gerar_hash(SENHA), papel))
        objetivo = repos.plano.incluir_objetivo("Fortalecer a renda solidária").id
        repos.plano.incluir_meta(Meta(objetivo, "Realizar uma feira artesanal"))
        repos.plano.incluir_tarefas(
            [Tarefa(objetivo, "Convidar expositores", date(2026, 12, 12))]
        )
        repos.registros.incluir(
            Registro(TipoDeRegistro.ATA, date(2026, 12, 5), texto="Reunião com SEGREDO.")
        )


@pytest.fixture
def entrar(cliente):
    def _entrar(papel):
        resposta = cliente.post("/api/sessao", json={"usuario": papel, "senha": SENHA})
        assert resposta.status_code == 200

    return _entrar


def perguntar(cliente, pergunta):
    return cliente.post("/api/assistente", json={"pergunta": pergunta})


def test_sem_sessao_nao_responde(cliente):
    assert perguntar(cliente, "O que fazer nesta semana?").status_code == 401


@pytest.mark.parametrize("papel", [papel.value for papel in Papel])
def test_sem_chaves_o_sistema_responde_a_todo_papel(cliente, entrar, papel):
    entrar(papel)
    resposta = perguntar(cliente, "O que fazer nesta semana?")
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["origem"] == "sistema"
    assert "Convidar expositores: Desta semana. Prazo: 12/12/2026." in corpo["resposta"]
    assert corpo["fontes"] == [{"tipo": "tarefa", "id": 1, "titulo": "Convidar expositores"}]


def test_so_quem_pode_ler_registros_ve_a_ata(cliente, entrar):
    pergunta = "O que diz a ata da reunião?"
    entrar("gestao")
    assert "SEGREDO" in perguntar(cliente, pergunta).text
    entrar("consulta")
    resposta = perguntar(cliente, pergunta)
    assert "SEGREDO" not in resposta.text
    assert "Não encontrei" in resposta.json()["resposta"]
    assert resposta.json()["fontes"] == []


def test_pergunta_com_dado_pessoal_pede_para_refazer(cliente, entrar):
    entrar("gestao")
    corpo = perguntar(cliente, "Ligue para (81) 90000-0000").json()
    assert corpo["origem"] == "sistema"
    assert "Refaça a pergunta" in corpo["resposta"]


@pytest.mark.parametrize(
    "pergunta, codigo", [("  ", "texto_obrigatorio"), ("a" * 501, "texto_longo")]
)
def test_pergunta_invalida(cliente, entrar, pergunta, codigo):
    entrar("gestao")
    resposta = perguntar(cliente, pergunta)
    assert resposta.status_code == 422
    assert (resposta.json()["codigo"], resposta.json()["campo"]) == (codigo, "pergunta")


def test_so_a_mesma_sessao_avalia(cliente, entrar):
    entrar("gestao")
    caminho = f"/api/assistente/{perguntar(cliente, 'Ajuda').json()['id']}/avaliacao"
    assert cliente.post(caminho, json={"util": True}).status_code == 204
    assert cliente.post(caminho, json={"util": "sim"}).status_code == 422
    entrar("gestao")
    resposta = cliente.post(caminho, json={"util": False})
    assert resposta.status_code == 404
    assert resposta.json()["codigo"] == "nao_encontrado"


def test_so_administracao_le_as_metricas(cliente, entrar):
    for papel in ("consulta", "gestao"):
        entrar(papel)
        perguntar(cliente, "O que fazer nesta semana?")
        assert cliente.get("/api/ia/metricas").status_code == 403
    entrar("administracao")
    metricas = cliente.get("/api/ia/metricas").json()
    assert metricas["interacoes"] == 2
    assert metricas["por_origem"] == {"groq": 0, "gemini": 0, "sistema": 2}
    assert metricas["por_gatilho"] == {"G1": 4}


def test_o_banco_nao_guarda_pergunta_nem_resposta(cliente, entrar, configuracao):
    entrar("gestao")
    resposta = perguntar(cliente, "O que fazer nesta semana?").json()["resposta"]
    with abrir(configuracao.banco) as conexao:
        linha = str(conexao.execute("SELECT * FROM interacoes_ia").fetchone())
    assert "tarefa:1" in linha
    assert "fazer nesta semana" not in linha
    assert "Convidar" not in linha
    assert resposta not in linha
