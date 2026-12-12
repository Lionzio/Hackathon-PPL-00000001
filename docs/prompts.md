# Histórico de prompts

> **Em elaboração.** Novos registros entram ao longo do evento.

Os prompts são transcritos como foram enviados. Trechos entre colchetes, como `[pasta do hackathon]`, substituem caminhos locais e detalhes da conta, omitidos porque este repositório é público.

As mensagens de commit não trazem linhas de coautoria de IA. O uso de IA no projeto é registrado aqui.

## Ferramentas de IA utilizadas

| Ferramenta | Modelo | Uso |
|---|---|---|
| Claude Code | Claude Opus 5.5 | Repositório e estrutura mínima (P01), registro de prompts (P02), hook e configuração dos commits (P03), plano do MVP (P04), especificação (P05), base da API e da web (P06), divisão em sessões (P07), blueprint do MVP e novo nome do repositório (P11), login, papéis e assistente na especificação (P12), PostgreSQL e tabelas (P13), repositórios (P14), reorganização das pastas (P15), Project Charter (P16), divisão de IA e Dados em quatro frentes (P17), contrato, provedores e fluxo do assistente (P18), contas de demonstração e busca nos registros (P20), revisão e junção das frentes (P22), registro de uso do assistente (P24), sugestão de redação da meta (P25), blueprint em Markdown e regra de atualização (P26), personas no README e no blueprint (P28), andamento das frentes (P29), correções do login (P30), rota do assistente (P31), BE-04, BE-05 e correções da BE-03 (P32 e P33), telas Semana, Painel e Assistente (P34), revisão da BE-06 (P35), tela Matriz (P38), integração do login (P39) e atualização dos documentos (P40) |
| Claude Code | Claude Sonnet 5.5 | Resultado alcançado da meta (P08), IA obrigatória (P09) e assistente com PostgreSQL (P10) na especificação; validação e resposta por regra do assistente (P19), casos de avaliação e roteiro do clone limpo (P21) |
| OpenAI Codex | GPT-6 | Tela de login e navegação por permissão (P36), tela da entrevista (P37) |

## Registro de prompts

### P27: BE-02 · login, sessão e verificação de permissão

- **Data:** 12/12/2026, 13h51 (horário de Brasília)
- **Origem:** pedido da função Backend; proto-prompt transcrito da ficha BE-02 em `docs/blueprint-mvp.md`.

````text
Contexto: matriz de papéis, regras de sessão da seção 5 e rotas existentes. Objetivo: implementar autenticação por cookie e autorização por permissão. Restrições: scrypt da biblioteca padrão; token aleatório, salvo só como hash; papel lido do banco a cada requisição; negar por padrão. Formato: módulos dominio/acesso.py e rotas/sessao.py, com testes por critério.
````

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

### P17: IA e Dados em quatro frentes

- **Data:** 12/12/2026, às 12h37
- **Origem:** pedido da equipe, feito logo depois de autorizar o início da tarefa IA-01. Os nomes dos integrantes foram trocados por marcas entre colchetes, aqui e nos registros seguintes.

````text
PERSONA

Assuma o papel de um coordenador técnico com 10 anos de experiência em planejamento de software, triagem de backlog, Spec-Driven Development (SDD) e coordenação de frentes paralelas. Escreva em português brasileiro para [integrante de IA e Dados] e para a sessão “Coordenação Hackathon”. Fundamente as atribuições em fontes do projeto e justifique as decisões que afetam a ordem de execução.

CONTEXTO

O projeto é o MVP do Desafio 1 do Hackathon, aplicado à organização “Juntas somos mais fortes”. [integrante de IA e Dados], também identificado como [integrante de IA e Dados], é responsável pela frente de IA e Dados. Essa responsabilidade serve de contexto para a busca. A atribuição de cada tarefa deve ser verificada individualmente.

A organização do trabalho terá quatro sessões simultâneas de execução, todas subordinadas à sessão “Coordenação Hackathon”. A sessão “Estudos Hackathon” serve exclusivamente como fonte de consulta e fica fora da distribuição do trabalho.

Adote SDD. Para cada tarefa selecionada, planeje primeiro a mini-spec e organize a implementação a partir da especificação consolidada e de seus critérios de aceite.

TAREFA

1. Levante todas as tarefas atribuídas a [integrante de IA e Dados]. Consulte o blueprint, o backlog, as sprints, as mini-specs e os registros de coordenação disponíveis. Use as sessões anteriores às quais tiver acesso para complementar a busca. Consolide referências duplicadas pelo identificador ou pelo escopo confirmado. Cite a fonte da atribuição e indique se a responsabilidade é individual ou compartilhada. Registre conflitos de atribuição separadamente. Se alguma fonte relevante estiver inacessível, explicite o limite da cobertura.

2. Avalie o que pode avançar. Para cada tarefa, indique objetivo, sprint ou prioridade registrada, dependências, estado da especificação e próximo passo. Classifique-a como pronta para especificar, pronta para implementar, em andamento, bloqueada ou concluída. Para uma tarefa bloqueada, identifique o que falta e quem ou qual frente pode desbloqueá-la, se isso estiver registrado. Destaque quais mini-specs podem começar agora e quais implementações já têm especificação e dependências suficientes.

3. Planeje as mini-specs. Para cada tarefa ainda sem especificação consolidada, indique o que a mini-spec precisa decidir. Cubra escopo, interfaces ou dados afetados, critérios de aceite, testes previstos e dependências relevantes. Quando várias tarefas compartilharem o mesmo contrato ou decisão, proponha uma mini-spec comum e identifique as tarefas que ela atende. Explicite a passagem da especificação para a implementação.

4. Distribua o trabalho por quatro sessões de execução. Proponha exatamente quatro nomes baseados no backlog encontrado. Para cada sessão, informe missão, tarefas atribuídas, primeira mini-spec ou implementação a iniciar, entregas esperadas, dependências e o que deve reportar à “Coordenação Hackathon”. Dê a cada tarefa uma sessão principal. Identifique conflitos de edição de arquivos, contratos ou estruturas de dados e indique qual frente deve resolver a dependência primeiro. Se houver menos de quatro frentes prontas, indique quais sessões aguardam liberação e por qual motivo.

5. Recomende um modelo e um nível de esforço para cada sessão. Priorize Sonnet e Opus 5.5, com esforço médio ou alto. Use o tipo de trabalho para justificar a escolha, considerando volume de contexto, decisões de arquitetura e dependências entre frentes. Verifique a disponibilidade na ferramenta se puder consultá-la. Quando ela for desconhecida, marque a recomendação como condicional e indique o que usar entre as opções disponíveis caso a preferência não apareça.

6. Organize a primeira rodada de execução. Indique o que começa em paralelo, o que precisa aguardar e quais decisões devem passar pela “Coordenação Hackathon”. Defina um formato breve de reporte por sessão com tarefas, mini-spec ou entrega, evidência de conclusão, bloqueios e próximo passo.

RESTRIÇÕES

- Evite inventar tarefas, identificadores oficiais, atribuições, prazos, modelos disponíveis ou informações de sessões inacessíveis. Identifique claramente decisões propostas.
- Preserve a separação entre a sessão de coordenação, as quatro sessões de execução e a sessão de estudos.
- Entregue o inventário e o plano. A criação das sessões, a alteração de atribuições e a implementação das tarefas ficam para a etapa de execução.

FORMATO DE SAÍDA

Escreva em Markdown, com um resumo inicial de até cinco linhas e as seguintes seções:

1. Inventário completo das tarefas de [integrante de IA e Dados], em tabela, com identificador, tarefa, fonte, responsabilidade, status, dependência e próximo passo.
2. Plano de mini-specs e tarefas prontas para avançar, em ordem de dependência.
3. Quatro sessões propostas, em tabela, com nome, foco, tarefas, primeira entrega, modelo, esforço e justificativa.
4. Primeira rodada de trabalho, sequência entre as sessões e formato de reporte à “Coordenação Hackathon”.

Antes de entregar, confira se toda tarefa confirmada aparece uma única vez no inventário, se toda tarefa aberta tem um próximo passo e se as quatro sessões têm atribuições ou condições de início explícitas.
````

Depois de ler o plano, a equipe respondeu "Sim, abra as quatro". Cada frente abaixo trabalhou em sua própria branch e escreveu a mini-spec antes do código.

### P18: contrato, provedores e fluxo do assistente

- **Data:** 12/12/2026, às 12h44
- **Origem:** sessão própria, aberta pela sessão de coordenação com autorização da equipe. O texto foi redigido pela coordenação a partir do P17. A equipe aprovou a mini-spec na própria sessão antes do código.

