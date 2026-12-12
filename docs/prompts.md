# Histórico de prompts

> **Em elaboração.** Novos registros entram ao longo do evento.

Os prompts são transcritos como foram enviados. Trechos entre colchetes, como `[pasta do hackathon]`, substituem caminhos locais e detalhes da conta, omitidos porque este repositório é público.

As mensagens de commit não trazem linhas de coautoria de IA. O uso de IA no projeto é registrado aqui.

## Ferramentas de IA utilizadas

| Ferramenta | Modelo | Uso |
|---|---|---|
| Claude Code | Claude Opus 5.5 | Repositório e estrutura mínima (P01), registro de prompts (P02), hook e configuração dos commits (P03), plano do MVP (P04), especificação (P05), base da API e da web (P06), divisão em sessões (P07) |

## Registro de prompts

### P01: criação do repositório e da estrutura mínima

- **Data:** 12/12/2026, commit às 9h40 (horário de Brasília)
- **Origem:** a equipe pediu a criação do repositório público em uma sessão separada. O texto abaixo foi redigido por outra sessão do Claude Code a partir desse pedido e enviado à sessão que executou a tarefa.

````text
Background (from the session that started this one):
Hoje, 12/12/2026, a equipe do usuário participa do Hackathon de Impacto Social: IA & Gestão de Projetos (edital em `[pasta do hackathon]\Edital_Hackathon_Impacto_Social_IA_GP_2026.docx_assinado_assinado.pdf`; para ler, use `pdftotext -layout -enc UTF-8`). A entrega é até as 15h. A equipe escolheu o Desafio 1 (planejamento estratégico e gestão de projetos) para a ONG Juntas Somos Mais Fortes, do Recife. A stack será monorrepositório com Python/FastAPI no backend e React/Vite/TypeScript no frontend. O usuário pediu, em palavras próprias, para criar o repositório na conta dele do GitHub, de forma pública, e que isso fosse feito em sessão separada. A sessão de origem está gerando o PDF de planejamento na pasta `Hackathon` ao mesmo tempo.

Regras do edital que importam aqui: item 6.1, todo código, configuração e script é gerado por IA; 6.3, o repositório precisa de `docs/spec.md`, `docs/prompts.md` e commits feitos durante o evento; 6.4, nada de código preparado antes; 7.1 e 7.2, repositório público, `docs/charter.md` de uma página, código sob MIT e documentos sob CC BY 4.0, e repositório "obrigatoriamente criado a partir do modelo oficial disponibilizado no Kit do Participante"; 5.3, só dados sintéticos.

O link do modelo oficial NÃO foi recebido. Uma busca no GitHub achou `nucleo-ia-gp/kit-hackathon` (público, marcado como template), mas não há confirmação de que seja o oficial deste edital, e ele diverge: usa Apache-2.0 em vez de MIT, põe `CHARTER.md` na raiz em vez de `docs/charter.md`, não tem `spec.md` nem `prompts.md` e fala em "Demo Day". O `gh` está autenticado como `Lionzio`, [permissões da conta omitidas].

Task:
Crie o repositório público do hackathon na conta `Lionzio` do GitHub e deixe um clone local pronto para a equipe.

1. Confirme que `gh` está logado como `Lionzio` e que não existe repositório com o nome `hackathon-juntas-somos-mais-fortes`. Se existir, não sobrescreva: pergunte ao usuário.
2. Procure na pasta `[pasta do hackathon]` se apareceu o link do modelo oficial. Se houver um link confirmado pelo usuário ou por material oficial, crie com `gh repo create ... --public --template <modelo>`. Se não houver, crie um repositório público comum, sem usar `nucleo-ia-gp/kit-hackathon` nem copiar arquivos dele.
3. Clone em `[pasta do hackathon]\hackathon-juntas-somos-mais-fortes`. Atenção: a pasta de usuário inteira é um repositório Git, então confirme com `git rev-parse --show-toplevel` que está dentro do clone antes de qualquer `git add`.
4. Sem modelo, faça um primeiro commit na `main` só com a estrutura mínima: `README.md` curto (propósito, desafio, situação "em construção", licenças, e aviso de que é protótipo de hackathon, não um canal oficial da ONG), `LICENSE` (MIT), `docs/LICENSE` (CC BY 4.0, texto curto com link oficial), `docs/spec.md`, `docs/prompts.md` e `docs/charter.md` com os títulos das seções e a marca "em elaboração", e `.gitignore` para Python, Node e `.env`. No charter, use as seções do item 7.1: problema, beneficiários, solução, premissas, riscos e próximos passos. Com modelo, preserve a estrutura dele e acrescente apenas o que faltar do item 7.2.
5. Envie e confira no GitHub que o repositório está público, que a branch padrão é `main` e que os arquivos estão lá.

