"""Testes dos tipos que as outras partes usam."""

import ast
from pathlib import Path

from assistente_ia import contrato
from assistente_ia.contrato import ConfiguracaoDaIA, FalhaDoProvedor, Gatilho, Origem

PACOTE = Path(contrato.__file__).parent


def test_gatilhos_e_origens_usam_os_valores_da_spec():
    assert [g.value for g in Gatilho] == [f"G{n}" for n in range(1, 9)]
    assert [o.value for o in Origem] == ["groq", "gemini", "sistema"]


def test_chave_nao_aparece_na_configuracao_nem_na_falha():
    configuracao = ConfiguracaoDaIA(chave_groq="ficticia-1", chave_gemini="ficticia-2")

    assert "ficticia" not in repr(configuracao)
    assert str(FalhaDoProvedor(Gatilho.CHAVE_RECUSADA)) == "G5"


def test_pacote_nao_importa_o_backend():
    for arquivo in PACOTE.rglob("*.py"):
        for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
            nomes = []
            if isinstance(no, ast.Import):
                nomes = [alias.name for alias in no.names]
            elif isinstance(no, ast.ImportFrom):
                nomes = [no.module or ""]
            assert not any(nome.split(".")[0] == "planejamento" for nome in nomes), arquivo