````text
Background:
Hackathon de hoje, 12/12/2026, com entrega até as 15h (Brasília). O produto ajuda a gestão de uma ONG a sair de perguntas simples para um plano com tarefas semanais. Monorrepositório público: `Frontend/` (React), `Backend/` (FastAPI), `IA/` (só README na develop), `Database/` (PostgreSQL). `docs/spec.md` é o contrato do produto; o blueprint está em `[pasta do hackathon]\Estudos\blueprint-mvp.pdf` (leia com pdftotext; seções 5.4 a 5.9 e fichas IA-01, IA-04, IA-05).

Você é uma de quatro sessões paralelas, subordinadas à sessão "Coordenação Hackathon", que aprova mini-specs e junta as branches. As outras: `ia-validacao` (IA-03: filtro de dado pessoal, intenções, validação e resposta por regra), `dados-contexto` (DAD-04 e IA-02: contas, busca e contexto em `Backend/`), `qualidade` (IA-06 e INT-02). [integrante de backend] faz o backend (login, rotas do plano, painel) e ainda não enviou nada.

Contrato que a Coordenação propõe como ponto de partida da MS-1 (melhore, se houver motivo): pacote `assistente_ia` em `IA/src/assistente_ia`, que não importa `Backend/`. `contrato.py` com dataclasses congeladas: `ItemDeContexto(id, tipo, titulo, texto)`, com id como `tarefa:2`; `Pedido(pergunta, intencao, contexto)`; `RespostaGerada(resposta, fontes)`; enums `Gatilho` G1 a G8 e `Origem` groq/gemini/sistema; `Atendimento(resposta, fontes, origem, gatilhos, latencia_ms, consumos)`, com consumo de tokens por provedor, inclusive de resposta reprovada, porque ela também custa; protocolo `ProvedorDeTexto`. O fluxo recebe como funções o validador `(RespostaGerada, Pedido) -> bool` e a regra `(Pedido) -> RespostaGerada`, escritos por `ia-validacao`. A intenção é identificada uma vez; o Backend busca os itens dela; a regra só formata o contexto, sem novo acesso a dados.

Achados já verificados nas bibliotecas (langchain-google-genai 4.6.0, langchain-groq 1.2.1, langgraph 1.3.3): no Gemini, `max_retries=0` ativa as 5 tentativas padrão do Google; para nenhuma nova tentativa, use `max_retries=1`. A biblioteca do Google também envia o timeout ao servidor no cabeçalho `X-Server-Timeout`; confirme se há um mínimo aceito acima de 8 s e, se houver, separe o limite local de 8 s do valor enviado.

Regras da equipe: todo código é gerado por IA; só dados fictícios; nenhuma chave, senha ou nome de integrante em arquivo do repositório, log ou mensagem de commit; commits sem linhas de coautoria de IA (há hook). Código e textos em português simples, com um teste por critério.

Task:
Missão: IA-01 agora; IA-04 depois, quando a Coordenação liberar; IA-05 só se ela confirmar às 13h30.

**Etapa 1, até 10 minutos: MS-1, o contrato do assistente.** As outras sessões esperam por ela.
1. Leia `docs/spec.md` (H8, H7, H13, RN30 a RN33, Contrato da API, Arquitetura) e o blueprint.
2. Copie da pasta principal `[pasta do projeto]\IA` os arquivos `pyproject.toml`, `uv.lock`, `.python-version` e `src/`, que já têm as bibliotecas escolhidas. Não altere nada naquela pasta. Retire nome e e-mail de autor do `pyproject.toml` e corrija a descrição.
3. Escreva `docs/mini-specs/MS-1-contrato-do-assistente.md`, com no máximo uma página e meia: escopo, tipos e assinaturas, quais módulos ficam em `IA/` e em `Backend/`, como o Backend instala o pacote, erros fora de G1 a G7 (por exemplo 400 e 404), limite de 8 s por provedor, critérios de aceite e testes.
4. Crie `contrato.py` com esses tipos, faça commit na sua branch e **encerre o turno com o reporte**. Aguarde a aprovação da Coordenação.

**Etapa 2, após a aprovação: IA-01.** Adaptadores do Groq e do Gemini e fluxo em LangGraph, na ordem Groq, Gemini, regra, com uma tentativa em cada e o motivo de cada troca. Testes sem internet: um por gatilho de G1 a G7, queda dos dois e limite de tempo, de preferência com servidor HTTP local falso para os adaptadores. Nunca registre chave, pergunta ou resposta em log. Se `GROQ_API_KEY` ou `GEMINI_API_KEY` estiver preenchida em `Backend/.env` da pasta principal, faça um teste real com texto fictício, sem exibir a chave; senão, diga que o teste real ficou pendente.

**Limites.** Só você altera `IA/pyproject.toml` e `IA/uv.lock`. Não edite `docs/spec.md`, `docs/prompts.md`, `Database/` nem `Frontend/`. Não toque em `Backend/` antes da IA-04. Se precisar de `Backend/.env`, copie o da pasta principal sem mostrar o conteúdo. O banco local é compartilhado: não rode `planejamento.semear`. Faça commits só na sua branch, sem push e sem merge.

**Reporte ao encerrar cada turno:** tarefa e mini-spec; entrega (branch e commit); evidência (testes e resultado); bloqueio e quem resolve; próximo passo; texto curto para `spec.md` e `prompts.md`.
````

Ajuste enviado às 12h57, depois da revisão (P22):

````text
Decisão de [integrante de IA e Dados]: a etapa que depende de [integrante de backend] (BE-01 a BE-05) aguarda a entrega dele. Ninguém assume tarefas do backend.

A IA-01 está aceita, com uma correção que não depende de ninguém. Em `fluxo.py`, reproduzi que um telefone dentro de um item do contexto chega ao provedor. Aplique `tem_dado_pessoal` ao título e ao texto de cada item antes de chamar um provedor. O provedor e o validador usam o contexto filtrado; a regra usa o completo. Se não sobrar item, vá direto à regra. Registre isso na MS-1, com teste.

Depois, escreva a MS-5 (IA-04: rota, registro sem texto, custo e avaliação só pela mesma sessão), separando o que dá para programar sem [integrante de backend] do que espera o login e as rotas dele. Pare para a aprovação da Coordenação e não altere `Backend/` ainda.

O teste real continua pendente: as chaves estão vazias em `Backend/.env`. Continuam valendo os limites: commits só na sua branch, sem push.

Devolva: commit, resultado dos testes, a MS-5 e bloqueios.
````

### P19: validação e resposta por regra

- **Data:** 12/12/2026, às 12h44
- **Origem:** sessão própria, aberta pela sessão de coordenação com autorização da equipe. O texto foi redigido pela coordenação a partir do P17. A equipe aprovou a mini-spec na própria sessão antes do código.

````text
Background:
Hackathon de hoje, 12/12/2026, com entrega até as 15h (Brasília). O produto ajuda a gestão de uma ONG a sair de perguntas simples para um plano com tarefas semanais e tem um assistente: Groq, depois Gemini, depois regra do sistema. Monorrepositório público: `Frontend/` (React), `Backend/` (FastAPI), `IA/` (só README na develop), `Database/` (PostgreSQL). `docs/spec.md` é o contrato do produto; o blueprint está em `[pasta do hackathon]\Estudos\blueprint-mvp.pdf` (leia com pdftotext; seções 5.5 a 5.8, 8.2 e ficha IA-03).

Você é uma de quatro sessões paralelas, subordinadas à sessão "Coordenação Hackathon", que aprova mini-specs e junta as branches. As outras: `ia-provedores` (IA-01: contrato, provedores e fluxo), `dados-contexto` (DAD-04 e IA-02: contas, busca e contexto em `Backend/`), `qualidade` (IA-06 e INT-02).

Contrato proposto, que `ia-provedores` está fechando na MS-1 e pode mudar: pacote `assistente_ia` em `IA/src/assistente_ia`, que não importa `Backend/`. Tipos em `contrato.py`: `ItemDeContexto(id, tipo, titulo, texto)`, com id como `tarefa:2`; `Pedido(pergunta, intencao, contexto)`; `RespostaGerada(resposta, fontes)`; `Gatilho` G1 a G8. Você fornece o validador `(RespostaGerada, Pedido) -> bool` e a regra `(Pedido) -> RespostaGerada`. A intenção é identificada uma vez, pela sua função; o Backend busca os itens dessa intenção, já filtrados pelo papel; a regra só formata o contexto, sem acessar dados.

Regras da equipe: todo código é gerado por IA; só dados fictícios; nenhuma chave, senha ou nome de integrante em arquivo do repositório ou mensagem de commit; commits sem linhas de coautoria de IA (há hook). Código e textos em português simples, com um teste por critério.

Task:
Missão: IA-03, validação da resposta e resposta determinística.

