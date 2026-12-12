"""Erros de negócio, com código estável e mensagem em linguagem simples."""


class ErroDeNegocio(Exception):
    """Pedido recusado por uma regra. A camada HTTP responde 422."""

    def __init__(self, codigo: str, mensagem: str, campo: str | None = None) -> None:
        super().__init__(mensagem)
        self.codigo = codigo
        self.mensagem = mensagem
        self.campo = campo


class NaoEncontrado(ErroDeNegocio):
    """O item pedido não existe. A camada HTTP responde 404."""


class Conflito(ErroDeNegocio):
    """O pedido não cabe na situação atual. A camada HTTP responde 409."""
