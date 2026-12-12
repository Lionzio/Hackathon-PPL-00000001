"""BE-05: registros e painel, pela API completa, com login e PostgreSQL."""

from datetime import date

import pytest

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.conta import Conta, Papel
from planejamento.dominio.plano import Meta
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.dominio.tarefa import Situacao, Tarefa

SENHA = "senha-ficticia-123"
ATA = {"tipo": "ata", "data": "2026-12-05", "texto": "Reunião de planejamento da feira."}
OFICINA = {"tipo": "atendimento", "data": "2026-12-10", "atividade": "Oficina", "total": 18}
RODA = {"tipo": "atendimento", "data": "2026-12-11", "atividade": "Roda de leitura", "total": 12}


@pytest.fixture
def entrar(app, cliente, scrypt_rapido):
    """Cria a conta do papel e entra com ela, no lugar de quem estava."""

    def _entrar(papel: Papel):
        usuario = f"{papel.value}.teste"
        with app.state.abrir_repositorios() as repos:
            if repos.contas.obter_por_usuario(usuario) is None:
                repos.contas.incluir(Conta(usuario, gerar_hash(SENHA), papel))
        resposta = cliente.post("/api/sessao", json={"usuario": usuario, "senha": SENHA})
        assert resposta.status_code == 200
        return cliente

    return _entrar


@pytest.fixture
def gestao(entrar):
    return entrar(Papel.GESTAO)


def _registrar(cliente, *registros):
    for registro in registros:
        resposta = cliente.post("/api/registros", json=registro)
        assert resposta.status_code == 201, resposta.text


def _conferir_recusa(cliente, entrada, codigo, campo):
    antes = cliente.get("/api/painel").json()
    resposta = cliente.post("/api/registros", json=entrada)
    assert resposta.status_code == 422
    assert (resposta.json()["codigo"], resposta.json()["campo"]) == (codigo, campo)
    assert resposta.json()["mensagem"]
    assert cliente.get("/api/painel").json() == antes


# CA5.1


def test_ata_registrada_aparece_no_painel_com_o_tipo_do_filtro(gestao):
    resposta = gestao.post("/api/registros", json=ATA)
    assert resposta.status_code == 201
    ata = resposta.json()
    assert ata == {**ATA, "id": ata["id"]}
    _registrar(gestao, OFICINA)
    registros = gestao.get("/api/painel").json()["registros"]
    assert [r for r in registros if r["tipo"] == "ata"] == [ata]


def test_atendimento_registrado_traz_so_os_campos_do_seu_tipo(gestao):
    resposta = gestao.post("/api/registros", json=OFICINA)
    assert resposta.status_code == 201
    assert resposta.json() == {**OFICINA, "id": resposta.json()["id"]}


# CA5.2 e RN19