**Etapa 1, até 10 minutos: MS-4.** Leia `docs/spec.md` (H8, RN30 a RN33) e o blueprint. Escreva `docs/mini-specs/MS-4-validacao-e-regra.md`, com no máximo uma página e meia, decidindo:
- como comparar números e datas da resposta com os do contexto, incluindo 12/12/2026 e 2026-12-12, números por extenso e quantidades contadas, e o que se aceita perder;
- como reconhecer e-mail, telefone e CPF (RN31) sem confundir datas, anos e totais;
- palavras, prioridade e empate entre as intenções Semana, Lacunas, Avanço, Atendimentos, Registros, Ajuda e Nenhuma, sem diferenciar acentos e maiúsculas;
- como reprovar texto que afirma ter concluído, alterado ou apagado algo (CA8.4) sem reprovar "tarefa concluída" vinda do contexto;
- texto de cada resposta por regra, limite de 800 caracteres e o caso "Não encontrei isso nos registros";
- critérios de aceite e testes.

Ainda nesta etapa, adiante os módulos que só dependem do texto da pergunta: `IA/src/assistente_ia/dados_pessoais.py` e `intencoes.py`, com testes em `IA/tests/`. Para testar antes da MS-1, use um ambiente temporário fora do repositório, como `uv run --no-project --with pytest` com `PYTHONPATH`; não crie `pyproject.toml`, `__init__.py` nem `contrato.py`. Faça commit na sua branch e **encerre o turno com o reporte**.

**Etapa 2, quando a Coordenação aprovar a MS-4 e indicar a branch com o contrato:** traga essa branch para a sua e escreva `validacao.py` e `regra.py`. Testes obrigatórios: número inventado, fonte inexistente, resposta sem fonte, mais de 800 caracteres, ação afirmada, pergunta com telefone, e-mail e CPF, cada intenção e a pergunta sem correspondência.

**Limites.** Crie só esses quatro módulos e seus testes. Não edite `IA/pyproject.toml`, `IA/uv.lock`, `contrato.py`, `docs/spec.md`, `docs/prompts.md`, `Backend/`, `Database/` nem `Frontend/`. Dependência nova: peça à Coordenação. Faça commits só na sua branch, sem push; o único merge permitido é o da branch que a Coordenação indicar.

**Reporte ao encerrar cada turno:** tarefa e mini-spec; entrega (branch e commit); evidência (testes e resultado); bloqueio e quem resolve; próximo passo; texto curto para `spec.md` e `prompts.md`. Avise se o validador recusar uma resposta correta.
````

Ajuste enviado às 12h57, depois da revisão (P22):

````text
Decisão de [integrante de IA e Dados]: a etapa que depende de [integrante de backend] (backend) aguarda a entrega dele. A sua frente não depende disso e pode terminar.

A branch com o contrato, prevista na sua etapa 2, é `claude/ia-provedores-09b5f2` (commit `b9dc24e`). Pode juntá-la à sua branch. Testei em cópia descartável: sem conflito e com 170 testes passando. Mantenha o nome `dados_pessoais.py`.

Reproduzi três falhas. Corrija na MS-4 e no código, com um teste para cada uma:
1. O validador aceita "Pronto, tarefa concluída!" e "A tarefa foi concluída." citando uma tarefa "A fazer", quando outra tarefa do contexto está concluída. Aceite concluída, alterada, apagada e semelhantes, com ou sem "foi", só quando todas as fontes citadas trouxerem a palavra.
2. "Quando é a feira?" fica sem intenção. Inclua "quando" em Lacunas.
3. "Quantas tarefas faltam?" cai em Atendimentos. "Quantos" e "quantas" só contam se nenhuma outra intenção pontuar.

Commits só na sua branch, sem push.

Devolva: commit e resultado de todos os testes de `IA/` depois da junção.
````

### P20: contas de demonstração e busca nos registros

- **Data:** 12/12/2026, às 12h44
- **Origem:** sessão própria, aberta pela sessão de coordenação com autorização da equipe. O texto foi redigido pela coordenação a partir do P17. A equipe aprovou a mini-spec na própria sessão antes do código.

````text
Background:
Hackathon de hoje, 12/12/2026, com entrega até as 15h (Brasília). O produto ajuda a gestão de uma ONG a sair de perguntas simples para um plano com tarefas semanais e tem login, três papéis e um assistente: Groq, depois Gemini, depois regra. Monorrepositório público: `Frontend/` (React), `Backend/` (FastAPI), `IA/`, `Database/` (`esquema.sql` e cenário fictício). `docs/spec.md` é o contrato do produto; o blueprint está em `[pasta do hackathon]\Estudos\blueprint-mvp.pdf` (leia com pdftotext; seções 5.1 a 5.5 e fichas DAD-04 e IA-02).

Já prontos na `develop` (`4a15ebe`): PostgreSQL 17 em container na porta 15432, nove tabelas, portas em `Backend/src/planejamento/aplicacao/portas.py` e repositórios em memória e no PostgreSQL, com os mesmos testes nas duas versões. Cada caso de uso abre `with abrir_repositorios() as repositorios:`, uma só transação.

Você é uma de quatro sessões paralelas, subordinadas à sessão "Coordenação Hackathon", que aprova mini-specs e junta as branches. As outras: `ia-provedores` (IA-01: contrato, provedores e fluxo), `ia-validacao` (IA-03: intenções, validação e regra), `qualidade` (IA-06 e INT-02). [integrante de backend] faz login (BE-02), entrevista e metas (BE-03), semana (BE-04) e painel (BE-05), e ainda não enviou nada.

Contrato proposto, que `ia-provedores` está fechando na MS-1 e pode mudar: `ItemDeContexto(id, tipo, titulo, texto)`, com id como `tarefa:2`, e `Pedido(pergunta, intencao, contexto)`. A intenção é identificada em `IA/`; o Backend busca os itens dela, já filtrados pelo papel.

Achado: a busca em português do PostgreSQL reduz "reunião" a `reuniã` e "reuniões" a `reuniõ`, então singular e plural em -ão não se encontram.

Regras da equipe: todo código é gerado por IA; só dados fictícios; nenhuma chave, senha ou nome de integrante em arquivo do repositório, log ou mensagem de commit; commits sem linhas de coautoria de IA (há hook). Código e textos em português simples, com um teste por critério.

Task:
Missão: DAD-04 agora; IA-02 em seguida, na parte que não depende de [integrante de backend].

**Etapa 1, até 10 minutos: duas mini-specs curtas**, de até uma página cada, em `docs/mini-specs/`.
- `MS-2-contas-de-demonstracao.md` (DAD-04, com impacto na BE-02 de [integrante de backend]): formato do texto do hash `scrypt` (n=2^14, r=8, p=5, sal por conta, conforme a spec), um só módulo para gerar e conferir a senha, em tempo constante, que [integrante de backend] também usará; contas `administracao.demo`, `gestao.demo` e `consulta.demo`; recusa antes de apagar qualquer dado se `SENHA_DEMO` faltar ou tiver menos de 10 caracteres; critérios e testes.
- `MS-3-contexto-por-permissao.md` (IA-02): quais itens cada intenção busca, limite de 8 itens e 4.000 caracteres, ordem e corte, identificadores, filtro por papel antes da busca (CA8.6), tratamento do singular e plural em -ão e dos acentos, busca com qualquer um dos termos e proteção contra texto livre na consulta; o que depende de BE-02 a BE-05; critérios e testes.

Faça commit na sua branch e **encerre o turno com o reporte**. Aguarde a aprovação da Coordenação.

**Etapa 2, após a aprovação: DAD-04.** Módulo de senha, contas no `planejamento.semear`, `SENHA_DEMO=` vazio em `Backend/.env.example` e testes. Carregar duas vezes dá o mesmo estado, com total de atendimentos 18. O README deve dizer como definir a senha, sem publicar uma senha padrão.

**Etapa 3, quando a Coordenação liberar: busca nas atas e nos relatórios**, como método novo do repositório de registros, nas versões em memória e PostgreSQL. O contexto completo espera as tarefas de [integrante de backend].

**Limites.** Só você altera `Database/` e `semear.py`. Evite mudar o esquema: tabela existente não é atualizada, e todos teriam de recriar o banco; se for inevitável, peça antes. Não edite `docs/spec.md`, `docs/prompts.md`, `IA/`, `Frontend/`, `principal.py` nem `rotas/`. Para testar, copie `Backend/.env` da pasta principal `[pasta do projeto]` sem mostrar o conteúdo. O banco local é compartilhado: teste a carga só nos esquemas temporários do pytest e não rode `planejamento.semear` nem `docker compose down`. Faça commits só na sua branch, sem push e sem merge.

