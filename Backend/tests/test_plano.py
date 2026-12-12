from datetime import date, datetime, timedelta, timezone

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.conta import Conta, Papel
from planejamento.dominio.plano import Meta, lacunas
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.infra.repositorios_postgres import PlanoPostgres
from planejamento.principal import criar_app
from planejamento.rotas.erros import registrar_erros
from planejamento.rotas.plano import exigir_edicao, exigir_leitura, rotas


SENHA = "senha-ficticia-123"
RESPOSTAS = {
    "missao": "Acolher crianças autistas e suas famílias.",
    "visao": "Ser referência em acolhimento no Recife.",
    "objetivo": "Fortalecer a renda solidária",
    "meta": "Realizar uma feira artesanal",
    "medida": "10 expositores",
    "prazo": "2027-01-02",
    "responsavel": "coordenação de eventos",
}


class _RelogioFixo:
    data = date(2026, 12, 12)

    def hoje(self):
        return self.data


class _RelogioComHora(_RelogioFixo):
    """Para a aplicação completa, em que o login também usa a hora."""

    def __init__(self, data=date(2026, 12, 12)):
        self.data = data

    def agora(self):
        fuso = timezone(timedelta(hours=-3))
        return datetime(self.data.year, self.data.month, self.data.day, 12, tzinfo=fuso)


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


def _responder(cliente, pergunta, resposta):
    return cliente.put(f"/api/entrevista/{pergunta}", json={"resposta": resposta})


def _responder_ate(cliente, ultima, **trocas):
    """Responde em ordem, até `ultima` inclusive, e devolve o plano."""
    for pergunta, resposta in {**RESPOSTAS, **trocas}.items():
        recebida = _responder(cliente, pergunta, resposta)
        assert recebida.status_code == 200, recebida.json()
        if pergunta == ultima:
            return recebida.json()
    raise AssertionError(ultima)


def _concluir(cliente, **trocas):
    plano = _responder_ate(cliente, "responsavel", **trocas)
    assert plano["proxima_pergunta"] is None
    return plano


def _entrada(meta, **trocas):
    """Corpo de `PUT /metas/{id}`, que substitui a meta inteira."""
    campos = ("descricao", "medida", "prazo", "responsavel", "resultado")
    return {**{campo: meta[campo] for campo in campos}, **trocas}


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
    assert resposta.json()["codigo"] == "data_passada"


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
    _concluir(cliente)
    objetivo = cliente.post("/api/objetivos", json={"titulo": " Feira "}).json()
    meta = cliente.post(f"/api/objetivos/{objetivo['id']}/metas", json={
        "descricao": " Realizar feira ", "medida": "10 expositores",
        "prazo": "2027-01-02", "responsavel": "coordenação de eventos",
        "resultado": "12 expositores",
    }).json()
    plano = cliente.get("/api/plano").json()
    assert plano["objetivos"][1]["metas"][0]["id"] == meta["id"]
    assert plano["objetivos"][1]["metas"][0]["situacao"] == "completa"


def test_meta_sem_prazo_fica_incompleta_e_pode_ser_completada(cliente_memoria):
    cliente = cliente_memoria
    _concluir(cliente)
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
    _concluir(cliente)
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


# Diferenças corrigidas, na numeração da MS-10.


@pytest.mark.parametrize("resposta", ["amanhã", "2027-02-30", "20270102", "2027-W01-6", "02/01/2027"])
def test_d1_d6_entrevista_recusa_data_fora_do_formato(cliente_memoria, resposta):
    _responder_ate(cliente_memoria, "medida")
    recusa = _responder(cliente_memoria, "prazo", resposta)
    assert recusa.status_code == 422
    assert recusa.json()["codigo"] == "data_invalida"
    assert recusa.json()["campo"] == "resposta"


