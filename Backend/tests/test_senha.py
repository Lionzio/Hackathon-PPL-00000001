"""MS-2: geração e conferência do hash de senha."""

import hashlib
import re
import secrets

import pytest

from planejamento.aplicacao.senha import conferir, gerar_hash
from planejamento.dominio.erros import ErroDeNegocio


@pytest.fixture
def senha():
    return f"Aa{secrets.token_hex(8)}"


def test_ms2_1_so_a_senha_certa_confere(senha):
    """O único com o custo real do cálculo."""
    guardado = gerar_hash(senha)

    assert conferir(senha, guardado)
    for errada in ["", senha.swapcase(), senha + " ", senha[:-1]]:
        assert not conferir(errada, guardado)


@pytest.mark.usefixtures("scrypt_rapido")
def test_ms2_1_espaco_conta_e_acento_vale_em_qualquer_teclado(senha):
    assert conferir(f" {senha}é", gerar_hash(f" {senha}é"))
    assert not conferir(f"{senha}é", gerar_hash(f" {senha}é"))


@pytest.mark.usefixtures("scrypt_rapido")
def test_ms2_2_cada_hash_tem_seu_sal_e_nao_mostra_a_senha(senha):
    primeiro, segundo = gerar_hash(senha), gerar_hash(senha)

    assert primeiro != segundo
    assert senha not in primeiro
    assert re.fullmatch(r"scrypt\$16384\$8\$5\$[\w+/]{22}==\$[\w+/]{43}=", primeiro)


@pytest.mark.parametrize("tamanho", [0, 9, 129])
def test_ms2_3_recusa_tamanho_fora_do_limite(tamanho):
    with pytest.raises(ErroDeNegocio) as erro:
        gerar_hash("x" * tamanho)

    assert (erro.value.codigo, erro.value.campo) == ("valor_invalido", "senha")


@pytest.mark.usefixtures("scrypt_rapido")
@pytest.mark.parametrize("tamanho", [10, 128])
def test_ms2_3_aceita_os_limites(tamanho):
    assert conferir("x" * tamanho, gerar_hash("x" * tamanho))


def test_ms2_4_usuario_inexistente_faz_o_mesmo_calculo(scrypt_rapido, monkeypatch, senha):
    guardado = gerar_hash(senha)
    chamadas = []
    original = hashlib.scrypt

    def contar(texto, *, salt, **parametros):
        chamadas.append((len(salt), parametros))
        return original(texto, salt=salt, **parametros)

    monkeypatch.setattr(hashlib, "scrypt", contar)

    assert conferir(senha, guardado)
    assert not conferir(senha, None)
    assert len(chamadas) == 2
    assert chamadas[0] == chamadas[1] == (16, {"n": 2**14, "r": 8, "p": 5, "dklen": 32})


@pytest.mark.parametrize(
    "corrompido",
    ["", "hash", "scrypt$16384$8$5$", "scrypt$16384$8$5$YQ==$YQ==", "scrypt$2$8$5$YQ==$YQ=="],
)
def test_hash_corrompido_e_erro_e_nao_senha_errada(senha, corrompido):
    with pytest.raises(ValueError, match="formato desconhecido"):
        conferir(senha, corrompido)
