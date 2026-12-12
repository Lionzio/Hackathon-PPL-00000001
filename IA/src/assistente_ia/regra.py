"""Resposta do sistema, sem IA: só formata o contexto recebido (H8)."""

from assistente_ia.contrato import (
    LIMITE_DA_RESPOSTA,
    Intencao,
    ItemDeContexto,
    Pedido,
    RespostaGerada,
)

NAO_ENCONTREI = (
    "Não encontrei isso nos registros. Veja as telas Semana, Matriz ou Painel."
)
AJUDA = (
    "Entrevista: responda uma pergunta por vez. Matriz: veja as metas e o que falta. "
    "Semana: acompanhe as tarefas. Painel: veja metas, atendimentos e registros. "
    "Entrevista e alterações são só para Gestão e Administração."
)
AVISO_DE_CORTE = "Há mais itens nas telas."

_CABECALHOS = {
    Intencao.SEMANA: "Tarefas para acompanhar:",
    Intencao.LACUNAS: "Metas e o que falta:",
    Intencao.AVANCO: "Avanço dos objetivos:",
    Intencao.ATENDIMENTOS: "Atendimentos registrados:",
    Intencao.REGISTROS: "Registros encontrados:",
}
_MAXIMO_DE_REGISTROS = 3


def responder_por_regra(pedido: Pedido) -> RespostaGerada:
    """Monta a resposta com os itens do contexto, em até 800 caracteres."""
    if pedido.intencao == Intencao.AJUDA:
        return RespostaGerada(AJUDA)
    if pedido.intencao == Intencao.NENHUMA or not pedido.contexto:
        return RespostaGerada(NAO_ENCONTREI)

    itens = pedido.contexto
    if pedido.intencao == Intencao.REGISTROS:
        itens = itens[:_MAXIMO_DE_REGISTROS]

    linhas = [_CABECALHOS[pedido.intencao]]
    fontes = []
    for posicao, item in enumerate(itens, start=1):
        linha = _linha(item)
        reserva = len(AVISO_DE_CORTE) + 1 if posicao < len(pedido.contexto) else 0
        ocupado = len("\n".join([*linhas, linha])) + reserva
        if ocupado > LIMITE_DA_RESPOSTA:
            if fontes:
                break
            # Nem a primeira linha cabe: corta na última palavra inteira.
            espaco = len(linha) - (ocupado - LIMITE_DA_RESPOSTA) - 1
            linha = linha[:espaco].rsplit(" ", 1)[0] + "…"
        linhas.append(linha)
        fontes.append(item.id)

    if len(fontes) < len(pedido.contexto):
        linhas.append(AVISO_DE_CORTE)
    return RespostaGerada("\n".join(linhas), tuple(fontes))


def _linha(item: ItemDeContexto) -> str:
    texto = " ".join(item.texto.split())
    return f"- {item.titulo}: {texto}" if texto else f"- {item.titulo}"