Limites: não crie código de aplicação, não convide colaboradores, não publique o PDF nem outros arquivos da pasta `Hackathon`, não inclua nomes, e-mails, telefones, endereço da ONG, chaves ou dados reais. Mexa somente dentro da pasta do clone. Não afirme como pronto o que não existe.

Pronto quando: o repositório público estiver no ar e o clone local estiver limpo e sincronizado. No relatório final, informe a URL, o caminho do clone, se foi criado a partir do modelo oficial ou não e, se não foi, avise que o item 7.2 pode exigir recriá-lo quando o link aparecer.

[caminho da pasta local de notas entre sessões omitido]
````

### P02: registro do primeiro prompt

- **Data:** 12/12/2026
- **Origem:** pedido da equipe, na mesma sessão do P01.

```text
registre em docs/prompts.md o prompt que gerou esta estrutura
```

### P03: commits sem linhas de coautoria

- **Data:** 12/12/2026
- **Origem:** pergunta da equipe, seguida da aprovação da proposta feita pela IA: um hook para qualquer ferramenta, a configuração do Claude Code e a reescrita dos dois commits já publicados.

```text
Como retirar o "Lionzio and Claude" aplicado para qualquer colaborador e qualquer IA?
```

```text
Sim, pode fazer as duas partes
```

### P04: plano do MVP

- **Data:** 12/12/2026, antes da criação do repositório
- **Origem:** pedido da equipe, na sessão de planejamento. Os nomes dos integrantes foram trocados por marcas entre colchetes.

````text
PERSONA

Assuma o papel de um líder técnico e gerente de produto com 10 anos de experiência em planejar MVPs para equipes pequenas, estruturar aplicações web com Python e React e transformar requisitos de edital em entregas demonstráveis. Combine gerenciamento de produto e projeto, arquitetura de software, engenharia de IA, engenharia de contexto e Spec-Driven Development (SDD). Escreva em português brasileiro, com linguagem objetiva e decisões justificadas.

CONTEXTO

Recrie o PDF de análise e planejamento para o Desafio 1 aplicado à organização “Juntas somos mais fortes”. O documento será usado pela equipe para decidir o escopo do MVP, distribuir o trabalho e acompanhar a entrega do hackathon.

A equipe tem quatro integrantes:
- [integrante de negócios] atua em negócios e cuida de produto e projeto.
- O solicitante, [dev 2] e [dev 3] são responsáveis pelo desenvolvimento e pelos aspectos técnicos.

A stack deve ser baseada em Python, FastAPI, React, Vite, TypeScript, JavaScript, HTML e CSS.

Use o PDF anterior, quando disponível, para recuperar análises e decisões que ainda se apliquem. Use o edital, o enunciado oficial do Desafio 1 e os materiais fornecidos sobre a organização para fundamentar o conteúdo. Se o PDF anterior estiver indisponível e as fontes oficiais forem suficientes, recrie o documento a partir delas. Se faltar uma informação indispensável para identificar o objetivo do desafio ou suas exigências de entrega, reúna os pedidos de informação em uma única mensagem. Registre as demais lacunas como pendências com impacto explícito no plano.

TAREFA

1. Analise a aplicação do desafio à organização. Sintetize o problema, o público-alvo, o resultado esperado e os critérios do edital. Apresente os prós e contras relevantes para a decisão, considerando valor para o público, aderência à organização, disponibilidade de dados, esforço, dependências, riscos e manutenção. Para cada risco material, indique uma mitigação ou uma condição que afete a viabilidade.

