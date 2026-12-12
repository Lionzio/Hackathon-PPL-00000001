import pytest

from assistente_ia.dados_pessoais import RESPOSTA_PARA_DADO_PESSOAL, tem_dado_pessoal


@pytest.mark.parametrize(
    "texto",
    [
        "Ligue para (81) 99999-8888",
        "O número é 81 99999 8888",
        "+55 81 98888-7777",
        "Telefone 99999-8888",
        "Telefone 9 9999-8888",
        "Fixo 3333-4444",
        "Fixo (81) 3333 4444",
        "Meu número é 81999998888",
    ],
)
def test_reconhece_telefone(texto):
    assert tem_dado_pessoal(texto)


@pytest.mark.parametrize(
    "texto",
    ["Escreva para pessoa.teste@exemplo.org", "e-mail: A+B@exemplo.com.br."],
)
def test_reconhece_email(texto):
    assert tem_dado_pessoal(texto)


@pytest.mark.parametrize(
    "texto",
    ["CPF 000.000.000-00", "CPF 00000000000", "cpf 123 456 789 09"],
)
def test_reconhece_cpf(texto):
    assert tem_dado_pessoal(texto)


@pytest.mark.parametrize(
    "texto",
    [
        "O que fazer até 12/12/2026?",
        "Prazos de 2026-12-07 2026-12-13",
        "A feira é em 02/01/2027 ou 09/01/2027?",
        "Planejamento 2026-2027",
        "De 2026 a 2027, ou 2026 2027",
        "Foram 1.200 atendimentos, 18 e 12",
        "A tarefa 2 tem 10 expositores",
        "",
    ],
)
def test_nao_confunde_datas_anos_e_totais(texto):
    assert not tem_dado_pessoal(texto)


def test_resposta_pede_para_refazer_e_nao_cita_fontes():
    assert "Refaça a pergunta" in RESPOSTA_PARA_DADO_PESSOAL.resposta
    assert RESPOSTA_PARA_DADO_PESSOAL.fontes == ()
