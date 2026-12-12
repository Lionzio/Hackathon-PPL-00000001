# Personas e Matriz de Priorização de Produto (MVP Hackathon)
**Contexto:** Plataforma de Suporte ao Gerenciamento de Projetos e Processos para ONGs e OSCs.

---

## Lado A: Usuários Operacionais da ONG (Quem alimenta e usa o sistema)

### 1. Rosângela (46 anos) — A Liderança-Faz-Tudo
* **Papel no Produto:** Usuária Decisora / Admin.
* **Perfil:** Fundadora ou presidente operacional. Configura os projetos, aprova despesas, acompanha o panorama geral da ONG e apresenta resultados para parceiros.
* **Contexto de Uso:** Acessa a plataforma entre reuniões, no celular durante visitas ao território ou à noite no computador. Tem pouquíssimo tempo e baixa tolerância a sistemas complexos estilo ERP corporativo.
* **Job-to-be-Done (JTBD):** *"Quando abro o sistema, quero saber em pouco tempo se algum projeto está com dinheiro acabando, tarefa atrasada ou prestação de contas pendente, sem precisar cobrar minha equipe no WhatsApp."*
* **Requisitos de MVP:**
  * **Dashboard "Semáforo" (Visão Executiva):** Saldo por projeto, prazos de entrega e alertas de risco em linguagem simples (sem jargão técnico).
  * **Aprovação em 1 clique:** Fluxo rápido para autorizar compras ou pagamentos solicitados pela equipe.
  * **Gerador automático de resumo executivo:** Exportação limpa para apresentar em reuniões com conselheiros ou doadores.

### 2. Sônia (52 anos) — O Apoio Administrativo-Contábil
* **Papel no Produto:** Usuária de Conformidade / Auditora Interna.
* **Perfil:** Assistente administrativa acumulada ou contadora externa terceirizada. Organiza notas fiscais, confere orçamentos e fecha a prestação de contas.
* **Contexto de Uso:** Usa o **desktop**, trabalha com prazos rígidos e precisa cruzar movimentação bancária com as entregas físicas do projeto.
* **Job-to-be-Done (JTBD):** *"Quando chega o período de prestação de contas, quero baixar um dossiê organizado por projeto e rubrica, com todas as notas fiscais e evidências já validadas, sem ter que caçar arquivos soltos em grupos de mensagens."*
* **Requisitos de MVP:**
  * **Trava preventiva de gasto (Checklist de Compliance):** O sistema avisa antes da compra se aquela rubrica exige 3 orçamentos ou regra específica do edital.
  * **Exportação em lote ("Pacote Prestação de Contas"):** Geração automática de ZIP/PDF estruturado por centro de custo/projeto.
  * **Log de pendências:** Visualização rápida de despesas lançadas sem nota fiscal anexada.

### 3. Mariana (34 anos) — A Coordenadora / Gerente de Projetos
* **Papel no Produto:** Usuária Gestora de Projetos (Core User / PM).
* **Perfil:** Formada na área social (Serviço Social, Pedagogia) ou administração, com experiência prática em coordenação. Gerencia múltiplos projetos simultâneos com financiadores diferentes, lidera a equipe de campo e responde pelo cumprimento do cronograma, escopo e indicadores.
* **Contexto de Uso:** Alterna entre o computador no escritório (planejamento, análise de indicadores e redação de relatórios) e o celular em visitas a campo. Precisa conectar a execução da equipe ponta com as exigências técnicas do Marco Lógico/edital.
* **Job-to-be-Done (JTBD):** "Quando gerencio vários projetos ao mesmo tempo, quero visualizar o avanço das metas, redistribuir tarefas da equipe e consolidar os dados de impacto sem precisar cruzar dezenas de planilhas manuais toda semana."
* **Requisitos de MVP:**
    * **Gestão Visual de Projetos (Kanban + Cronograma de Metas):** Visão clara das entregas por etapa, responsáveis e status em tempo real.
    * **Painel de Indicadores (Outputs vs. Outcomes):** Acompanhamento automático do progresso das metas pactuadas (ex.: 75% das oficinas realizadas) alimentado pelos registros da equipe.
    * **Gestão de Riscos e Mudanças (Scope Creep):** Registro rápido de imprevistos em campo para justificar eventuais ajustes de rota aos financiadores.
