"""Catálogo de modelos lido de arquivos JSON, que a organização pode ajustar."""

import json
from pathlib import Path

from planejamento.dominio.modelo import Etapa, Modelo


class CatalogoJson:
    def __init__(self, pasta: Path) -> None:
        self._pasta = pasta

    def listar(self) -> list[Modelo]:
        modelos = [self._ler(arquivo) for arquivo in self._pasta.glob("*.json")]
        return sorted(modelos, key=lambda modelo: modelo.nome)

    @staticmethod
    def _ler(arquivo: Path) -> Modelo:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        etapas = tuple(
            Etapa(titulo=etapa["titulo"], semanas_antes=etapa["semanas_antes"])
            for etapa in dados["etapas"]
        )
        return Modelo(id=dados["id"], nome=dados["nome"], etapas=etapas)
