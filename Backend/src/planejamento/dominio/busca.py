"""Busca textual simples em português: normalização e termos da pergunta."""

import re
from unicodedata import combining, normalize

TAMANHO_MINIMO = 3

# Já normalizadas. A segunda lista são palavras do pedido, e não do assunto.
_COMUNS = frozenset(
    """
    algo algum alguma alguns algumas ainda ali antes aquela aquele aquilo aqui ate
    cada com como das dela dele depois dos ela elas ele eles entre era essa essas esse
    esses esta estao estas estava este estes estou eu foi foram for fosse ha havia isso
    isto lhe mais mas mesmo meu minha muito muita nada nao nas nem nos nossa nosso num
    numa para pela pelas pelo pelos pode podem por porque pra qual quais quando quanto
    quanta quantos quantas que quem sao sem ser sera seu seus sim sobre sua suas tambem
    tem temos tenho ter teve tinha toda todas todo tudo uma umas uns vai voce voces
    """.split()
)
_DO_PEDIDO = frozenset(
    """
    ata atas atendimento atendimentos conte decidida decidido diga dizer fale lista listar
    liste mostra mostrar mostre pergunta queria quero registrada registradas registrado
    registrados registramos registro registros relatorio relatorios resuma resumo saber
    ultima ultimas ultimo ultimos
    """.split()
)


def normalizar(texto: str) -> str:
    """Minúsculas, sem acento nem pontuação, e com o plural em -ão unificado.

    O PostgreSQL aplica a mesma regra aos registros: ao mudar aqui, mude em
    `RegistrosPostgres`. Sem isso, "reunião" e "reuniões" não se encontram.
    """
    decomposto = normalize("NFD", texto)
    sem_acento = "".join(letra for letra in decomposto if not combining(letra)).lower()
    palavras = re.sub(r"[^a-z0-9]+", " ", sem_acento).strip()
    return re.sub(r"aes\b", "ae", re.sub(r"(oes|aos)\b", "ao", palavras))


def extrair_termos(pergunta: str) -> list[str]:
    """Palavras que dizem o assunto da pergunta, na ordem e sem repetição."""
    ignoradas = _COMUNS | _DO_PEDIDO
    return [
        palavra
        for palavra in dict.fromkeys(normalizar(pergunta).split())
        if len(palavra) >= TAMANHO_MINIMO and palavra not in ignoradas
    ]


def radicais(texto: str) -> frozenset[str]:
    """Aproxima o dicionário do PostgreSQL para a versão em memória: tira -s e a vogal final."""
    return frozenset(
        re.sub(r"[aeo]$", "", palavra.removesuffix("s")) for palavra in normalizar(texto).split()
    )