---

## Lado B: Usuários Externos / Financiadores (Quem consome os dados ou audita o impacto)

*Nota estratégica para o MVP:* Nem todos os investidores precisam de um login complexo, mas a plataforma deve gerar **saídas (outputs) ou portais de transparência** desenhados especificamente para cada perfil.

### 3. Roberto (44 anos) — O Gestor Público / Fiscal de Edital (MROSC)
* **Papel no Produto:** Auditor de Conformidade Legal e Financeira.
* **Perfil:** Servidor público responsável por fiscalizar termos de fomento e colaboração (Lei nº 13.019/2014).
* **Job-to-be-Done (JTBD):** *"Quero verificar rapidamente se cada centavo gasto bate com o Plano de Trabalho aprovado e se há comprovação documental válida, reduzindo o tempo de análise e o risco de apontamento pelo Tribunal de Contas."*
* **Como a Plataforma o atende:**
  * **Espelho do Plano de Trabalho:** Comparativo lado a lado entre Meta Pactuada vs. Meta Executada e Orçado vs. Realizado por rubrica.
  * **Trilha de auditoria:** Histórico rastreável de quem aprovou cada despesa e os comprovantes anexados.

### 4. Camila (37 anos) — A Gerente de Investimento Social Privado (ESG / Institutos)
* **Papel no Produto:** Monitora de Indicadores de Impacto (*Outcomes*).
* **Perfil:** Gestora da área de Sustentabilidade/ESG ou Instituto Empresarial (perfil Censo GIFE).
* **Job-to-be-Done (JTBD):** *"Quero acompanhar indicadores reais de transformação e receber relatórios visuais padronizados para prestar contas à diretoria da empresa sobre o retorno social do nosso investimento."*
* **Como a Plataforma a atende:**
  * **Link de Acompanhamento em Tempo Real (View-Only):** Painel compartilhável com o progresso dos indicadores sem necessidade de relatórios manuais por e-mail.
  * **Conexão com ODS:** Tagging automático das metas do projeto aos Objetivos de Desenvolvimento Sustentável.

---

## Matriz de Priorização para o Pitch e MVP do Hackathon

Para evitar o escopo inchado durante o hackathon, a arquitetura do produto deve girar em torno de **uma fonte única da verdade** que resolve as dores de todos os atores simultaneamente:

| Etapa do Fluxo na Plataforma | Quem executa | O que acontece no sistema | Quem se beneficia na ponta |
| :--- | :--- | :--- | :--- |
| **1. Cadastro do Projeto** | Rosângela + Sônia | Importa metas, prazos e rubricas do edital/doador. | Define as regras de trava e alertas preventivos. |
| **2. Execução em Campo** | Rosângela + Sônia | Registra presença, fotos e recibos via celular em menos de 3 min. | Elimina planilhas paralelas e retrabalho operacional. |
| **3. Validação e Compliance** | Rosângela + Sônia | Sistema cruza recibo com rubrica e sinaliza pendências documentais. | Garante segurança jurídica e evita glosas financeiras. |
| **4. Saída Multiformato** | Automático (Sistema) | Transforma o mesmo dado em **Dossiê Fiscal**, **Dashboard ESG** e **Card de Transparência**. | Atende **Roberto**, **Camila**, **Henrique** e **Patrícia** sem trabalho extra da equipe. |

### Tese Central para o Pitch
> *"Hoje, uma ONG pequena precisa trabalhar quatro vezes para prestar contas a quatro tipos diferentes de financiadores. Nossa plataforma cria uma **fonte única da verdade** e traduz automaticamente esses registros para a linguagem de cada investidor."*