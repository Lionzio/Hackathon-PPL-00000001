# Especificação e requisitos

> **Situação: proposta, aguardando validação de produto** (ver [Decisões a validar](#decisões-a-validar)). Nenhuma das histórias H1 a H13 funciona de ponta a ponta ainda. Existem a base da API e da web, o banco, os repositórios, a carga do cenário com as contas de demonstração e, em `IA/`, os provedores, a validação e a resposta por regra do assistente e a sugestão de redação, ainda sem rota nem tela. O detalhe de cada parte do assistente e dos dados está nas [mini-specs](mini-specs/).

**Fontes.** `[E 7.1]`: item do edital nº 01/2026. `[D1.2]`: requisito 2 do Desafio 1. `[ONG 2]`: slide 2 da apresentação da organização. O que não tem fonte é proposta da equipe.

## Problema

A organização declara processos estratégicos "ainda pouco estruturados" `[ONG 2]`. O Desafio 1 descreve a dor como falta de planejamento estratégico e baixa proficiência em gestão de projetos. Na prática, falta um caminho simples entre o que a ONG quer alcançar e o que precisa ser feito nesta semana.

**Proposta de valor:** responder perguntas simples e sair com um plano que diz o que fazer nesta semana.

## Usuários

- **Usa:** quem faz a gestão da ONG, com pouca familiaridade com tecnologia `[D1.3]`.
- **Administra o acesso:** quem cria contas e define papéis. Em uma ONG pequena, pode ser a própria gestão (hipótese a validar).
- **Acompanha:** pessoa voluntária que consulta metas e tarefas, sem alterar (hipótese; a ONG relata falta de voluntários ativos `[ONG 2]`).
- **Beneficia-se:** crianças autistas e suas famílias atendidas no Recife `[ONG 1]`, de forma indireta, pela continuidade das ações.

## Escopo

1. **Entrevista** guiada, uma pergunta por vez, que monta missão, visão, objetivo e meta.
2. **Matriz** do planejamento, com indicação do que falta em cada meta.
3. **Semana:** plano de ação gerado a partir de um modelo e tarefas da semana.
4. **Painel** único com metas, atas e relatórios de atendimento.
5. **Login** e três papéis de acesso: Administração, Gestão e Consulta.
6. **Painel de acesso** para criar contas, trocar papéis e desativar.
7. **Assistente** que responde perguntas sobre o plano e os registros: Groq, depois Gemini, depois regra do sistema.
8. **Sugestão de redação** de uma meta com IA, se houver tempo.

## Fora do escopo

Mais de uma organização na mesma instalação, mais de um plano, edição de papéis ou de modelos pela tela, recuperação de senha por e-mail, login social, segundo fator, anexos, orçamento, notificações, hospedagem e outros usos de IA dentro do produto além da sugestão de redação (RF7) e do assistente (RF8). O assistente não altera dados nem guarda histórico de conversas. Cadastro de crianças ou famílias não entra nem em versões futuras sem análise de proteção de dados.

## Requisitos

Prioridade: **D** deve estar na entrega; **P** pode entrar se houver tempo.

| ID | Requisito funcional | Origem |
|---|---|---|
| RF1 (D) | O sistema DEVE guiar a pessoa por perguntas simples | `[D1.1]` |
| RF2 (D) | O sistema DEVE gerar a matriz com missão, visão, objetivos e metas, e apontar lacunas | `[D1.1]`; lacunas: proposta |
| RF3 (D) | O sistema DEVE converter um objetivo em plano de ação a partir de um modelo | `[D1.2]` |
| RF4 (D) | O sistema DEVE mostrar as tarefas por semana de forma visual | `[D1.2]` |
| RF5 (D) | O sistema DEVE reunir atas, metas e relatórios de atendimento em um painel | `[D1.4]` |
| RF6 (D) | O sistema DEVE ser utilizável por quem tem pouca prática com tecnologia | `[D1.3]` |
| RF7 (P) | O sistema PODE sugerir a redação de uma meta com IA | Decisão da equipe |
| RF8 (D) | O sistema DEVE responder perguntas sobre o plano e os registros em um assistente, com base nos dados salvos (RAG), e continuar respondendo por regra quando os provedores de IA falharem | Decisão da equipe |
| RF9 (D) | O sistema DEVE exigir login | Decisão da equipe |
| RF10 (D) | O sistema DEVE aplicar permissões por papel na API | Decisão da equipe |
| RF11 (D) | O sistema DEVE oferecer um painel para criar contas, trocar papéis e desativar acessos | Decisão da equipe |
| RF12 (D) | O sistema DEVE registrar o uso da IA e as mudanças de acesso, sem guardar textos | Proposta |

| ID | Requisito não funcional | Origem |
|---|---|---|
| RNF1 (D) | Todo código, configuração e script é gerado por IA, sem edição manual | `[E 6.1, 8.4]` |
| RNF2 (D) | Somente dados sintéticos | `[E 5.3]` |
| RNF3 (D) | Executar a partir de um clone limpo, seguindo só o README | `[E 7.1]` |
| RNF4 (D) | Nenhuma chave ou senha no repositório | Repositório público `[E 7.1]` |
| RNF5 (D) | Uso por teclado, foco visível, rótulo em todo campo, contraste WCAG AA e situação indicada por texto, não só por cor | Proposta, apoia `[D1.3]` |
| RNF6 (D) | Funcionar sem serviço pago e sem chave de IA | Proposta |
| RNF7 (D) | Proteger credenciais: hash com `scrypt`, sessão em cookie `HttpOnly` e limite de tentativas | Proposta, decorre do login |
| RNF8 (D) | Enviar à IA o mínimo de dados e só o que o papel permite ler | `[E 5.3, 9.2]` |
| RNF9 (D) | Responder erros em formato único e registrar cada requisição com identificador, sem conteúdo | Proposta |
| RNF10 (D) | Adaptar a interface a partir de 360 px, sem rolagem lateral | Proposta |
| RNF11 (D) | Entregar spec, prompts e charter, com licenças MIT e CC BY 4.0, até as 15h | `[E 6.3, 7.1, 7.2]` |

## Vocabulário

| Termo | Significado |
|---|---|
| Objetivo | Resultado amplo que a ONG quer alcançar |
| Meta | Resultado verificável ligado a um objetivo. Tem descrição, medida, prazo, responsável e, depois da ação, resultado alcançado |
| Lacuna | Medida, prazo ou responsável ainda não informado em uma meta |
| Modelo | Lista pronta de etapas para um tipo de ação |
| Tarefa | Etapa de um modelo aplicada a um objetivo |
| Registro | Ata ou relatório de atendimento |
| Hoje | Data do computador em que a API é executada |
| Fonte | Meta, tarefa ou registro usado em uma resposta do assistente |
| Papel | Conjunto fixo de permissões de uma conta: Administração, Gestão ou Consulta |
| Origem | Quem produziu a resposta do assistente: `groq`, `gemini` ou `sistema` |

## Regras de negócio

**Textos**

- **RN1.** Espaços nas pontas são removidos. Texto obrigatório vazio é recusado.
- **RN2.** Limites: 500 caracteres por campo; 5.000 no texto da ata.

**Entrevista e metas**

- **RN3.** As perguntas seguem a ordem da tabela abaixo. Responder a uma pergunta antes das anteriores é recusado. Uma pergunta já respondida pode ser respondida de novo, e a nova resposta substitui a anterior. A entrevista trata sempre do primeiro objetivo e da sua primeira meta; os demais são incluídos na matriz, depois de concluída a entrevista.
- **RN4.** Só medida, prazo e responsável podem ser pulados, com "Ainda não sei". Pular cria uma lacuna e avança. Pergunta pulada não volta na retomada: a lacuna é resolvida na matriz.
- **RN5.** O próximo passo é a primeira pergunta nem respondida nem pulada. Sem nenhuma, a entrevista está concluída.
- **RN6.** Uma meta é `completa` quando tem medida, prazo e responsável; caso contrário é `incompleta` e informa as lacunas nessa ordem.
- **RN7.** O prazo de uma meta não pode ser anterior a hoje no momento em que é informado. Um prazo já salvo e mantido igual não é verificado de novo.
- **RN8.** Responsável é uma função, como "coordenação de eventos", e não o nome de uma pessoa.
- **RN23.** Uma meta pode receber o resultado alcançado, um texto opcional, como "12 expositores". Vazio significa não informado. Ele não faz parte da entrevista, não é uma lacuna e não muda a situação da meta. O sistema mostra o resultado ao lado da medida, sem comparar os dois. O campo exibe o mesmo aviso sobre nomes e informações de saúde da RN21.

| Ordem | Pergunta (`id`) | Texto na tela | Ajuda na tela | Pode pular |
|---|---|---|---|---|
| 1 | `missao` | Por que a organização existe? | Diga quem ela ajuda e como. | Não |
| 2 | `visao` | Como vocês querem que a organização esteja daqui a alguns anos? | Imagine o que terá mudado. | Não |
| 3 | `objetivo` | Qual é o resultado mais importante a buscar agora? | Escolha um só. Outros podem ser incluídos depois. | Não |
| 4 | `meta` | O que precisa acontecer para esse resultado ser alcançado? | Exemplo: realizar uma feira artesanal. | Não |
| 5 | `medida` | Como vocês vão saber que deu certo? | Exemplo: número de expositores. | Sim |
| 6 | `prazo` | Até quando isso deve acontecer? | Escolha uma data. | Sim |
| 7 | `responsavel` | Quem cuida disso? | Informe a função, não o nome da pessoa. | Sim |

**Plano de ação e tarefas**

- **RN9.** A data do evento deve ser hoje ou uma data futura.
- **RN10.** Prazo da tarefa = data do evento − 7 dias × `semanas_antes`. Zero é o dia do evento; −1 é uma semana depois.
- **RN11.** Se o prazo calculado for anterior a hoje, a tarefa fica sem data, para reprogramar. Prazo igual a hoje é válido.
- **RN12.** Cada objetivo tem no máximo um plano de ação. Uma segunda geração é recusada e não altera as tarefas.
- **RN13.** A semana vai de segunda a domingo. Uma data no meio da semana é ajustada para a segunda-feira anterior.
- **RN14.** Cada tarefa aparece em um só grupo, nesta precedência:
  1. `reprogramar`: não concluída e sem prazo.
  2. `atrasadas`: não concluída e com prazo anterior a hoje.
  3. `da_semana`: prazo dentro da semana consultada, concluída ou não.
  4. Nos demais casos, a tarefa não aparece na semana consultada.
- **RN15.** `reprogramar` e `atrasadas` aparecem em qualquer semana consultada, para não serem esquecidas.
- **RN16.** Avanço do objetivo = tarefas concluídas / total. Sem tarefas, mostrar "sem plano de ação", e não 0%.
- **RN17.** Uma tarefa pode ser concluída, reaberta ou receber nova data, que não pode ser anterior a hoje. Tarefa sem data também pode ser concluída: continua sem data, sai do grupo `reprogramar` e conta no avanço. A data de conclusão é gravada ao concluir e apagada ao reabrir.

**Painel e registros**

- **RN18.** Ata tem data e texto. Relatório de atendimento tem data, atividade e total. A data não pode ser futura.
- **RN19.** O total é um inteiro maior ou igual a zero. Texto, fração e valor lógico são recusados.
- **RN20.** Registros aparecem do mais recente para o mais antigo; na mesma data, o último incluído vem primeiro. O total geral é a soma dos relatórios de atendimento.
- **RN21.** A tela da ata avisa: "Não escreva nomes nem informações de saúde de crianças ou famílias."

**Falhas**

- **RN22.** Uma operação recusada ou interrompida não altera nada do que já estava salvo.

**Acesso**

- **RN24.** Cada conta tem um só papel. O que não está permitido na tabela abaixo é negado. A API decide a cada requisição, com o papel lido do banco; a tela só esconde o que não se aplica.
- **RN25.** O nome de usuário é único e indica uma função, como `gestao.eventos`, e não uma pessoa. A senha tem de 10 a 128 caracteres, mantém os espaços das pontas (exceção à RN1) e só o seu hash é guardado. Nenhuma resposta da API traz senha ou hash.
- **RN26.** A sessão vale 8 horas e termina ao sair, ao redefinir a senha ou ao desativar a conta.
- **RN27.** Cinco falhas seguidas bloqueiam a conta por 15 minutos. Entrar com sucesso zera a contagem.
- **RN28.** Contas não são excluídas, só desativadas. A última Administração ativa não pode ser rebaixada nem desativada.
- **RN29.** Toda mudança de acesso é gravada na auditoria, na mesma operação.

| Recurso | Ação | Permissão | Administração | Gestão | Consulta |
|---|---|---|---|---|---|
| Plano, objetivos e metas | Ler | `plano:ler` | Sim | Sim | Sim |
| Plano, objetivos e metas | Responder, incluir, alterar, pedir sugestão | `plano:editar` | Sim | Sim | Não |
| Tarefas | Ler a semana | `plano:ler` | Sim | Sim | Sim |
| Tarefas | Gerar, concluir, reprogramar | `tarefas:editar` | Sim | Sim | Não |
| Painel | Ver metas, avanço e total geral | `plano:ler` | Sim | Sim | Sim |
| Atas e relatórios | Ler o conteúdo | `registros:ler` | Sim | Sim | Não |
| Atas e relatórios | Registrar | `registros:criar` | Sim | Sim | Não |
| Assistente | Perguntar e avaliar | `assistente:usar` | Sim | Sim | Sim, sem atas e relatórios |
| Contas | Criar, trocar papel, redefinir senha, desativar | `usuarios:gerir` | Sim | Não | Não |
| Auditoria e métricas de IA | Ler | `auditoria:ler` | Sim | Não | Não |

**Uso da IA**

- **RN30.** A ordem é Groq, Gemini e regra do sistema, com uma tentativa em cada provedor e até 8 segundos de espera em cada um.
- **RN31.** Pergunta com e-mail, telefone ou CPF não sai do computador. Um item do contexto com esses dados também não é enviado a provedor; a regra do sistema, que é local, ainda pode usá-lo.
- **RN32.** A resposta de um provedor só é aceita se tiver texto de até 800 caracteres, citar apenas fontes do contexto, usar apenas números e datas do contexto e não afirmar que concluiu, alterou ou apagou algo. Resposta sem fonte só é aceita quando diz que não encontrou. A mesma data em outro formato é aceita. Uma contagem vale se for igual ao número de fontes citadas daquele tipo. "Concluída", "alterada", "apagada" e semelhantes só valem se estiverem em todas as fontes citadas.
- **RN33.** Perguntas e respostas não são gravadas. São gravados só horário, papel, origem, gatilho, latência, tokens, custo, identificadores das fontes, a marca de útil e o tipo, que separa pergunta de sugestão de redação. A interação fica ligada à sessão de quem perguntou só enquanto a sessão existir, para permitir a avaliação.

### Modelos de plano de ação

Os tipos de ação vêm de `[ONG 1]`. As etapas são exemplo da equipe e ficam em arquivo, para a organização ajustar.

| `semanas_antes` | `feira` (Feira artesanal) | `palestra` (Palestra ou visita a escola) | `campanha` (Campanha temática) |
|---|---|---|---|
| 4 | Confirmar local e autorização de uso | Sem etapa | Definir mensagem e público |
| 3 | Convidar expositores e voluntários | Combinar tema e data com a escola | Preparar textos e imagens |
| 2 | Divulgar a feira | Preparar material de apoio | Combinar apoio de parceiros |
| 1 | Conferir materiais e escala | Confirmar equipe e transporte | Programar as publicações |
| 0 | Realizar a feira | Realizar a palestra ou visita | Iniciar a campanha |
| −1 | Registrar resultados no painel | Registrar resultados no painel | Registrar resultados no painel |

### Exemplo de referência

Serve de base para os testes e para a demonstração. Hoje é sábado, 12/12/2026; modelo `feira`; evento em 02/01/2027.

| Etapa | Cálculo | Prazo | Grupo na semana de 07/12/2026 |
|---|---|---|---|
| Confirmar local e autorização de uso | 4 semanas antes: 05/12/2026 | Sem data | `reprogramar` |
| Convidar expositores e voluntários | 3 semanas antes | 12/12/2026 | `da_semana` |
| Divulgar a feira | 2 semanas antes | 19/12/2026 | Não aparece |
| Conferir materiais e escala | 1 semana antes | 26/12/2026 | Não aparece |
| Realizar a feira | Dia do evento | 02/01/2027 | Não aparece |
| Registrar resultados no painel | 1 semana depois | 09/01/2027 | Não aparece |

Avanço inicial: 0 de 6. Após concluir "Convidar expositores e voluntários": 1 de 6.

## Critérios de aceite

Cada critério vira um teste automático ou um roteiro manual com o mesmo identificador.

### H1. Entrevista (RF1, RF6)

Como gestão da ONG, quero responder a uma pergunta por vez para montar o plano sem saber o método.

- **CA1.1** Dado que estou na pergunta da visão, quando respondo e avanço, então a resposta é salva e aparece a pergunta do objetivo.
- **CA1.2** Dado um campo obrigatório vazio ou só com espaços, quando avanço, então continuo na mesma pergunta e vejo o motivo junto ao campo.
- **CA1.3** Dado que respondi até a meta, quando fecho e reabro o sistema, então a entrevista retoma na medida.
- **CA1.4** Dado que estou no prazo, quando escolho "Ainda não sei", então avanço para o responsável e a meta registra a lacuna de prazo.

### H2. Matriz (RF2)

Como gestão, quero ver a matriz e o que falta para confiar nas metas.

- **CA2.1** Dada a entrevista concluída, quando abro a matriz, então vejo missão, visão, objetivos e metas, cada meta sob o seu objetivo.
- **CA2.2** Dada uma meta sem prazo, quando abro a matriz, então ela aparece como "incompleta" com a lacuna "prazo"; quando informo o prazo, o aviso desaparece.
- **CA2.3** Dado um plano vazio, quando abro a matriz, então vejo um convite para começar a entrevista.
- **CA2.4** Dada uma meta, mesmo com o prazo já vencido, quando informo o resultado alcançado, então ele aparece na matriz e no painel ao lado da medida, e a situação e as lacunas da meta não mudam.

### H3. Plano de ação (RF3)

Como gestão, quero partir de um modelo para não montar a lista do zero.

- **CA3.1** Dado o exemplo de referência, quando gero o plano, então os prazos são os da tabela.
- **CA3.2** Dada uma etapa cujo prazo já passou, quando gero o plano, então ela fica para reprogramar, sem data.
- **CA3.3** Dada uma data de evento passada, ou um objetivo que já tem plano, quando tento gerar, então o pedido é recusado e as tarefas existentes não mudam.
- **CA3.4** Dado um plano gerado, quando o consulto, então as tarefas aparecem agrupadas por semana, em ordem de data, com as que não têm data em um grupo próprio no início.

### H4. Semana (RF4)

Como gestão, quero saber o que fazer nesta semana.

- **CA4.1** Dado o exemplo de referência, quando abro a semana atual, então "Convidar expositores" está em "nesta semana" e "Confirmar local" em "reprogramar", cada uma em um só grupo.
- **CA4.2** Dado o avanço de 0 de 6, quando concluo uma tarefa, então o avanço do objetivo mostra 1 de 6.
- **CA4.3** Dado que o servidor não responde, quando concluo uma tarefa, então ela volta à situação anterior e vejo "Tentar de novo".
- **CA4.4** Dada uma tarefa para reprogramar, quando informo uma nova data, então ela sai desse grupo e aparece na semana da nova data.

### H5. Painel (RF5)

Como gestão, quero achar atas, metas e atendimentos em um só lugar.

- **CA5.1** Dada uma ata com data e texto, quando a registro, então ela aparece no painel e continua visível ao filtrar por "atas".
- **CA5.2** Dado um total negativo, fracionado ou em texto, quando tento registrar, então o valor é recusado e o total geral não muda.
- **CA5.3** Dados relatórios de 18 e 12 atendimentos, quando abro o painel, então vejo o total 30, as metas com sua situação e o avanço de cada objetivo.

### H6. Facilidade de uso (RF6, RNF5, RNF10)

Como pessoa pouco habituada à tecnologia, quero usar sem treinamento.

- **CA6.1** Dadas as cenas da demonstração, quando uso só o teclado, então consigo concluir todas, com o foco sempre visível.
- **CA6.2** Dada uma pessoa que não programou o sistema, quando ela usa a entrevista, então conclui sem ajuda.
- **CA6.3** Dada uma tela de 360 px de largura, quando percorro as telas, então não há rolagem lateral, e textos e botões têm contraste AA.

### H7. Sugestão de redação com IA (RF7, opcional)

Em 12/12/2026, a equipe decidiu manter esta história no MVP. A parte de `IA/` e o registro de uso estão prontos, conforme a [MS-7](mini-specs/MS-7-sugestao-de-redacao.md). A rota e a tela dependem do login, das metas e da matriz.

Como gestão, quero uma sugestão de texto para deixar a meta mais clara.

- **CA7.1** A sugestão aparece ao lado do original e só o substitui após aceite.
- **CA7.2** Uma sugestão com número que não está no original é descartada.
- **CA7.3** Sem chave, sem rede ou com demora, o texto original continua válido e a entrevista segue.

Na sugestão de redação, a IA recebe só o texto da meta e o objetivo ligado a ela, nunca atas, atendimentos ou dados de pessoas. O assistente (H8) tem regras próprias.

A sugestão vem de uma API gratuita de modelo de linguagem, com alternativa em caso de falha. A proposta é tentar o Groq e depois o Gemini, uma vez cada (decisão V8). Passa ao seguinte se faltar a chave ou houver falha de rede, demora, chave recusada, limite atingido, erro do servidor ou sugestão reprovada. Se nenhum responder, o texto original permanece e o restante do sistema funciona normalmente.

É reprovada a sugestão com número ou data que não está na meta, mesmo que esteja no objetivo, com mais de 500 caracteres ou com e-mail, telefone ou CPF. Meta ou objetivo com esses dados não são enviados. Sugestão igual ao original conta como ausência de sugestão. A validação não percebe número retirado, troca de unidade, como "20 famílias" por "20% das famílias", nem compromisso inventado sem número. Por isso a pessoa compara os dois textos antes de aceitar (CA7.1).

Como o texto sai do computador, a tela mostra o que será enviado e avisa para não incluir nomes nem informações de saúde. Só dados fictícios são enviados aos provedores. As chaves ficam apenas em variáveis de ambiente, nunca no repositório. A sugestão foi testada com servidores falsos; o teste com os provedores reais está pendente.

### H8. Assistente de perguntas (RF8)

Como gestão, quero perguntar em linguagem comum sobre o plano e os registros para achar a informação e o próximo passo sem procurar tela por tela.

- **CA8.1** Dado o exemplo de referência com o plano gerado, quando pergunto o que fazer nesta semana, então a resposta traz as mesmas tarefas da tela Semana e indica as fontes.
- **CA8.2** Dada uma ata sobre a feira, quando pergunto o que foi registrado sobre a feira, então a resposta usa a ata e a lista como fonte.
- **CA8.3** Dada uma pergunta sem informação nos dados, quando pergunto, então vejo "Não encontrei isso nos registros", sem fontes.
- **CA8.4** Dado um pedido para concluir, alterar ou apagar algo, quando o envio, então nenhum dado muda.
- **CA8.5** Dado que o Groq falha, quando pergunto, então o Gemini responde; se os dois falharem ou não houver chaves, então a regra do sistema responde, e as demais telas continuam funcionando.
- **CA8.6** Dada uma conta com papel Consulta, quando ela pergunta, então nenhum trecho de ata ou relatório aparece na resposta nem no contexto enviado ao provedor.
- **CA8.7** Dada uma pergunta com e-mail, telefone ou CPF, quando a envio, então ela não é repassada a nenhum provedor, e o sistema pede para refazê-la.
- **CA8.8** Toda resposta mostra a origem (Groq, Gemini ou sistema) e o aviso de conferir antes de usar.

O assistente usa RAG: busca os dados do sistema relacionados à pergunta e responde só com base neles. O fluxo, em LangGraph, é verificar, recuperar, gerar, validar e, se preciso, passar ao próximo da ordem.

**Contexto**

- Tarefas, metas, avanço e totais vêm dos mesmos casos de uso das telas; o modelo de linguagem não os calcula.
- Atas e relatórios são encontrados por busca textual em português, que aceita registros com qualquer um dos termos da pergunta e traz primeiro os que têm mais termos. A comparação ignora acentos e liga o singular ao plural em -ão, como "reunião" e "reuniões". Não há embeddings nesta versão.
- O contexto tem no máximo 8 itens e 4.000 caracteres, cada um com identificador, e só o que o papel da pessoa permite ler. Sem nenhum item, a regra do sistema responde, sem chamar provedor.
- O modelo de linguagem não recebe ferramentas, conexão com o banco nem dados da conta. Ele é orientado a tratar o texto das atas como dado, e não como instrução.
- A pergunta tem até 500 caracteres.

**Ordem de atendimento**

| ID | Gatilho | No Groq | No Gemini |
|---|---|---|---|
| G1 | Chave ausente | Vai ao Gemini | Vai à regra do sistema |
| G2 | Sem resposta em 8 segundos | Vai ao Gemini | Vai à regra do sistema |
| G3 | Falha de rede, erro 5xx ou outro erro 4xx. O 4xx registra alerta, pois indica configuração errada | Vai ao Gemini | Vai à regra do sistema |
| G4 | Limite atingido (429) | Vai ao Gemini | Vai à regra do sistema |
| G5 | Chave recusada (401, 403 ou 400 por chave inválida) | Vai ao Gemini e registra alerta | Vai à regra do sistema e registra alerta |
| G6 | Resposta vazia ou fora do formato | Vai ao Gemini | Vai à regra do sistema |
| G7 | Resposta reprovada na validação (RN32) | Vai ao Gemini | Vai à regra do sistema |
| G8 | Dado pessoal reconhecido na pergunta (RN31) | Não é enviada | Não é enviada |

O limite de 8 segundos conta a chamada inteira, do início ao fim.

**Resposta do sistema, sem IA**

| Intenção | Palavras que ativam (exemplos) | Conteúdo |
|---|---|---|
| Semana | semana, hoje, fazer, próxima | Tarefas desta semana, atrasadas e sem data |
| Lacunas | falta, incompleta, prazo, responsável, quando | Metas incompletas e o que falta em cada uma; depois, as completas |
| Avanço | avanço, andamento, progresso | Concluídas sobre o total, por objetivo |
| Atendimentos | atendimentos, total, quantos | Total geral e, se o papel permitir, os últimos relatórios |
| Registros | ata, reunião, registrado | Até 3 registros com os termos, se o papel permitir |
| Ajuda | como, ajuda, começar | O que cada tela faz |
| Nenhuma | Sem correspondência | "Não encontrei isso nos registros" e atalhos para Semana, Matriz e Painel |

Ganha a intenção com mais palavras diferentes na pergunta, sem diferenciar acentos e maiúsculas. No empate, a ordem é Registros, Atendimentos, Avanço, Lacunas, Semana e Ajuda. "Quantos" e "quantas" só contam quando nenhuma outra palavra ativa uma intenção. A resposta lista os itens do contexto em até 800 caracteres e cita só os que mostrou.

Diferente da sugestão de redação, o assistente envia ao provedor a pergunta e trechos de metas, tarefas, atas e relatórios. Por isso só podem ser usados dados fictícios, e a tela avisa disso. O filtro da RN31 não reconhece com segurança nomes nem informações de saúde. Uso com dados reais exige rever provedor, plano e proteção de dados.

### H9. Login (RF9)

Como gestão, quero entrar com usuário e senha para que nem toda pessoa no computador leia ou altere o plano.

- **CA9.1** Dadas credenciais corretas, quando entro, então vejo as telas permitidas ao meu papel.
- **CA9.2** Dadas credenciais erradas, quando tento entrar, então vejo a mesma mensagem, sem saber se o erro é no usuário ou na senha.
- **CA9.3** Dadas 5 falhas seguidas, quando tento de novo, então a tentativa é recusada por 15 minutos.
- **CA9.4** Dado que saí, ou que passaram 8 horas, quando uso a sessão antiga, então a API responde 401 e a tela volta ao login.
- **CA9.5** Dada uma conta desativada, quando tento entrar, então vejo a mesma mensagem de credenciais inválidas.

### H10. Acesso por papel (RF10)

Como pessoa voluntária que acompanha o trabalho, quero ver o plano só com as permissões do meu papel, para não correr o risco de alterar dados ou ler atas.

- **CA10.1** Dado o papel Consulta, quando entro, então leio a matriz, a semana, as metas e os totais do painel.
- **CA10.2** Dado o papel Consulta, quando uma escrita é enviada direto à API, então ela recebe 403 e nada muda.
- **CA10.3** Sem sessão, toda rota, exceto a de entrar, responde 401.
- **CA10.4** Dada uma sessão aberta, quando o papel da conta é trocado, então a mudança vale já na requisição seguinte.

### H11. Painel de acesso (RF11)

Como administração, quero criar contas, trocar papéis e desativar acessos sem ajuda técnica.

- **CA11.1** Dada uma conta criada com papel Consulta, quando ela entra, então tem só essas permissões.
- **CA11.2** Quando troco um papel, então a mudança aparece na lista e na auditoria.
- **CA11.3** Dada uma conta com sessão aberta, quando a desativo, então a sessão deixa de valer.
- **CA11.4** Quando tento rebaixar ou desativar a última Administração ativa, então o pedido é recusado e nada muda.
- **CA11.5** Dados os papéis Gestão e Consulta, quando acessam o painel de acesso, então não o veem no menu e recebem 403 na API.

### H12. Avaliação da entrega (RNF1 a RNF4, RNF11)

Como avaliadora da banca, quero executar o protótipo e conferir os documentos sem depender da equipe.

- **CA12.1** Dado um clone limpo, quando sigo só o README, então o sistema abre com o cenário fictício.
- **CA12.2** O repositório público traz spec, prompts, charter, licenças e nenhum segredo.
- **CA12.3** O charter cabe em uma página e traz as seis seções de `[E 7.1]`.
- **CA12.4** A equipe gera um trecho de código por IA ao vivo, a partir de um critério desta especificação `[E 6.5]`.

### H13. Supervisão e rastreabilidade (RF12, RNF9)

Como administração, quero ver como a IA e os acessos foram usados para corrigir falhas e responder por incidentes.

- **CA13.1** Cada interação com a IA registra origem, gatilho da troca, latência, tokens e custo, sem a pergunta nem a resposta.
- **CA13.2** Quando marco uma resposta como útil ou não útil, então a marca entra nas métricas.
- **CA13.3** Criar conta, trocar papel, redefinir senha e desativar geram registro com autor, alvo, ação e horário, sem senha.
- **CA13.4** Todo erro segue o formato único e traz o identificador da requisição no cabeçalho `X-Requisicao-Id`.

## Telas e estados

Sem sessão, só a tela de login aparece. Depois dela, a navegação tem Entrevista, Matriz, Semana, Painel, Assistente e Acesso, conforme o papel. Consulta não vê Entrevista nem Acesso; Gestão não vê Acesso. Há um botão para sair em todas as telas.

| Tela | Ação principal | Vazio | Erro |
|---|---|---|---|
| Login | Entrar com usuário e senha | Formulário | Mensagem única; mantém o usuário digitado e limpa a senha |
| Entrevista | Avançar; "Voltar" e "Ainda não sei" quando couber; progresso "pergunta 3 de 7" | Começa na primeira pergunta | Mensagem junto ao campo; o texto digitado permanece |
| Matriz | Completar meta; informar resultado alcançado; incluir objetivo ou meta; "Sugerir redação" e aceitar ou descartar | Convite para começar a entrevista | Aviso com "Tentar de novo"; sem sugestão, o texto original permanece |
| Semana | Gerar plano (modelo e data); concluir ou reprogramar tarefa; mudar de semana | Sem objetivo: ir para a entrevista. Sem plano: escolher um modelo. Semana livre: dizer que não há tarefas | Tarefa volta à situação anterior, com "Tentar de novo" |
| Painel | Registrar ata ou atendimento; filtrar por tipo | Explica o que aparecerá ali | Mensagem junto ao campo ou "Tentar de novo" |
| Assistente | Perguntar, ver a resposta com fontes e origem, marcar como útil ou não | Exemplos de perguntas e aviso sobre o envio ao provedor | Resposta do sistema quando os provedores falham; "Tentar de novo" se a API não responder |
| Acesso | Criar conta; trocar papel; redefinir senha; desativar com confirmação | Não ocorre: há ao menos uma conta | Explica a recusa, como a da última Administração |

Toda tela mostra "Carregando" enquanto espera a API. Botões ficam desativados durante o envio, para evitar registro duplicado.

## Contrato da API

Prefixo `/api`, JSON, datas em `AAAA-MM-DD`. Os nomes dos campos são os usados no código.

Toda rota exige sessão, exceto `POST /sessao`. Sem sessão válida, a resposta é 401 `nao_autenticado`; sem permissão, 403 `sem_permissao`. Essas duas falhas valem para todas as rotas e não se repetem na tabela.

| Operação | Entrada | Resposta | Falhas |
|---|---|---|---|
| `POST /sessao` | `{"usuario", "senha"}` | 200 `Sessao` e cookie | 401 `credenciais_invalidas`; 429 `muitas_tentativas`; 422 |
| `GET /sessao` | Nenhuma | 200 `Sessao` | Nenhuma prevista |
| `DELETE /sessao` | Nenhuma | 204 | Nenhuma prevista |
| `GET /plano` | Nenhuma | 200 `Plano` | Nenhuma prevista |
| `PUT /entrevista/{pergunta}` | `{"resposta": "texto"}` ou `{"resposta": null}` para pular | 200 `Plano` | 404 `pergunta_inexistente`; 409 `pergunta_fora_de_ordem`; 422 |
| `POST /objetivos` | `{"titulo"}` | 201 `Objetivo` | 409 `pergunta_fora_de_ordem`, antes do fim da entrevista (RN3); 422 |
| `POST /objetivos/{id}/metas` | `{"descricao", "medida", "prazo", "responsavel", "resultado"}`; só a descrição é obrigatória | 201 `Meta` | 404; 409 `pergunta_fora_de_ordem` (RN3); 422 |
| `PUT /metas/{id}` | Igual à anterior; substitui a meta inteira | 200 `Meta` | 404; 422 |
| `POST /metas/{id}/sugestao` | Nenhuma | 200 `{"sugestao": "texto"}`, ou `{"sugestao": null}` se não houver sugestão válida; não grava | 404 |
| `GET /modelos` | Nenhuma | 200 lista de modelos com etapas | Nenhuma prevista |
| `POST /objetivos/{id}/plano-de-acao` | `{"modelo_id", "data_evento"}` | 201 `Objetivo` com tarefas | 404; 409 `plano_ja_gerado`; 422 |
| `GET /semana?inicio=2026-12-07` | Sem `inicio`, usa a semana atual | 200 `Semana` | 422 |
| `PATCH /tarefas/{id}` | `{"situacao"}`, `{"prazo"}` ou ambos | 200 `Tarefa` | 404; 422 |
| `GET /painel` | Nenhuma | 200 `Painel` | Nenhuma prevista |
| `POST /registros` | `{"tipo": "ata", "data", "texto"}` ou `{"tipo": "atendimento", "data", "atividade", "total"}` | 201 `Registro` | 422 |
| `POST /assistente` | `{"pergunta": "texto"}` | 200 `Resposta`; não altera plano nem registros | 422 |
| `POST /assistente/{id}/avaliacao` | `{"util": true}` | 204 | 404, também para interação de outra sessão; 422 |
| `GET /usuarios` | Nenhuma | 200 lista de `Conta` | Nenhuma prevista |
| `POST /usuarios` | `{"usuario", "senha", "papel"}` | 201 `Conta` | 409 `usuario_existente`; 422 |
| `PATCH /usuarios/{id}` | `{"papel"}`, `{"ativo"}`, `{"senha"}` ou combinação | 200 `Conta` | 404; 409 `ultima_administracao`; 422 |
| `GET /auditoria` | Nenhuma | 200 últimos 100 eventos, do mais recente ao mais antigo | Nenhuma prevista |
| `GET /ia/metricas` | Nenhuma | 200 `Metricas` | Nenhuma prevista |

Depois de publicado, o contrato só recebe acréscimos. Remover ou renomear um campo exige mudar esta especificação, a rota e os tipos da web no mesmo commit.

### Formatos

`Plano`, com a entrevista parada no prazo:

```json
{
  "missao": "Acolher crianças autistas e suas famílias.",
  "visao": "Ser referência em acolhimento no Recife.",
  "objetivos": [
    {
      "id": 1,
      "titulo": "Fortalecer a renda solidária",
      "metas": [
        {
          "id": 1,
          "descricao": "Realizar uma feira artesanal",
          "medida": "10 expositores",
          "prazo": null,
          "responsavel": null,
          "resultado": null,
          "situacao": "incompleta",
          "lacunas": ["prazo", "responsavel"]
        }
      ],
      "tarefas": [],
      "avanco": { "concluidas": 0, "total": 0 }
    }
  ],
  "proxima_pergunta": "prazo"
}
```

`proxima_pergunta` é `null` quando a entrevista está concluída.

`Semana`, no exemplo de referência:

```json
{
  "inicio": "2026-12-07",
  "fim": "2026-12-13",
  "da_semana": [
    { "id": 2, "objetivo_id": 1, "titulo": "Convidar expositores e voluntários", "prazo": "2026-12-12", "situacao": "a_fazer" }
  ],
  "atrasadas": [],
  "reprogramar": [
    { "id": 1, "objetivo_id": 1, "titulo": "Confirmar local e autorização de uso", "prazo": null, "situacao": "a_fazer" }
  ]
}
```

`situacao` da tarefa: `a_fazer` ou `concluida`.

`Painel`:

```json
{
  "objetivos": [
    { "id": 1, "titulo": "Fortalecer a renda solidária", "avanco": { "concluidas": 1, "total": 6 }, "metas": [] }
  ],
  "registros": [
    { "id": 2, "tipo": "atendimento", "data": "2026-12-10", "atividade": "Oficina", "total": 18 },
    { "id": 1, "tipo": "ata", "data": "2026-12-05", "texto": "Reunião de planejamento da feira." }
  ],
  "total_atendimentos": 18
}
```

`metas` segue o formato de `Plano`. O filtro por tipo é feito na tela, sobre `registros`. Para o papel Consulta, `registros` vem vazio e `total_atendimentos` continua presente.

`Sessao`:

```json
{ "usuario": "consulta.demo", "papel": "consulta", "permissoes": ["plano:ler", "assistente:usar"] }
```

`papel`: `administracao`, `gestao` ou `consulta`.

`Conta`:

```json
{ "id": 2, "usuario": "gestao.demo", "papel": "gestao", "ativo": true }
```

Evento de auditoria. `acao`: `criar_conta`, `trocar_papel`, `redefinir_senha`, `desativar` ou `reativar`:

```json
{ "quando": "2026-12-12T13:40:00-03:00", "autor": "administracao.demo", "acao": "trocar_papel", "alvo": "gestao.demo", "antes": "gestao", "depois": "consulta" }
```

`Resposta` do assistente. `origem`: `groq`, `gemini` ou `sistema`. `tipo` da fonte: `meta`, `tarefa`, `objetivo`, `registro` ou `painel`. O tipo `painel`, sempre com `id` 0, é o total geral de atendimentos:

```json
{
  "id": 7,
  "resposta": "Nesta semana: Convidar expositores e voluntários, até 12/12/2026.",
  "fontes": [{ "tipo": "tarefa", "id": 2, "titulo": "Convidar expositores e voluntários" }],
  "origem": "sistema"
}
```

`Metricas`, com contagens por origem e por gatilho:

```json
{
  "interacoes": 12,
  "por_origem": { "groq": 8, "gemini": 2, "sistema": 2 },
  "por_gatilho": { "G2": 2, "G4": 2 },
  "avaliadas": 5,
  "uteis": 4,
  "custo_total_usd": 0.0,
  "latencia_p95_ms": 2100
}
```

Os números de `Metricas` são só exemplo de formato. O custo é uma estimativa pelo preço do plano pago; no plano gratuito, o gasto é zero. `latencia_p95_ms` é `null` quando não há interações. `Metricas` conta só as perguntas ao assistente. As sugestões de redação são registradas com o tipo `sugestao`, ficam fora desses números e não recebem avaliação.

Todo erro, inclusive os de validação do FastAPI, usa o mesmo formato:

```json
{ "codigo": "texto_obrigatorio", "mensagem": "Escreva uma resposta para continuar.", "campo": "resposta" }
```

`campo` é `null` quando o erro não se refere a um campo. Códigos 422: `texto_obrigatorio`, `texto_longo`, `data_invalida`, `data_passada`, `data_futura`, `total_invalido`, `valor_invalido`. Código 404 de item: `nao_encontrado`.

## Arquitetura

Monorrepositório com quatro pastas principais:

```text
Frontend/                       React, Vite e TypeScript
└── src/
    ├── api/                    cliente HTTP e tipos gerados do OpenAPI
    ├── telas/                  Login, Entrevista, Matriz, Semana, Painel, Assistente, Acesso
    ├── componentes/            usados por mais de uma tela
    └── estilos/                variáveis de cor, espaço e texto
Backend/                        Python e FastAPI
├── src/planejamento/
│   ├── dominio/                entidades e regras de negócio, sem FastAPI, SQL nem LangChain
│   ├── aplicacao/              casos de uso, senha e portas (repositórios, relógio)
│   ├── infra/                  repositórios, leitura dos modelos e relógio
│   └── rotas/                  HTTP: valida, chama o caso de uso, traduz erros
├── modelos/                    feira.json, palestra.json, campanha.json
└── tests/
IA/                             adaptadores do Groq e do Gemini, fluxo do assistente e avaliação
Database/
├── esquema.sql                 tabelas e restrições
└── sinteticos/                 cenário da demonstração
docs/                           especificação, mini-specs, prompts e charter
compose.yaml                    PostgreSQL local
```

- As dependências apontam para `dominio`. O relógio é uma porta: nos testes, hoje é sempre 12/12/2026.
- Prazos, lacunas, grupos, avanço e permissões são calculados só na API. A web exibe e não repete a regra.
- **Banco.** PostgreSQL 17, iniciado por `compose.yaml` (imagem `postgres:17-alpine`), sem ORM, com consultas parametrizadas e atrás das portas de repositório. A porta é 15432, para não disputar a 5432 com outros projetos, e só aceita conexões do próprio computador. `POSTGRES_PASSWORD` é obrigatória e `POSTGRES_PORTA` é opcional.
- Variáveis em `Backend/.env`, fora do Git; o repositório traz só um `.env.example` sem valores. `SENHA_DEMO` é exigida apenas para carregar o cenário.
- Os testes das regras de domínio não dependem do banco. Os de repositório rodam na versão em memória e no PostgreSQL, em esquemas temporários que não tocam nos dados da demonstração.
- **Sessão.** O cookie leva um token aleatório de 32 bytes, e o banco guarda só o hash dele. O cookie é `HttpOnly`, `SameSite=Strict` e `Secure` quando houver HTTPS. As escritas conferem o cabeçalho `Origin`. A senha usa `hashlib.scrypt` (n=2^14, r=8, p=5, sal por conta), guardada como `scrypt$16384$8$5$<sal>$<hash>`, e o cálculo também é feito para usuário inexistente.
- `IA/` não importa `Backend/`: recebe o contexto já filtrado pela permissão e devolve a resposta. Quem liga as duas partes é a API.
- A IA é chamada só pela API, pela porta `ProvedorDeTexto`, com adaptadores LangChain para Groq e Gemini e sem novas tentativas (`max_retries=0` no Groq e `1` no Gemini, em que `0` ativaria o padrão de cinco). A porta e os adaptadores ficam em `IA/`. A ordem de atendimento fica no grafo do LangGraph, e não em `with_fallbacks`, porque a resposta reprovada na validação também precisa passar ao próximo provedor. A sugestão de redação usa a mesma porta e o mesmo fluxo, com outras instruções, e o aceite usa `PUT /metas/{id}`.
- Nos testes, provedores falsos cobrem sucesso, cada gatilho e a queda dos dois. Variáveis, todas opcionais: `GROQ_API_KEY`, `GEMINI_API_KEY`, `IA_MODELO_GROQ` (padrão `openai/gpt-oss-20b`), `IA_MODELO_GEMINI` (`gemini-3.5-flash-lite`) e `IA_LIMITE_SEGUNDOS` (8 por provedor). A configuração da API já as lê; falta a rota que usa os provedores. Os adaptadores foram testados com servidores falsos; o teste com os provedores reais está pendente.
- Cada requisição gera uma linha de registro com identificador, método, rota, status, duração e papel. Corpo, cookie, chave e texto nunca são registrados.
- Sem roteador, biblioteca visual ou gerenciador de estado na web: são poucas telas.
- Dependências: `fastapi`, `uvicorn`, `langchain-core`, `langgraph`, `langchain-groq` e `langchain-google-genai`, com `groq`, `httpx`, `httpx2`, `langsmith` e `pydantic` declarados em `IA/`; `psycopg[binary]` e `python-dotenv`; `pytest` e `httpx` para testes; `react`, `react-dom`, `vite` e `typescript`; `vitest`, `jsdom` e `@testing-library/react` para testes; `openapi-typescript` para gerar os tipos.
- Na demonstração, a API também serve a versão compilada da web, em um só endereço local. Ela escuta apenas em `127.0.0.1`: o login protege o uso no computador, mas o protótipo não foi preparado para ficar exposto na internet.

## Dados sintéticos

O cenário da demonstração é carregado por um comando próprio, que apaga os dados locais e recomeça. Ele também cria as contas de demonstração; sem ele, não há como entrar.

- Entrevista respondida até a medida, com os valores do exemplo de `Plano`. Próxima pergunta: prazo.
- Registros: uma ata de 05/12/2026 e um relatório de "Oficina", de 10/12/2026, com total 18.
- Contas: `administracao.demo`, `gestao.demo` e `consulta.demo`, com a senha lida de `SENHA_DEMO`. Se ela faltar ou não tiver de 10 a 128 caracteres, o comando é recusado e nada é apagado.
- Missão, visão e demais textos são exemplos criados pela equipe, não declarações da ONG.

### Roteiro da demonstração

Os resultados abaixo valem para 12/12/2026. Em outro dia, usar uma data de evento três semanas à frente.

| Cena | Ação | Critérios |
|---|---|---|
| 1 | Entrar como Gestão, retomar a entrevista no prazo, escolher "Ainda não sei" e informar o responsável | CA9.1, CA1.3, CA1.4 |
| 2 | Ver na matriz a meta sem prazo e completá-la com 02/01/2027 | CA2.1, CA2.2 |
| 3 | Gerar o plano da feira para 02/01/2027 | CA3.1, CA3.2, CA3.4 |
| 4 | Concluir "Convidar expositores e voluntários" e ver 1 de 6 | CA4.1, CA4.2 |
| 5 | Registrar um atendimento de 12 e uma ata; ver o total 30 e as metas no painel | CA5.1, CA5.3 |
| 6 | Como Administração, trocar o papel de uma conta para Consulta e mostrar que ela vê, mas não altera | CA11.2, CA10.2, CA10.4 |
| 7 | Perguntar ao assistente o que fazer nesta semana, com e sem chaves de IA, e algo que não está nos dados | CA8.1, CA8.3, CA8.5, CA8.8 |

## Decisões a validar

| ID | Decisão proposta | Efeito se mudar |
|---|---|---|
| V1 | Textos das sete perguntas | Só conteúdo da tela |
| V2 | Etapas e semanas dos três modelos | Arquivos de modelo e exemplo de referência |
| V3 | Responsável informado como função, sem nome de pessoa (RN8) | Texto da tela; nomes reais violariam `[E 5.3]` |
| V4 | "Ainda não sei" para medida, prazo e responsável (RN4) | Regra da entrevista e CA1.4 |
| V5 | Relatório de atendimento com data, atividade e total | Contrato de `registros` e tela do painel |
| V6 | Tarefa com duas situações, a fazer e concluída | Contrato da tarefa e tela da semana |
| V7 | Resultado alcançado em texto livre e opcional, informado na matriz (RN23) | Contrato da meta, matriz, painel e tabela `metas` |
| V8 | IA por API gratuita, na ordem Groq, Gemini e regra do sistema | Assistente, arquitetura e instruções de chaves no README |
| V9 | PostgreSQL como banco de todo o sistema (confirmada em 12/12/2026) | `infra`, carga do cenário, testes e pré-requisitos do README |
| V10 | Assistente obrigatório; sugestão de redação opcional | RF7, RF8 e ordem de corte |
| V11 | RAG com busca textual, sem embeddings; embeddings ficam para depois | Recuperação do assistente |
| V12 | Três papéis fixos, e Administração inclui o que Gestão pode fazer (RN24) | Tabela de permissões, testes e painel de acesso |
| V13 | Consulta não lê atas nem relatórios, inclusive pelo assistente | CA8.6, CA10.1 e formato de `Painel` |
