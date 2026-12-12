# MS-5. Rota, registro e métricas do assistente

**Situação:** aprovada em 12/12/2026, com as três decisões do fim. P1 a P5 programadas; P6 a P8 esperam as entregas indicadas. **Tarefa:** IA-04.
**Atende:** CA8.4, CA8.8, CA13.1, CA13.2 e RN33 da [especificação](../spec.md). **Usa:** [MS-1](MS-1-contrato-do-assistente.md), MS-3 (contexto) e MS-4 (regra e validação).

## Escopo

`POST /assistente`, `POST /assistente/{id}/avaliacao` e `GET /ia/metricas`, com gravação só de metadados e custo estimado. Ficam fora: login, permissões e linha de registro da requisição (backend), contexto (IA-02), tela e sugestão de redação (IA-05).

## Caminho de uma pergunta

1. A rota exige `assistente:usar`.
2. O caso de uso retira espaços das pontas e confere a pergunta: vazia é 422 `texto_obrigatorio`; acima de 500 caracteres, 422 `texto_longo`. O `campo` é `pergunta`.
3. Identifica a intenção e busca o contexto em uma transação, que **termina aqui**.
4. Chama `atender`, sem transação aberta: pode levar 16 segundos.
5. Grava a interação em outra transação e responde com o `id`, a resposta, as fontes e a origem. Os títulos das fontes vêm do contexto.

Se a gravação falhar, a API responde erro 500: sem registro, a CA13.1 não seria cumprida.

## Registro sem texto

Grava na tabela `interacoes_ia`, que já existe e não muda:

| Coluna | Valor |
|---|---|
| `sessao` | Hash da sessão. Fica `NULL` se a pessoa sair enquanto espera a resposta |
| `quando`, `papel` | Relógio da API e papel lido na requisição |
| `origem`, `gatilhos`, `latencia_ms` | Do `Atendimento`, com os gatilhos na ordem |
| `tokens_entrada`, `tokens_saida` | Soma dos consumos, inclusive de resposta reprovada |
| `custo_usd` | Estimativa, conforme a seção seguinte |
| `fontes` | Só identificadores, como `tarefa:2` |
| `util` | `NULL` até a avaliação |

O tipo `Interacao` não tem campo para pergunta, resposta nem nome de usuário. Assim, nenhum repositório consegue gravá-los.

## Custo

Custo = tokens de cada consumo × preço do modelo, por milhão de tokens, com `Decimal` e 6 casas. É uma **estimativa pelo preço do plano pago**: no plano gratuito, o gasto é zero.

| Modelo | Entrada (US$) | Saída (US$) | Fonte, em 12/12/2026 |
|---|---|---|---|
| `openai/gpt-oss-20b` | 0,17 | 0,36 | Página do modelo no console do Groq |
| `gemini-3.5-flash-lite` | 0,30 | 2,50 | Página de preços da API do Gemini; falta conferir na página |

A tabela fica em `configuracao.py`, com a data. Modelo fora dela conta como zero e gera um aviso no log quando a configuração é lida. Chamada sem resposta no limite (G2) não informa tokens, então o custo real pode ser um pouco maior.

## Avaliação só pela mesma sessão

Uma só operação altera `util` onde `id` **e** `sessao` conferem. Se nenhuma linha mudar, a resposta é 404 `nao_encontrado`, igual para interação inexistente, de outra sessão ou de sessão encerrada, sem revelar qual foi o caso. Avaliar de novo substitui a marca. `util` aceita só `true` ou `false`.

## Métricas

`GET /ia/metricas` exige `auditoria:ler` (só Administração) e segue o formato `Metricas`:

- `por_origem` traz sempre as três origens, mesmo com zero. `por_gatilho` traz só os que ocorreram e conta cada ocorrência: Groq e Gemini sem chave somam 2 em G1.
- `latencia_p95_ms` é o menor tempo que cobre 95% das interações, ou `null` se não houver nenhuma.

