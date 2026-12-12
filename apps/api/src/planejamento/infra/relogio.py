"""Relógio do computador em que a API é executada."""

from datetime import date


class RelogioDoSistema:
    def hoje(self) -> date:
        return date.today()
