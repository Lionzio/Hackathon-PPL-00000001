"""Leitura das variáveis do assistente, todas opcionais."""

import logging

import pytest

from planejamento.configuracao import PRECOS, ler_configuracao

VARIAVEIS = (
    "GROQ_API_KEY",
    "GEMINI_API_KEY",
    "IA_MODELO_GROQ",
    "IA_MODELO_GEMINI",
    "IA_LIMITE_SEGUNDOS",
)


@pytest.fixture(autouse=True)
def vazias(monkeypatch):
    """Não depende do que está em `Backend/.env`."""
    monkeypatch.setenv("POSTGRES_PASSWORD", "senha-de-teste")
    for variavel in VARIAVEIS:
        monkeypatch.setenv(variavel, "")


def test_sem_variaveis_valem_os_padroes_da_spec(caplog):
    ia = ler_configuracao().ia

    assert (ia.chave_groq, ia.chave_gemini) == (None, None)
    assert (ia.modelo_groq, ia.modelo_gemini) == tuple(PRECOS)
    assert ia.limite_segundos == 8
    assert caplog.text == ""


def test_variaveis_preenchidas_e_chave_fora_do_repr(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "chave-ficticia")
    monkeypatch.setenv("IA_LIMITE_SEGUNDOS", "2.5")

    configuracao = ler_configuracao()

    assert configuracao.ia.chave_groq == "chave-ficticia"
    assert configuracao.ia.limite_segundos == 2.5
    assert "chave-ficticia" not in repr(configuracao)


def test_modelo_sem_preco_avisa(monkeypatch, caplog):
    monkeypatch.setenv("IA_MODELO_GROQ", "modelo-sem-preco")

    with caplog.at_level(logging.WARNING):
        ler_configuracao()

    assert "modelo-sem-preco" in caplog.text


@pytest.mark.parametrize("limite", ["oito", "0", "-1", "nan", "inf"])
def test_limite_invalido_explica_o_que_corrigir(monkeypatch, limite):
    monkeypatch.setenv("IA_LIMITE_SEGUNDOS", limite)

    with pytest.raises(RuntimeError, match="IA_LIMITE_SEGUNDOS"):
        ler_configuracao()
