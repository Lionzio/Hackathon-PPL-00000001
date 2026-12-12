# MS-11. Tela Semana e geração do plano

**Tarefa:** FE-04, executada por IA e Dados em apoio ao Frontend.
**Atende:** RF3, RF4, RF6 e RNF5; histórias H3, H4 e H6; RN9 a RN17, RN22 e RN24 da [especificação](../spec.md). **Usa:** [MS-8](MS-8-plano-de-acao-e-semana.md), com as regras da API.

## Fluxo principal

1. A pessoa abre a Semana. Sem objetivo, a tela a orienta a responder à entrevista.
2. Em um objetivo sem tarefas, ela escolhe o modelo, vê as etapas, informa a data do evento e gera o plano.
3. A tela mostra os grupos "Para reprogramar", "Atrasadas" e "Nesta semana", nessa ordem, e o avanço de cada objetivo.
4. Ela conclui, reabre ou dá nova data a uma tarefa, e muda de semana.

## Acesso

| Papel | O que vê |
|---|---|
| Administração e Gestão (`tarefas:editar`) | Grupos, avanço, formulário e botões |
| Consulta (só `plano:ler`) | Grupos e avanço, sem formulário nem botões de alterar |

A tela esconde o que não se aplica, com as permissões de `GET /sessao`. Quem decide é a API.

## Contrato consumido

| Operação | Uso |
|---|---|
| `GET /sessao` | Permissões |
| `GET /plano` | Objetivos e avanço |
| `GET /modelos` | Modelos e etapas |
| `POST /objetivos/{id}/plano-de-acao` | Gerar. Falhas: 404, 409 `plano_ja_gerado`, 422 |
| `GET /semana?inicio=AAAA-MM-DD` | Grupos da semana |
| `PATCH /tarefas/{id}` | `situacao` ou `prazo`. Falhas: 404, 422 `data_passada` |

A web não calcula prazo nem grupo: usa os que a API devolve.

## Estados

| Estado | Comportamento |
|---|---|
| Carregando ou enviando | Texto "Carregando" ou botão desativado |
| Sem objetivo | Orienta a ir para a entrevista |
| Sem plano | Formulário, ou aviso para quem só consulta |
| Semana livre | Diz que não há tarefas |
| Falha ao alterar | A tarefa volta à situação anterior e aparece "Tentar de novo" |
| 403 ou 422 | Mensagem da API |

As datas aparecem em DD/MM/AAAA, sem mudar de dia por causa do fuso.

## Critérios e testes

| ID | Como a tela atende | Teste previsto |
|---|---|---|
| CA3.4 | Tarefas sem data em um grupo próprio, no início | Grupos com `fetch` falso |
| CA4.1 | Cada tarefa no grupo que a API devolve | Grupos com `fetch` falso |
| CA4.2 | O avanço é lido de novo após concluir | De 0 para 1 de 6 |
| CA4.3 | Volta à situação anterior, com "Tentar de novo" | Falha de rede ao concluir |
| CA4.4 | Nova data recarrega a semana | Com a API real |
| CA10.1 | Consulta lê, sem botões | Sessão de Consulta |

CA3.1 a CA3.3 são regras da API, testadas na BE-04. Teclado e largura de 360 px são conferidos no navegador, na FE-08.

## Dependências

BE-02, BE-03 e BE-04, já na `develop` local. A entrada pelo login e o menu por permissão são da FE-01. Sem ela, a API responde 401 à tela.