2. Defina o MVP e seu design. Descreva a proposta de valor, a jornada principal, os fluxos e as telas necessários, incluindo estados de erro, vazio e carregamento quando aplicáveis. Priorize o que precisa estar pronto para a demonstração e indique o que fica para depois. Defina como a equipe verificará se o MVP atende ao desafio. Vincule métricas, metas e prazos às fontes disponíveis ou apresente-os como propostas a validar.

3. Projete a arquitetura e o monorrepositório. Use Python e FastAPI no backend, React e Vite no frontend e TypeScript como linguagem principal da aplicação web. Explicite o papel de HTML e CSS na interface e o de JavaScript na execução do frontend e nos pontos em que seu uso direto se justificar. Mostre a árvore das pastas essenciais conforme o edital, as responsabilidades dos módulos, o contrato entre frontend e backend e como rodar, testar e integrar a aplicação. Aplique Clean Code, Clean Architecture, SOLID, DRY, KISS, atomização e componentização às decisões concretas de separação de responsabilidades, reuso e manutenção. Justifique qualquer dependência adicional pelo requisito que ela atende.

4. Converta o escopo em especificações e backlog. Identifique e priorize os requisitos funcionais e não funcionais. Escreva histórias de usuário com critérios de aceite verificáveis e vincule cada história aos requisitos correspondentes. Aplique SDD para especificar o comportamento esperado, as interfaces e as falhas relevantes antes da implementação. Defina uma Definition of Done comum à equipe, com revisão, testes, integração e evidência de aceite.

5. Planeje a execução pelos quatro integrantes. Para cada sprint, informe objetivo, tarefas priorizadas, responsável principal, dependências, trabalho que pode correr em paralelo e entregável verificável. Atribua a [integrante de negócios] a priorização do backlog, a validação de produto, o acompanhamento do projeto e a preparação da demonstração. Distribua as tarefas técnicas entre o solicitante, [dev 2] e [dev 3]. Apresente a divisão como proposta se as especialidades individuais não tiverem sido informadas. Priorize a integração de um fluxo completo e use os prazos do edital. Se os prazos estiverem ausentes, planeje por ordem de dependência e sinalize que o calendário está pendente.

6. Delimite o uso de IA. Indique onde a IA pode apoiar o trabalho da equipe, de que contexto precisa e quais saídas exigem revisão humana. Se houver IA no produto, vincule-a a um requisito e especifique entradas, fontes de contexto, permissões, critérios de avaliação e comportamento em caso de falha. Justifique sua inclusão no MVP com base no desafio, no edital e no esforço disponível.

RESTRIÇÕES

- Mantenha o escopo no Desafio 1 e na organização indicada.
- Evite inventar características da organização, dados, prazos, critérios do edital ou competências individuais da equipe. Identifique fatos, decisões propostas e pendências.
- Cite o item, a seção ou a página do edital que fundamenta cada exigência relevante.
- Evite repetir o backlog no plano de sprints. Use os identificadores das histórias e dos requisitos para relacionar as seções.
- Mantenha o detalhamento técnico suficiente para a equipe começar a trabalhar. Evite implementar a solução ou incluir código de produção no PDF.

FORMATO DE SAÍDA

Gere e anexe um único PDF em português brasileiro, com texto pesquisável e cerca de 4 a 6 páginas. Organize o documento nesta ordem:

1. Análise do desafio na organização e quadro de prós, contras e riscos.
2. MVP, design e fluxo de demonstração.
3. Stack, arquitetura e árvore do monorrepositório.
4. Requisitos, histórias de usuário e critérios de aceite.
5. Sprints, responsáveis, dependências e Definition of Done.
6. Uso de IA e pendências que afetam o plano.

Use tabelas compactas para o backlog e as sprints. Antes de entregar, confira se cada requisito obrigatório tem uma entrega planejada, se cada tarefa tem um responsável e se o fluxo de demonstração pode ser verificado pelos critérios de aceite.
````

### P05: especificação

- **Data:** 12/12/2026, às 9h51
- **Origem:** a IA propôs escrever `docs/spec.md` com os requisitos, os critérios de aceite, o contrato da API, as perguntas da entrevista e as etapas dos três modelos. A equipe respondeu:

```text
Sim, pode escrever
```

