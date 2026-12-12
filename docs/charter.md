# Project Charter — PrIA
- Projeto: PrIA
- Solução: MVP de Hackathon — Plataforma Web Mobile-First com IA Semi-Agêntica
- Contexto: Desafio de Inovação Tecnológica para o Terceiro Setor (ONGs e OSCs)
- Versão: 1.1

## Visão e Tese Central
Eliminar o retrabalho operacional e a falta de planejamento estratégico nas Organizações da Sociedade Civil (OSCs), criando uma fonte única da verdade onde o planejamento conversacional e os registros simples do dia a dia se transformam em gestão visual, alertas de risco e prestação de contas para investidores e órgãos fiscalizadores.

O PrIA busca transformar a gestão de projetos sociais em uma atividade mais simples, acessível e orientada à execução, permitindo que gestores de ONGs respondam a perguntas objetivas e obtenham um plano de ação claro sobre o que precisa ser feito a cada semana.

## Justificativa e Problema
Organizações da Sociedade Civil (OSCs) possuem alto engajamento com suas causas, mas frequentemente operam sem planejamento estratégico estruturado, sem visibilidade da capacidade real de horas da equipe e sem gestão preventiva de riscos.

Paralelamente, sofrem com o chamado "efeito retrabalho múltiplo": precisam organizar e formatar os mesmos dados operacionais e financeiros de diferentes maneiras para atender às exigências de editais públicos (MROSC), investidores privados (ESG) e diretoria interna.

Esse cenário gera:

- Sobrecarga administrativa e operacional.
- Dificuldade de acompanhar metas e resultados.
- Falta de visibilidade sobre a capacidade e disponibilidade da equipe.
- Riscos de atrasos, inconsistências e glosas financeiras.
- Dificuldade de demonstrar resultados e impacto social.
- Redução do tempo disponível para as atividades diretamente relacionadas à causa social.

O PrIA pretende reduzir esses problemas por meio de uma plataforma única que conecta planejamento, execução, acompanhamento e transparência.

## Beneficiários
### Beneficiários diretos
- Gestores e coordenadores de projetos de ONGs e OSCs, especialmente aqueles com pouca familiaridade com ferramentas tecnológicas.
- Pessoas voluntárias que participam da execução e do acompanhamento das ações.
- Equipes administrativas responsáveis pela organização documental e prestação de contas.

### Beneficiários indiretos
- Comunidades atendidas pelas iniciativas das ONGs.
- Instituições financiadoras e parceiros sociais, que passam a ter maior transparência sobre a aplicação dos recursos e os resultados alcançados.

## Solução Proposta
O PrIA será uma aplicação web responsiva, com abordagem Mobile-First, na qual a gestão responde a perguntas simples e recebe como resultado um planejamento estruturado, com metas, tarefas e prioridades semanais.

A plataforma utilizará inteligência artificial de maneira semi-agêntica para apoiar a organização das informações, enquanto regras determinísticas serão responsáveis pelas validações operacionais e pelos alertas de risco.

O objetivo é que o gestor consiga transformar uma conversa simples em um plano de ação executável, sem precisar dominar metodologias complexas de gestão de projetos.

### Escopo do MVP (In-Scope)
1. Aplicação Web Responsiva (Mobile-First)

Interface simplificada, adequada a usuários com baixa familiaridade tecnológica, oferecendo um ambiente centralizado para acompanhamento de projetos, tarefas, registros e alertas.

2. Assistente Conversacional Semi-Agêntico (Texto)

Chatbot guiado por perguntas estruturadas e interações com botões, capaz de:

- Apoiar a definição de objetivos e metas.
- Transformar objetivos em tarefas semanais.
- Considerar as horas disponíveis da equipe.
- Organizar prioridades e prazos.
- Registrar imprevistos e informações de execução.

3. Motor de Regras e Alertas de Risco

Cruzamento automático de informações para identificar situações que exigem atenção, incluindo:

- Horas planejadas versus capacidade disponível da equipe.
- Tarefas atrasadas e metas não cumpridas.
- Pendências de documentação e comprovantes fiscais.
- Inconsistências básicas de orçamento e rubricas.
- Situações que possam comprometer a execução do projeto.

4. Visão Estendida para Auditor e Investidor (Fonte Única da Verdade)

A partir dos mesmos registros operacionais, a plataforma deverá permitir diferentes perspectivas de acompanhamento:

- Visão Fiscal/MROSC: espelho de orçamento previsto versus realizado, trilha de aprovação e organização dos comprovantes.
- Visão Investidor ESG: painel de visualização (view-only), com progresso das metas e indicadores relacionados aos Objetivos de Desenvolvimento Sustentável (ODS).

### Fora do Escopo (Out-of-Scope)
Não fazem parte desta versão do MVP:

