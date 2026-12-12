"""BE-04: plano de ação e tarefas da semana (MS-8). Hoje é 12/12/2026, um sábado."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date

import pytest
from fastapi.testclient import TestClient

from planejamento.aplicacao.senha import gerar_hash
from planejamento.dominio.conta import Conta, Papel
from planejamento.dominio.erros import ErroDeNegocio
from planejamento.dominio.modelo import Etapa, Modelo
from planejamento.dominio.plano_de_acao import atualizar_tarefa, planejar_tarefas
from planejamento.dominio.semana import agrupar_semana
from planejamento.dominio.tarefa import Situacao, Tarefa

HOJE = date(2026, 12, 12)
EVENTO = date(2027, 1, 2)
SENHA = "senha-ficticia-123"
GRUPOS = ("da_semana", "atrasadas", "reprogramar")

LOCAL = "Confirmar local e autorização de uso"
CONVITE = "Convidar expositores e voluntários"
# Tabela do exemplo de referência: etapa, prazo e grupo na semana de 07/12/2026.
REFERENCIA = [
    (LOCAL, None, "reprogramar"),
    (CONVITE, "2026-12-12", "da_semana"),
    ("Divulgar a feira", "2026-12-19", None),
    ("Conferir materiais e escala", "2026-12-26", None),
    ("Realizar a feira", "2027-01-02", None),
    ("Registrar resultados no painel", "2027-01-09", None),
]


@pytest.fixture
def entrar(app, scrypt_rapido):
    """Cria a conta e devolve um cliente com a sessão dela."""

    def _entrar(papel: Papel) -> TestClient:
        usuario = f"{papel.value}.demo"
        with app.state.abrir_repositorios() as repositorios:
            repositorios.contas.incluir(Conta(usuario, gerar_hash(SENHA), papel))
        cliente = TestClient(app, headers={"Origin": "http://testserver"})
        resposta = cliente.post("/api/sessao", json={"usuario": usuario, "senha": SENHA})
        assert resposta.status_code == 200
        return cliente

    return _entrar


@pytest.fixture
def gestao(entrar):
    return entrar(Papel.GESTAO)


@pytest.fixture
def objetivo_id(app):
    with app.state.abrir_repositorios() as repositorios:
        return repositorios.plano.incluir_objetivo("Fortalecer a renda solidária").id


def gerar(cliente, objetivo_id, modelo_id="feira", data_evento="2027-01-02"):
    return cliente.post(
        f"/api/objetivos/{objetivo_id}/plano-de-acao",
        json={"modelo_id": modelo_id, "data_evento": data_evento},
    )


@pytest.fixture
def tarefas(gestao, objetivo_id):
    """Plano do exemplo de referência: `id` de cada tarefa pelo título."""
    resposta = gerar(gestao, objetivo_id)
    assert resposta.status_code == 201
    return {tarefa["titulo"]: tarefa["id"] for tarefa in resposta.json()["tarefas"]}


def semana(cliente, inicio=None):
    resposta = cliente.get("/api/semana", params={"inicio": inicio} if inicio else None)
    assert resposta.status_code == 200
    return resposta.json()


def grupos_da(titulo, resposta):
    return [g for g in GRUPOS if titulo in [tarefa["titulo"] for tarefa in resposta[g]]]


def erro(resposta):
    return resposta.status_code, resposta.json()["codigo"], resposta.json()["campo"]


# Critérios de aceite, pela API, com login e PostgreSQL


def test_ca3_1_reproduz_a_tabela_do_exemplo_de_referencia(gestao, objetivo_id):
    resposta = gerar(gestao, objetivo_id)

    assert resposta.status_code == 201
    objetivo = resposta.json()
    assert [(t["titulo"], t["prazo"]) for t in objetivo["tarefas"]] == [
        (titulo, prazo) for titulo, prazo, _ in REFERENCIA
    ]
    assert {t["situacao"] for t in objetivo["tarefas"]} == {"a_fazer"}
    assert objetivo["avanco"] == {"concluidas": 0, "total": 6}
    assert gestao.get("/api/plano").json()["objetivos"] == [objetivo]

    atual = semana(gestao, "2026-12-07")
    assert {titulo: grupos_da(titulo, atual) for titulo, _, _ in REFERENCIA} == {
        titulo: [grupo] if grupo else [] for titulo, _, grupo in REFERENCIA
    }


def test_ca3_2_etapa_com_prazo_passado_fica_sem_data():
    modelo = Modelo("m", "M", (Etapa("Ontem", 1), Etapa("Hoje", 0)))

    # O prazo da primeira etapa seria 05/12/2026; o da segunda é hoje, que vale.
    assert planejar_tarefas(1, modelo, HOJE, HOJE) == [
        Tarefa(1, "Ontem", None),
        Tarefa(1, "Hoje", HOJE),
    ]


def test_ca3_3_evento_passado_e_recusado_sem_criar_tarefas(gestao, objetivo_id):
    antes = gestao.get("/api/plano").json()

    recusa = gerar(gestao, objetivo_id, data_evento="2026-12-11")

    assert erro(recusa) == (422, "data_passada", "data_evento")
    assert gestao.get("/api/plano").json() == antes
    assert gerar(gestao, objetivo_id, data_evento="2026-12-12").status_code == 201


def test_ca3_3_segunda_geracao_e_recusada_sem_mudar_as_tarefas(gestao, objetivo_id, tarefas):
    gestao.patch(f"/api/tarefas/{tarefas[CONVITE]}", json={"situacao": "concluida"})
    antes = gestao.get("/api/plano").json()

    recusa = gerar(gestao, objetivo_id, "palestra", "2027-03-01")

    assert erro(recusa) == (409, "plano_ja_gerado", None)
    assert gestao.get("/api/plano").json() == antes


def test_rn12_dois_pedidos_ao_mesmo_tempo_geram_um_so_plano(gestao, objetivo_id):
    with ThreadPoolExecutor(2) as executor:
        respostas = list(executor.map(lambda _: gerar(gestao, objetivo_id), range(2)))

    assert sorted(r.status_code for r in respostas) == [201, 409]
    assert len(gestao.get("/api/plano").json()["objetivos"][0]["tarefas"]) == 6


def test_ca3_4_tarefas_em_ordem_de_data_com_as_sem_data_no_inicio():
    etapas = (Etapa("Depois", -1), Etapa("Evento", 0), Etapa("Passada", 4), Etapa("Antes", 2))

    planejadas = planejar_tarefas(1, Modelo("m", "M", etapas), EVENTO, HOJE)

    assert [t.titulo for t in planejadas] == ["Passada", "Antes", "Evento", "Depois"]
    assert planejadas[0].prazo is None


def test_ca3_4_cada_semana_traz_as_suas_tarefas(gestao, tarefas):
    segundas = ["2026-12-07", "2026-12-14", "2026-12-21", "2026-12-28", "2027-01-04"]

    semanas = [semana(gestao, segunda) for segunda in segundas]

    assert [[t["titulo"] for t in s["da_semana"]] for s in semanas] == [
        [titulo] for titulo, prazo, _ in REFERENCIA if prazo
    ]
    # RN15: a tarefa sem data aparece em qualquer semana, no grupo próprio.
    assert [[t["titulo"] for t in s["reprogramar"]] for s in semanas] == [[LOCAL]] * 5


def test_ca4_1_semana_atual_no_formato_do_contrato(gestao, objetivo_id, tarefas):
    assert semana(gestao) == {
        "inicio": "2026-12-07",
        "fim": "2026-12-13",
        "da_semana": [
            {
                "id": tarefas[CONVITE],
                "objetivo_id": objetivo_id,
                "titulo": CONVITE,
                "prazo": "2026-12-12",
                "situacao": "a_fazer",
            }
        ],
        "atrasadas": [],
        "reprogramar": [
            {
                "id": tarefas[LOCAL],
                "objetivo_id": objetivo_id,
                "titulo": LOCAL,
                "prazo": None,
                "situacao": "a_fazer",
            }
        ],
    }


def test_ca4_2_concluir_muda_o_avanco_de_0_para_1_de_6(app, gestao, tarefas):
    def avanco():
        return gestao.get("/api/plano").json()["objetivos"][0]["avanco"]

    assert avanco() == {"concluidas": 0, "total": 6}

    rota = f"/api/tarefas/{tarefas[CONVITE]}"
    resposta = gestao.patch(rota, json={"situacao": "concluida"})

    assert resposta.status_code == 200
    assert resposta.json()["situacao"] == "concluida"
    assert resposta.json()["prazo"] == "2026-12-12"
    assert avanco() == {"concluidas": 1, "total": 6}
    assert grupos_da(CONVITE, semana(gestao)) == ["da_semana"]
    with app.state.abrir_repositorios() as repositorios:
        assert repositorios.plano.obter_tarefa(tarefas[CONVITE]).concluida_em == HOJE

    gestao.patch(rota, json={"situacao": "a_fazer"})
    assert avanco() == {"concluidas": 0, "total": 6}
    with app.state.abrir_repositorios() as repositorios:
        assert repositorios.plano.obter_tarefa(tarefas[CONVITE]).concluida_em is None


def test_ca4_4_nova_data_tira_de_reprogramar_e_poe_na_semana_da_data(gestao, tarefas):
    resposta = gestao.patch(f"/api/tarefas/{tarefas[LOCAL]}", json={"prazo": "2026-12-16"})

    assert resposta.status_code == 200
    assert resposta.json()["prazo"] == "2026-12-16"
    assert grupos_da(LOCAL, semana(gestao)) == []
    assert grupos_da(LOCAL, semana(gestao, "2026-12-14")) == ["da_semana"]


# Papéis


def test_consulta_le_a_semana_mas_nao_gera_nem_altera(entrar, gestao, objetivo_id, tarefas):
    consulta = entrar(Papel.CONSULTA)
    antes = gestao.get("/api/plano").json()

    assert semana(consulta) == semana(gestao)
    assert erro(gerar(consulta, objetivo_id)) == (403, "sem_permissao", None)
    recusa = consulta.patch(f"/api/tarefas/{tarefas[CONVITE]}", json={"situacao": "concluida"})
    assert erro(recusa) == (403, "sem_permissao", None)
    assert gestao.get("/api/plano").json() == antes


def test_administracao_gera_e_altera(entrar, objetivo_id):
    administracao = entrar(Papel.ADMINISTRACAO)
    resposta = gerar(administracao, objetivo_id)
    assert resposta.status_code == 201
    rota = f"/api/tarefas/{resposta.json()['tarefas'][0]['id']}"
    assert administracao.patch(rota, json={"situacao": "concluida"}).status_code == 200


def test_sem_sessao_recusa_as_tres_rotas(cliente):
    respostas = [
        gerar(cliente, 1),
        cliente.get("/api/semana"),
        cliente.patch("/api/tarefas/1", json={"situacao": "concluida"}),
    ]
    assert [erro(r) for r in respostas] == [(401, "nao_autenticado", None)] * 3


# Recusas


def test_objetivo_ou_tarefa_inexistente_responde_404(gestao):
    assert erro(gerar(gestao, 999)) == (404, "nao_encontrado", None)
    recusa = gestao.patch("/api/tarefas/999", json={"situacao": "concluida"})
    assert erro(recusa) == (404, "nao_encontrado", None)


@pytest.mark.parametrize(
    ("modelo_id", "data_evento", "codigo", "campo"),
    [
        ("inexistente", "2027-01-02", "valor_invalido", "modelo_id"),
        ("feira", "02/01/2027", "data_invalida", "data_evento"),
        ("feira", "2027-02-30", "data_invalida", "data_evento"),
        ("feira", "2027-01-02T00:00:00", "data_invalida", "data_evento"),
        ("feira", 1798848000, "data_invalida", "data_evento"),
        ("feira", None, "data_invalida", "data_evento"),
        ("feira", "9999-12-31", "data_invalida", "data_evento"),
    ],
)
def test_geracao_recusa_valor_invalido_sem_criar_tarefas(
    gestao, objetivo_id, modelo_id, data_evento, codigo, campo
):
    assert erro(gerar(gestao, objetivo_id, modelo_id, data_evento)) == (422, codigo, campo)
    assert gestao.get("/api/plano").json()["objetivos"][0]["tarefas"] == []


@pytest.mark.parametrize(
    ("corpo", "codigo", "campo"),
    [
        ({}, "valor_invalido", None),
        ({"situacao": "feita"}, "valor_invalido", "situacao"),
        ({"situacao": None}, "valor_invalido", "situacao"),
        ({"titulo": "Outro"}, "valor_invalido", "titulo"),
        ({"prazo": None}, "data_invalida", "prazo"),
        ({"prazo": "16/12/2026"}, "data_invalida", "prazo"),
        # RN22: com a data recusada, a situação também não muda.
        ({"situacao": "concluida", "prazo": "2026-12-11"}, "data_passada", "prazo"),
    ],
)
def test_alteracao_recusada_nao_muda_a_tarefa(gestao, tarefas, corpo, codigo, campo):
    antes = gestao.get("/api/plano").json()

    recusa = gestao.patch(f"/api/tarefas/{tarefas[CONVITE]}", json=corpo)

    assert erro(recusa) == (422, codigo, campo)
    assert gestao.get("/api/plano").json() == antes


@pytest.mark.parametrize("inicio", ["", "07/12/2026", "2026-13-01", "9999-12-31"])
def test_semana_recusa_data_invalida(gestao, inicio):
    recusa = gestao.get("/api/semana", params={"inicio": inicio})
    assert erro(recusa) == (422, "data_invalida", "inicio")


# Funções puras


@pytest.mark.parametrize("dia", [date(2026, 12, 7), date(2026, 12, 9), date(2026, 12, 13)])
def test_rn13_qualquer_dia_leva_a_segunda_feira(dia):
    grupos = agrupar_semana([], HOJE, dia)
    assert (grupos.inicio, grupos.fim) == (date(2026, 12, 7), date(2026, 12, 13))


def test_rn14_cada_tarefa_fica_em_um_so_grupo():
    concluida = Situacao.CONCLUIDA
    sem_data = Tarefa(1, "Sem data", None, id=1)
    sem_data_concluida = Tarefa(1, "Sem data, concluída", None, concluida, HOJE, id=2)
    # Também é desta semana, mas "atrasadas" vem antes na precedência.
    atrasada = Tarefa(1, "Atrasada", date(2026, 12, 8), id=3)
    passada_concluida = Tarefa(1, "Passada, concluída", date(2026, 12, 8), concluida, HOJE, id=4)
    domingo = Tarefa(1, "Domingo", date(2026, 12, 13), id=5)
    de_hoje = Tarefa(1, "Hoje", HOJE, id=6)
    seguinte = Tarefa(1, "Segunda seguinte", date(2026, 12, 14), id=7)
    todas = [seguinte, domingo, de_hoje, passada_concluida, atrasada, sem_data_concluida, sem_data]

    atual = agrupar_semana(todas, HOJE, HOJE)
    assert atual.reprogramar == (sem_data,)
    assert atual.atrasadas == (atrasada,)
    assert atual.da_semana == (passada_concluida, de_hoje, domingo)

    # RN15: as pendências continuam visíveis na semana seguinte.
    proxima = agrupar_semana(todas, HOJE, date(2026, 12, 14))
    assert (proxima.reprogramar, proxima.atrasadas) == ((sem_data,), (atrasada,))
    assert proxima.da_semana == (seguinte,)


def test_rn17_concluir_reabrir_e_reprogramar():
    tarefa = Tarefa(1, "Confirmar local", None, id=1)

    concluida = atualizar_tarefa(tarefa, HOJE, Situacao.CONCLUIDA)
    assert (concluida.prazo, concluida.concluida_em) == (None, HOJE)
    # Concluir de novo, em outro dia, mantém a primeira data.
    assert atualizar_tarefa(concluida, EVENTO, Situacao.CONCLUIDA) == concluida
    assert atualizar_tarefa(concluida, EVENTO, Situacao.A_FAZER) == tarefa

    # Hoje vale como nova data; ontem, não.
    assert atualizar_tarefa(tarefa, HOJE, prazo=HOJE).prazo == HOJE
    with pytest.raises(ErroDeNegocio) as recusa:
        atualizar_tarefa(tarefa, HOJE, prazo=date(2026, 12, 11))
    assert recusa.value.codigo == "data_passada"
