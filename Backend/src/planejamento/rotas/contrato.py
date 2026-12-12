"""Modelos Pydantic publicados no OpenAPI para o contrato da API.

As rotas de produto serão ligadas aos casos de uso nas tarefas BE-02 em diante.
"""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, StrictBool


class ModeloEntrada(BaseModel):
    model_config = ConfigDict(extra="forbid")


class RespostaTexto(ModeloEntrada):
    resposta: str | None


class CriarObjetivo(ModeloEntrada):
    titulo: str


class MetaEntrada(ModeloEntrada):
    descricao: str
    medida: str | None = None
    prazo: date | None = None
    responsavel: str | None = None
    resultado: str | None = None


class CriarPlanoAcao(ModeloEntrada):
    modelo_id: str
    data_evento: date


class AtualizarTarefa(ModeloEntrada):
    situacao: Literal["a_fazer", "concluida"] | None = None
    prazo: date | None = None


class AtaEntrada(ModeloEntrada):
    tipo: Literal["ata"]
    data: date
    texto: str


class AtendimentoEntrada(ModeloEntrada):
    tipo: Literal["atendimento"]
    data: date
    atividade: str
    total: int


class AssistenteEntrada(ModeloEntrada):
    pergunta: str


class AvaliacaoEntrada(ModeloEntrada):
    util: StrictBool


class SessaoEntrada(ModeloEntrada):
    usuario: str
    senha: str


class UsuarioEntrada(ModeloEntrada):
    usuario: str
    senha: str
    papel: Literal["administracao", "gestao", "consulta"]


class UsuarioAtualizacao(ModeloEntrada):
    papel: Literal["administracao", "gestao", "consulta"] | None = None
    ativo: bool | None = None
    senha: str | None = None


class Avanco(BaseModel):
    concluidas: int
    total: int


class MetaResposta(MetaEntrada):
    id: int
    situacao: Literal["incompleta", "completa"]
    lacunas: list[str]


class TarefaResposta(BaseModel):
    id: int
    objetivo_id: int
    titulo: str
    prazo: date | None
    situacao: Literal["a_fazer", "concluida"]


class ObjetivoResposta(BaseModel):
    id: int
    titulo: str
    metas: list[MetaResposta]
    tarefas: list[TarefaResposta]
    avanco: Avanco


class PlanoResposta(BaseModel):
    missao: str | None
    visao: str | None
    objetivos: list[ObjetivoResposta]
    proxima_pergunta: str | None


class SemanaResposta(BaseModel):
    inicio: date
    fim: date
    da_semana: list[TarefaResposta]
    atrasadas: list[TarefaResposta]
    reprogramar: list[TarefaResposta]


class AtaResposta(BaseModel):
    id: int
    tipo: Literal["ata"]
    data: date
    texto: str


class AtendimentoResposta(BaseModel):
    id: int
    tipo: Literal["atendimento"]
    data: date
    atividade: str
    total: int


class PainelResposta(BaseModel):
    objetivos: list[ObjetivoResposta]
    registros: list[AtaResposta | AtendimentoResposta]
    total_atendimentos: int


class SessaoResposta(BaseModel):
    usuario: str
    papel: Literal["administracao", "gestao", "consulta"]
    permissoes: list[str]


class ContaResposta(BaseModel):
    id: int
    usuario: str
    papel: Literal["administracao", "gestao", "consulta"]
    ativo: bool


class FonteResposta(BaseModel):
    tipo: Literal["meta", "tarefa", "objetivo", "registro", "painel"]
    id: int
    titulo: str


class AssistenteResposta(BaseModel):
    id: int
    resposta: str
    fontes: list[FonteResposta]
    origem: Literal["groq", "gemini", "sistema"]


class EventoAuditoria(BaseModel):
    quando: datetime
    autor: str
    acao: Literal["criar_conta", "trocar_papel", "redefinir_senha", "desativar", "reativar"]
    alvo: str
    antes: str | None = None
    depois: str | None = None


class MetricasResposta(BaseModel):
    interacoes: int
    por_origem: dict[str, int]
    por_gatilho: dict[str, int]
    avaliadas: int
    uteis: int
    custo_total_usd: float
    latencia_p95_ms: int | None

