import pytest

from assistente_ia.intencoes import Intencao, identificar_intencao


@pytest.mark.parametrize(
    ("pergunta", "esperada"),
    [
        ("O que preciso fazer nesta semana?", Intencao.SEMANA),
        ("Tem alguma coisa atrasada?", Intencao.SEMANA),
        ("O que está sem data?", Intencao.SEMANA),
        ("qq tem p fazer essa semana", Intencao.SEMANA),
        ("O que falta nas metas?", Intencao.LACUNAS),
        ("Quem cuida da feira?", Intencao.LACUNAS),
        ("Quando é a feira?", Intencao.LACUNAS),
        ("Quantas tarefas faltam?", Intencao.LACUNAS),
        ("Quando foi a reunião?", Intencao.REGISTROS),
        ("Quantos temos?", Intencao.ATENDIMENTOS),
        ("Como está o andamento do objetivo?", Intencao.AVANCO),
        ("Quantos atendimentos já registramos?", Intencao.ATENDIMENTOS),
        ("O que foi decidido sobre a feira?", Intencao.REGISTROS),
        ("O que foi registrado sobre a feira?", Intencao.REGISTROS),
        ("Por onde eu começo?", Intencao.AJUDA),
        ("Quanto dinheiro temos em caixa?", Intencao.NENHUMA),
        ("", Intencao.NENHUMA),
    ],
)
def test_identifica_cada_intencao(pergunta, esperada):
    assert identificar_intencao(pergunta) == esperada


def test_ignora_acentos_e_maiusculas():
    assert identificar_intencao("AVANCO") == identificar_intencao("avanço")
    assert identificar_intencao("Reunião") == Intencao.REGISTROS


def test_ganha_a_intencao_com_mais_palavras():
    assert identificar_intencao("O que falta fazer nesta semana?") == Intencao.SEMANA


def test_no_empate_vale_a_ordem():
    assert identificar_intencao("Qual o prazo desta semana?") == Intencao.LACUNAS


def test_compara_palavra_inteira():
    assert identificar_intencao("Uma data de batata") == Intencao.NENHUMA
