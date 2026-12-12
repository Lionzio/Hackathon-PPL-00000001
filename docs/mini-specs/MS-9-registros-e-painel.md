# MS-9. Registros e painel

**Situação:** em revisão desde 12/12/2026. **Tarefa:** BE-05, cedida pelo Backend a IA e Dados.
**Atende:** CA5.1, CA5.2, CA5.3, CA10.1 e CA10.2 (no que toca ao painel), V13, RN1, RN2, RN18 a RN20 e RN24 da [especificação](../spec.md).

## Objetivo

Reunir, em uma só leitura, o avanço dos objetivos, as metas, as atas e os relatórios de atendimento (H5), sem mostrar o conteúdo dos registros ao papel Consulta (H10).

## Escopo

`POST /registros` e `GET /painel`. Ficam fora: a tela, o filtro por tipo e o aviso da RN21 (FE-05), alterar ou excluir registros, a busca do assistente (IA-02) e mudanças em repositórios ou no banco.

## Interfaces

| Rota | Permissão | Sucesso | Erros |
|---|---|---|---|
| `POST /registros` | `registros:criar` | 201 `Registro` | 401, 403, 422 |
| `GET /painel` | `plano:ler` | 200 `Painel` | 401, 403 |

Entrada: `{"tipo": "ata", "data", "texto"}` ou `{"tipo": "atendimento", "data", "atividade", "total"}`. `Registro` é um item de `registros`, com `id` e só os campos do seu tipo. Cada objetivo do painel tem o mesmo formato do `Plano`, inclusive `tarefas`.

## Regras

Os campos são conferidos na ordem da tabela, e a resposta traz o primeiro erro, com `campo`.

| Campo | Recusado quando | Código |
|---|---|---|
| `tipo` | Falta ou não é `ata` nem `atendimento` | `valor_invalido` |
| Outro campo | Não pertence ao tipo, como `total` em uma ata | `valor_invalido` |
| `data` | Falta ou não é uma data real no formato AAAA-MM-DD | `data_invalida` |
| `data` | É posterior a hoje, pelo relógio da API (RN18) | `data_futura` |
| `texto`, `atividade` | Falta, ou fica vazio sem os espaços das pontas (RN1) | `texto_obrigatorio` |
| `texto`, `atividade` | Passa de 5.000 ou de 500 caracteres, sem os espaços das pontas (RN2) | `texto_longo` |
| `texto`, `atividade` | Não é texto, ou tem caractere que o banco não guarda | `valor_invalido` |
| `total` | Falta, não é inteiro, é negativo ou passa de 2.147.483.647, o limite da coluna (RN19) | `total_invalido` |

- `12.0`, `"12"` e `true` não são inteiros para esta regra. Nada é convertido.
- Pedido recusado não grava nada, e o total geral não muda (CA5.2).
- O painel lista os registros na ordem da RN20 e soma todos os relatórios de atendimento.
- Sem `registros:ler`, a API devolve `registros` vazio e mantém o total (V13). O descarte ocorre no caso de uso, antes de a resposta ser montada.

## Arquivos e contratos compartilhados

| Arquivo em `Backend/` | Conteúdo |
|---|---|
| `dominio/registro.py` | `criar_ata`, `criar_atendimento` e `total_de_atendimentos`: funções puras, com hoje como parâmetro |
| `aplicacao/painel.py` | `registrar` e `ler_painel` |
| `rotas/painel.py` | Entradas próprias e as duas rotas |
| `principal.py` | Só a importação e um `include_router`, depois do de `plano` |
| `tests/test_painel.py` | Testes desta mini-spec |

As entradas aceitam qualquer valor e deixam a recusa para o domínio. Com os modelos de `rotas/contrato.py`, o Pydantic converteria `12.0` em 12 e todo erro sairia como `valor_invalido`. O OpenAPI continua a mostrar os tipos certos.

Usados sem mudança: `ObjetivoMatriz` e `_objetivo`, de `rotas/plano.py`; `AtaResposta` e `AtendimentoResposta`, de `rotas/contrato.py`; `exigir`, de `rotas/sessao.py`; e as portas.

## Dependências

BE-02 (sessão e permissões), BE-03 (formato dos objetivos) e DAD-03 (repositório de registros). FE-05 e IA-02 esperam esta entrega.

## Critérios e testes

| ID | Critério | Atende |
|---|---|---|
| MS9.1 | A ata registrada aparece no painel, com o `tipo` que a tela usa para filtrar | CA5.1 |
| MS9.2 | Total −1, 1,5, `12.0`, `"dez"`, `"12"`, `true`, ausente ou acima do limite recebe 422 `total_invalido`, e o total geral não muda | CA5.2, RN19 |
| MS9.3 | Relatórios de 18 e 12 mostram o total 30, as metas com situação e o avanço de cada objetivo | CA5.3 |
| MS9.4 | Consulta vê objetivos e total, com `registros` vazio; o JSON bruto não tem texto de ata nem atividade | CA10.1, V13 |
| MS9.5 | Consulta recebe 403 ao registrar, mesmo com entrada inválida, e nada muda; Gestão e Administração registram e leem | CA10.2, RN24 |
| MS9.6 | Data de amanhã é `data_futura`; a de hoje passa; data inexistente ou em outro formato é `data_invalida` | RN18 |
| MS9.7 | Textos: espaços das pontas saem; vazio e acima do limite são recusados; no limite, passam | RN1, RN2 |
| MS9.8 | Do mais recente ao mais antigo; na mesma data, o último incluído vem primeiro | RN20 |
| MS9.9 | Sem sessão, as duas rotas respondem 401 | CA10.3 |

Os testes das rotas usam a aplicação completa, com login e PostgreSQL em esquema temporário.
