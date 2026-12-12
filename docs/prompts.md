# Histórico de prompts

> **Em elaboração.** Novos registros entram ao longo do evento.

Os prompts são transcritos como foram enviados. Trechos entre colchetes, como `[pasta do hackathon]`, substituem caminhos locais e detalhes da conta, omitidos porque este repositório é público.

As mensagens de commit não trazem linhas de coautoria de IA. O uso de IA no projeto é registrado aqui.

## Ferramentas de IA utilizadas

| Ferramenta | Modelo | Uso |
|---|---|---|
| Claude Code | Claude Opus 5.5 | Repositório e estrutura mínima (P01), registro de prompts (P02), hook e configuração dos commits (P03), plano do MVP (P04), especificação (P05), base da API e da web (P06), divisão em sessões (P07), blueprint do MVP e novo nome do repositório (P11), login, papéis e assistente na especificação (P12), PostgreSQL e tabelas (P13), repositórios (P14), reorganização das pastas (P15), Project Charter (P16) |
| Claude Code | Claude Sonnet 5.5 | Resultado alcançado da meta (P08), IA obrigatória (P09) e assistente com PostgreSQL (P10) na especificação |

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

### P08: resultado alcançado da meta

- **Data:** 12/12/2026, às 10h10
- **Origem:** o estudo de negócio apontou que o sistema mostrava tarefas feitas, mas não se a meta foi alcançada. A IA perguntou se incluía o campo "resultado alcançado" na meta. A equipe respondeu:

```text
Sim, inclua na spec
```

### P09: IA obrigatória no MVP

- **Data:** 12/12/2026
- **Origem:** pedido feito pela equipe em outra sessão do Claude Code, que o repassou à sessão do repositório. A outra sessão perguntou se avisava esta para tornar a IA obrigatória na especificação.

```text
A solução tem que conter IA, inclua modelos de llms gratuitos
```

```text
Sim, avise
```

Depois, na mesma sessão, a equipe definiu o tipo de modelo, e a correção também foi repassada:

```text
Usaremos uma chave de API gratuita, como Gemini e/ou Groq com esquema de fallback.
```

### P10: assistente com RAG e PostgreSQL

- **Data:** 12/12/2026, por volta das 11h40
- **Origem:** pedido feito pela equipe em outra sessão do Claude Code, que o repassou à sessão do repositório com uma proposta de desenho.

```text
Confira se a spec já usa Groq e Gemini. e inclua RAG, Langchain, Langgraph e Postgress para o chatbot com IA usar como banco de dados acessível.
```

### P11: blueprint do MVP

- **Data:** 12/12/2026, recebido por volta das 12h
- **Origem:** pedido da equipe. Os nomes dos integrantes foram trocados por marcas entre colchetes.

````text
PERSONA

Assuma o papel de um líder de produto e arquitetura de software com 10 anos de experiência em planejar MVPs para equipes pequenas, organizar monorrepositórios, aplicar Spec-Driven Development (SDD) e projetar integrações com LLMs. Escreva em português brasileiro para uma equipe que usará o documento para executar e validar o MVP. Explicite as decisões e as evidências necessárias para verificá-las.

CONTEXTO

O projeto é o MVP do Desafio 1 aplicado à organização “Juntas somos mais fortes”, com foco em apoiar o planejamento e o acompanhamento de metas em ONGs e OSCs. Trabalhe com a stack já definida de Python, FastAPI, React, Vite, TypeScript, JavaScript, HTML e CSS.

Use esta divisão de responsabilidades:
- Negócios, produto e projeto — [integrante de negócios].
- Frontend — [integrante de frontend].
- Backend — [integrante de backend].
- IA e Dados — [integrante de IA e Dados].

O MVP deve incluir login, um painel de administração de acesso com RBAC e um chatbot de apoio que siga esta ordem de atendimento — Groq, depois Gemini e, por fim, uma resposta determinística.

TAREFA

1. Consolide as fontes do projeto. Leia o edital, o enunciado do Desafio 1, os documentos relevantes da pasta e as decisões das sessões às quais você tiver acesso. Localize a pasta de estudos. Use o edital como referência para exigências obrigatórias e a instrução atual como referência para o escopo e a equipe. Cite arquivos, seções ou páginas que fundamentem decisões relevantes. Registre conflitos, lacunas e premissas. Quando uma lacuna afetar apenas parte do plano, explicite a condição e avance com as demais partes.

