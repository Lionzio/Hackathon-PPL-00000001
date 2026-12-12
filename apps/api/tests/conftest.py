"""Aplicação de teste: banco temporário e hoje fixo em 12/12/2026."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from planejamento.configuracao import Configuracao
from planejamento.principal import criar_app


class RelogioFixo:
    def hoje(self) -> date:
        return date(2026, 12, 12)


@pytest.fixture
def configuracao(tmp_path: Path) -> Configuracao:
    return replace(
        Configuracao(), banco=tmp_path / "teste.db", web=tmp_path / "sem-web"
    )


@pytest.fixture
def app(configuracao: Configuracao) -> FastAPI:
    return criar_app(configuracao, RelogioFixo())


@pytest.fixture
def cliente(app: FastAPI) -> TestClient:
    return TestClient(app)
