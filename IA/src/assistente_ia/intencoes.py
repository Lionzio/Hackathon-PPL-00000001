"""Identifica sobre o que é a pergunta, sem usar IA (H8)."""

import re
import unicodedata

from assistente_ia.contrato import Intencao

# Já sem acentos. A ordem das intenções resolve o empate.
_PALAVRAS = {
    Intencao.REGISTROS: (
        "ata atas reuniao reunioes registro registros registrado registrada "
        "decidido decidiu decidimos anotado"
    ),
    Intencao.ATENDIMENTOS: "atendimento atendimentos atendidos atendidas total",
    Intencao.AVANCO: "avanco andamento progresso",
    Intencao.LACUNAS: (
        "falta faltam faltando incompleta incompletas prazo prazos "
        "responsavel responsaveis cuida lacuna lacunas quando"
    ),
    Intencao.SEMANA: (
        "semana hoje fazer proxima proximas proximo atrasada atrasadas atrasado "
        "tarefa tarefas"
    ),
    Intencao.AJUDA: "como ajuda comecar comeco usar",
}

# Só valem quando nenhuma outra intenção pontua: "quantas tarefas faltam?".
_PALAVRAS_FRACAS = {Intencao.ATENDIMENTOS: "quantos quantas"}

# Expressões de mais de uma palavra.
_EXPRESSOES = {Intencao.SEMANA: ("sem data",)}


def normalizar(texto: str) -> str:
    """Devolve o texto em minúsculas e sem acentos."""
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).casefold()


def identificar_intencao(pergunta: str) -> Intencao:
    """Ganha a intenção com mais palavras diferentes na pergunta."""
    palavras = re.findall(r"[a-z0-9]+", normalizar(pergunta))
    frase = f" {' '.join(palavras)} "
    distintas = set(palavras)

    melhor, maior = Intencao.NENHUMA, 0
    for intencao, lista in _PALAVRAS.items():
        pontos = len(distintas & set(lista.split()))
        pontos += sum(f" {e} " in frase for e in _EXPRESSOES.get(intencao, ()))
        if pontos > maior:
            melhor, maior = intencao, pontos

    if melhor == Intencao.NENHUMA:
        for intencao, lista in _PALAVRAS_FRACAS.items():
            if distintas & set(lista.split()):
                return intencao
    return melhor