**Reporte ao encerrar cada turno:** tarefa e mini-spec; entrega (branch e commit); evidência (testes e resultado); bloqueio e quem resolve; próximo passo; texto curto para `spec.md` e `prompts.md`; e uma mensagem pronta para [integrante de backend] sobre o módulo de senha.
````

Ajuste enviado às 12h57, depois da revisão (P22):

````text
Decisão de [integrante de IA e Dados]: a etapa que depende de [integrante de backend] aguarda a entrega dele. Para você, isso significa não começar `contexto.py` até a Coordenação avisar que BE-02 a BE-05 chegaram. Ninguém assume tarefas do backend.

A DAD-04 e a busca nos registros estão aceitas. Faça só este ajuste na MS-3:
1. Use `painel:0`, e não `painel:1`.
2. Retire `Pedido.omitidos`: fica fora do MVP. Mantenha o corte em 8 itens e 4.000 caracteres.
3. Registre que o filtro de dado pessoal nos itens fica no fluxo de `IA/`, com `ia-provedores`, e não no Backend.
4. Acrescente a BE-03 às dependências, porque as lacunas das metas vêm dela.

Commits só na sua branch, sem push. Não é preciso rodar os testes de novo, pois só o documento muda.

Devolva: o commit da MS-3. Depois, aguarde.
````

### P21: avaliação do assistente e clone limpo

- **Data:** 12/12/2026, às 12h44
- **Origem:** sessão própria, aberta pela sessão de coordenação com autorização da equipe. O texto foi redigido pela coordenação a partir do P17.

````text
Background:
Hackathon de hoje, 12/12/2026, com entrega até as 15h (Brasília). O produto ajuda a gestão de uma ONG a sair de perguntas simples para um plano com tarefas semanais e tem login, três papéis e um assistente: Groq, depois Gemini, depois regra. Monorrepositório público: `Frontend/` (React), `Backend/` (FastAPI), `IA/`, `Database/` (PostgreSQL). `docs/spec.md` é o contrato do produto, com o roteiro da demonstração em cenas 1 a 7; o blueprint está em `[pasta do hackathon]\Estudos\blueprint-mvp.pdf` (leia com pdftotext; seções 2.2, 3.2, 8 e 9 e fichas IA-06 e INT-02). O edital está na mesma pasta.

Situação às 12h45: existem a base da API e da web, o banco e os repositórios. Login, rotas do plano, telas do fluxo e assistente ainda não existem. Por isso, a execução da avaliação só vem depois; agora é preparação.

Você é uma de quatro sessões paralelas, subordinadas à sessão "Coordenação Hackathon", que aprova mini-specs e junta as branches. As outras: `ia-provedores` (IA-01, IA-04), `ia-validacao` (IA-03), `dados-contexto` (DAD-04, IA-02). Você avalia o que elas fizerem, então não escreve o código delas.

Contrato proposto, que `ia-provedores` está fechando na MS-1 e pode mudar: `POST /assistente` recebe `{"pergunta"}` e devolve `id`, `resposta`, `fontes` e `origem` (groq, gemini ou sistema), como na spec.

Regras da equipe: todo código e script é gerado por IA; só dados fictícios; nenhuma chave, senha ou nome de integrante em arquivo do repositório ou mensagem de commit; commits sem linhas de coautoria de IA (há hook). Textos em português simples.

Task:
Missão: preparar a IA-06 (avaliar o chatbot) e a INT-02 (clone limpo e fluxo completo) e executá-las quando a Coordenação liberar.

**Etapa 1, até 15 minutos.**
1. Escreva `docs/mini-specs/MS-6-avaliacao-e-clone-limpo.md`, com no máximo uma página e meia: como classificar cada resposta em relevante, parcial ou errada; como dois avaliadores pontuam sem ver a nota um do outro; execuções com Groq, com Gemini e sem chaves; evidência de cada item; o que impede a entrega e o que só é registrado; critérios e dependências.
2. Crie `IA/avaliacao/casos.json` com as 12 perguntas de uso e os 8 casos de proteção do blueprint 8.2. Para cada um: id, papel da conta, pergunta, resultado esperado conforme o cenário de `Database/sinteticos/cenario.json` e as cenas, fontes esperadas e critério da spec. Dados pessoais de teste devem ser claramente fictícios. Não inclua resultados que não foram medidos.
3. Escreva na mini-spec o roteiro do clone limpo: comandos do README e as sete cenas, com espaço para horário, resultado e evidência.
4. Confira agora, só com leitura, o que o edital exige e já pode ser verificado: `docs/spec.md`, `docs/prompts.md`, `docs/charter.md`, licenças MIT e CC BY 4.0, commits do dia e ausência de segredos no histórico do Git. Liste cada falha com arquivo e linha, sem corrigir. O charter e o P16 estão sendo alterados na pasta principal `[pasta do projeto]`, ainda sem commit; leia-os lá.

Faça commit na sua branch e **encerre o turno com o reporte**. Aguarde a Coordenação.

**Etapa 2, quando liberada:** execute a IA-06 e depois a INT-02, relatando falhas com cena, causa provável e quem resolve. Não corrija a nota para atingir a meta nem conserte em silêncio.

**Limites.** Crie só a mini-spec e `IA/avaliacao/`. Não edite `docs/spec.md`, `docs/prompts.md`, `docs/charter.md`, código, `Database/` nem dependências. O banco local é compartilhado e já tem nome e porta fixos: não rode `docker compose up` ou `down` nem `planejamento.semear` nesta etapa. Não mostre o conteúdo de `.env`. Faça commits só na sua branch, sem push e sem merge.

**Reporte ao encerrar cada turno:** tarefa e mini-spec; entrega (branch e commit); evidência; bloqueio e quem resolve; próximo passo; texto curto para `prompts.md`.
````

Ajuste enviado às 12h57, depois da revisão (P22):

````text
Decisão de [integrante de IA e Dados]: a etapa que depende de [integrante de backend] aguarda a entrega dele. Não execute a IA-06 nem a INT-02 até a Coordenação avisar que a IA-04 e a INT-01 estão na `develop`.

A MS-6 está aceita com estes ajustes, que podem ser feitos agora:
1. U08: o total terá a fonte `painel:0`. Torne-a a fonte esperada e deixe os dois relatórios como fontes aceitas.
2. U02 e U03: a regra do sistema sempre lista todas as tarefas da semana. Aceite também "Convidar expositores e voluntários" como fonte, sem mudar os fatos esperados.
3. Ordem das execuções: E3 (sem chaves), E1 (Groq) e E2 (Gemini), se houver tempo. O que faltar fica como "não executado".
4. Crie a planilha vazia para dois avaliadores. Eles ainda não foram definidos, então não escreva nomes.

Seu alerta sobre as palavras foi testado: das perguntas citadas, só "Quando é a feira?" ficava sem intenção, e `ia-validacao` vai corrigir.

Commits só na sua branch, sem push.

Devolva: o commit com a MS-6, o `casos.json` e a planilha. Depois, aguarde.
````

### P22: revisão das mini-specs e junção das frentes

- **Data:** 12/12/2026, às 12h46
- **Origem:** pedido da equipe à sessão de coordenação.

````text
PERSONA

Assuma o papel de um coordenador técnico com 10 anos de experiência em revisão de especificações, Spec-Driven Development (SDD) e integração de frentes paralelas. Escreva em português brasileiro para [integrante de IA e Dados]. Dê um parecer direto e fundamente cada pedido de revisão em uma decisão, inconsistência ou dependência concreta.

CONTEXTO

Estamos executando o MVP do Desafio 1 aplicado à organização “Juntas somos mais fortes”. O trabalho está organizado em quatro sessões de execução, que se reportam à sessão “Coordenação Hackathon”. A sessão “Estudos Hackathon” é apenas fonte de consulta.

As sessões planejam mini-specs antes da implementação. Quero saber como estão as frentes, quais mini-specs já podem orientar a execução, se alguma decisão depende de mim e quais mensagens devo encaminhar para fazer o trabalho avançar.

TAREFA

1. Verifique a Coordenação Hackathon e as quatro sessões de execução. Localize o reporte mais recente de cada uma e confira as evidências disponíveis, como mini-specs, backlog, arquivos e decisões registradas. Para cada sessão, informe a tarefa atual, a última entrega confirmada, os bloqueios e o próximo passo. Se uma sessão estiver inacessível ou houver divergência entre o reporte e os artefatos, diga exatamente o que foi possível verificar.

