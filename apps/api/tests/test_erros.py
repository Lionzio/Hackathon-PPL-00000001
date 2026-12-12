import pytest

from planejamento.dominio.erros import Conflito, ErroDeNegocio, NaoEncontrado


@pytest.mark.parametrize(
    ("erro", "status"),
    [
        (ErroDeNegocio("texto_obrigatorio", "Escreva uma resposta.", "resposta"), 422),
        (NaoEncontrado("nao_encontrado", "Item não encontrado."), 404),
        (Conflito("plano_ja_gerado", "Este objetivo já tem um plano."), 409),
    ],
)
def test_erro_de_negocio_usa_o_formato_unico(app, cliente, erro, status):
    @app.get("/teste-erro")
    def falhar():
        raise erro

    resposta = cliente.get("/teste-erro")

    assert resposta.status_code == status
    assert resposta.json() == {
        "codigo": erro.codigo,
        "mensagem": erro.mensagem,
        "campo": erro.campo,
    }


def test_erro_de_validacao_usa_o_formato_unico(app, cliente):
    @app.get("/teste-validacao")
    def validar(total: int):
        return total

    resposta = cliente.get("/teste-validacao", params={"total": "abc"})

    assert resposta.status_code == 422
    assert resposta.json()["codigo"] == "valor_invalido"
    assert resposta.json()["campo"] == "total"