@pytest.mark.parametrize("prazo", ["amanhã", "", "20270102", "2027-01-02T00:00:00", 1798848000])
def test_d5_d6_matriz_recusa_data_fora_do_formato(cliente_memoria, prazo):
    meta = _concluir(cliente_memoria)["objetivos"][0]["metas"][0]
    corpo = _entrada(meta, prazo=prazo)
    for recusa in (
        cliente_memoria.put(f"/api/metas/{meta['id']}", json=corpo),
        cliente_memoria.post("/api/objetivos/1/metas", json=corpo),
    ):
        assert recusa.status_code == 422
        assert recusa.json()["codigo"] == "data_invalida"
        assert recusa.json()["campo"] == "prazo"


def test_rn2_limite_de_500_caracteres_depois_de_retirar_os_espacos(cliente_memoria):
    assert _responder(cliente_memoria, "missao", f"  {'a' * 500}  ").status_code == 200
    recusa = _responder(cliente_memoria, "missao", "a" * 501)
    assert recusa.status_code == 422
    assert recusa.json()["codigo"] == "texto_longo"
    meta = _concluir(cliente_memoria)["objetivos"][0]["metas"][0]
    for campo in ("descricao", "medida", "responsavel", "resultado"):
        recusa = cliente_memoria.put(
            f"/api/metas/{meta['id']}", json=_entrada(meta, **{campo: "a" * 501})
        )
        assert (recusa.status_code, recusa.json()["codigo"], recusa.json()["campo"]) == (
            422, "texto_longo", campo,
        )


@pytest.mark.parametrize("pergunta", ["missao", "visao", "objetivo", "meta"])
def test_d3_pergunta_obrigatoria_nao_pode_ser_pulada(cliente_memoria, pergunta):
    _concluir(cliente_memoria)
    recusa = _responder(cliente_memoria, pergunta, None)
    assert recusa.status_code == 422
    assert recusa.json()["codigo"] == "texto_obrigatorio"
    assert recusa.json()["campo"] == "resposta"


def test_rn3_nova_resposta_substitui_a_anterior_sem_criar_itens(cliente_memoria):
    _concluir(cliente_memoria)
    novas = {
        "missao": "Nova missão", "visao": "Nova visão", "objetivo": "Novo objetivo",
        "meta": "Nova meta", "medida": "20 expositores", "prazo": "2027-02-01",
        "responsavel": "coordenação geral",
    }
    for pergunta, resposta in novas.items():
        assert _responder(cliente_memoria, pergunta, resposta).status_code == 200
    plano = cliente_memoria.get("/api/plano").json()
    assert (plano["missao"], plano["visao"]) == ("Nova missão", "Nova visão")
    assert [objetivo["titulo"] for objetivo in plano["objetivos"]] == ["Novo objetivo"]
    (meta,) = plano["objetivos"][0]["metas"]
    assert [meta[campo] for campo in ("descricao", "medida", "prazo", "responsavel")] == [
        "Nova meta", "20 expositores", "2027-02-01", "coordenação geral",
    ]


@pytest.mark.parametrize("pergunta", ["medida", "prazo", "responsavel"])
def test_d8_pular_pergunta_ja_respondida_cria_a_lacuna(cliente_memoria, pergunta):
    _concluir(cliente_memoria)
    plano = _responder(cliente_memoria, pergunta, None).json()
    meta = plano["objetivos"][0]["metas"][0]
    assert meta[pergunta] is None
    assert meta["situacao"] == "incompleta" and meta["lacunas"] == [pergunta]
    assert plano["proxima_pergunta"] is None
    # RN3: a pergunta pulada ainda pode ser respondida ao voltar.
    plano = _responder(cliente_memoria, pergunta, RESPOSTAS[pergunta]).json()
    assert plano["objetivos"][0]["metas"][0]["lacunas"] == []


def test_d9_apagar_campo_na_matriz_nao_reabre_a_entrevista(cliente_memoria):
    meta = _concluir(cliente_memoria)["objetivos"][0]["metas"][0]
    corpo = _entrada(meta, medida="  ", prazo=None, responsavel=None)
    assert cliente_memoria.put(f"/api/metas/{meta['id']}", json=corpo).status_code == 200
    plano = cliente_memoria.get("/api/plano").json()
    assert plano["objetivos"][0]["metas"][0]["lacunas"] == ["medida", "prazo", "responsavel"]
    assert plano["proxima_pergunta"] is None


