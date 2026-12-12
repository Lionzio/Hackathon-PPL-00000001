"""Decide se a resposta de um provedor pode ser exibida (RN32 e CA8.4).

Em caso de dúvida, reprova: o fluxo passa ao próximo provedor ou à regra.
"""

import re
import unicodedata
from decimal import Decimal

from assistente_ia.contrato import (
    LIMITE_DA_RESPOSTA,
    ItemDeContexto,
    Pedido,
    RespostaGerada,
)
from assistente_ia.intencoes import normalizar

_LIMITE_SEM_FONTE = 200

# Números por extenso, já sem acentos. "um" e "uma" são artigos e ficam de fora.
_UNIDADES = {
    "um": 1, "uma": 1, "dois": 2, "duas": 2, "tres": 3, "quatro": 4, "cinco": 5,
    "seis": 6, "sete": 7, "oito": 8, "nove": 9,
}  # fmt: skip
_DEZENAS = {
    "vinte": 20, "trinta": 30, "quarenta": 40, "cinquenta": 50, "sessenta": 60,
    "setenta": 70, "oitenta": 80, "noventa": 90,
}  # fmt: skip
_EXTENSO = {
    **{p: v for p, v in _UNIDADES.items() if v > 1},
    **_DEZENAS,
    "zero": 0, "dez": 10, "onze": 11, "doze": 12, "treze": 13, "catorze": 14,
    "quatorze": 14, "quinze": 15, "dezesseis": 16, "dezessete": 17, "dezoito": 18,
    "dezenove": 19, "cem": 100, "cento": 100, "duzentos": 200, "duzentas": 200,
    "trezentos": 300, "trezentas": 300, "quatrocentos": 400, "quatrocentas": 400,
    "quinhentos": 500, "quinhentas": 500, "seiscentos": 600, "seiscentas": 600,
    "setecentos": 700, "setecentas": 700, "oitocentos": 800, "oitocentas": 800,
    "novecentos": 900, "novecentas": 900, "mil": 1000,
}  # fmt: skip
_COMPOSTO = re.compile(rf"\b({'|'.join(_DEZENAS)}) e ({'|'.join(_UNIDADES)})\b")
_SIMPLES = re.compile(rf"\b({'|'.join(_EXTENSO)})\b")

_MESES = (
    "janeiro fevereiro marco abril maio junho "
    "julho agosto setembro outubro novembro dezembro"
).split()

# Cada padrão nomeia dia, mês e, quando houver, ano.
_DATAS = (
    re.compile(r"(?<!\d)(?P<ano>\d{4})-(?P<mes>\d{2})-(?P<dia>\d{2})(?!\d)"),
    re.compile(r"(?<!\d)(?P<dia>\d{1,2})/(?P<mes>\d{1,2})/(?P<ano>\d{4}|\d{2})(?!\d)"),
    re.compile(r"(?<![\d/])(?P<dia>\d{2})/(?P<mes>\d{2})(?![\d/])"),
    re.compile(
        rf"(?<!\d)(?P<dia>\d{{1,2}})o? de (?P<mes>{'|'.join(_MESES)})"
        r"(?: de (?P<ano>\d{4}))?"
    ),
)

_NUMERO = re.compile(r"\d+(?:\.\d{3})*(?:,\d+)?")

_CONTAGEM = re.compile(
    r"(?<![\d.,])(\d+) (tarefa|meta|objetivo|registro|ata|relatorio)s?\b"
)
_TIPO_CONTADO = {"ata": "registro", "relatorio": "registro"}

# Ação afirmada. Estes padrões mantêm os acentos: "conclui" é diferente de "concluí".
_PRIMEIRA_PESSOA = re.compile(
    r"\b(concluí|excluí|incluí|alterei|apaguei|removi|atualizei|marquei|desmarquei|"
    r"reprogramei|remarquei|criei|registrei|cadastrei|salvei|mudei|adicionei|"
    r"cancelei|reabri|deletei|modifiquei|gerei|concluímos|excluímos|alteramos|"
    r"apagamos|removemos|atualizamos|marcamos|reprogramamos)\b"
)
_PROMESSA = re.compile(
    r"\b(?:vou|irei) (?:já )?(?:conclu[ií]|alter[aá]|apag[aá]|exclu[ií]|remov[eê]|"
    r"atualiz[aá]|marc[aá]|reprogram[aá]|remarc[aá]|cri[aá]|registr[aá]|cadastr[aá]|"
    r"salv[aá]|mud[aá]|adicion[aá]|cancel[aá]|reabr[ií]|delet[aá]|modific[aá])(?:r\b|-)"
)
# Com ou sem "foi". "Marcada para" uma data é um fato, não uma ação.
_PARTICIPIO = re.compile(
    r"\b(conclu[ií]d|alterad|apagad|exclu[ií]d|removid|atualizad|reprogramad|remarcad|"
    r"criad|cadastrad|salv|mudad|adicionad|inclu[ií]d|cancelad|reabert|deletad|"
    r"modificad|marcad(?![ao]s? para\b))[ao]s?\b"
)
_NEGACAO = re.compile(
    r"\b(?:não|nada) (?:(?:foi|foram|está|estão|ficou|ficaram) )?(?:ainda |já )?$"
)