2. Renomeie o repositório local e remoto para “Hackathon PPL-00000001”. Antes de alterar, identifique a raiz do repositório, a pasta de destino e qual remoto corresponde ao projeto. Verifique se já existe um destino com o nome solicitado e preserve o histórico, as branches e as alterações de trabalho existentes. Use o nome literal na pasta local e no nome de exibição remoto, quando disponível. Se o provedor exigir um identificador sem espaços, use a variante válida mais próxima na URL e registre a diferença. Obtenha a URL canônica após a renomeação, atualize o remoto correspondente no Git local e verifique se ele aponta para o mesmo repositório. Se uma etapa estiver bloqueada por permissão, colisão ou limitação do provedor, prossiga com o blueprint e informe o estado exato da renomeação.

3. Defina produto, escopo e design. Identifique as personas a partir das fontes, descreva as jornadas prioritárias e delimite o MVP. Especifique fluxos, telas, componentes, estados de carregamento, vazio e erro, além de responsividade e acessibilidade. Liste os requisitos funcionais e não funcionais com identificador, prioridade e condição verificável. Vincule cada exigência aplicável do edital ao requisito e à evidência que demonstrará seu atendimento.

4. Especifique a arquitetura. Mostre a árvore do monorrepositório conforme o edital, as responsabilidades dos módulos, o fluxo entre frontend, API, armazenamento e chatbot e o mínimo necessário para rodar o sistema. Defina quais dados persistem, quem pode acessá-los e como os templates serão armazenados, selecionados, preenchidos e validados, caso façam parte do escopo. Aplique Clean Code, Clean Architecture, SOLID, DRY, KISS, atomização e componentização às fronteiras e decisões que a equipe precisa implementar. Para gestão de APIs, especifique contratos, validação, respostas de erro, compatibilidade e observabilidade na medida exigida pelo MVP.

5. Especifique login, autorização e painel. Defina o fluxo de autenticação, a sessão, os papéis, as permissões no backend e as operações que o painel permitirá. Apresente uma matriz de papéis por recurso e ação. Inclua critérios de aceite e testes para acesso permitido, acesso negado e alterações de permissões. Se o produto atender mais de uma organização na mesma instância, especifique o isolamento dos dados.

6. Especifique o chatbot e seus fallbacks. Defina onde ele participa da jornada, como o contexto será montado, quais dados podem ser enviados a cada provedor e como a resposta será validada. Descreva os gatilhos para passar de Groq a Gemini e de Gemini ao fluxo determinístico, incluindo timeout, indisponibilidade e falhas de validação pertinentes. Defina o conteúdo e os limites da resposta determinística, os pontos de supervisão humana e os registros necessários para medir qualidade, custo e falhas. Inclua testes para o fluxo normal, cada transição, a proteção de dados e o comportamento quando nenhuma resposta útil puder ser entregue.

7. Construa o roadmap, as sprints e o backlog por foco. Use os prazos do edital e a capacidade conhecida da equipe. Quando faltarem datas ou disponibilidade, identifique as estimativas como propostas e preserve a ordem de dependência. Para cada sprint, indique objetivo, responsáveis, dependências, trabalho em paralelo, entregável integrado e critério de saída.

   Cada história deve ter identificador, persona, objetivo, valor esperado, requisitos vinculados e critérios de aceite. Cada tarefa deve apontar para uma ou mais histórias. Requisitos de infraestrutura, integração, testes e observabilidade também precisam dessa ligação. Quando o vínculo for indireto, explicite qual história a tarefa viabiliza.

   Para cada tarefa, inclua identificador, foco, responsável, sprint, prioridade, dependências, especificação SDD, resultado esperado e forma de verificação. Acrescente um proto-prompt curto e editável para IA, específico para a tarefa, com contexto de entrada, objetivo, restrições e formato da resposta esperada. Inclua uma recomendação prática de implementação ou validação. Use os mesmos identificadores no roadmap, no backlog e no plano de testes.