2. Revise todas as mini-specs declaradas prontas. Abra a versão mais recente identificável de cada uma e confira, conforme aplicável:
   - Vínculo com a tarefa, a história de usuário e o requisito correspondente.
   - Escopo, comportamento esperado e tratamento de casos de falha.
   - Dependências, contratos compartilhados e impactos em outras sessões.
   - Critérios de aceite verificáveis e testes previstos.
   - Aderência ao blueprint e às decisões registradas pela Coordenação.

   Dê um parecer por mini-spec. Use “pronta para implementar”, “pronta após ajuste”, “bloqueada por decisão ou dependência” ou “artefato indisponível”. Cite o arquivo ou registro consultado. Quando houver um problema, indique o trecho ou item, o impacto sobre a implementação e a menor correção que resolve a lacuna.

3. Responda diretamente se [integrante de IA e Dados] precisa intervir. Para cada decisão que dependa dele, informe o que precisa ser decidido, quais opções estão em aberto, a recomendação e o que fica bloqueado enquanto isso. Encaminhe correções de responsabilidade da própria frente à sessão de execução. Destine à Coordenação os conflitos de prioridade, de contrato ou de ordem entre frentes.

4. Prepare as mensagens necessárias, prontas para copiar e colar. Para cada prompt, informe a sessão de destino, quando enviar e se pode ser enviado em paralelo com os demais. O texto deve citar a tarefa ou mini-spec, explicar o problema, pedir uma ação específica e dizer qual evidência a sessão deve devolver à Coordenação. Se uma sessão já estiver executando a ação, indique o que acompanhar. Inclua um comando de terminal apenas quando ele for necessário e seu uso puder ser fundamentado no repositório.

RESTRIÇÕES

- Evite presumir acesso a outras sessões, declarar uma mini-spec revisada com base apenas no reporte ou tratar pendências antigas como atuais sem conferir a fonte.
- Limite a revisão ao que pode afetar implementação, integração, escopo ou aceite. Indique sugestões editoriais apenas quando mudarem o entendimento da especificação.
- Entregue os prompts para que eu os encaminhe. Preserve os arquivos, o código e os estados das sessões durante a revisão.

FORMATO DE SAÍDA

Responda em Markdown. Comece com um resumo de até cinco linhas que responda “Preciso revisar alguma coisa?” e “Preciso mandar algum prompt agora?”. Em seguida, apresente:

1. Acompanhamento das sessões — tabela com sessão, estado verificado, última evidência, bloqueio e próximo passo.
2. Revisão das mini-specs — tabela com tarefa, artefato, parecer, ajuste ou decisão necessária e responsável.
3. Decisões para [integrante de IA e Dados] — somente o que depende dele, em ordem de impacto.
4. Prompts para encaminhar — um bloco copiável por sessão que precise de ação, com a ordem de envio indicada.

Se nenhuma decisão ou mensagem for necessária, diga isso explicitamente e informe qual é o próximo marco verificável.
````

Depois dos ajustes, a IA perguntou se podia enviar as quatro branches à `develop` e, em seguida, atualizar a especificação e este histórico. A equipe respondeu "Sim, pode enviar" às duas perguntas.

### P23: situação do projeto no charter

- **Data:** 12/12/2026, às 13h10
- **Origem:** pedido da equipe.

```text
atualize a situação do projeto no charter
```

### P24: registro de uso do assistente

- **Data:** 12/12/2026, às 13h00
- **Origem:** na sessão de provedores (P18), a equipe respondeu "Aprovar MS-5" depois de ler a mini-spec. Ela separa o que depende do login do que pode ser feito antes. Às 13h05, a coordenação enviou o texto abaixo.

````text
MS-5: parecer da Coordenação e nova base na develop.

Vi que a equipe aprovou a MS-5 na sua sessão às 13h00 e que P1 a P5 já estão no commit afb1fc3. A Coordenação concorda com as três recomendações:
1. Custo estimado pelo preço do plano pago. Já está em `docs/spec.md`, com `latencia_p95_ms` nulo sem interações e o filtro de dado pessoal nos itens.
2. P1 a P5 antes do backend: de acordo. Só acrescente a `portas.py`, `configuracao.py` e repositórios; não renomeie nem mude o que já existe.
3. A dependência de acesso deve entregar o hash da sessão, o papel e as permissões. O pedido ao responsável pelo backend vai pela equipe.

A develop no GitHub está em 7183469: as quatro frentes (3980e2a) mais a spec e o histórico atualizados. Teste a junção da sua branch com ela, em cópia descartável. Não comece P6 a P8 nem crie rota sem login.

Continuam valendo: commits só na sua branch, sem push e sem merge na develop.

Devolva: commit final, resultado dos testes de `Backend/` e `IA/` já com a develop junto, a lista de arquivos de `Backend/` alterados e o que ficou pendente.
````

Às 13h07, a equipe pediu à coordenação:

```text
Revise o commit afb1fc3 e envie à develop
```

### P25: sugestão de redação da meta

- **Data:** 12/12/2026, às 13h13
- **Origem:** a coordenação sugeriu cortar a função, e a equipe respondeu "Não tire. Por que deveríamos tirar?". Depois, autorizou a execução com "Sim, pode liberar". O texto abaixo foi redigido pela coordenação e enviado à sessão de provedores.

````text
IA-05 (sugestão de redação) liberada pela equipe: faça agora só a parte de `IA/`.

Parta da develop atual (0f9389a ou mais nova), em branch nova. Leia em `docs/spec.md` a H7 (CA7.1 a CA7.3), o contrato da sugestão e as regras RN30 a RN33.

1. Escreva `docs/mini-specs/MS-7-sugestao-de-redacao.md`, com no máximo uma página: entrada, saída, validação, o que acontece quando os dois provedores falham (o texto original permanece), o que espera a rota e a tela, critérios e testes. A equipe já autorizou a execução; não pare para aprovação, a menos que a spec deixe uma decisão de produto em aberto.
2. Programe em `IA/`, reaproveitando os provedores, o limite de 8 s, a ordem Groq e Gemini e o filtro de dado pessoal já prontos. Não mude o comportamento do assistente.
3. Teste sem internet: sucesso, cada provedor falhando, os dois falhando, sugestão reprovada e texto com dado pessoal.

Fora desta etapa: rota, tela e qualquer arquivo de `Backend/` ou `Frontend/`. Continuam valendo: commits só na sua branch, sem push, sem nomes de integrantes, sem chaves e sem linhas de coautoria. Não edite `docs/spec.md` nem `docs/prompts.md`.

Devolva: commit, resultado de todos os testes de `IA/`, o que falta para a rota e a tela, e textos curtos para `spec.md` e `prompts.md`.
````

Na mesma sessão, a IA perguntou como separar as sugestões das perguntas no registro de uso e se podia criar a coluna naquele momento. A equipe respondeu "Sim, com coluna" e "Criar agora". À coordenação, respondeu "Sim, revise e junte" e, depois da correção, "Sim, pode enviar".

### P26: blueprint em Markdown e regra de atualização

- **Data:** 12/12/2026, às 13h13
- **Origem:** pedido da equipe à sessão de coordenação.

````text
PERSONA

Assuma o papel de um engenheiro de software com 10 anos de experiência em documentação técnica versionada e acompanhamento de projetos. Escreva em português brasileiro, com linguagem objetiva para os integrantes do Hackathon que vão usar e manter o blueprint durante a execução do MVP.

CONTEXTO

O planejamento do MVP está em `[pasta do hackathon]\Estudos\blueprint-mvp.pdf`. Quero uma versão Markdown no mesmo repositório para servir de contexto para novas sessões de trabalho e acompanhar o que está sendo feito, como está sendo feito e o que já foi validado.

TAREFA

1. Leia o PDF inteiro e converta seu conteúdo para `Estudos/blueprint-mvp.md`. Preserve a hierarquia de títulos, as tabelas, os identificadores, as sprints, as tarefas, as histórias de usuário, os requisitos, os critérios de aceite, os testes e as demais seções que constarem no original. Ajuste a formatação para a leitura em Markdown e adicione um link relativo para o PDF. Quando algum trecho for ilegível ou ambíguo, sinalize o ponto e a página de origem.

2. Inclua no Markdown uma seção de acompanhamento da execução. Use os identificadores do blueprint para vincular os registros ao planejamento. Para cada atualização, registre a tarefa, o responsável, a data, o status, o que foi feito, como foi feito e a evidência disponível. Acrescente bloqueios ou próximos passos quando forem relevantes. Use apenas evidências verificáveis para preencher o estado inicial. Se o Markdown já existir, preserve as atualizações feitas pela equipe.