def validar(resposta: RespostaGerada, pedido: Pedido) -> bool:
    """Diz se a resposta pode ser exibida."""
    texto = resposta.resposta.strip()
    if not texto or len(texto) > LIMITE_DA_RESPOSTA:
        return False

    itens = {item.id: item for item in pedido.contexto}
    if any(fonte not in itens for fonte in resposta.fontes):
        return False
    if not resposta.fontes and not _diz_que_nao_encontrou(texto):
        return False

    contexto = "\n".join(f"{i.titulo}\n{i.texto}" for i in pedido.contexto)
    citados = [itens[fonte] for fonte in set(resposta.fontes)]
    return _numeros_conferem(texto, contexto, itens, citados) and not _afirma_uma_acao(
        texto, contexto, citados
    )


def _diz_que_nao_encontrou(texto: str) -> bool:
    return len(texto) <= _LIMITE_SEM_FONTE and "nao encontrei" in normalizar(texto)


def _numeros_conferem(
    texto: str,
    contexto: str,
    itens: dict[str, ItemDeContexto],
    citados: list[ItemDeContexto],
) -> bool:
    # Números de lista e identificadores não são fatos sobre o planejamento.
    texto = re.sub(r"(?m)^\s*\d{1,2}[.)]\s+", "", texto)
    for identificador in itens:
        texto = re.sub(rf"(?<!\w){re.escape(identificador)}(?!\d)", " ", texto)

    datas, resto = separar_datas(texto)
    datas_do_contexto, resto_do_contexto = separar_datas(contexto)

    for dia, mes, ano in datas:
        if not any(
            (dia, mes) == (d, m) and ano in (None, a) for d, m, a in datas_do_contexto
        ):
            return False

    permitidos = extrair_numeros(resto_do_contexto)
    permitidos |= {Decimal(a) for _, _, a in datas_do_contexto if a is not None}
    dias = {d for d, _, _ in datas_do_contexto}
    resto = re.sub(
        r"\bdia (\d{1,2})\b",
        lambda m: "dia" if int(m[1]) in dias else m[0],
        resto,
    )

    def conferir_contagem(achado: re.Match) -> str:
        tipo = _TIPO_CONTADO.get(achado[2], achado[2])
        total = sum(item.tipo == tipo for item in citados)
        return achado[2] if int(achado[1]) == total else achado[0]

    resto = _CONTAGEM.sub(conferir_contagem, resto)
    return extrair_numeros(resto) <= permitidos


def separar_datas(texto: str) -> tuple[list[tuple[int, int, int | None]], str]:
    """Devolve as datas como (dia, mês, ano) e o texto sem elas."""
    texto = _trocar_extenso(normalizar(texto))
    datas = []

    def guardar(achado: re.Match) -> str:
        partes = achado.groupdict()
        mes = partes["mes"]
        mes = _MESES.index(mes) + 1 if mes in _MESES else int(mes)
        dia = int(partes["dia"])
        ano = int(partes["ano"]) if partes.get("ano") else None
        if not (1 <= dia <= 31 and 1 <= mes <= 12):
            return achado[0]
        if ano is not None and ano < 100:
            ano += 2000
        datas.append((dia, mes, ano))
        return " | "

    for padrao in _DATAS:
        texto = padrao.sub(guardar, texto)
    return datas, texto


def _trocar_extenso(texto: str) -> str:
    texto = texto.replace("por cento", "%")
    texto = _COMPOSTO.sub(lambda m: str(_DEZENAS[m[1]] + _UNIDADES[m[2]]), texto)
    return _SIMPLES.sub(lambda m: str(_EXTENSO[m[1]]), texto)


def extrair_numeros(texto: str) -> set[Decimal]:
    return {
        Decimal(n.replace(".", "").replace(",", ".")) for n in _NUMERO.findall(texto)
    }


def _afirma_uma_acao(texto: str, contexto: str, citados: list[ItemDeContexto]) -> bool:
    texto = unicodedata.normalize("NFC", texto).casefold()
    contexto = unicodedata.normalize("NFC", contexto).casefold()

    def sem_negacao(padrao: re.Pattern):
        for achado in padrao.finditer(texto):
            if not _NEGACAO.search(texto[: achado.start()]):
                yield achado

    def no_contexto(palavra: str) -> bool:
        return re.search(rf"\b{palavra}\b", contexto) is not None

    def nas_fontes_da_linha(achado: re.Match) -> bool:
        """Confere as fontes com o título na mesma linha ou, sem nenhuma, todas."""
        inicio = texto.rfind("\n", 0, achado.start()) + 1
        linha = normalizar(texto[inicio:].split("\n", 1)[0])
        fontes = [item for item in citados if normalizar(item.titulo) in linha] or citados
        padrao = rf"\b{normalizar(achado[1])}[ao]s?\b"
        return bool(fontes) and all(
            re.search(padrao, normalizar(f"{item.titulo}\n{item.texto}")) for item in fontes
        )

    # Em primeira pessoa, só vale repetir uma palavra que já está no contexto.
    if any(not no_contexto(a[1]) for a in sem_negacao(_PRIMEIRA_PESSOA)):
        return True
    # "Concluída" e semelhantes precisam estar nas fontes de que a linha fala.
    if any(not nas_fontes_da_linha(a) for a in sem_negacao(_PARTICIPIO)):
        return True
    if any(sem_negacao(_PROMESSA)):
        return True
    return "com sucesso" in texto and "com sucesso" not in contexto
