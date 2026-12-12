"""Servidor HTTP local que finge ser o Groq ou o Gemini."""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest


class ServidorFalso:
    """Guarda as requisições recebidas e devolve a resposta combinada no teste."""

    def __init__(self) -> None:
        self.requisicoes: list[dict] = []
        self.status = 200
        self.corpo: dict | str = {}
        self.espera = 0.0
        """Segundos antes de responder."""
        self.aos_poucos = False
        """Envia um espaço por vez, sem nunca terminar."""
        self.encerrar = threading.Event()
        falso = self

        class Atendente(BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                tamanho = int(self.headers.get("Content-Length", 0))
                falso.requisicoes.append(
                    {
                        "rota": self.path,
                        "cabecalhos": {k.lower(): v for k, v in self.headers.items()},
                        "corpo": json.loads(self.rfile.read(tamanho) or b"{}"),
                    }
                )
                try:
                    falso._responder(self)
                except OSError:
                    pass  # O cliente desistiu antes do fim.

            def log_message(self, *_: object) -> None:
                pass

        self._http = ThreadingHTTPServer(("127.0.0.1", 0), Atendente)
        self._http.daemon_threads = True
        self.url = f"http://127.0.0.1:{self._http.server_port}"
        threading.Thread(target=self._http.serve_forever, args=(0.01,), daemon=True).start()

    def _responder(self, atendente: BaseHTTPRequestHandler) -> None:
        self.encerrar.wait(self.espera)
        corpo = self.corpo if isinstance(self.corpo, str) else json.dumps(self.corpo)
        dados = corpo.encode()
        atendente.send_response(self.status)
        atendente.send_header("Content-Type", "application/json")
        if not self.aos_poucos:
            atendente.send_header("Content-Length", str(len(dados)))
            atendente.end_headers()
            atendente.wfile.write(dados)
            return
        atendente.end_headers()
        while not self.encerrar.is_set():
            atendente.wfile.write(b" ")
            atendente.wfile.flush()
            time.sleep(0.05)

    def fechar(self) -> None:
        self.encerrar.set()
        self._http.shutdown()
        self._http.server_close()


@pytest.fixture
def servidor():
    falso = ServidorFalso()
    yield falso
    falso.fechar()
