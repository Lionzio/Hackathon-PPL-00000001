"""Carrega o cenário fictício da demonstração. Apaga os dados locais."""

import json
from pathlib import Path

from planejamento.configuracao import ler_configuracao
from planejamento.infra.banco import abrir, preparar


def semear(banco: str, cenario: Path) -> None:
    dados = json.loads(cenario.read_text(encoding="utf-8"))
    preparar(banco)
    with abrir(banco) as conexao:
        conexao.execute(
            "TRUNCATE interacoes_ia, auditoria, sessoes, usuarios,"
            " registros, tarefas, metas, objetivos RESTART IDENTITY"
        )
        conexao.execute(
            "UPDATE plano SET missao = %s, visao = %s, perguntas_puladas = '{}'",
            (dados["missao"], dados["visao"]),
        )
        objetivo = conexao.execute(
            "INSERT INTO objetivos (titulo) VALUES (%s) RETURNING id",
            (dados["objetivo"],),
        ).fetchone()
        conexao.execute(
            "INSERT INTO metas (objetivo_id, descricao, medida) VALUES (%s, %s, %s)",
            (objetivo["id"], dados["meta"]["descricao"], dados["meta"]["medida"]),
        )
        conexao.cursor().executemany(
            "INSERT INTO registros (tipo, data, texto, atividade, total)"
            " VALUES (%(tipo)s, %(data)s, %(texto)s, %(atividade)s, %(total)s)",
            [
                {"texto": None, "atividade": None, "total": None, **registro}
                for registro in dados["registros"]
            ],
        )


if __name__ == "__main__":
    configuracao = ler_configuracao()
    semear(configuracao.banco, configuracao.cenario)
    print("Cenário fictício carregado.")