@pytest.mark.parametrize("total", ["-1", "1.5", "12.0", '"dez"', '"12"', "true", "null", "2147483648"])
def test_total_invalido_e_recusado_sem_mudar_o_total_geral(gestao, total):
    _registrar(gestao, OFICINA, RODA)
    # Corpo escrito à mão, para que 12.0 chegue à API exatamente assim.
    corpo = f'{{"tipo":"atendimento","data":"2026-12-10","atividade":"Oficina","total":{total}}}'
    resposta = gestao.post(
        "/api/registros", content=corpo, headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "total_invalido"
    assert resposta.json()["campo"] == "total"
    painel = gestao.get("/api/painel").json()
    assert painel["total_atendimentos"] == 30
    assert len(painel["registros"]) == 2


def test_total_ausente_e_recusado(gestao):
    _conferir_recusa(gestao, {k: v for k, v in OFICINA.items() if k != "total"}, "total_invalido", "total")


def test_total_zero_e_aceito(gestao):
    _registrar(gestao, {**OFICINA, "total": 0})
    assert gestao.get("/api/painel").json()["total_atendimentos"] == 0


# CA5.3


def test_painel_mostra_total_30_metas_com_situacao_e_avanco(app, gestao):
    with app.state.abrir_repositorios() as repos:
        feira = repos.plano.incluir_objetivo("Fortalecer a renda solidária")
        repos.plano.incluir_meta(
            Meta(feira.id, "Realizar a feira", "10 expositores", date(2027, 1, 2), "coordenação")
        )
        repos.plano.incluir_meta(Meta(feira.id, "Formar parcerias"))
        repos.plano.incluir_tarefas([
            Tarefa(feira.id, "Definir o local", date(2026, 12, 10), Situacao.CONCLUIDA, date(2026, 12, 10)),
            Tarefa(feira.id, "Divulgar", date(2026, 12, 20)),
        ])
        repos.plano.incluir_objetivo("Ampliar a leitura")
    _registrar(gestao, OFICINA, RODA, ATA)

    painel = gestao.get("/api/painel").json()

    assert set(painel) == {"objetivos", "registros", "total_atendimentos"}
    assert painel["total_atendimentos"] == 30
    assert [o["avanco"] for o in painel["objetivos"]] == [
        {"concluidas": 1, "total": 2}, {"concluidas": 0, "total": 0},
    ]
    assert [(m["situacao"], m["lacunas"]) for m in painel["objetivos"][0]["metas"]] == [
        ("completa", []), ("incompleta", ["medida", "prazo", "responsavel"]),
    ]
    assert painel["objetivos"] == gestao.get("/api/plano").json()["objetivos"]


def test_painel_vazio(gestao):
    assert gestao.get("/api/painel").json() == {
        "objetivos": [], "registros": [], "total_atendimentos": 0,
    }


# H10, V13 e RN24


def test_consulta_ve_metas_e_total_sem_nenhum_conteudo_dos_registros(app, entrar):
    with app.state.abrir_repositorios() as repos:
        objetivo = repos.plano.incluir_objetivo("Ampliar a leitura")
        repos.plano.incluir_meta(Meta(objetivo.id, "Abrir a biblioteca"))
    _registrar(entrar(Papel.GESTAO), ATA, OFICINA, RODA)

    resposta = entrar(Papel.CONSULTA).get("/api/painel")

    assert resposta.status_code == 200
    painel = resposta.json()
    assert painel["registros"] == []
    assert painel["total_atendimentos"] == 30
    assert painel["objetivos"][0]["metas"][0]["situacao"] == "incompleta"
    # O JSON bruto, e não só o campo `registros`.
    for conteudo in (ATA["texto"], OFICINA["atividade"], RODA["atividade"], '"texto"', '"atividade"'):
        assert conteudo not in resposta.text


@pytest.mark.parametrize("entrada", [ATA, OFICINA, {"tipo": "outro"}])
def test_consulta_nao_registra_e_nada_muda(app, entrar, entrada):
    resposta = entrar(Papel.CONSULTA).post("/api/registros", json=entrada)
    assert resposta.status_code == 403
    assert resposta.json()["codigo"] == "sem_permissao"
    with app.state.abrir_repositorios() as repos:
        assert repos.registros.listar() == []


@pytest.mark.parametrize("papel", [Papel.GESTAO, Papel.ADMINISTRACAO])
def test_gestao_e_administracao_registram_e_leem(entrar, papel):
    cliente = entrar(papel)
    _registrar(cliente, ATA, OFICINA)
    painel = cliente.get("/api/painel").json()
    assert [r["tipo"] for r in painel["registros"]] == ["atendimento", "ata"]
    assert painel["total_atendimentos"] == 18


def test_sem_sessao_as_duas_rotas_respondem_401(cliente):
    assert cliente.get("/api/painel").status_code == 401
    assert cliente.post("/api/registros", json=ATA).status_code == 401


# RN18


@pytest.mark.parametrize("registro", [ATA, OFICINA])
def test_data_futura_e_recusada(gestao, registro):
    _conferir_recusa(gestao, {**registro, "data": "2026-12-13"}, "data_futura", "data")


def test_data_de_hoje_e_aceita(gestao):
    _registrar(gestao, {**ATA, "data": "2026-12-12"})


@pytest.mark.parametrize(
    "data", ["", "ontem", "2026-02-30", "12/12/2026", "20261205", "2026-12-05T00:00:00", 0, None]
)
def test_data_invalida_e_recusada(gestao, data):
    _conferir_recusa(gestao, {**ATA, "data": data}, "data_invalida", "data")


# RN1 e RN2


@pytest.mark.parametrize(
    ("registro", "campo", "limite"), [(ATA, "texto", 5000), (OFICINA, "atividade", 500)]
)
def test_limites_dos_textos(gestao, registro, campo, limite):
    no_limite = gestao.post("/api/registros", json={**registro, campo: f"  {'a' * limite}\n"})
    assert no_limite.status_code == 201
    assert no_limite.json()[campo] == "a" * limite
    _conferir_recusa(gestao, {**registro, campo: "a" * (limite + 1)}, "texto_longo", campo)


@pytest.mark.parametrize(("registro", "campo"), [(ATA, "texto"), (OFICINA, "atividade")])
def test_texto_vazio_ausente_ou_de_outro_tipo_e_recusado(gestao, registro, campo):
    sem_campo = {k: v for k, v in registro.items() if k != campo}
    for entrada in ({**registro, campo: " \n "}, {**registro, campo: None}, sem_campo):
        _conferir_recusa(gestao, entrada, "texto_obrigatorio", campo)
    for valor in (123, "com \x00 nulo"):
        _conferir_recusa(gestao, {**registro, campo: valor}, "valor_invalido", campo)


def test_texto_com_caractere_unicode_invalido_e_recusado(gestao):
    resposta = gestao.post(
        "/api/registros",
        content=r'{"tipo":"ata","data":"2026-12-05","texto":"\ud800"}',
        headers={"Content-Type": "application/json"},
    )
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "valor_invalido"


# Formato da entrada


@pytest.mark.parametrize("entrada", [{}, {"tipo": "foto"}, {"tipo": None}, {"tipo": ["ata"]}])
def test_tipo_desconhecido_e_recusado(gestao, entrada):
    _conferir_recusa(gestao, entrada, "valor_invalido", "tipo")


@pytest.mark.parametrize("corpo", ["", "[]", "[1]", "5", "null", "{"])
def test_corpo_que_nao_e_um_objeto_recebe_422(gestao, corpo):
    resposta = gestao.post(
        "/api/registros", content=corpo, headers={"Content-Type": "application/json"}
    )
    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "valor_invalido"


def test_campo_de_outro_tipo_e_recusado(gestao):
    _conferir_recusa(gestao, {**ATA, "total": 5}, "valor_invalido", "total")


def test_openapi_publica_os_tipos_da_entrada(app):
    esquemas = app.openapi()["components"]["schemas"]
    atendimento = esquemas["EntradaDeAtendimento"]
    assert set(atendimento["required"]) == {"tipo", "data", "atividade", "total"}
    assert atendimento["properties"]["total"]["type"] == "integer"
    assert atendimento["properties"]["data"]["format"] == "date"
    assert "default" not in atendimento["properties"]["total"]


# RN20


def test_registros_do_mais_recente_ao_mais_antigo(gestao):
    # O mais antigo entra por último, e dois têm a mesma data.
    for dia, texto in ((5, "primeira"), (10, "segunda"), (10, "terceira"), (1, "quarta")):
        _registrar(gestao, {**ATA, "data": f"2026-12-{dia:02}", "texto": texto})
    textos = [r["texto"] for r in gestao.get("/api/painel").json()["registros"]]
    assert textos == ["terceira", "segunda", "primeira", "quarta"]


def test_total_geral_soma_registros_que_ja_estavam_no_banco(app, gestao):
    with app.state.abrir_repositorios() as repos:
        repos.registros.incluir(
            Registro(TipoDeRegistro.ATENDIMENTO, date(2026, 11, 1), atividade="Oficina", total=7)
        )
    _registrar(gestao, RODA)
    assert gestao.get("/api/painel").json()["total_atendimentos"] == 19
