"""Reconhece e-mail, telefone e CPF em um texto (RN31).

Não reconhece nomes nem informações de saúde.
"""

import re

from assistente_ia.contrato import RespostaGerada

RESPOSTA_PARA_DADO_PESSOAL = RespostaGerada(
    "Sua pergunta parece ter e-mail, telefone ou CPF, e por isso não foi enviada. "
    "Refaça a pergunta sem esses dados."
)

_DATA = re.compile(r"(?<!\d)(?:\d{1,2}/\d{1,2}/\d{2,4}|\d{4}-\d{2}-\d{2})(?!\d)")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
_CPF = re.compile(r"(?<!\d)\d{3}[.\s]?\d{3}[.\s]?\d{3}[-.\s]?\d{2}(?!\d)")

_TELEFONES = (
    # Com DDD, com ou sem +55.
    re.compile(
        r"(?<!\d)(?:\+?55[\s.-]?)?(?:\(\d{2}\)|\d{2})[\s.-]?(?:9[\s.-]?)?\d{4}[\s.-]?\d{4}(?!\d)"
    ),
    # Celular sem DDD.
    re.compile(r"(?<!\d)9[\s.]?\d{4}[\s.-]?\d{4}(?!\d)"),
    # Fixo sem DDD.
    re.compile(r"(?<!\d)\d{4}[\s-]\d{4}(?!\d)"),
    # Algarismos seguidos, sem pontuação.
    re.compile(r"\d{8,}"),
)

_INTERVALO_DE_ANOS = re.compile(r"(?:19|20)\d\d[\s.-]+(?:19|20)\d\d$")


def tem_dado_pessoal(texto: str) -> bool:
    """Diz se o texto traz e-mail, telefone ou CPF."""
    if _EMAIL.search(texto):
        return True

    sem_datas = _DATA.sub(" | ", texto.replace("–", "-"))
    if _CPF.search(sem_datas):
        return True

    return any(
        not _INTERVALO_DE_ANOS.search(achado.group())
        for padrao in _TELEFONES
        for achado in padrao.finditer(sem_datas)
    )
