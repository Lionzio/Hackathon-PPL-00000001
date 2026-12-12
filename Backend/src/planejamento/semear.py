"""Carrega o cenário fictício e as contas da demonstração. Apaga os dados locais."""

import json
import sys
from pathlib import Path

from planejamento.aplicacao.senha import gerar_hash
from planejamento.configuracao import ler_configuracao
from planejamento.dominio.erros import ErroDeNegocio
from planejamento.infra.banco import abrir, preparar


def semear(banco: str, cenario: Path, senha_demo: str) -> None:
    """Recusa a senha inválida antes de abrir o banco, sem apagar nada."""
    dados = json.loads(cenario.read_text(encoding="utf-8"))
    contas = [
        {**conta, "senha_hash": gerar_hash(senha_demo)} for conta in dados["contas"]
    ]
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
        conexao.cursor().executemany(
            "INSERT INTO usuarios (usuario, senha_hash, papel)"
            " VALUES (%(usuario)s, %(senha_hash)s, %(papel)s)",
            contas,
        )


def executar() -> None:
    configuracao = ler_configuracao()
    if configuracao.senha_demo is None:
        sys.exit("Defina SENHA_DEMO em Backend/.env. Nada foi apagado. Veja o README.")
    try:
        semear(configuracao.banco, configuracao.cenario, configuracao.senha_demo)
    except ErroDeNegocio as erro:
        sys.exit(f"SENHA_DEMO recusada. {erro.mensagem} Nada foi apagado.")
    print("Cenário fictício e contas de demonstração carregados.")


if __name__ == "__main__":
    executar()
