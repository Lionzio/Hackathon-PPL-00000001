"""MS-3: busca nos registros, igual em memória e no PostgreSQL."""

from datetime import date, timedelta
from functools import partial
from unicodedata import normalize

import pytest

from planejamento.dominio.busca import extrair_termos, normalizar
from planejamento.dominio.registro import Registro, TipoDeRegistro
from planejamento.infra.banco import preparar
from planejamento.infra.repositorios_memoria import BancoEmMemoria
from planejamento.infra.repositorios_postgres import abrir_repositorios

ATA = "Reunião de planejamento da feira."
DIA = date(2026, 12, 5)


@pytest.fixture(params=["memoria", "postgres"])
def abrir(request):
    if request.param == "memoria":
        return BancoEmMemoria()
    banco = request.getfixturevalue("banco")
    preparar(banco)
    return partial(abrir_repositorios, banco)


def ata(texto, dia=DIA):
    return Registro(TipoDeRegistro.ATA, dia, texto=texto)


def atendimento(atividade, dia=DIA):
    return Registro(TipoDeRegistro.ATENDIMENTO, dia, atividade=atividade, total=18)


def perguntar(abrir, registros, pergunta, **opcoes):
    """Devolve o texto dos registros encontrados para a pergunta."""
    with abrir() as r:
        for registro in registros:
            r.registros.incluir(registro)
    with abrir() as r:
        encontrados = r.registros.buscar(extrair_termos(pergunta), **opcoes)
    return [registro.texto or registro.atividade for registro in encontrados]


@pytest.mark.parametrize(
    ("texto", "pergunta"),
    [
        (ATA, "O que foi decidido nas reuniões?"),
        (ATA, "reuniao"),
        (ATA, "REUNIOES"),
        (normalize("NFD", ATA), "reunião"),
        ("AS REUNIÕES ATRASARAM", "reunião"),
        ("Compra de pães", "pães"),
        ("Conversa com as mães", "mãe"),
        ("Conversa com a mãe", "mães"),
        ("Roda com os irmãos", "irmão"),
        ("Recebemos doações", "doação"),
        ("Contato dos voluntários", "voluntário"),
        ("Horário da feira/oficina", "oficina"),
    ],
)
def test_ms3_1_plural_e_acento_nao_impedem_de_achar(abrir, texto, pergunta):
    assert perguntar(abrir, [ata(texto), ata("Outro assunto")], pergunta) == [texto]


def test_ms3_1_acha_pela_atividade_do_relatorio(abrir):
    registros = [ata(ATA), atendimento("Oficina")]

    assert perguntar(abrir, registros, "Como foram as oficinas?") == ["Oficina"]


def test_ms3_2_basta_um_termo_e_quem_tem_mais_vem_primeiro(abrir):
    registros = [
        ata("Feira com expositores", DIA),
        ata("Feira adiada", DIA + timedelta(days=1)),
        ata("Feira confirmada", DIA + timedelta(days=1)),
        ata("Contas do mês", DIA + timedelta(days=2)),
    ]

    achados = perguntar(abrir, registros, "expositores da feira", limite=10)

    assert achados == ["Feira com expositores", "Feira confirmada", "Feira adiada"]


def test_ms3_2_respeita_o_limite(abrir):
    registros = [ata(f"Feira {n}", DIA + timedelta(days=n)) for n in range(5)]

    assert perguntar(abrir, registros, "feira") == ["Feira 4", "Feira 3", "Feira 2"]


@pytest.mark.parametrize("pergunta", ["Quanto dinheiro temos em caixa?", "", "O que é isso?"])
def test_ms3_2_sem_correspondencia_devolve_vazio(abrir, pergunta):
    assert perguntar(abrir, [ata(ATA), atendimento("Oficina")], pergunta) == []


@pytest.mark.parametrize(
    "termo",
    ["feira' | !(x) & :* --", "!feira", "x | :*", "'; DROP TABLE registros; --", "\x00", "%s", "\\"],
)
def test_ms3_3_texto_livre_nao_vira_operador(abrir, termo):
    with abrir() as r:
        r.registros.incluir(ata(ATA))
        r.registros.incluir(atendimento("Oficina"))
        pela_pergunta = r.registros.buscar(extrair_termos(termo))
        direto = r.registros.buscar([termo])

        assert len(r.registros.listar()) == 2
    for encontrados in (pela_pergunta, direto):
        assert all("feira" in termo and r.texto == ATA for r in encontrados)


def test_termos_ficam_so_com_o_assunto():
    assert extrair_termos("O que foi registrado sobre a Feira? E a feira, não?") == ["feira"]
    assert extrair_termos("Mostre as últimas atas") == []


def test_normalizar_de_novo_nao_muda_o_texto():
    texto = normalizar("Reuniões, irmãos & mães!")

    assert texto == normalizar(texto) == "reuniao irmao mae"
