def test_lista_os_tres_modelos_da_especificacao(cliente):
    resposta = cliente.get("/api/modelos")

    assert resposta.status_code == 200
    assert {modelo["id"] for modelo in resposta.json()} == {
        "feira",
        "palestra",
        "campanha",
    }


def test_feira_tem_as_etapas_do_exemplo_de_referencia(cliente):
    modelos = {modelo["id"]: modelo for modelo in cliente.get("/api/modelos").json()}

    etapas = modelos["feira"]["etapas"]

    assert [etapa["semanas_antes"] for etapa in etapas] == [4, 3, 2, 1, 0, -1]
    assert etapas[1]["titulo"] == "Convidar expositores e voluntários"