8. Defina testes e Definition of Done. Relacione os critérios de aceite aos testes pertinentes, cobrindo o fluxo completo do MVP, integração, UX e acessibilidade, RBAC e fallbacks do chatbot. Especifique dados de teste, resultado esperado e evidência a registrar. Defina a Definition of Done comum à equipe, incluindo especificação atualizada, revisão, testes, integração e evidência de aceite, conforme o tipo de tarefa.

9. Defina KPIs e resultados esperados. Inclua satisfação no uso da IA, aderência do planejamento ao acompanhamento das metas, relevância das recomendações, custo por interação e taxa de exposição indevida de dados. Selecione indicadores adicionais de privacidade, segurança, rastreabilidade, observabilidade, supervisão humana e equidade quando houver uma forma viável de medi-los. Para cada KPI, informe método de cálculo, fonte, frequência, responsável e linha de base ou meta, quando fundamentadas. Especifique o denominador da taxa de exposição e como incidentes e testes controlados serão registrados.

   Para os resultados esperados, cubra melhoria da governança das ONGs e OSCs, execução de projetos e processos orientada a dados, aumento da produtividade administrativa e redução do tempo de elaboração do planejamento estratégico. Relacione cada resultado a um indicador, à situação de referência e ao método de comparação. Calcule ROI financeiro quando houver dados de custos e benefícios monetizáveis. Identifique separadamente o que é hipótese, projeção ou resultado observado.

10. Prepare o material de gestão para [integrante de negócios]. Use a matriz SWOT para transformar forças, fraquezas, oportunidades e ameaças em decisões de prioridade, ações de mitigação ou hipóteses a validar. Estruture a apresentação à banca e a retrospectiva com STAR — Situação, Tarefa, Ação e Resultado. Para entregas futuras, indique qual evidência permitirá preencher o resultado depois da execução.

RESTRIÇÕES

- Evite atribuir à organização dados, personas, processos, metas ou capacidades sem apoio nas fontes. Identifique propostas e premissas com impacto na execução.
- Mantenha o blueprint dentro do Desafio 1 e da capacidade da equipe. Amplie ou corrija o plano quando isso resolver uma lacuna, atender ao edital ou reduzir um risco concreto. Justifique as mudanças relevantes.
- Preserve credenciais e dados pessoais fora do PDF, dos proto-prompts e dos exemplos de configuração. Especifique regras de minimização de dados e de acesso a registros.
- Limite as mudanças no repositório à renomeação, aos ajustes diretamente necessários para manter o acesso e à criação do PDF solicitado. Evite commits, pushes e alterações no código como parte desta entrega.

FORMATO DE SAÍDA

Gere um único PDF pesquisável chamado “blueprint-mvp.pdf” na pasta de estudos do repositório. Se a pasta estiver definida nos documentos, use o caminho indicado. Se não houver uma pasta identificável, use “estudos/” na raiz e informe essa decisão.

Organize o documento com um resumo executivo de até duas páginas, seguido por seções detalhadas de fontes e escopo, personas e UX/UI, requisitos, arquitetura e dados, RBAC e chatbot, roadmap e sprints, backlog por foco, testes e Definition of Done, KPIs e resultados esperados, SWOT e STAR. Use tabelas para requisitos, sprints, permissões e indicadores. Apresente cada tarefa em uma ficha com seu proto-prompt. Dê ao detalhamento a extensão necessária para cobrir o backlog com legibilidade.

Antes de entregar, confira se cada tarefa tem responsável, sprint, proto-prompt e vínculo com pelo menos uma história associada a uma persona. Verifique se cada requisito obrigatório tem uma entrega e evidência de aceite e se todas as páginas do PDF estão legíveis. Na mensagem final, disponibilize o PDF e informe o estado das renomeações local e remota, a URL final verificada quando disponível e as pendências que afetam a execução.
````

### P12: especificação com login, papéis e assistente

- **Data:** 12/12/2026, às 12h15
- **Origem:** a IA perguntou se começava pela atualização e pelo envio da especificação, primeira tarefa do blueprint. A equipe respondeu:

```text
Sim, comece
```

### P13: PostgreSQL e tabelas

- **Data:** 12/12/2026, às 12h20
- **Origem:** a IA perguntou qual banco usar para criar as tabelas. A equipe respondeu:

```text
Liguei o Docker, usaremos PostgreSQL, confira as portas antes para não haver conflitos com outros projetos.
```

### P14: repositórios de plano, contas e sessões

- **Data:** 12/12/2026, às 12h26
- **Origem:** a IA perguntou se começava a tarefa DAD-03, com os repositórios de plano, contas e sessões. A equipe respondeu:

```text
Sim, comece
```

### P15: reorganização das pastas

- **Data:** 12/12/2026, recebido por volta das 12h28
- **Origem:** pedido da equipe

````text
PERSONA

Assuma o papel de um engenheiro de software sênior com 10 anos de experiência em manutenção de monorrepositórios e reorganização de projetos web, APIs, integrações de IA e persistência. Faça a mudança com foco em manter o projeto executável pelos comandos habituais da equipe.

CONTEXTO

Reorganize o repositório do Hackathon aberto no workspace. A estrutura deve ter quatro pastas principais na raiz, com estes nomes e esta capitalização exatos:

- Frontend/
- Backend/
- IA/
- Database/

Essas quatro pastas organizam os componentes da solução. Documentação, automação e outras pastas de uso geral podem permanecer na raiz quando servirem ao repositório inteiro ou não se encaixarem em um único domínio.

TAREFA

1. Inspecione a árvore atual, as instruções locais e o estado do Git. Identifique a responsabilidade de cada pasta existente, quem depende dela e quais alterações de trabalho do usuário precisam ser preservadas.

2. Classifique as pastas pelo papel que exercem no projeto. Use Frontend/ para a aplicação web e seus componentes de interface, Backend/ para a API e a lógica de servidor, IA/ para módulos próprios de integração, orquestração ou avaliação de IA e Database/ para migrações, esquemas e outros recursos próprios da camada de persistência. Considere apenas o que existir no repositório.

3. Execute as movimentações. Reaproveite as pastas existentes quando já corresponderem ao destino e preserve suas subestruturas. Para uma pasta compartilhada entre domínios, verifique se já existem subpastas que possam ser movidas de forma independente. Se a separação exigir refatoração fora do escopo, preserve a pasta e registre o motivo. Verifique colisões antes de mover e trate mudanças apenas de maiúsculas e minúsculas de forma que o Git reconheça a capitalização final.

4. Atualize as referências afetadas. Confira imports, manifests, comandos de desenvolvimento, caminhos de arquivos, configurações de build e testes, pipelines e documentação de execução, conforme existirem. Ajuste os caminhos necessários para manter os pontos de entrada e os fluxos atuais funcionando.

5. Valide a mudança. Confirme os quatro nomes na raiz, revise as referências aos caminhos antigos e execute as verificações existentes que cubram os componentes movidos. Confira o diff e o estado do Git para identificar movimentações incorretas, arquivos perdidos ou mudanças sem relação com a reorganização. Informe quais verificações executou e quais ficaram pendentes.

RESTRIÇÕES

- Preserve o comportamento da aplicação e as alterações preexistentes do usuário.
- Evite sobrescrever arquivos, duplicar módulos ou alterar dependências para forçar uma classificação.
- Limite as edições à reorganização e aos ajustes necessários para manter o funcionamento. Evite refatorações de lógica e mudanças em ambientes externos.
- Faça as alterações localmente, sem criar commits ou enviar mudanças ao remoto.

FORMATO DE SAÍDA

Entregue a reorganização no workspace e responda em português brasileiro. Mostre a árvore final até o nível necessário para entender a nova estrutura. Resuma as movimentações em uma tabela com origem e destino. Informe quais pastas permaneceram na raiz por exceção, com uma justificativa breve, e indique o resultado das verificações.

Atualize a blueprint com essa estrutura de repositório.
````

### P16: Project Charter

- **Data:** 12/12/2026, às 12h40
- **Origem:** pedido da equipe.