def test_d9_matriz_durante_a_entrevista_nao_pula_as_perguntas_pendentes(cliente_memoria):
    meta = _responder_ate(cliente_memoria, "meta")["objetivos"][0]["metas"][0]
    corpo = _entrada(meta, descricao="Realizar duas feiras")
    assert cliente_memoria.put(f"/api/metas/{meta['id']}", json=corpo).status_code == 200
    assert cliente_memoria.get("/api/plano").json()["proxima_pergunta"] == "medida"


def test_d10_texto_vazio_conta_como_lacuna():
    assert lacunas(Meta(1, "Meta", medida="", prazo=None, responsavel="  ")) == [
        "medida", "prazo", "responsavel",
    ]


def test_rn7_prazo_vencido_so_e_aceito_se_mantido_igual(cliente_memoria):
    meta = _concluir(cliente_memoria)["objetivos"][0]["metas"][0]
    cliente_memoria.app.state.relogio = relogio = _RelogioFixo()
    relogio.data = date(2027, 1, 3)
    assert _responder(cliente_memoria, "prazo", "2027-01-02").status_code == 200
    recusa = cliente_memoria.put(f"/api/metas/{meta['id']}", json=_entrada(meta, prazo="2027-01-01"))
    assert (recusa.status_code, recusa.json()["codigo"]) == (422, "data_passada")
    hoje = cliente_memoria.put(f"/api/metas/{meta['id']}", json=_entrada(meta, prazo="2027-01-03"))
    assert hoje.status_code == 200


# Aplicação completa: PostgreSQL em esquema temporário, login e permissões.


@pytest.fixture
def contas(app, scrypt_rapido):
    with app.state.abrir_repositorios() as repositorios:
        for papel in Papel:
            repositorios.contas.incluir(Conta(f"{papel.value}.demo", gerar_hash(SENHA), papel))


def _entrar(app, papel):
    cliente = TestClient(app, headers={"Origin": "http://testserver"})
    resposta = cliente.post("/api/sessao", json={"usuario": f"{papel}.demo", "senha": SENHA})
    assert resposta.status_code == 200
    return cliente


@pytest.fixture
def gestao(app, contas):
    return _entrar(app, "gestao")


def test_ca1_1_resposta_da_visao_e_salva_e_avanca(gestao):
    plano = _responder_ate(gestao, "visao")
    assert plano["visao"] == RESPOSTAS["visao"]
    assert plano["proxima_pergunta"] == "objetivo"
    assert gestao.get("/api/plano").json() == plano


@pytest.mark.parametrize("vazia", ["", "   "])
def test_ca1_2_resposta_vazia_mantem_a_pergunta_e_explica(gestao, vazia):
    antes = _responder_ate(gestao, "missao")
    recusa = _responder(gestao, "visao", vazia)
    assert recusa.status_code == 422
    assert recusa.json()["codigo"] == "texto_obrigatorio"
    assert recusa.json()["campo"] == "resposta" and recusa.json()["mensagem"]
    assert gestao.get("/api/plano").json() == antes


def test_ca1_3_entrevista_retoma_na_medida_ao_reabrir_o_sistema(gestao, configuracao):
    antes = _responder_ate(gestao, "meta")
    reaberta = _entrar(criar_app(configuracao, _RelogioComHora()), "gestao")
    plano = reaberta.get("/api/plano").json()
    assert plano == antes
    assert plano["proxima_pergunta"] == "medida"


def test_ca1_4_ainda_nao_sei_no_prazo_avanca_e_registra_a_lacuna(gestao):
    _responder_ate(gestao, "medida")
    plano = _responder(gestao, "prazo", None).json()
    assert plano["proxima_pergunta"] == "responsavel"
    assert "prazo" in plano["objetivos"][0]["metas"][0]["lacunas"]
    plano = _responder(gestao, "responsavel", RESPOSTAS["responsavel"]).json()
    assert plano["objetivos"][0]["metas"][0]["lacunas"] == ["prazo"]
    assert plano["proxima_pergunta"] is None