3. Registre uma regra de colaboração no `AGENTS.md` da raiz ou no arquivo equivalente de instruções gerais já adotado pelo repositório. Se esse arquivo não existir, use o `AGENTS.md` da raiz. A regra deve determinar que o integrante que executou uma tarefa atualize `Estudos/blueprint-mvp.md` assim que concluir o trabalho, antes de marcar ou comunicar a tarefa como concluída. A atualização deve descrever o que foi feito, a abordagem usada e a validação realizada. Se houve avanço parcial ou a tarefa ficou bloqueada, registre o ponto em que parou, a pendência e o próximo passo. Inclua no blueprint um link para essa regra.

4. Confira a entrega. Compare os títulos, as tabelas e os identificadores do Markdown com o PDF. Verifique se os links relativos funcionam e se a regra indica o arquivo correto, o responsável, o momento da atualização e os campos a preencher.

RESTRIÇÕES

- Preserve o PDF original e as instruções existentes no repositório.
- Evite resumir o blueprint, inferir conclusões a partir do planejamento ou apresentar validações previstas como executadas.
- Limite as alterações ao Markdown do blueprint e ao arquivo que registra a regra de colaboração.

FORMATO DE SAÍDA

Entregue os arquivos no repositório. Na resposta, indique o caminho do Markdown, onde a regra foi registrada, o que foi conferido e quais trechos, se houver, ficaram pendentes de verificação.
````

Depois da conversão, a IA perguntou se podia criar no repositório do GitHub uma versão sem os nomes da equipe. A equipe respondeu "Sim, pode criar".

### P28: personas e impacto no MVP

- **Data:** 12/12/2026, às 13h44
- **Origem:** pedido da equipe à sessão de coordenação.

````text
PERSONA

Assuma o papel de um líder técnico de produto com 10 anos de experiência em sincronização de repositórios Git, análise de personas e planejamento de MVPs com Spec-Driven Development (SDD). Escreva em português brasileiro para a equipe do Hackathon. Fundamente as mudanças em evidências do repositório e transforme a análise de produto em itens verificáveis para a próxima implementação.

CONTEXTO

Estamos trabalhando no MVP do Desafio 1 aplicado à organização “Juntas somos mais fortes”. O repositório de trabalho é “Hackathon PPL-00000001”, dentro do workspace do Hackathon. [integrante de negócios], responsável por Negócios, vai publicar um commit com as personas. Quero sincronizar minha cópia local, entender o impacto dessas personas no MVP e atualizar o `README.md` e o `docs/blueprint-mvp.md`.

Siga o `AGENTS.md` do próprio repositório. O blueprint público em `docs/blueprint-mvp.md` é o registro de acompanhamento da equipe.

TAREFA

1. Sincronize o repositório local. Confirme a raiz Git, a branch de trabalho, o remoto de integração, o upstream e as alterações locais existentes. Busque as referências remotas e incorpore as mudanças da branch de integração pertinente quando a atualização puder preservar o trabalho local e o histórico. Se houver divergência ou sobreposição de alterações, identifique o bloqueio e use as referências remotas para avançar com a análise que for possível. No fim, informe a branch e o commit que ficaram na cópia local.

2. Localize o commit das personas. Procure pelo conteúdo nas referências remotas pertinentes. Confirme o hash, a branch e os arquivos alterados antes de analisar. Se o commit estiver publicado em outra branch, leia o conteúdo a partir dessa referência e indique se ele já entrou na branch de integração. Se ainda não estiver disponível, prossiga com a sincronização e as atualizações documentais sustentadas pelas fontes atuais e deixe a análise das novas personas explicitamente pendente.

3. Traduza as personas em implicações para o MVP. Para cada persona, identifique seu objetivo, suas necessidades e os obstáculos registrados. Relacione esses elementos às histórias, aos requisitos e aos fluxos existentes. Verifique, conforme aplicável, acesso por papel, linguagem, acessibilidade e critérios de aceite. Diferencie o que já está coberto, o que precisa de ajuste para o MVP e o que merece discussão para uma etapa posterior. Para cada ajuste necessário, indique a tarefa ou história afetada, a frente responsável e uma forma de verificar o resultado. Trate mudanças de escopo sem decisão registrada como propostas.

4. Atualize o `README.md`. Incorpore o público atendido, os fluxos relevantes e as referências às personas quando o conteúdo estiver confirmado e acessível na branch documentada. Preserve os comandos e pré-requisitos já corretos. Atualize instruções de execução somente quando uma mudança no repositório as tiver tornado desatualizadas. Descreva como disponível apenas o que puder verificar.

5. Atualize o `docs/blueprint-mvp.md`. Registre o trabalho conforme o `AGENTS.md`, com a função responsável, data e hora de Brasília, status e evidência. Ajuste a linha da tarefa correspondente quando houver uma tarefa existente aplicável. Preserve o planejamento a partir do “Resumo executivo” e os registros anteriores. Use “Mudanças desde o PDF” para alterações de planejamento confirmadas. Registre decisões ainda abertas como pendências, com o impacto e o próximo passo.

6. Confira a entrega. Revise o diff dos dois documentos, verifique os links alterados e confira se as afirmações sobre as personas e sobre o estado do MVP correspondem às fontes. Indique quais próximos itens de implementação estão claros e quais ainda dependem de uma decisão ou integração.

RESTRIÇÕES

- Preserve alterações locais, histórico e branches em uso. Evite reset destrutivo, descarte de arquivos, reescrita de histórico, publicação remota e integração indiscriminada de branches.
- Limite as edições desta etapa ao README e ao blueprint. A análise deve orientar a implementação posterior.
- Evite inventar personas, requisitos, status ou evidências. Nos documentos públicos, identifique responsáveis pela função e mantenha dados pessoais e segredos fora dos registros.

FORMATO DE SAÍDA

Faça a sincronização e as edições no repositório. Entregue um resumo curto em quatro partes:

1. Sincronização local — branch, commit e eventuais pendências.
2. Personas e impacto no MVP — referência do commit e uma tabela compacta com persona, necessidade, cobertura atual, ação e critério de aceite.
3. Documentos atualizados — links para o README e o blueprint, com o que mudou e o que foi conferido.
4. Próximos passos — itens de implementação em ordem de dependência e decisões que ainda precisam ser tomadas.

Se o commit das personas estiver indisponível, identifique a pendência e apresente as etapas que foi possível concluir.

Feche as branchs que não estão sendo usadas ou já foram mergeadas.
````

### P29: andamento das quatro frentes

- **Data:** 12/12/2026, às 14h03
- **Origem:** pedido da equipe à sessão de coordenação.

````text
PERSONA

Assuma o papel de um coordenador técnico de produto e projeto com 10 anos de experiência em acompanhamento de sprints, integração de frentes paralelas e revisão de entregas com Spec-Driven Development (SDD). Escreva em português brasileiro. Use evidências para consolidar o andamento e indique próximos passos que cada responsável possa executar.

CONTEXTO

Estamos executando o MVP do Desafio 1 do Hackathon, aplicado à organização “Juntas somos mais fortes”. A equipe está dividida em quatro frentes:

- [integrante de IA e Dados] — IA e Dados.
- [integrante de backend] — Backend.
- [integrante de frontend] — Frontend.
- [integrante de negócios] — Negócios, Produto e Projeto.

Consulte a sessão “Coordenação Hackathon”, todas as sessões de execução acessíveis e o planejamento do projeto. Use “Estudos Hackathon” como fonte de consulta. No repositório “Hackathon PPL-00000001”, siga o `AGENTS.md` vigente e use `docs/blueprint-mvp.md` para registrar o acompanhamento.

TAREFA

1. Levante as tarefas dos quatro integrantes. Consulte o backlog, as sprints, as mini-specs, os reportes das sessões e os registros do blueprint. Use o planejamento para confirmar escopo e responsabilidade. Cruze os reportes com evidências disponíveis, como commits, branches, arquivos e resultados de testes. Consolide duplicatas pelo identificador da tarefa e indique quais sessões ou fontes ficaram fora da consulta por falta de acesso.

2. Classifique o que falta e o que está parcial para cada integrante. Use os status oficiais do blueprint no registro e aplique os seguintes critérios para organizar a resposta:
   - Faltam — tarefas que ainda exigem execução e para as quais não foi identificado um resultado parcial verificável. Se o início não puder ser confirmado, indique “sem registro” ou “status a confirmar”.
   - Parciais — tarefas com artefato, implementação ou outro resultado verificável que ainda dependa de trabalho, integração, teste, revisão ou aceite. Diga qual etapa falta. Quando a implementação estiver pronta, use a indicação “feita, falta revisão” ou o status equivalente no blueprint.
   - Indique bloqueios dentro da categoria correspondente e aponte a dependência. Use uma única linha por tarefa e exclua das listas de pendências as entregas cuja conclusão esteja confirmada.

