"""Gera e confere o hash das senhas. É o único lugar que faz esse cálculo (RN25)."""

import hashlib
import hmac
import secrets
from base64 import b64decode, b64encode
from unicodedata import normalize

from planejamento.dominio.erros import ErroDeNegocio

MINIMO = 10
MAXIMO = 128
_N, _R, _P = 2**14, 8, 5
_PREFIXO = f"scrypt${_N}${_R}${_P}$"
_TAMANHO_DO_SAL = 16
_TAMANHO_DO_HASH = 32


def validar(senha: str) -> str:
    """Devolve a senha em NFC. Os espaços das pontas são mantidos, ao contrário da RN1."""
    senha = normalize("NFC", senha)
    if not MINIMO <= len(senha) <= MAXIMO:
        raise ErroDeNegocio(
            "valor_invalido",
            f"A senha deve ter de {MINIMO} a {MAXIMO} caracteres.",
            "senha",
        )
    return senha


def gerar_hash(senha: str) -> str:
    """Devolve `scrypt$n$r$p$sal$hash`, com um sal novo a cada chamada."""
    sal = secrets.token_bytes(_TAMANHO_DO_SAL)
    calculado = _calcular(validar(senha), sal)
    return f"{_PREFIXO}{b64encode(sal).decode()}${b64encode(calculado).decode()}"


def conferir(senha: str, senha_hash: str | None) -> bool:
    """Compara em tempo constante.

    Para usuário inexistente, passe `None`: o cálculo é feito do mesmo jeito, para
    que a demora não revele quais contas existem. Hash corrompido levanta `ValueError`.
    """
    if senha_hash is None:
        sal, esperado = bytes(_TAMANHO_DO_SAL), bytes(_TAMANHO_DO_HASH)
    else:
        sal, esperado = _separar(senha_hash)
    iguais = hmac.compare_digest(_calcular(normalize("NFC", senha), sal), esperado)
    return iguais and senha_hash is not None


def _calcular(senha: str, sal: bytes) -> bytes:
    return hashlib.scrypt(
        # `surrogatepass`: JSON aceita caracteres que o UTF-8 comum recusaria com erro.
        senha.encode("utf-8", "surrogatepass"),
        salt=sal,
        n=_N,
        r=_R,
        p=_P,
        dklen=_TAMANHO_DO_HASH,
    )


def _separar(senha_hash: str) -> tuple[bytes, bytes]:
    partes = senha_hash.removeprefix(_PREFIXO).split("$")
    if senha_hash.startswith(_PREFIXO) and len(partes) == 2:
        try:
            sal, esperado = (b64decode(parte, validate=True) for parte in partes)
        except ValueError:
            pass
        else:
            if len(sal) == _TAMANHO_DO_SAL and len(esperado) == _TAMANHO_DO_HASH:
                return sal, esperado
    # Sem a causa original, para o hash não aparecer no erro.
    raise ValueError("Hash de senha em formato desconhecido.")
