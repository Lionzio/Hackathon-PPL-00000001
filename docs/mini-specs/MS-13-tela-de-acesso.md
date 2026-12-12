# MS-13. Tela de acesso

**Tarefa:** FE-06, executada por IA e Dados, em apoio ao Frontend.
**Atende:** RF11; história H11; RN24 a RN29 da [especificação](../spec.md).

## Objetivo

Permitir que a Administração veja as contas, crie uma conta, troque o papel, redefina a senha, desative e reative.

## Escopo

Só a tela `Acesso`. Ficam fora: a tela de auditoria, o login, o item no menu conforme o papel (FE-01) e qualquer mudança na API (BE-06).

**Papel de acesso:** Administração (`usuarios:gerir`). Quem decide é a API; a tela só mostra a resposta dela.

## Fluxo principal

1. A tela busca as contas e mostra usuário, papel e "Ativa" ou "Desativada".
2. Em "Nova conta", a pessoa informa usuário, senha e papel. O efeito de cada papel aparece junto à escolha. Consulta, o papel com menos permissões, vem marcado.
3. Em cada conta, "Trocar papel", "Redefinir senha" e "Desativar" abrem um quadro na própria página, com "Cancelar". "Reativar" age direto.
4. Desativar só chama a API após a confirmação, que avisa que as sessões abertas serão encerradas.
5. A lista muda só com a conta devolvida pela API.

## Contrato consumido

| Operação | Sucesso | Falhas tratadas |
|---|---|---|
| `GET /usuarios` | 200, lista de `Conta` | 403 `sem_permissao` |
| `POST /usuarios` com `{"usuario", "senha", "papel"}` | 201 `Conta` | 409 `usuario_existente`; 422 com `campo` |
| `PATCH /usuarios/{id}` com `{"papel"}`, `{"ativo"}` ou `{"senha"}` | 200 `Conta` | 404; 409 `ultima_administracao`; 422 com `campo` |

`Conta`: `{"id", "usuario", "papel", "ativo"}`. Erro: `{"codigo", "mensagem", "campo"}`.

## Estados da interface

| Estado | O que aparece |
|---|---|
| Carregando | "Carregando…" |
| Falha ao buscar, inclusive 403 | Mensagem da API e "Tentar de novo", sem lista nem formulário |
| Enviando | Botões do formulário ou da conta desativados |
| Erro em um campo | Mensagem junto ao campo. O usuário digitado permanece e a senha é limpa |
| Ação recusada | Mensagem da API junto à conta, que continua como estava |
| 403 durante uma ação | A tela busca a lista de novo e mostra a recusa |
| Sucesso | Frase anunciada ao leitor de tela, como "Conta gestao.demo desativada." |

A tela confere só usuário preenchido e senha de 10 a 128 caracteres. A regra da última Administração fica na API e não é antecipada.

**Acessibilidade:** todo campo tem rótulo. Ao abrir um quadro, o foco vai para ele; ao cancelar ou concluir, volta ao botão que o abriu. O layout atende 360 px.

## Critérios de aceite

| ID | Onde é atendido |
|---|---|
| CA11.1 | Tela: cria a conta com o papel escolhido. API: aplica as permissões |
| CA11.2 | Tela: a lista mostra o novo papel. API: grava na auditoria |
| CA11.3 | Tela: confirma e pede a desativação. API: encerra a sessão |
| CA11.4 | API: recusa. Tela: mostra a mensagem e mantém a conta |
| CA11.5 | API: 403. Tela: mostra a recusa, sem lista nem formulário. FE-01: esconde o item do menu |

## Dependências

BE-06 (rotas de contas), FE-01 (sessão e menu) e os componentes `Aviso`, `Botao` e `Campo`. Sem pacotes novos.

## Testes

Em `Frontend/src/telas/Acesso.test.tsx`, com `fetch` falso: lista; criar conta; usuário repetido; senha curta; trocar papel; recusa ao rebaixar a última Administração; desativar só após confirmar; cancelar sem chamar a API, com o foco de volta; reativar; redefinir senha; 403 ao abrir e durante uma ação. Eles não substituem o teste com a API real, previsto na integração.