- Comandos de voz ou transcrição de áudio.
- Integração com API oficial ou não oficial do WhatsApp. As notificações ocorrerão dentro da própria plataforma.
- Substituição de sistemas contábeis oficiais, incluindo ERP fiscal, emissão de notas fiscais e assinatura digital com certificado ICP-Brasil.
- Integração bancária automática (Open Finance).
- Integrações complexas com sistemas externos de editais e órgãos fiscalizadores.
- Utilização de dados pessoais ou sensíveis reais durante a demonstração do hackathon.

## Premissas e Restrições
### Premissas
- O protótipo utilizará exclusivamente dados fictícios durante o desenvolvimento e a demonstração do hackathon.
- O MVP será desenvolvido priorizando software de código aberto, ferramentas gratuitas e serviços com planos gratuitos.
- A aplicação deverá funcionar localmente em um computador, sem dependência de infraestrutura paga para a demonstração.
- A arquitetura de inteligência artificial utilizará modelos gratuitos, com uma estratégia de fallback para garantir a continuidade das funcionalidades.
- A gestão da ONG conseguirá reservar um momento por semana para atualizar as tarefas e acompanhar o planejamento, premissa que deverá ser validada durante o piloto.
- A adoção pela equipe dependerá de interações curtas, preferencialmente inferiores a três minutos, e linguagem livre de jargões técnicos.
- A plataforma deverá permitir a evolução da arquitetura sem dependência estrutural de um único provedor de IA.

### Restrições
- Prazo limitado de desenvolvimento, característico de um hackathon.
- Escopo reduzido, priorizando um fluxo funcional de ponta a ponta.
- Interação exclusivamente via interface web e texto.
- Disponibilidade e limites de utilização dos modelos gratuitos dependem das políticas dos respectivos provedores.
- A hospedagem e a operação em produção não fazem parte da infraestrutura garantida nesta etapa.

## Arquitetura de Inteligência Artificial e Estratégia de Fallback
O PrIA adotará uma arquitetura de IA desacoplada dos provedores de modelos, permitindo substituir ou adicionar modelos sem necessidade de alterações significativas na lógica de negócio da aplicação.

A estratégia busca reduzir custos, evitar dependência de um único fornecedor e garantir que as funcionalidades essenciais continuem disponíveis mesmo quando os serviços de IA estiverem indisponíveis ou atingirem seus limites gratuitos.

### Hierarquia de Fallback
A aplicação seguirá a seguinte ordem de processamento:

1. Nível 1 — Modelo gratuito de IA 1

Primeira opção para processamento de linguagem natural, interpretação das respostas do usuário, organização de informações e apoio à construção do planejamento.

2. Nível 2 — Modelo gratuito de IA 2

Será acionado automaticamente caso o primeiro modelo esteja indisponível, apresente falhas ou atinja limites de utilização.

3. Nível 3 — Processamento determinístico

Última camada de fallback, baseada em regras de negócio, validações programadas e fluxos estruturados, sem dependência de modelos de inteligência artificial.

Esse nível deverá preservar as funcionalidades essenciais do MVP, como:

- Organização de informações em estruturas previamente definidas.
- Validação de campos obrigatórios.
- Aplicação de regras de planejamento.
- Identificação de atrasos e pendências.
- Cálculo de horas e indicadores.
- Geração de respostas padronizadas a partir de regras predefinidas.

### Diretrizes Arquiteturais
- Implementar uma camada de abstração para comunicação com os modelos de IA.
- Evitar dependência direta da aplicação em APIs específicas de fornecedores.
- Centralizar o gerenciamento de erros, limites e indisponibilidade dos provedores.
- Priorizar regras determinísticas para cálculos, validações fiscais e alertas operacionais.
- Não permitir que a IA aprove despesas ou tome decisões fiscais de maneira autônoma.
- Manter a possibilidade de revisão humana das informações estruturadas pela IA.

Princípio central: A inteligência artificial melhora a experiência de interação, mas não deve ser um ponto único de falha para a operação do PrIA.

## Custos e Recursos Financeiros
A estratégia financeira do PrIA será baseada na utilização de tecnologias gratuitas ou de baixo custo, reduzindo ao mínimo as despesas necessárias para desenvolver e validar a solução.

### Custos com Inteligência Artificial
Não estão previstos custos com consumo de modelos de IA durante o desenvolvimento e a operação planejada do MVP.

A aplicação utilizará exclusivamente modelos com opções de utilização gratuita, seguindo a estratégia de fallback descrita na seção anterior:

- Modelo gratuito de IA 1.
- Modelo gratuito de IA 2.
- Processamento determinístico, sem utilização de IA.

Dessa forma, caso um provedor apresente indisponibilidade ou atinja seu limite de utilização gratuita, a aplicação poderá recorrer às alternativas disponíveis sem exigir a contratação imediata de um serviço pago. Essa estratégia permite manter os custos de processamento de IA em zero durante a execução planejada do MVP, desde que os provedores e suas respectivas modalidades gratuitas permaneçam disponíveis e atendam aos requisitos de utilização.