### P06: base da API e da web

- **Data:** 12/12/2026, às 9h58
- **Origem:** a IA perguntou se criava a base da API e da web na `develop`. A equipe respondeu:

```text
Sim, crie a base
```

### P07: divisão do trabalho em sessões

- **Data:** 12/12/2026, às 10h00
- **Origem:** pedido da equipe, feito durante o P06. O nome do integrante foi trocado por uma marca entre colchetes.

```text
Crie múltiplas sessões em modelos e esforços condizentes para minhas atribuições. Uma das sessões tem que ser para estudar o projeto.

A dor a ser resolvida.

Cliente.

Impacto.

Rentabilidade.

E similares/correlatos que serão validados com [integrante de negócios].
```

## Resultados e evidências

### P01

- **Resultado:** commit `ac1fb79`, com `README.md`, `LICENSE`, `.gitignore`, `docs/LICENSE`, `docs/spec.md`, `docs/prompts.md` e `docs/charter.md`. Nenhum código de aplicação foi criado.
- **Conferido:** repositório público, branch padrão `main`, sete arquivos presentes no GitHub e clone local sincronizado. O `gitleaks` não encontrou segredos nos arquivos do commit.
- **Pendência:** o link do modelo oficial não foi encontrado nos materiais disponíveis, e o repositório foi criado sem ele. O item 7.2 do edital pode exigir recriá-lo.
- **Decisão posterior da equipe:** o kit do participante são as informações do guia e do edital, sem um repositório fixo a copiar. Este repositório segue a estrutura mínima do item 7.2.

### P02

- **Resultado:** commit `0207882`, com o registro P01 neste arquivo.

### P03

- **Resultado:** hook `.githooks/commit-msg`, configuração `.claude/settings.json` e instrução de ativação no `README.md`. Os dois primeiros commits foram reescritos sem a linha de coautoria, com autor, datas e arquivos preservados; só o código do commit citado no P01 mudou, de `4aac5e3` para `ac1fb79`.
- **Conferido:** em um repositório temporário, o hook retirou as linhas de Claude, Copilot, Cursor e de um coautor humano, manteve texto comum que cita essas expressões e o Git recusou uma mensagem que só tinha coautoria.
- **Limites:** o hook precisa ser ativado em cada clone e não atua em commits feitos pelo site do GitHub nem com `--no-verify`.

### P04

- **Resultado:** PDF de cinco páginas com análise, MVP, arquitetura, histórias e sprints, mantido fora deste repositório.
- **Conferido:** as 21 tarefas têm responsável, os requisitos obrigatórios têm tarefa e as cenas da demonstração apontam para critérios de aceite.

### P05

- **Resultado:** `docs/spec.md` com 22 regras de negócio, 23 critérios de aceite e o contrato da API. Ainda não há código.
- **Mudanças em relação ao plano:** uma única operação para responder à entrevista; perguntas que podem ser puladas (CA1.4); plano agrupado por semana (CA3.4); nova data para tarefas a reprogramar (CA4.4); atividade no relatório de atendimento.
- **Conferido por script:** exemplos JSON válidos, datas do exemplo de referência, sequência das regras e critérios citados no roteiro.
- **Pendência:** validação de produto das decisões V1 a V6.

### P06

- **Resultado:** `apps/api` com a rota de modelos, o formato único de erro, as tabelas do SQLite, a carga do cenário fictício e o cálculo de avanço; `apps/web` com a navegação entre as quatro telas, o cliente da API e os componentes de campo, botão e aviso. A tela Semana já lê os modelos da API; as outras três mostram "Em construção".
- **Conferido:** 11 testes da API e 4 da web passaram, e a web compilou. No navegador, a lista de modelos apareceu pelo servidor de desenvolvimento e pela versão compilada, sem erros no console no primeiro caso e sem rolagem lateral em 375 px de largura no segundo.
- **Limites:** nenhuma história H1 a H6 está completa. O TypeScript ficou na versão 5, exigida pelo `openapi-typescript`.

### P07

- **Resultado parcial:** o estudo de negócio começou em uma sessão própria e fica fora deste repositório até a validação. As sessões de código ainda não tinham começado quando este registro foi escrito.
