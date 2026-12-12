"""Carrega o cenário fictício da demonstração. Apaga os dados locais."""

import json
from pathlib import Path

from planejamento.configuracao import ler_configuracao
from planejamento.infra.banco import abrir, preparar


def semear(banco: Path, cenario: Path) -> None:
    dados = json.loads(cenario.read_text(encoding="utf-8"))
    preparar(banco)
    with abrir(banco) as conexao:
        for tabela in ("registros", "tarefas", "metas", "objetivos"):
            conexao.execute(f"DELETE FROM {tabela}")
        conexao.execute(
            "UPDATE plano SET missao = ?, visao = ?, perguntas_puladas = '[]' WHERE id = 1",
            (dados["missao"], dados["visao"]),
        )
        conexao.execute(
            "INSERT INTO objetivos (id, titulo) VALUES (1, ?)", (dados["objetivo"],)
        )
        conexao.execute(
            "INSERT INTO metas (objetivo_id, descricao, medida) VALUES (1, ?, ?)",
            (dados["meta"]["descricao"], dados["meta"]["medida"]),
        )
        conexao.executemany(
            "INSERT INTO registros (tipo, data, texto, atividade, total)"
            " VALUES (:tipo, :data, :texto, :atividade, :total)",
            [
                {"texto": None, "atividade": None, "total": None, **registro}
                for registro in dados["registros"]
            ],
        )


if __name__ == "__main__":
    configuracao = ler_configuracao()
    semear(configuracao.banco, configuracao.cenario)
    print(f"Cenário fictício carregado em {configuracao.banco}")