### Custos de Infraestrutura
Os custos previstos estão concentrados na infraestrutura necessária para disponibilizar e manter a plataforma em funcionamento.

Os principais itens são:
- Banco de dados
- Hospedagem
- Domínio

Sempre que possível, serão priorizados planos gratuitos (free tiers), ferramentas de código aberto e serviços com escalabilidade sob demanda.

### Premissas Financeiras
- Durante o hackathon, o desenvolvimento e a demonstração deverão ocorrer localmente, utilizando ferramentas gratuitas.
- Não haverá contratação obrigatória de planos pagos de IA.
- Os custos de infraestrutura serão avaliados conforme a necessidade real de disponibilização da plataforma.
- A hospedagem, o suporte e a manutenção em produção não estão contemplados nesta etapa.
- Eventuais contratações de serviços pagos dependerão de avaliação de custo-benefício.
- O crescimento da base de usuários poderá exigir revisão dos recursos de infraestrutura e do orçamento operacional.

Resumo financeiro: O PrIA não prevê custos com modelos de IA na arquitetura planejada para o MVP. Os custos recorrentes, quando a solução for disponibilizada em produção, estarão concentrados principalmente em infraestrutura, como banco de dados, hospedagem, domínio e armazenamento.

## Riscos e Estratégias de Mitigação
- A equipe da ONG não adotar o sistema
- Dados pessoais chegarem aos modelos de IA
- IA gerar informações incorretas	Decisões baseadas em dados inconsistentes
- Indisponibilidade de um provedor de IA
- Limites de utilização gratuita dos modelos
- Alteração das políticas dos provedores gratuitos
- Custos de infraestrutura acima do esperado
- Prazo curto para desenvolvimento.
- Excesso de funcionalidades na demonstração

## Critérios de Sucesso do MVP
O MVP será considerado bem-sucedido quando demonstrar, de maneira integrada, que é possível transformar informações simples fornecidas pelo gestor em um planejamento estruturado e acompanhável.

- Simplificar o planejamento
- Organizar a execução
- Monitorar a capacidade da equipe
- Prevenir riscos
- Garantir continuidade operacional
- Facilitar a transparência
- Demonstrar acessibilidade

## Próximos Passos e Validação
Após a conclusão do MVP, estão previstas as seguintes atividades:

- Validação com a ONG: revisar as perguntas do assistente, os modelos de planejamento, os papéis de usuários e as necessidades reais da organização.
- Definição de uma pessoa de referência: selecionar um representante da ONG para acompanhar a utilização da plataforma e orientar a equipe.
- Preparação do piloto: escolher uma ação real, como a organização de uma feira ou atividade comunitária, para validar o fluxo de planejamento e execução.
- Execução de piloto de 30 dias: acompanhar a utilização da plataforma, registrando metas concluídas, tarefas entregues no prazo e tempo dedicado ao planejamento.
- Avaliação de segurança e infraestrutura: antes de utilizar dados reais, revisar os requisitos de proteção de dados, o tratamento de informações pessoais, os provedores de IA, as cópias de segurança e a hospedagem.
- Avaliação financeira: estimar os custos de infraestrutura, manutenção e suporte com base nos resultados do piloto.
- Decisão de continuidade: avaliar os resultados e definir a evolução do PrIA, considerando sua sustentabilidade técnica, operacional e financeira.

## Visão de Evolução e Sustentabilidade
Após a validação do MVP, o PrIA poderá evoluir para um modelo de sustentabilidade baseado em patrocínio institucional e disponibilização de licenças para organizações sociais.

### Modelo B2B2C / Patrocínio Institucional
Institutos empresariais, fundações, gestores de editais e empresas com agenda ESG poderão financiar o acesso à plataforma para as ONGs apoiadas.

Em contrapartida, terão acesso a informações estruturadas de acompanhamento, indicadores de impacto e maior transparência sobre a aplicação dos recursos.

### Modelo Freemium para ONGs
A plataforma poderá oferecer:

- Plano gratuito para planejamento básico e gestão de tarefas.
- Planos subsidiados ou financiados por instituições parceiras.
- Recursos avançados para múltiplos projetos.
- Trilhas ampliadas de auditoria e prestação de contas.
- Portais personalizados de transparência e acompanhamento.
- A evolução comercial dependerá da validação do valor entregue às organizações e da avaliação dos custos reais de operação.

Princípio orientador do projeto: O PrIA deve simplificar a gestão de quem transforma a realidade social. A tecnologia, a inteligência artificial e a automação devem trabalhar a favor das pessoas, reduzindo burocracia, aumentando a transparência e permitindo que as organizações dediquem mais tempo à sua missão.