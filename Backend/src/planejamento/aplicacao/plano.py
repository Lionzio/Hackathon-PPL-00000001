"""Casos de uso da entrevista e da matriz de metas."""

from dataclasses import replace
from datetime import date

from planejamento.aplicacao.portas import AbrirRepositorios, RepositorioDoPlano
from planejamento.dominio.erros import Conflito, ErroDeNegocio, NaoEncontrado
from planejamento.dominio.plano import (
    PERGUNTAS,
    PERGUNTAS_PULAVEIS,
    Meta,
    Objetivo,
    Plano,
    lacunas,
    proxima_pergunta,
)


def ler_plano(abrir: AbrirRepositorios) -> Plano:
    with abrir() as repositorios:
        return repositorios.plano.ler()


def responder(abrir: AbrirRepositorios, pergunta: str, resposta: str | None, hoje: date) -> Plano:
    if pergunta not in PERGUNTAS:
        raise NaoEncontrado("pergunta_inexistente", "Essa pergunta não existe.", "pergunta")
    if resposta is not None:
        resposta = resposta.strip()
        if not resposta:
            raise ErroDeNegocio("texto_obrigatorio", "Informe uma resposta.", "resposta")
        if len(resposta) > 500:
            raise ErroDeNegocio("texto_longo", "Use até 500 caracteres.", "resposta")
    elif pergunta not in PERGUNTAS_PULAVEIS:
        raise ErroDeNegocio("texto_obrigatorio", "Essa pergunta precisa ser respondida.", "resposta")

    with abrir() as repositorios:
        plano = repositorios.plano.ler()
        atual = proxima_pergunta(plano)
        objetivo = plano.objetivos[0] if plano.objetivos else None
        meta = objetivo.metas[0] if objetivo and objetivo.metas else None
        # Passada esta conferência, o objetivo e a meta de que a pergunta depende existem.
        if atual is not None and PERGUNTAS.index(pergunta) > PERGUNTAS.index(atual):
            raise Conflito("pergunta_fora_de_ordem", "Responda primeiro à pergunta atual.", "pergunta")
        if pergunta == "prazo" and resposta is not None:
            prazo = ler_data(resposta, "resposta")
            if prazo < hoje and prazo != meta.prazo:
                raise ErroDeNegocio("data_passada", "O prazo deve ser hoje ou uma data futura.", "resposta")
            resposta = prazo.isoformat()

        missao, visao = plano.missao, plano.visao
        puladas = set(plano.perguntas_puladas)
        if resposta is None:
            # Uma resposta anterior é apagada: pular sempre cria a lacuna (RN4).
            puladas.add(pergunta)
            repositorios.plano.alterar_meta(replace(meta, **{pergunta: None}))
        else:
            puladas.discard(pergunta)
            if pergunta == "missao":
                missao = resposta
            elif pergunta == "visao":
                visao = resposta
            elif pergunta == "objetivo":
                if objetivo:
                    repositorios.plano.renomear_objetivo(objetivo.id, resposta)
                else:
                    objetivo = repositorios.plano.incluir_objetivo(resposta)
            elif pergunta == "meta":
                if meta:
                    repositorios.plano.alterar_meta(replace(meta, descricao=resposta))
                else:
                    repositorios.plano.incluir_meta(Meta(objetivo.id, resposta))
            elif pergunta in {"medida", "prazo", "responsavel"}:
                repositorios.plano.alterar_meta(replace(meta, **{pergunta: date.fromisoformat(resposta) if pergunta == "prazo" else resposta}))
        repositorios.plano.salvar_textos(missao, visao, puladas)
        return repositorios.plano.ler()


def incluir_objetivo(abrir: AbrirRepositorios, titulo: str) -> Objetivo:
    titulo = titulo.strip()
    _validar_texto(titulo, "titulo")
    with abrir() as repositorios:
        _exigir_entrevista_concluida(repositorios.plano.ler())
        return repositorios.plano.incluir_objetivo(titulo)


def incluir_meta(abrir: AbrirRepositorios, objetivo_id: int, dados: dict, hoje: date) -> Meta:
    with abrir() as repositorios:
        objetivo = repositorios.plano.obter_objetivo(objetivo_id)
        if objetivo is None:
            raise NaoEncontrado("nao_encontrado", "Esse objetivo não existe.")
        _exigir_entrevista_concluida(repositorios.plano.ler())
        meta = _validar_meta(Meta(objetivo_id, **dados), hoje, None)
        return repositorios.plano.incluir_meta(meta)


def atualizar_meta(abrir: AbrirRepositorios, meta_id: int, dados: dict, hoje: date) -> Meta:
    with abrir() as repositorios:
        atual = repositorios.plano.obter_meta(meta_id)
        if atual is None:
            raise NaoEncontrado("nao_encontrado", "Essa meta não existe.")
        meta = _validar_meta(replace(atual, **dados), hoje, atual)
        repositorios.plano.alterar_meta(meta)
        _manter_entrevista(repositorios.plano, atual, meta)
        return meta


def ler_data(texto: str, campo: str) -> date:
    """Aceita só `AAAA-MM-DD`. `fromisoformat` sozinho aceitaria outras formas ISO."""
    try:
        data = date.fromisoformat(texto)
    except ValueError:
        data = None
    if data is None or data.isoformat() != texto:
        raise ErroDeNegocio("data_invalida", "Informe uma data válida.", campo)
    return data


def _exigir_entrevista_concluida(plano: Plano) -> None:
    """Objetivos e metas extras só entram depois da entrevista (RN3)."""
    if proxima_pergunta(plano) is not None:
        raise Conflito(
            "pergunta_fora_de_ordem",
            "Conclua a entrevista antes de incluir outros objetivos e metas.",
        )


def _manter_entrevista(repositorio: RepositorioDoPlano, antes: Meta, depois: Meta) -> None:
    """Campo apagado na matriz vira lacuna, sem reabrir a entrevista (RN4).

    A entrevista só trata da primeira meta do primeiro objetivo (RN3).
    """
    plano = repositorio.ler()
    primeiro = plano.objetivos[0]
    if not primeiro.metas or primeiro.metas[0].id != depois.id:
        return
    apagados = set(lacunas(depois)) - set(lacunas(antes))
    if apagados:
        repositorio.salvar_textos(plano.missao, plano.visao, plano.perguntas_puladas | apagados)


def _validar_texto(valor: str, campo: str) -> str:
    valor = valor.strip()
    if not valor:
        raise ErroDeNegocio("texto_obrigatorio", "Preencha este campo.", campo)
    if len(valor) > 500:
        raise ErroDeNegocio("texto_longo", "Use até 500 caracteres.", campo)
    return valor


def _validar_meta(meta: Meta, hoje: date, anterior: Meta | None) -> Meta:
    descricao = _validar_texto(meta.descricao, "descricao")
    medida = _validar_opcional(meta.medida, "medida")
    responsavel = _validar_opcional(meta.responsavel, "responsavel")
    resultado = _validar_opcional(meta.resultado, "resultado")
    if meta.prazo and meta.prazo < hoje and (anterior is None or meta.prazo != anterior.prazo):
        raise ErroDeNegocio("data_passada", "O prazo deve ser hoje ou uma data futura.", "prazo")
    return replace(meta, descricao=descricao, medida=medida, responsavel=responsavel, resultado=resultado)


def _validar_opcional(valor: str | None, campo: str) -> str | None:
    if valor is None:
        return None
    valor = valor.strip()
    if len(valor) > 500:
        raise ErroDeNegocio("texto_longo", "Use até 500 caracteres.", campo)
    return valor or None