## Partes e dependências

**Pode ser programado sem o login**, após aprovação e junção das branches de IA-01, IA-02 (primeira entrega) e IA-03:

| Parte | Arquivo em `Backend/` |
|---|---|
| P1. Instalar o pacote: `uv add --editable ../IA` | `pyproject.toml`, `uv.lock` |
| P2. Chaves, modelos, limite e preços | `configuracao.py`, `.env.example` |
| P3. `Interacao`, `Metricas` e cálculo do custo | `dominio/interacao.py` |
| P4. `RepositorioDeInteracoes`: `incluir`, `avaliar(id, sessao, util) -> bool` e `medir` | `aplicacao/portas.py`, `infra/` (memória e PostgreSQL) |
| P5. Classe `Assistente`, com `perguntar`, `avaliar` e `medir`. Recebe `identificar_intencao`, `montar_contexto` e `atender` como funções | `aplicacao/assistente.py` |

P4 só acrescenta o campo `interacoes` a `Repositorios`; nada do que o backend já usa muda de nome. Em memória, excluir a sessão também desliga as interações dela, como faz o banco.

**Espera outra entrega:**

| Parte | Espera |
|---|---|
| P6. `rotas/assistente.py` e ligação em `principal.py` | Backend (BE-02): uma dependência que confira a permissão e entregue o hash da sessão, o papel e as permissões |
| P7. `montar_contexto` real | IA-02, que espera BE-02 a BE-05 |
| P8. Testes com login e com cada papel | Backend (BE-01 e BE-02), P6 e P7 |

`montar_contexto` recebe `(repositorios, pergunta, intencao, permissoes)` e devolve a tupla de itens. Até lá, P5 é testada com contexto e provedores falsos. Não será criada rota provisória sem login.

## Critérios e testes

| ID | Critério | Parte |
|---|---|---|
| MS5.1 | Após a pergunta, nenhuma coluna da linha gravada contém pergunta, resposta, título ou texto do contexto | P5, no PostgreSQL |
| MS5.2 | Resposta reprovada do Groq e aprovada do Gemini: tokens e custo somam os dois | P3, P5 |
| MS5.3 | Custo de 1.500 tokens de entrada e 300 de saída: US$ 0,000363 no Groq e US$ 0,001200 no Gemini; modelo desconhecido custa zero e avisa | P3 |
| MS5.4 | A mesma sessão avalia e troca a marca; outra sessão, sessão encerrada e id inexistente recebem 404 e nada muda | P4, P5 |
| MS5.5 | Sair durante a espera não impede a resposta: grava com `sessao` nula | P4 |
| MS5.6 | Não há transação aberta enquanto o provedor responde | P5 |
| MS5.7 | Pergunta vazia e com 501 caracteres recebem 422 e não geram registro; com 500, passa | P5 |
| MS5.8 | Métricas corretas sem interação e com 20 interações de origens e gatilhos conhecidos | P4 |
| MS5.9 | Pedido para apagar ou concluir algo deixa plano, tarefas e registros iguais (CA8.4) | P5 |
| MS5.10 | Sem sessão, 401; Consulta pergunta, mas não lê métricas (403); só Administração lê | P8 |
| MS5.11 | Sem chaves, `POST /assistente` responde com origem `sistema` | P8 |

Os testes do repositório rodam em memória e no PostgreSQL, em esquema temporário.

## Decisões aprovadas

1. O custo é estimado pelo preço do plano pago, e não zero, para projetar o gasto (KPI-05). A tela, se mostrar o valor, deve dizer "estimativa".
2. P1 a P5 começam antes da entrega do login. Elas só acrescentam partes a `portas.py`, `configuracao.py` e aos repositórios, que o restante do backend também usa; convém juntar cedo.
3. A dependência de acesso (P6) deve entregar o hash da sessão, além do papel e das permissões. Sem ele, a avaliação pela mesma sessão não funciona.
