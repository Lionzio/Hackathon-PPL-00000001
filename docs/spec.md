# Especificação e requisitos

> **Situação: proposta, aguardando validação de produto** (ver [Decisões a validar](#decisões-a-validar)). Nada do que está descrito aqui foi implementado ainda.

**Fontes.** `[E 7.1]`: item do edital nº 01/2026. `[D1.2]`: requisito 2 do Desafio 1. `[ONG 2]`: slide 2 da apresentação da organização. O que não tem fonte é proposta da equipe.

## Problema

A organização declara processos estratégicos "ainda pouco estruturados" `[ONG 2]`. O Desafio 1 descreve a dor como falta de planejamento estratégico e baixa proficiência em gestão de projetos. Na prática, falta um caminho simples entre o que a ONG quer alcançar e o que precisa ser feito nesta semana.

**Proposta de valor:** responder perguntas simples e sair com um plano que diz o que fazer nesta semana.

## Usuários

- **Usa:** quem faz a gestão da ONG, com pouca familiaridade com tecnologia `[D1.3]`.
- **Beneficia-se:** crianças autistas e suas famílias atendidas no Recife `[ONG 1]`, de forma indireta, pela continuidade das ações.

## Escopo

1. **Entrevista** guiada, uma pergunta por vez, que monta missão, visão, objetivo e meta.
2. **Matriz** do planejamento, com indicação do que falta em cada meta.
3. **Semana:** plano de ação gerado a partir de um modelo e tarefas da semana.
4. **Painel** único com metas, atas e relatórios de atendimento.

## Fora do escopo

Login, vários usuários ao mesmo tempo, mais de um plano, edição de modelos pela tela, anexos, orçamento, notificações, hospedagem e IA dentro do produto. Cadastro de crianças ou famílias não entra nem em versões futuras sem análise de proteção de dados.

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
| RF7 (P) | O sistema PODE sugerir a redação de uma meta com IA | Proposta |

| ID | Requisito não funcional | Origem |
|---|---|---|
| RNF1 (D) | Todo código, configuração e script é gerado por IA, sem edição manual | `[E 6.1, 8.4]` |
| RNF2 (D) | Somente dados sintéticos | `[E 5.3]` |
| RNF3 (D) | Executar a partir de um clone limpo, seguindo só o README | `[E 7.1]` |
| RNF4 (D) | Nenhuma chave ou senha no repositório | Repositório público `[E 7.1]` |
| RNF5 (D) | Uso por teclado, foco visível, rótulo em todo campo, contraste WCAG AA e situação indicada por texto, não só por cor | Proposta, apoia `[D1.3]` |
| RNF6 (D) | Funcionar sem serviço pago | Proposta |

## Vocabulário

| Termo | Significado |
|---|---|
| Objetivo | Resultado amplo que a ONG quer alcançar |
| Meta | Resultado verificável ligado a um objetivo. Tem descrição, medida, prazo e responsável |
| Lacuna | Medida, prazo ou responsável ainda não informado em uma meta |
| Modelo | Lista pronta de etapas para um tipo de ação |
| Tarefa | Etapa de um modelo aplicada a um objetivo |
| Registro | Ata ou relatório de atendimento |
| Hoje | Data do computador em que a API é executada |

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
- **RN17.** Uma tarefa pode ser concluída, reaberta ou receber nova data, que não pode ser anterior a hoje. Tarefa sem data também pode ser concluída: continua sem data, sai do grupo `reprogramar` e conta no avanço.

**Painel e registros**

- **RN18.** Ata tem data e texto. Relatório de atendimento tem data, atividade e total. A data não pode ser futura.
- **RN19.** O total é um inteiro maior ou igual a zero. Texto, fração e valor lógico são recusados.
- **RN20.** Registros aparecem do mais recente para o mais antigo; na mesma data, o último incluído vem primeiro. O total geral é a soma dos relatórios de atendimento.
- **RN21.** A tela da ata avisa: "Não escreva nomes nem informações de saúde de crianças ou famílias."

**Falhas**

- **RN22.** Uma operação recusada ou interrompida não altera nada do que já estava salvo.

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

### H6. Facilidade de uso (RF6, RNF5)

Como pessoa pouco habituada à tecnologia, quero usar sem treinamento.

- **CA6.1** Dadas as cenas da demonstração, quando uso só o teclado, então consigo concluir todas, com o foco sempre visível.
- **CA6.2** Dada uma pessoa que não programou o sistema, quando ela usa a entrevista, então conclui sem ajuda.

### H7. Sugestão de redação com IA (RF7, opcional)

Só entra se todos os critérios de H1 a H6 passarem até 13h30. Nesse caso, estes critérios são obrigatórios:

- **CA7.1** A sugestão aparece ao lado do original e só o substitui após aceite.
- **CA7.2** Uma sugestão com número que não está no original é descartada.
- **CA7.3** Sem chave, sem rede ou com demora, o texto original continua válido e a entrevista segue.

A IA receberia só o texto da meta e o objetivo ligado a ela, nunca atas, atendimentos ou dados de pessoas.

## Telas e estados

Navegação fixa com quatro itens: Entrevista, Matriz, Semana e Painel.

| Tela | Ação principal | Vazio | Erro |
|---|---|---|---|
| Entrevista | Avançar; "Voltar" e "Ainda não sei" quando couber; progresso "pergunta 3 de 7" | Começa na primeira pergunta | Mensagem junto ao campo; o texto digitado permanece |
| Matriz | Completar meta; incluir objetivo ou meta | Convite para começar a entrevista | Aviso com "Tentar de novo" |
| Semana | Gerar plano (modelo e data); concluir ou reprogramar tarefa; mudar de semana | Sem objetivo: ir para a entrevista. Sem plano: escolher um modelo. Semana livre: dizer que não há tarefas | Tarefa volta à situação anterior, com "Tentar de novo" |
| Painel | Registrar ata ou atendimento; filtrar por tipo | Explica o que aparecerá ali | Mensagem junto ao campo ou "Tentar de novo" |

Toda tela mostra "Carregando" enquanto espera a API. Botões ficam desativados durante o envio, para evitar registro duplicado.

## Contrato da API

Prefixo `/api`, JSON, datas em `AAAA-MM-DD`. Os nomes dos campos são os usados no código.

| Operação | Entrada | Resposta | Falhas |
|---|---|---|---|
| `GET /plano` | Nenhuma | 200 `Plano` | Nenhuma prevista |
| `PUT /entrevista/{pergunta}` | `{"resposta": "texto"}` ou `{"resposta": null}` para pular | 200 `Plano` | 404 `pergunta_inexistente`; 409 `pergunta_fora_de_ordem`; 422 |
| `POST /objetivos` | `{"titulo"}` | 201 `Objetivo` | 422 |
| `POST /objetivos/{id}/metas` | `{"descricao", "medida", "prazo", "responsavel"}`; só a descrição é obrigatória | 201 `Meta` | 404; 422 |
| `PUT /metas/{id}` | Igual à anterior; substitui a meta inteira | 200 `Meta` | 404; 422 |
| `GET /modelos` | Nenhuma | 200 lista de modelos com etapas | Nenhuma prevista |
| `POST /objetivos/{id}/plano-de-acao` | `{"modelo_id", "data_evento"}` | 201 `Objetivo` com tarefas | 404; 409 `plano_ja_gerado`; 422 |
| `GET /semana?inicio=2026-12-07` | Sem `inicio`, usa a semana atual | 200 `Semana` | 422 |
| `PATCH /tarefas/{id}` | `{"situacao"}`, `{"prazo"}` ou ambos | 200 `Tarefa` | 404; 422 |
| `GET /painel` | Nenhuma | 200 `Painel` | Nenhuma prevista |
| `POST /registros` | `{"tipo": "ata", "data", "texto"}` ou `{"tipo": "atendimento", "data", "atividade", "total"}` | 201 `Registro` | 422 |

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

`metas` segue o formato de `Plano`. O filtro por tipo é feito na tela, sobre `registros`.

Todo erro, inclusive os de validação do FastAPI, usa o mesmo formato:

```json
{ "codigo": "texto_obrigatorio", "mensagem": "Escreva uma resposta para continuar.", "campo": "resposta" }
```

`campo` é `null` quando o erro não se refere a um campo. Códigos 422: `texto_obrigatorio`, `texto_longo`, `data_invalida`, `data_passada`, `data_futura`, `total_invalido`, `valor_invalido`. Código 404 de item: `nao_encontrado`.

## Arquitetura

Monorrepositório com duas aplicações:

```text
apps/
├── api/                        Python e FastAPI
│   ├── src/planejamento/
│   │   ├── dominio/            entidades e regras RN1 a RN20, sem FastAPI nem SQLite
│   │   ├── aplicacao/          casos de uso e portas (repositório, relógio)
│   │   ├── infra/              SQLite e leitura dos modelos
│   │   └── rotas/              HTTP: valida, chama o caso de uso, traduz erros
│   ├── modelos/                feira.json, palestra.json, campanha.json
│   └── tests/
└── web/                        React, Vite e TypeScript
    └── src/
        ├── api/                cliente HTTP e tipos gerados do OpenAPI
        ├── telas/              Entrevista, Matriz, Semana, Painel
        ├── componentes/        usados por mais de uma tela
        └── estilos/            variáveis de cor, espaço e texto
dados/sinteticos/               cenário da demonstração
```

- As dependências apontam para `dominio`. O relógio é uma porta: nos testes, hoje é sempre 12/12/2026.
- Prazos, lacunas, grupos e avanço são calculados só na API. A web exibe e não repete a regra.
- SQLite usa o módulo padrão do Python, em arquivo local fora do Git. Sem ORM.
- Sem roteador, biblioteca visual ou gerenciador de estado na web: são quatro telas.
- Dependências: `fastapi` e `uvicorn`; `pytest` e `httpx` para testes; `react`, `react-dom`, `vite` e `typescript`; `vitest`, `jsdom` e `@testing-library/react` para testes; `openapi-typescript` para gerar os tipos.
- Na demonstração, a API também serve a versão compilada da web, em um só endereço local. Ela escuta apenas em `127.0.0.1`, porque não há login.

## Dados sintéticos

O cenário da demonstração é carregado por um comando próprio, que apaga os dados locais e recomeça. Sem esse comando, o sistema inicia vazio.

- Entrevista respondida até a medida, com os valores do exemplo de `Plano`. Próxima pergunta: prazo.
- Registros: uma ata de 05/12/2026 e um relatório de "Oficina", de 10/12/2026, com total 18.
- Missão, visão e demais textos são exemplos criados pela equipe, não declarações da ONG.

### Roteiro da demonstração

Os resultados abaixo valem para 12/12/2026. Em outro dia, usar uma data de evento três semanas à frente.

| Cena | Ação | Critérios |
|---|---|---|
| 1 | Reabrir a entrevista no prazo, escolher "Ainda não sei" e informar o responsável | CA1.3, CA1.4 |
| 2 | Ver na matriz a meta sem prazo e completá-la com 02/01/2027 | CA2.1, CA2.2 |
| 3 | Gerar o plano da feira para 02/01/2027 | CA3.1, CA3.2, CA3.4 |
| 4 | Concluir "Convidar expositores e voluntários" e ver 1 de 6 | CA4.1, CA4.2 |
| 5 | Registrar um atendimento de 12 e uma ata; ver o total 30 e as metas no painel | CA5.1, CA5.3 |

## Decisões a validar

| ID | Decisão proposta | Efeito se mudar |
|---|---|---|
| V1 | Textos das sete perguntas | Só conteúdo da tela |
| V2 | Etapas e semanas dos três modelos | Arquivos de modelo e exemplo de referência |
| V3 | Responsável informado como função, sem nome de pessoa (RN8) | Texto da tela; nomes reais violariam `[E 5.3]` |
| V4 | "Ainda não sei" para medida, prazo e responsável (RN4) | Regra da entrevista e CA1.4 |
| V5 | Relatório de atendimento com data, atividade e total | Contrato de `registros` e tela do painel |
| V6 | Tarefa com duas situações, a fazer e concluída | Contrato da tarefa e tela da semana |