3. Priorize os próximos passos. Para cada tarefa aberta, informe identificador, sprint, status, o que já existe, o que falta, evidência e próximo passo. Destaque quais entregas desbloqueiam outras frentes e quais podem avançar em paralelo. Se duas fontes divergirem e a evidência não resolver a diferença, descreva o conflito e indique quem pode confirmá-lo. Preserve as responsabilidades definidas para cada frente.

4. Atualize `docs/blueprint-mvp.md`. Em “Registros”, acrescente no início o que esta sessão efetivamente conferiu, com evidência, data e hora de Brasília e a função do responsável. Em “Situação por tarefa”, atualize o status e a data apenas quando houver evidência que sustente a mudança. Preserve registros anteriores e o planejamento a partir do “Resumo executivo”. Use “Mudanças desde o PDF” apenas para mudanças de planejamento confirmadas. Nos registros públicos, use as funções da equipe no lugar dos nomes.

5. Redija uma mensagem para eu enviar ao grupo do Discord. Escreva na minha voz, em primeira pessoa do singular e em linguagem natural. Resuma o que avancei e o que ainda falta na minha frente. Explique as dependências que afetam o MVP e diga pelo nome o que preciso que [integrante de backend], [integrante de frontend] ou [integrante de negócios] façam ou confirmem, quando houver um pedido concreto. Termine com o que vou retomar ou acompanhar depois dessas contribuições. Entregue a mensagem pronta para copiar e colar.

RESTRIÇÕES

- Evite inventar status, atribuições, avanços, prazos ou resultados de testes. Uma mini-spec pronta comprova a especificação. Uma branch ou um commit, por si só, não comprova integração, teste ou aceite.
- Preserve o histórico do blueprint e os registros dos demais integrantes. Limite as edições ao arquivo solicitado.
- Mantenha senhas, chaves e dados pessoais fora dos registros públicos. Entregue a mensagem para que eu a envie ao Discord.
- Na mensagem, use um tom colaborativo e concentre os pedidos no que destrava o MVP.

FORMATO DE SAÍDA

Entregue três seções em Markdown:

1. Andamento por integrante. Use quatro subseções, uma para [integrante de IA e Dados], [integrante de backend], [integrante de frontend] e [integrante de negócios]. Em cada uma, separe “Faltam” e “Parciais”. Use tabelas compactas com ID, sprint, status, o que falta, evidência e próximo passo. Indique quando uma categoria estiver vazia. Abra com as dependências prioritárias.
2. Blueprint atualizado. Inclua o link do arquivo, as mudanças de status registradas e as verificações que continuam pendentes.
3. Mensagem para o Discord. Entregue um único texto de cerca de 120 a 220 palavras, com parágrafos curtos e pedidos concretos.
````

### P30: correções do login

- **Data:** 12/12/2026, às 14h08
- **Origem:** depois de conferir a BE-02 (P27), a IA perguntou se podia corrigir as pendências do login e juntá-lo à `develop`. A equipe respondeu:

```text
Sim, corrija e junte
```

### P31: rota do assistente

- **Data:** 12/12/2026, às 14h13
- **Origem:** a IA perguntou se podia começar a rota do assistente (IA-04). A equipe respondeu:

```text
Sim, comece
```

### P32: BE-04 e BE-05 em sessões paralelas

- **Data:** 12/12/2026, às 14h21
- **Origem:** pedido da equipe à sessão de coordenação, que abriu uma sessão por tarefa com as mini-specs MS-8 e MS-9.

````text
PERSONA

Assuma o papel de um líder técnico de backend com 10 anos de experiência em coordenação de sessões paralelas, Spec-Driven Development (SDD), Python, FastAPI e integração com PostgreSQL. Escreva em português brasileiro. Conduza as tarefas desde a confirmação do escopo até a implementação e a validação.

CONTEXTO

Estamos trabalhando no MVP do Desafio 1 aplicado à organização “Juntas somos mais fortes”, no repositório “Hackathon PPL-00000001”. [Integrante de backend] concordou que eu, [integrante de IA e Dados], assuma a execução das duas tarefas mencionadas como `B4-04` e `BE-05`. Essa autorização se limita a essas entregas.

Crie exatamente duas sessões de execução, uma por tarefa, ambas com **Opus 5.5, esforço alto**. As duas devem se reportar à “Coordenação Hackathon”. Siga o `AGENTS.md` vigente do repositório.

TAREFA

1. Confirme as tarefas e o ponto de partida. Consulte o blueprint, o backlog, as mini-specs, os registros de coordenação disponíveis e a branch de integração. Verifique se `B4-04` é um identificador válido ou se os registros confirmam que ele se refere a `BE-04`. Se a correspondência continuar ambígua, deixe essa tarefa pendente e avance com `BE-05`. Para cada tarefa confirmada, identifique o escopo, as dependências, o trabalho já existente e quem está mexendo nos mesmos arquivos ou contratos.

2. Crie as duas sessões. Nomeie cada uma com o identificador confirmado e o título da tarefa. Configure e verifique o modelo e o esforço. Passe à sessão a referência do código de partida, as fontes que ela deve ler, o escopo e as dependências conhecidas. Se a configuração solicitada estiver indisponível, informe a limitação e avance com o levantamento que puder ser feito na Coordenação. Preserve a configuração pedida ao criar as sessões.

3. Produza uma mini-spec por tarefa, na localização adotada pelo projeto. Reaproveite uma mini-spec existente quando ela já cobrir a entrega. Registre objetivo, escopo, requisitos e histórias vinculados, interfaces, regras de negócio, dependências, critérios de aceite e testes. Identifique arquivos e contratos compartilhados. Quando uma decisão puder afetar as duas sessões, alinhe-a na Coordenação antes das alterações conflitantes.

4. Implemente as duas tarefas a partir das mini-specs. Preserve o trabalho já realizado e siga as fronteiras e convenções do repositório. Separe as alterações por tarefa para facilitar a revisão. Execute em paralelo o que for independente e ordene o trabalho quando uma entrega alterar um contrato ou componente compartilhado. Se uma dependência externa impedir parte da implementação, conclua o escopo independente e registre com precisão o que falta.

5. Valide e consolide. Execute as verificações existentes pertinentes a cada critério de aceite e acrescente cobertura apenas quando houver um cenário relevante ainda sem teste. Confira também a compatibilidade entre as duas entregas. Peça a cada sessão um reporte com mini-spec, arquivos alterados, critérios atendidos, testes executados, resultados e pendências. Atualize `docs/blueprint-mvp.md` conforme o `AGENTS.md` antes de comunicar a conclusão, usando a função no registro público e preservando os registros anteriores.

RESTRIÇÕES

- Limite as mudanças às duas tarefas confirmadas e às dependências diretamente necessárias. Preserve as demais atribuições da equipe.
- Evite duplicar trabalho em andamento, sobrescrever alterações locais ou ampliar o escopo para resolver dependências de outras frentes.
- Use o identificador confirmado nas sessões, mini-specs e registros. Evite registrar validações que não foram executadas ou publicar alterações sem autorização.

FORMATO DE SAÍDA

Entregue uma tabela com uma linha por tarefa e as colunas “Tarefa confirmada”, “Sessão e configuração”, “Mini-spec”, “Implementação”, “Validação” e “Pendências”. Inclua links para os artefatos e indique quais critérios de aceite foram demonstrados. Se alguma sessão ou tarefa não puder avançar, descreva o bloqueio concreto e o que foi possível concluir.
````

### P33: lacunas e correções da BE-03

- **Data:** 12/12/2026, às 14h23

```text
Crie uma sessão para o preenchimento das lacunas da BE-03 e com as correções.
```

### P34: telas em paralelo

- **Data:** 12/12/2026, às 14h29
- **Origem:** pedido da equipe. A coordenação escolheu FE-04, FE-05 e FE-07 e abriu uma sessão para cada tela. No texto, o nome da pessoa do frontend foi trocado pela função.

```text
[Integrante de frontend] está fazendo apenas a FE-01 e a FE-02, quais podemos adiantar? Selecione 3.
```

### P35: revisão da BE-06

- **Data:** 12/12/2026, às 14h33
- **Origem:** pedido da equipe, com o nome da pessoa do backend trocado pela função.

```text
[Integrante de backend] fez merge da B-06, revise e corrija se necessário.
```

### P36: tela de login e navegação por permissão

- **Data:** 12/12/2026, às 14h
- **Origem:** pedido da equipe à sessão de Frontend, após a apresentação do plano da FE-01.

```text
Você é um desenvolvedor front-end, use as informações em todos os arquivos md e a cada plano de execução criado cheque comigo se o resultado está correto e siga com o plano inicia de FE-01
```

### P37: FE-02 · tela da entrevista

- **Data:** 12/12/2026, por volta das 14h20
- **Origem:** pedido da equipe à sessão de Frontend.