def test_ca2_1_matriz_mostra_cada_meta_sob_o_seu_objetivo(gestao):
    _concluir(gestao)
    objetivo = gestao.post("/api/objetivos", json={"titulo": " Ampliar o acolhimento "})
    assert objetivo.status_code == 201
    assert objetivo.json() == {
        "id": 2, "titulo": "Ampliar o acolhimento", "metas": [], "tarefas": [],
        "avanco": {"concluidas": 0, "total": 0},
    }
    for objetivo_id, descricao in ((2, "Abrir uma turma"), (1, "Vender pela internet")):
        criada = gestao.post(f"/api/objetivos/{objetivo_id}/metas", json={"descricao": descricao})
        assert criada.status_code == 201
        assert criada.json()["lacunas"] == ["medida", "prazo", "responsavel"]
    plano = gestao.get("/api/plano").json()
    assert (plano["missao"], plano["visao"]) == (RESPOSTAS["missao"], RESPOSTAS["visao"])
    assert {o["titulo"]: [m["descricao"] for m in o["metas"]] for o in plano["objetivos"]} == {
        RESPOSTAS["objetivo"]: [RESPOSTAS["meta"], "Vender pela internet"],
        "Ampliar o acolhimento": ["Abrir uma turma"],
    }
    assert plano["proxima_pergunta"] is None


def test_ca2_2_prazo_pulado_e_completado_na_matriz(gestao):
    meta = _concluir(gestao, prazo=None)["objetivos"][0]["metas"][0]
    assert meta["situacao"] == "incompleta" and meta["lacunas"] == ["prazo"]
    resposta = gestao.put(f"/api/metas/{meta['id']}", json=_entrada(meta, prazo="2027-01-02"))
    assert resposta.status_code == 200
    plano = gestao.get("/api/plano").json()
    completa = plano["objetivos"][0]["metas"][0]
    assert completa["prazo"] == "2027-01-02"
    assert completa["situacao"] == "completa" and completa["lacunas"] == []
    assert plano["proxima_pergunta"] is None


def test_ca2_3_plano_vazio_comeca_pela_missao(gestao):
    assert gestao.get("/api/plano").json() == {
        "missao": None, "visao": None, "objetivos": [], "proxima_pergunta": "missao",
    }


def test_ca2_4_resultado_com_prazo_vencido_nao_muda_a_situacao(gestao):
    meta = _concluir(gestao, medida=None)["objetivos"][0]["metas"][0]
    gestao.app.state.relogio = _RelogioComHora(date(2027, 1, 3))
    gestao = _entrar(gestao.app, "gestao")
    corpo = _entrada(meta, resultado=" 12 expositores ")
    assert gestao.put(f"/api/metas/{meta['id']}", json=corpo).status_code == 200
    alterada = gestao.get("/api/plano").json()["objetivos"][0]["metas"][0]
    assert alterada == {**meta, "resultado": "12 expositores"}
    gestao.put(f"/api/metas/{meta['id']}", json=_entrada(meta, resultado="  "))
    assert gestao.get("/api/plano").json()["objetivos"][0]["metas"][0]["resultado"] is None


ESCRITAS = [
    ("PUT", "/api/entrevista/missao", {"resposta": "Outra"}),
    ("POST", "/api/objetivos", {"titulo": "Outro"}),
    ("POST", "/api/objetivos/1/metas", {"descricao": "Outra"}),
    ("PUT", "/api/metas/1", {"descricao": "Outra"}),
]


def test_consulta_le_o_plano_mas_nao_altera(app, gestao):
    antes = _concluir(gestao)
    consulta = _entrar(app, "consulta")
    assert consulta.get("/api/plano").json() == antes
    for metodo, rota, corpo in ESCRITAS:
        recusa = consulta.request(metodo, rota, json=corpo)
        assert (recusa.status_code, recusa.json()["codigo"]) == (403, "sem_permissao")
    assert gestao.get("/api/plano").json() == antes