```text
preencha o docs/charter.md com base na spec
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

### P08

- **Resultado:** `docs/spec.md` com a regra RN23, o critério CA2.4, o campo `resultado` no contrato da meta e a decisão V7. O código ainda não tem o campo.
- **Conferido por script:** exemplos JSON válidos, regras RN1 a RN23 e 24 critérios de aceite sem identificador repetido.
- **Pendência:** validação de produto da decisão V7.

### P09

- **Resultado:** `docs/spec.md` com RF7 obrigatório, H7 sem a condição das 13h30 (CA7.1 a CA7.3 mantidos), API gratuita com fallback (Groq e Gemini), no lugar do modelo local proposto antes, contrato da sugestão, variáveis e decisão V8. Nenhum código foi alterado.
- **Pendência:** nenhuma chave foi criada e nenhum provedor foi testado; validação de produto da decisão V8.

### P10

- **Resultado:** `docs/spec.md` com RF8 e H8 (assistente com RAG, LangChain e LangGraph), PostgreSQL no lugar do SQLite, contrato `POST /assistente`, regras de privacidade e decisões V9 a V11. Nenhum código foi alterado.
- **Pendência:** PostgreSQL, bibliotecas e provedores não foram instalados nem testados; validação das decisões V9 a V11.

### P11

- **Resultado:** PDF de 26 páginas com requisitos, arquitetura, papéis, chatbot, sprints e 33 tarefas com proto-prompt, mantido fora deste repositório. O repositório passou a se chamar `Hackathon-PPL-00000001`; o endereço antigo redireciona.
- **Conferido:** por script, toda tarefa tem responsável, sprint, proto-prompt e história, e todo requisito obrigatório tem tarefa e teste previsto. Histórico e branches iguais antes e depois da mudança de nome.

### P12

- **Resultado:** `docs/spec.md` com login, três papéis, painel de acesso, assistente obrigatório com resposta do sistema quando os provedores falham, regras RN24 a RN33, histórias H9 a H13 e contrato das novas rotas. A sugestão de redação passou a opcional. Nenhum código foi alterado.
- **Conferido por script:** exemplos JSON válidos, regras em sequência, critérios sem repetição e sem referência a critério inexistente.
- **Pendência:** validação de produto das decisões V1 a V13 e escolha do banco (V9).

### P13

- **Resultado:** `compose.yaml` com PostgreSQL 17 na porta 15432, escolhida após conferir containers, portas em uso e faixas reservadas do sistema. SQLite removido. Nove tabelas, incluindo resultado da meta, data de conclusão da tarefa, contas, sessões, auditoria e interações com a IA.
- **Testes:** 22 testes da API passaram. Cobrem criação repetida sem perda, transação desfeita em caso de erro, recusa de estados inválidos e carga do cenário. Os dados permaneceram após reiniciar o banco, e a API respondeu em `/api/modelos`.
- **Pendência:** repositórios, login e assistente ainda não usam as novas tabelas.

### P14

- **Resultado:** entidades de plano, registros e contas; portas de repositório; e duas implementações, em memória e no PostgreSQL. Cada caso de uso abre uma só transação, que também inclui a auditoria.
- **Testes:** 57 testes da API passaram. Os mesmos casos rodam nas duas implementações. No PostgreSQL, também foi conferido que operações simultâneas esperam a vez na geração do plano, na contagem de falhas de entrada e na proteção da última Administração.
- **Pendência:** as rotas ainda não usam os repositórios.

### P15

- **Resultado:** `apps/web` passou a `Frontend`, `apps/api` a `Backend` e `dados` a `Database`. As tabelas saíram de `banco.py` para `Database/esquema.sql`, sem mudança de conteúdo. `IA` foi criada só com um README, porque ainda não há código de IA. Registros anteriores deste histórico mantêm os caminhos da época.
- **Conferido:** todos os arquivos chegaram ao novo lugar com o mesmo conteúdo. Em uma cópia limpa e na pasta de trabalho, passaram 57 testes da API, 4 da web e a compilação. A carga do cenário, a API servindo a web e o servidor de desenvolvimento funcionaram. O blueprint, fora deste repositório, recebeu a nova estrutura.

### P16

- **Resultado:** `docs/charter.md` com as seis seções do item 7.1 do edital, a partir da especificação. Premissas de uso e próximos passos, como o piloto de 30 dias, são propostas da equipe.
- **Conferido:** convertido para PDF em A4, o documento ocupa uma página.
- **Pendência:** revisão da equipe e atualização da situação do projeto antes da entrega.
