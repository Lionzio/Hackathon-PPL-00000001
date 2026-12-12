"""Casos de uso para administrar contas e consultar a auditoria."""

from dataclasses import replace

from planejamento.aplicacao import senha as senhas
from planejamento.aplicacao.portas import AbrirRepositorios
from planejamento.dominio.conta import Acao, Conta, EventoDeAuditoria, Papel
from planejamento.dominio.erros import Conflito, ErroDeNegocio, NaoEncontrado

# O mesmo limite da entrada: um nome maior criaria uma conta que não consegue entrar.
LIMITE_DO_USUARIO = 120


def listar_contas(abrir: AbrirRepositorios) -> list[Conta]:
    with abrir() as repos:
        return repos.contas.listar()


def criar_conta(
    abrir: AbrirRepositorios, relogio, autor: str, usuario: str, senha: str, papel: Papel
) -> Conta:
    usuario = _conferir_usuario(usuario)
    hash_senha = senhas.gerar_hash(senha)
    with abrir() as repos:
        conta = repos.contas.incluir(Conta(usuario, hash_senha, papel))
        repos.auditoria.incluir(
            EventoDeAuditoria(relogio.agora(), autor, Acao.CRIAR_CONTA, usuario, depois=papel.value)
        )
        return conta


def atualizar_conta(
    abrir: AbrirRepositorios,
    relogio,
    autor: str,
    id: int,
    papel: Papel | None = None,
    ativo: bool | None = None,
    senha: str | None = None,
) -> Conta:
    if papel is None and ativo is None and senha is None:
        raise ValueError("A atualização deve conter ao menos um campo.")

    with abrir() as repos:
        conta = repos.contas.obter(id)
        if conta is None:
            raise NaoEncontrado("nao_encontrado", "Essa conta não foi encontrada.")

        papel_novo = papel if papel is not None else conta.papel
        ativo_novo = ativo if ativo is not None else conta.ativo
        perde_ultima_admin = (
            conta.ativo
            and conta.papel is Papel.ADMINISTRACAO
            and (not ativo_novo or papel_novo is not Papel.ADMINISTRACAO)
        )
        if perde_ultima_admin and repos.contas.contar_administracoes_ativas() <= 1:
            raise Conflito(
                "ultima_administracao",
                "A última conta de Administração ativa não pode ser rebaixada nem desativada.",
            )

        agora = relogio.agora()
        eventos: list[EventoDeAuditoria] = []
        if papel is not None and papel != conta.papel:
            eventos.append(
                EventoDeAuditoria(agora, autor, Acao.TROCAR_PAPEL, conta.usuario,
                                  antes=conta.papel.value, depois=papel.value)
            )
        if ativo is not None and ativo != conta.ativo:
            acao = Acao.REATIVAR if ativo else Acao.DESATIVAR
            eventos.append(
                EventoDeAuditoria(agora, autor, acao, conta.usuario,
                                  antes="inativa" if ativo else "ativa",
                                  depois="ativa" if ativo else "inativa")
            )

        hash_senha = senhas.gerar_hash(senha) if senha is not None else conta.senha_hash
        if senha is not None:
            eventos.append(EventoDeAuditoria(agora, autor, Acao.REDEFINIR_SENHA, conta.usuario))

        atualizada = replace(
            conta,
            papel=papel_novo,
            ativo=ativo_novo,
            senha_hash=hash_senha,
            falhas=0 if senha is not None else conta.falhas,
            bloqueado_ate=None if senha is not None else conta.bloqueado_ate,
        )
        repos.contas.alterar(atualizada)
        if not ativo_novo or senha is not None:
            repos.sessoes.excluir_da_conta(conta.id)
        for evento in eventos:
            repos.auditoria.incluir(evento)
        return atualizada


def _conferir_usuario(usuario: str) -> str:
    usuario = usuario.strip()
    if not usuario:
        raise ErroDeNegocio("texto_obrigatorio", "Informe o nome de usuário.", "usuario")
    if len(usuario) > LIMITE_DO_USUARIO:
        raise ErroDeNegocio(
            "texto_longo", f"Use até {LIMITE_DO_USUARIO} caracteres.", "usuario"
        )
    if not usuario.isprintable():
        raise ErroDeNegocio("valor_invalido", "Use só letras, números e pontos.", "usuario")
    return usuario


def listar_auditoria(abrir: AbrirRepositorios) -> list[EventoDeAuditoria]:
    with abrir() as repos:
        return repos.auditoria.listar(limite=100)
