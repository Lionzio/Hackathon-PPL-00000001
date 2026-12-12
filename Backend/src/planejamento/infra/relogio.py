"""Relógio do computador em que a API é executada."""

from datetime import date, datetime


class RelogioDoSistema:
    def hoje(self) -> date:
        return date.today()

    def agora(self) -> datetime:
        return datetime.now().astimezone()
