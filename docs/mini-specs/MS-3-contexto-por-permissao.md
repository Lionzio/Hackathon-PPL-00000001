# MS-3. Contexto do assistente por permissão

**Situação:** aprovada em 12/12/2026. **Tarefa:** IA-02. **Depende de:** MS-1 (contrato de `IA/`), BE-02, BE-03 (lacunas das metas), BE-04 e BE-05.
**Base:** RN24, RN32, RNF8, CA8.1, CA8.2, CA8.3, CA8.6 e H8 da [especificação](../spec.md).

## Resultado

`Backend/src/planejamento/aplicacao/contexto.py` recebe pergunta, intenção e permissões e devolve os itens que podem ir ao provedor. Não calcula prazo, avanço nem total: usa os casos de uso das telas.

## Itens por intenção, em ordem de prioridade

| Intenção | Itens | Identificador |
|---|---|---|
| Semana | Tarefas atrasadas, da semana (a fazer antes das concluídas) e sem data. Se não houver, objetivos com a frase "Nenhuma tarefa nesta semana" | `tarefa:2`, `objetivo:1` |
| Lacunas | Metas incompletas, com as lacunas, e depois as completas | `meta:1` |
| Avanço | Objetivos, com concluídas sobre o total ou "sem plano de ação" | `objetivo:1` |
| Atendimentos | Total geral e, com `registros:ler`, os 3 últimos relatórios | `painel:0` (decisão 1), `registro:2` |
| Registros | Com `registros:ler`, até 3 registros com os termos. Pergunta sem termo útil, como "mostre as atas", traz os 3 mais recentes | `registro:1` |
| Ajuda | Nenhum: o texto é fixo, em `IA/` | Nenhum |
| Nenhuma | O que tiver algum termo: até 2 metas, 3 tarefas e, com `registros:ler`, 3 registros. Atende "Quando é a feira?" | `meta:1`, `tarefa:5`, `registro:1` |

Lista vazia significa "não encontrei". Datas no texto usam `12/12/2026`, para a validação da RN32 comparar com a resposta.

## Limites e corte

- No máximo 8 itens e 4.000 caracteres, somando identificador, título e texto. Título de até 120 caracteres e texto de até 800.
- Prazo, situação e lacunas vêm antes dos textos livres, para não serem cortados. Em ata longa, o trecho começa perto do primeiro termo encontrado. Todo corte termina com "…".
- Os itens entram na ordem da tabela. O primeiro que não couber encerra a lista (decisão 2).

## Permissão (CA8.6)

Sem `registros:ler`, a busca e a listagem de registros **não são chamadas**: nada é buscado para depois ser filtrado. O total geral é permitido pela RN24. As permissões vêm da mesma função usada pelas rotas (BE-02).

## Busca: `RepositorioDeRegistros.buscar(termos, limite=3)`

- `dominio/busca.py` extrai os termos da pergunta: minúsculas, sem acento, só letras e números, 3 caracteres ou mais, sem repetição e sem palavras comuns ("que", "não", "sobre") nem palavras do pedido ("ata", "registrado", "mostre").
- Procura no texto da ata e na atividade do relatório. Basta um dos termos. Ordem: mais termos encontrados e, no empate, a da RN20.
- **Plural e acentos.** Pergunta e registro passam pela mesma normalização antes do dicionário `portuguese`: sem acento; final `-oes` e `-aos` vira `-ao`; `-aes` vira `-ae`. Testado no PostgreSQL 17: "reunião", "reuniões" e "REUNIOES" chegam ao mesmo radical. Limite aceito: "pão" e "pães" não se encontram.
- **Texto livre.** Os termos seguem como parâmetro, e cada um passa por `plainto_tsquery`, que não interpreta operadores. Nenhum trecho da pergunta é concatenado ao SQL.
- A versão em memória usa a mesma extração e uma redução simples de plural. Não há extensão, índice nem mudança no esquema.

## Critérios e testes

| ID | Critério | Depende de |
|---|---|---|
| MS3.1 | "reuniões" encontra "Reunião de planejamento da feira."; "oficinas" encontra "Oficina"; a busca com e sem acento dá o mesmo resultado | Nada |
| MS3.2 | Registro com um só dos termos é encontrado; o que tem mais termos vem primeiro; termo ausente devolve vazio | Nada |
| MS3.3 | `feira' \| !(x) & :* --` não gera erro nem traz registro sem relação | Nada |
| MS3.4 | Com 9 itens, saem 8; com textos longos, nunca passa de 4.000 caracteres nem perde prazo e situação | MS-1 |
| MS3.5 | Para Consulta, um repositório que falha ao ser chamado não é chamado, em nenhuma intenção, e nenhum texto de ata ou relatório aparece | MS-1, BE-02 |
| MS3.6 | Semana traz as mesmas tarefas da tela (CA8.1); as lacunas são iguais às da matriz; avanço e total são iguais aos do painel | BE-03, BE-04, BE-05 |

MS3.1 a MS3.3 rodam em memória e no PostgreSQL e formam a primeira entrega, já concluída. O resto espera as dependências.

## Decisões da Coordenação (12/12/2026)

1. **Fonte do total geral.** Novo tipo de fonte `painel`, com `painel:0` e título "Total de atendimentos".
2. **Aviso de corte.** Fora do MVP. O corte em 8 itens e 4.000 caracteres continua, sem informar quantos ficaram fora.
3. **Dado pessoal dentro da ata.** O filtro dos itens do contexto fica no fluxo de `IA/` (IA-01), e não no Backend.
4. **Início.** `contexto.py` só começa depois da entrega de BE-02 a BE-05. **Revista às 14h13:** a coordenação pediu para começar com o login pronto. Desde a chegada da BE-03 e da BE-04, a semana e as lacunas vêm das mesmas funções das telas. O total vem de `somar_atendimentos`, que não lê o texto dos registros.
