"""Casos de uso da entrevista e da matriz de metas."""

from dataclasses import replace
from datetime import date

from planejamento.aplicacao.portas import AbrirRepositorios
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
            raise ErroDeNegocio("texto_muito_longo", "Use até 500 caracteres.", "resposta")
    elif pergunta not in PERGUNTAS_PULAVEIS:
        raise ErroDeNegocio("pergunta_nao_pulavel", "Essa pergunta precisa ser respondida.", "resposta")

    with abrir() as repositorios:
        plano = repositorios.plano.ler()
        atual = proxima_pergunta(plano)
        respondidas = {"missao": plano.missao, "visao": plano.visao}
        objetivo = plano.objetivos[0] if plano.objetivos else None
        respondidas["objetivo"] = objetivo.titulo if objetivo else None
        meta = objetivo.metas[0] if objetivo and objetivo.metas else None
        respondidas.update({
            "meta": meta.descricao if meta else None,
            "medida": meta.medida if meta else None,
            "prazo": meta.prazo if meta else None,
            "responsavel": meta.responsavel if meta else None,
        })
        if atual is not None and PERGUNTAS.index(pergunta) > PERGUNTAS.index(atual):
            raise Conflito("pergunta_fora_de_ordem", "Responda primeiro à pergunta atual.", "pergunta")
        if pergunta == "prazo" and resposta is not None:
            try:
                prazo = date.fromisoformat(resposta)
            except ValueError:
                raise ErroDeNegocio("prazo_invalido", "Informe uma data válida no formato AAAA-MM-DD.", "resposta") from None
            prazo_atual = respondidas["prazo"]
            if prazo < hoje and prazo != prazo_atual:
                raise ErroDeNegocio("prazo_no_passado", "O prazo deve ser hoje ou uma data futura.", "resposta")
            resposta = prazo.isoformat()

        missao, visao = plano.missao, plano.visao
        puladas = set(plano.perguntas_puladas)
        if resposta is None:
            puladas.add(pergunta)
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
                if not objetivo:
                    raise ErroDeNegocio("entrevista_incompleta", "Responda ao objetivo primeiro.")
                if meta:
                    repositorios.plano.alterar_meta(replace(meta, descricao=resposta))
                else:
                    repositorios.plano.incluir_meta(Meta(objetivo.id, resposta))
            elif pergunta in {"medida", "prazo", "responsavel"}:
                if not objetivo or not meta:
                    raise ErroDeNegocio("entrevista_incompleta", "Responda à meta primeiro.")
                repositorios.plano.alterar_meta(replace(meta, **{pergunta: date.fromisoformat(resposta) if pergunta == "prazo" else resposta}))
        repositorios.plano.salvar_textos(missao, visao, puladas)
        return repositorios.plano.ler()


def incluir_objetivo(abrir: AbrirRepositorios, titulo: str) -> Objetivo:
    titulo = titulo.strip()
    _validar_texto(titulo, "titulo")
    with abrir() as repositorios:
        return repositorios.plano.incluir_objetivo(titulo)


def incluir_meta(abrir: AbrirRepositorios, objetivo_id: int, dados: dict, hoje: date) -> Meta:
    with abrir() as repositorios:
        objetivo = repositorios.plano.obter_objetivo(objetivo_id)
        if objetivo is None:
            raise NaoEncontrado("objetivo_inexistente", "Esse objetivo não existe.", "objetivo_id")
        meta = _validar_meta(Meta(objetivo_id, **dados), hoje, None)
        return repositorios.plano.incluir_meta(meta)


def atualizar_meta(abrir: AbrirRepositorios, meta_id: int, dados: dict, hoje: date) -> Meta:
    with abrir() as repositorios:
        atual = repositorios.plano.obter_meta(meta_id)
        if atual is None:
            raise NaoEncontrado("meta_inexistente", "Essa meta não existe.", "id")
        meta = _validar_meta(replace(atual, **dados), hoje, atual)
        repositorios.plano.alterar_meta(meta)
        return meta


def _validar_texto(valor: str, campo: str) -> str:
    valor = valor.strip()
    if not valor:
        raise ErroDeNegocio("texto_obrigatorio", "Preencha este campo.", campo)
    if len(valor) > 500:
        raise ErroDeNegocio("texto_muito_longo", "Use até 500 caracteres.", campo)
    return valor


def _validar_meta(meta: Meta, hoje: date, anterior: Meta | None) -> Meta:
    descricao = _validar_texto(meta.descricao, "descricao")
    medida = _validar_opcional(meta.medida, "medida")
    responsavel = _validar_opcional(meta.responsavel, "responsavel")
    resultado = _validar_opcional(meta.resultado, "resultado")
    if meta.prazo and meta.prazo < hoje and (anterior is None or meta.prazo != anterior.prazo):
        raise ErroDeNegocio("prazo_no_passado", "O prazo deve ser hoje ou uma data futura.", "prazo")
    return replace(meta, descricao=descricao, medida=medida, responsavel=responsavel, resultado=resultado)


def _validar_opcional(valor: str | None, campo: str) -> str | None:
    if valor is None:
        return None
    valor = valor.strip()
    if len(valor) > 500:
        raise ErroDeNegocio("texto_muito_longo", "Use até 500 caracteres.", campo)
    return valor or None
