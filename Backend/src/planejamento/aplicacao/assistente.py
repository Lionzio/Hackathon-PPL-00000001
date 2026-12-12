"""Casos de uso do assistente: perguntar, avaliar e medir."""

from collections.abc import Callable, Collection, Mapping
from dataclasses import dataclass
from decimal import Decimal

from assistente_ia.contrato import (
    LIMITE_DA_PERGUNTA,
    Atender,
    Atendimento,
    Consumo,
    IdentificarIntencao,
    Intencao,
    ItemDeContexto,
    Pedido,
)

from planejamento.aplicacao.portas import AbrirRepositorios, Relogio, Repositorios
from planejamento.dominio.conta import Papel
from planejamento.dominio.erros import ErroDeNegocio, NaoEncontrado
from planejamento.dominio.interacao import Interacao, Metricas, Preco

# Recebe os repositórios, a pergunta, a intenção e as permissões de quem perguntou.
# Devolve só o que essas permissões deixam ler (CA8.6).
MontarContexto = Callable[
    [Repositorios, str, Intencao, Collection[str]], tuple[ItemDeContexto, ...]
]


@dataclass(frozen=True)
class Fonte:
    tipo: str
    id: int
    titulo: str


@dataclass(frozen=True)
class Resposta:
    id: int
    """Identifica a interação, para a avaliação."""
    resposta: str
    fontes: tuple[Fonte, ...]
    origem: str


class Assistente:
    """Não confere permissão: a rota faz isso antes de chamar."""

    def __init__(
        self,
        abrir_repositorios: AbrirRepositorios,
        relogio: Relogio,
        identificar_intencao: IdentificarIntencao,
        montar_contexto: MontarContexto,
        atender: Atender,
        precos: Mapping[str, Preco],
    ) -> None:
        self._abrir_repositorios = abrir_repositorios
        self._relogio = relogio
        self._identificar_intencao = identificar_intencao
        self._montar_contexto = montar_contexto
        self._atender = atender
        self._precos = precos

    def perguntar(
        self, pergunta: str, sessao: str, papel: Papel, permissoes: Collection[str]
    ) -> Resposta:
        """Responde e registra só metadados. `sessao` é o hash do token."""
        pergunta = _conferir(pergunta)
        intencao = self._identificar_intencao(pergunta)
        with self._abrir_repositorios() as repositorios:
            contexto = self._montar_contexto(repositorios, pergunta, intencao, permissoes)

        # Fora da transação: a espera pelos provedores pode chegar a 16 segundos.
        atendimento = self._atender(Pedido(pergunta, intencao, contexto))

        with self._abrir_repositorios() as repositorios:
            interacao = repositorios.interacoes.incluir(
                self._registrar(atendimento, sessao, papel)
            )
        return Resposta(
            id=interacao.id,
            resposta=atendimento.resposta,
            fontes=_detalhar(atendimento.fontes, contexto),
            origem=atendimento.origem.value,
        )

    def avaliar(self, id: int, sessao: str, util: bool) -> None:
        """Só a sessão que perguntou avalia. O erro não revela se a interação existe."""
        with self._abrir_repositorios() as repositorios:
            if not repositorios.interacoes.avaliar(id, sessao, util):
                raise NaoEncontrado("nao_encontrado", "Essa resposta não foi encontrada.")

    def medir(self) -> Metricas:
        with self._abrir_repositorios() as repositorios:
            return repositorios.interacoes.medir()

    def _registrar(self, atendimento: Atendimento, sessao: str, papel: Papel) -> Interacao:
        consumos = atendimento.consumos
        custo = sum((self._custo(consumo) for consumo in consumos), Decimal(0))
        return Interacao(
            sessao=sessao,
            quando=self._relogio.agora(),
            papel=papel,
            origem=atendimento.origem.value,
            gatilhos=tuple(gatilho.value for gatilho in atendimento.gatilhos),
            latencia_ms=atendimento.latencia_ms,
            tokens_entrada=sum(consumo.tokens_entrada for consumo in consumos),
            tokens_saida=sum(consumo.tokens_saida for consumo in consumos),
            custo_usd=custo.quantize(Decimal("0.000001")),
            fontes=atendimento.fontes,
        )

    def _custo(self, consumo: Consumo) -> Decimal:
        # Modelo sem preço conta como zero. A configuração avisa ao iniciar.
        preco = self._precos.get(consumo.modelo)
        if preco is None:
            return Decimal(0)
        return preco.calcular(consumo.tokens_entrada, consumo.tokens_saida)


def _conferir(pergunta: str) -> str:
    pergunta = pergunta.strip()
    if not pergunta:
        raise ErroDeNegocio(
            "texto_obrigatorio", "Escreva uma pergunta para continuar.", "pergunta"
        )
    if len(pergunta) > LIMITE_DA_PERGUNTA:
        raise ErroDeNegocio(
            "texto_longo",
            f"Escreva uma pergunta de até {LIMITE_DA_PERGUNTA} caracteres.",
            "pergunta",
        )
    return pergunta


def _detalhar(
    fontes: tuple[str, ...], contexto: tuple[ItemDeContexto, ...]
) -> tuple[Fonte, ...]:
    itens = {item.id: item for item in contexto}
    return tuple(
        Fonte(itens[fonte].tipo.value, int(fonte.split(":")[1]), itens[fonte].titulo)
        for fonte in fontes
    )