```text
Pronto, agora que finalizamos a parte inicial de login inicialmente formulada pelo FE-01, mantenha o seu papel de desenvolvedor front-end e passe para os requisitos da FE-02, cheque as dependências iniciais se foram todas formadas siga para a geração, testando features e aplicando boas práticas de desenvolvimento e tudo mais, siga as orientações dos documentos em nosso trabalho e me requisite a cada decisão ou aplicação sendo feita no processo.

1. Use as indicações nos documentos, blueprint, spec e etc...
2. Faça registros no AGENTS.md e em todos os arquivos que requerem modificação a cada iteração
3. E confira a entrega.
4. A cada feito ou aplicação me requisite para saber se o trabalho está certo ou não

Ao finalizar me faça uma explicação completa do que foi feito e ao meu comando commite no github.

(Crie uma branch nova para essa aplicação, com o nome dela em específico como eu fiz para o FE-01)
```

A equipe escolheu reaplicar a FE-01 sobre a `develop` atual na nova branch e aprovou o fluxo de implementação da entrevista.

### P38: tela Matriz em sessão própria

- **Data:** 12/12/2026, às 14h37
- **Origem:** pedido da equipe; a coordenação abriu uma sessão para a FE-03.

```text
Também podemos adiantar a tela FE-03?
```

### P39: integração do login às telas

- **Data:** 12/12/2026, às 14h46
- **Origem:** pedido da equipe. O nome da pessoa do frontend foi trocado pela função. A integração foi feita na própria sessão de coordenação, porque já estava em andamento.

```text
[Integrante de frontend] vai subir a FE-01, está com conflitos, revise e corrija rapidamente e integre às demais telas. Crie uma sessão Opus 5.5 alto para isso.
```

### P40: atualização dos documentos

- **Data:** 12/12/2026, às 14h47
- **Origem:** dois pedidos seguidos da equipe à sessão de coordenação.

```text
Atualize prompts.md e spec.md

Atualize o readme e o blueprint. O que já podemos testar em localhost?
```

### P41: pedidos da sessão de backend

- **Data:** 12/12/2026, registrados às 14h49
- **Origem:** textos enviados pela pessoa do backend, na ordem em que foram registrados. O nome foi trocado pela função.

```text
Estou responsável pelo backend e me chamo [integrante de backend]. Estou na branch BE-01 · Publicar o contrato da API. Implemente o proto-prompt.

sou responsável pelo backend. Implemente BE-02 · Login, sessão e verificação de permissão. use o proto-prompt.

sou responsável pelo backend. Implementesou responsável pelo backend. Implemente BE-03-·-Regras-e-rotas-da-entrevista-e-das-metas. Use o proto-prompt.

No projeto, O mascote permite que o usuário peça dicas de gestao de projetos? Isso está implementado?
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

### P17

- **Resultado:** inventário das tarefas de IA e Dados e plano de quatro frentes paralelas, mantidos fora deste repositório. O contrato do assistente foi escrito primeiro, porque as outras frentes dependiam dele.

### P18

- **Resultado:** pacote `assistente_ia` em `IA/`, com contrato (MS-1), adaptadores do Groq e do Gemini e fluxo em LangGraph. Cada provedor tem uma tentativa e 8 segundos no total.
- **Testes:** 85, sem internet, contra um servidor HTTP local falso. Cobrem os gatilhos G1 a G8, a queda dos dois provedores e o log sem chave, pergunta ou resposta.
- **Corrigido na revisão:** um telefone escrito em uma ata chegava ao provedor. O fluxo passou a retirar esses itens.
- **Pendência:** o teste com os provedores reais depende das chaves. A rota do assistente ainda não existe.

### P19

- **Resultado:** filtro de dados pessoais, identificação da intenção, validação da resposta e resposta por regra (MS-4).
- **Corrigido na revisão:** o validador aceitava "tarefa concluída" para uma tarefa a fazer, "Quando é a feira?" ficava sem intenção e "Quantas tarefas faltam?" era tratada como pergunta sobre atendimentos.
- **Limites conhecidos:** recusa respostas corretas que somam, calculam porcentagem ou citam juntas uma tarefa concluída e outra a fazer. Nesses casos, o próximo da ordem responde.

### P20

- **Resultado:** módulo único de senha com `scrypt`, três contas de demonstração na carga do cenário (MS-2) e busca nos registros que liga "reunião" a "reuniões" (primeira parte da MS-3). O esquema do banco não mudou.
- **Testes:** 130 testes da API passaram. Duas cargas dão o mesmo estado, e a carga sem `SENHA_DEMO` é recusada sem apagar nada.
- **Pendência:** o contexto do assistente espera o login, as metas, a semana e o painel.

### P21

- **Resultado:** roteiro de avaliação e de clone limpo (MS-6), 20 casos, planilhas vazias para dois avaliadores e uma conferência inicial das exigências do edital.
- **Pendência:** nenhuma avaliação foi executada. Ela depende da rota do assistente e da integração das telas.

### P22

- **Resultado:** cinco mini-specs revisadas, quatro conflitos entre elas resolvidos e três falhas reproduzidas e corrigidas. As quatro frentes foram juntadas à `develop` no commit `3980e2a`.
- **Testes depois da junção:** 186 de `IA/`, 130 da API e 4 da web passaram. O `gitleaks` não encontrou segredos nos commits.
- **Pendência:** o assistente ainda não funciona de ponta a ponta.

### P23

- **Resultado:** `docs/charter.md` separa o que está pronto do que falta, conforme a `develop` no commit `7183469`.
- **Conferido:** a API tem só a rota `/api/modelos`, e as telas Entrevista, Matriz e Painel ainda não têm função. O documento continua em uma página A4.
- **Pendência:** atualizar de novo antes da entrega.

### P24

- **Resultado:** configuração dos provedores, custo estimado, gravação das interações sem texto e casos de uso de perguntar, avaliar e medir (MS-5). O commit `afb1fc3` foi revisado e entrou na `develop` como `0f9389a`.
- **Testes depois da junção:** 168 da API e 186 de `IA/` passaram.
- **Corrigido na revisão:** a mini-spec citava o nome de um integrante, retirado antes do envio.
- **Pendência:** a rota espera o login, e o contexto real espera as metas, a semana e o painel.

### P25

- **Resultado:** sugestão de redação em `IA/` (MS-7), que reaproveita o fluxo do assistente, e coluna `tipo` em `interacoes_ia`. Bancos antigos recebem a coluna sem perder dados.
- **Corrigido na revisão:** com certos números de quatro algarismos na meta e no objetivo, a busca por dado pessoal se confundia e a função parava com erro. A correção tem um teste que falhava antes dela (`e58815e`).
- **Testes depois da junção:** 223 de `IA/`, 172 da API e 4 da web passaram.
- **Pendência:** rota, tela e teste com os provedores reais.

### P26

- **Resultado:** `docs/blueprint-mvp.md`, com o conteúdo do PDF e o acompanhamento por tarefa, e `AGENTS.md`, com a regra de atualizá-lo ao terminar cada tarefa. O PDF e a primeira conversão, que citam nomes, ficam fora deste repositório.
- **Conferido:** os 192 identificadores do PDF aparecem o mesmo número de vezes no Markdown, e nenhum link interno está quebrado.

### P28

- **Resultado:** README com público e fluxo previsto, e blueprint com o impacto de cada persona, ajustes propostos e decisões abertas. Escopo e papéis não mudaram.

### P29

- **Resultado:** situação das 33 tarefas conferida no GitHub e registrada no blueprint.
- **Conferido:** o Groq respondeu a perguntas fictícias em um teste real. O Gemini recusou a chave, e a regra do sistema respondeu no lugar.

### P30

- **Resultado:** login ajustado para o assistente, a web e o formato único de erro (`6d23115`).
- **Testes:** 186 da API e 4 da web passaram. Entrar, consultar e sair funcionaram pela API e pelo Vite.

### P36

- **Resultado:** formulário de login, recuperação e encerramento de sessão, navegação por permissão e retorno ao login após 401 em uma tela autenticada. A interface segue o contrato de sessão documentado.
- **Conferido:** 15 testes do Frontend passaram com chamadas simuladas e a aplicação compilou.
- **Pendência:** revisão da equipe, checagem em 360 px e integração com a rota de sessão e seus tipos gerados pelo OpenAPI.

### P37

- **Resultado:** `FE2-TelaDaEntrevista` com a base atualizada e a tela da entrevista ligada ao contrato de leitura e gravação do plano.
- **Conferido:** 24 testes do Frontend passaram, a aplicação compilou e a primeira pergunta abriu no Chrome com a API simulada da prévia.
- **Pendência:** aceite da interface e validações com PostgreSQL, por teclado e em 360 px.