def test_administracao_tambem_altera_o_plano(app, gestao):
    _concluir(gestao)
    administracao = _entrar(app, "administracao")
    for metodo, rota, corpo in ESCRITAS:
        assert administracao.request(metodo, rota, json=corpo).status_code in (200, 201)


def test_sem_sessao_o_plano_nao_e_lido_nem_alterado(cliente, gestao):
    antes = _concluir(gestao)
    for metodo, rota, corpo in [("GET", "/api/plano", None), *ESCRITAS]:
        recusa = cliente.request(metodo, rota, json=corpo)
        assert (recusa.status_code, recusa.json()["codigo"]) == (401, "nao_autenticado")
    assert gestao.get("/api/plano").json() == antes


@pytest.mark.parametrize(
    ("metodo", "rota", "corpo", "status", "codigo", "campo"),
    [
        ("PUT", "/api/entrevista/inexistente", {"resposta": "X"}, 404, "pergunta_inexistente", "pergunta"),
        ("PUT", "/api/entrevista/meta", {"resposta": " "}, 422, "texto_obrigatorio", "resposta"),
        ("PUT", "/api/entrevista/prazo", {"resposta": "2026-12-11"}, 422, "data_passada", "resposta"),
        ("PUT", "/api/entrevista/missao", {"resposta": 5}, 422, "valor_invalido", "resposta"),
        ("POST", "/api/objetivos", {"titulo": "  "}, 422, "texto_obrigatorio", "titulo"),
        ("POST", "/api/objetivos", {"titulo": "a" * 501}, 422, "texto_longo", "titulo"),
        ("POST", "/api/objetivos/99/metas", {"descricao": "X"}, 404, "nao_encontrado", None),
        ("POST", "/api/objetivos/1/metas", {"descricao": "X", "prazo": "2026-12-11"}, 422, "data_passada", "prazo"),
        ("PUT", "/api/metas/99", {"descricao": "X"}, 404, "nao_encontrado", None),
        ("PUT", "/api/metas/1", {"descricao": " ", "medida": "Nova"}, 422, "texto_obrigatorio", "descricao"),
        ("PUT", "/api/metas/1", {"descricao": "X", "prazo": "2027-13-01"}, 422, "data_invalida", "prazo"),
    ],
)
def test_rn22_recusa_usa_o_codigo_previsto_e_nao_altera_o_plano(
    gestao, metodo, rota, corpo, status, codigo, campo
):
    antes = _concluir(gestao)
    recusa = gestao.request(metodo, rota, json=corpo)
    assert (recusa.status_code, recusa.json()["codigo"], recusa.json()["campo"]) == (
        status, codigo, campo,
    )
    assert gestao.get("/api/plano").json() == antes


def test_rn22_d7_antes_do_fim_da_entrevista_nada_extra_e_incluido(gestao):
    vazio = gestao.get("/api/plano").json()
    recusa = gestao.post("/api/objetivos", json={"titulo": "Outro"})
    assert (recusa.status_code, recusa.json()["codigo"]) == (409, "pergunta_fora_de_ordem")
    assert gestao.get("/api/plano").json() == vazio

    antes = _responder_ate(gestao, "medida")
    for recusa in (
        gestao.post("/api/objetivos", json={"titulo": "Outro"}),
        gestao.post("/api/objetivos/1/metas", json={"descricao": "Outra"}),
        _responder(gestao, "responsavel", "coordenação"),
    ):
        assert (recusa.status_code, recusa.json()["codigo"]) == (409, "pergunta_fora_de_ordem")
    assert gestao.get("/api/plano").json() == antes


def test_rn22_falha_no_meio_da_operacao_desfaz_tudo(gestao, monkeypatch):
    """O objetivo é incluído antes dos textos. Se a segunda gravação falha, ele não fica."""
    antes = _responder_ate(gestao, "visao")

    def falhar(*_):
        raise RuntimeError("falha simulada")

    with monkeypatch.context() as troca:
        troca.setattr(PlanoPostgres, "salvar_textos", falhar)
        with pytest.raises(RuntimeError, match="falha simulada"):
            _responder(gestao, "objetivo", "Objetivo interrompido")
    assert gestao.get("/api/plano").json() == antes
