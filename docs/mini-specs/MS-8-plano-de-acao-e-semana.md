# MS-8. Plano de ação e tarefas da semana

**Tarefa:** BE-04, executada por IA e Dados, por cessão do Backend.
**Atende:** RF3 e RF4; histórias H3 e H4; RN9 a RN17 e RN22 da [especificação](../spec.md).

## Objetivo

A partir de um modelo e da data do evento, gerar as tarefas de um objetivo, mostrar o que fazer em cada semana e permitir concluir, reabrir ou reprogramar uma tarefa.

## Escopo

Três rotas e suas regras. Ficam fora: as telas (CA4.3 e o desenho dos grupos da CA3.4), mudanças no banco e a edição dos modelos.

## Interfaces

| Operação | Permissão | Sucesso | Falhas |
|---|---|---|---|
| `POST /objetivos/{id}/plano-de-acao` com `{"modelo_id", "data_evento"}` | `plano:editar` | 201 `Objetivo` com tarefas | 404 `nao_encontrado`; 409 `plano_ja_gerado`; 422 |
| `GET /semana?inicio=AAAA-MM-DD` | `plano:ler` | 200 `Semana`; sem `inicio`, a semana atual | 422 |
| `PATCH /tarefas/{id}` com `{"situacao"}`, `{"prazo"}` ou ambos | `tarefas:editar` | 200 `Tarefa` | 404 `nao_encontrado`; 422 |

Códigos 422:

| Código | Quando |
|---|---|
| `data_invalida` | Data fora do formato `AAAA-MM-DD`, inexistente, nula ou sem semana completa no calendário |
| `data_passada` | Data do evento ou nova data da tarefa anterior a hoje |
| `valor_invalido` | Modelo inexistente, situação desconhecida ou nula, campo a mais ou `PATCH` sem nenhum campo |

Sem sessão, 401; sem permissão, 403.

Funções puras, com hoje como parâmetro:

- `planejar_tarefas(objetivo_id, modelo, data_evento, hoje) -> list[Tarefa]`
- `atualizar_tarefa(tarefa, hoje, situacao=None, prazo=None) -> Tarefa`
- `agrupar_semana(tarefas, hoje, inicio) -> Semana`. O assistente também vai usá-la.

## Regras

1. O evento é hoje ou no futuro (RN9). Prazo = evento − 7 dias × `semanas_antes` (RN10). Prazo anterior a hoje vira `null`; igual a hoje vale (RN11).
2. As tarefas são gravadas por data, com as sem data no início. Assim, a ordem não depende da ordem das etapas no arquivo do modelo (CA3.4).
3. O objetivo fica reservado durante a geração. Se já tiver tarefas, a resposta é 409 e nada muda (RN12). A ordem das conferências é objetivo, plano existente, modelo e data.
4. A semana começa na segunda-feira igual ou anterior a `inicio` (RN13). Cada tarefa entra no primeiro grupo que servir: `reprogramar`, `atrasadas`, `da_semana` (RN14). Os dois primeiros aparecem em qualquer semana (RN15) e reúnem as tarefas de todos os objetivos. A ordem é por data e, no empate, por `id`.
5. Concluir grava `concluida_em` com hoje; reabrir apaga. Concluir de novo mantém a primeira data. Tarefa sem data pode ser concluída e continua sem data (RN17).
6. A nova data não pode ser anterior a hoje, mesmo que seja igual à já salva: a RN17 não traz a exceção que a RN7 dá às metas. Para só concluir uma tarefa atrasada, envie apenas `situacao`.
7. Nova data e situação no mesmo pedido são gravadas juntas ou, se algo for recusado, nenhuma delas (RN22).

## Dependências

BE-03 (objetivos e o formato `Objetivo`), BE-02 (sessão e permissões), DAD-03 (catálogo) e os repositórios do plano, que já existem e não mudam.

## Arquivos e contratos compartilhados

| Arquivo em `Backend/` | Mudança |
|---|---|
| `src/planejamento/dominio/plano_de_acao.py` | Novo: prazos e atualização da tarefa |
| `src/planejamento/dominio/semana.py` | Novo: grupos da semana |
| `src/planejamento/aplicacao/plano_de_acao.py` | Novo: casos de uso |
| `src/planejamento/rotas/plano_de_acao.py` | Novo: rotas |
| `src/planejamento/principal.py` | Uma importação e um `include_router`; a BE-05 faz o mesmo |
| `tests/test_plano_de_acao.py` | Novo |

Só por importação: `ObjetivoMatriz`, `TarefaMatriz` e `_objetivo`, de `rotas/plano.py`, e os formatos de `rotas/contrato.py`. O contrato da API e o banco não mudam.

## Critérios e testes

Hoje é 12/12/2026 em todos os testes, salvo quando indicado.

| ID | Teste |
|---|---|
| CA3.1 | A tabela inteira do exemplo de referência: prazo e grupo das seis tarefas, pela API |
| CA3.2 | Etapa de 05/12/2026 fica sem data; etapa de 12/12/2026, igual a hoje, mantém a data |
| CA3.3 | Evento em 11/12/2026 e segunda geração são recusados, e o plano fica igual |
| CA3.4 | Tarefas em ordem de data, com as sem data no início, mesmo com etapas fora de ordem; cada semana consultada traz as suas |
| CA4.1 | "Convidar" só em `da_semana` e "Confirmar local" só em `reprogramar` |
| CA4.2 | Após concluir, o avanço em `GET /plano` passa de 0 de 6 para 1 de 6 |
| CA4.4 | Com nova data, a tarefa sai de `reprogramar` e aparece na semana dessa data |

Além deles: precedência dos grupos (RN14), ajuste para segunda-feira (RN13), `concluida_em` (RN17), 404, 422 de cada código, 401 sem sessão, e Consulta, que lê a semana, mas não gera plano nem altera tarefa. Os testes pela API usam login real e PostgreSQL em esquema temporário.

## Cuidado para a tela

`GET /plano` devolve as tarefas na ordem de inclusão, que é a de data logo após a geração. Depois de uma tarefa receber nova data, a tela precisa ordenar e agrupar por semana.
