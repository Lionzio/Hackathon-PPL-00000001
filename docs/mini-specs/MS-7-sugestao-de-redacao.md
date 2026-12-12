# MS-7. Sugestão de redação da meta

**Situação:** execução autorizada em 12/12/2026, só para a parte de `IA/`. **Tarefa:** IA-05. **Atende:** H7, CA7.2, CA7.3 e RN30 da [especificação](../spec.md). **Usa:** provedores e fluxo da [MS-1](MS-1-contrato-do-assistente.md).

## Entrada e saída

`sugestao.criar_sugestor(provedores) -> Sugerir`, em `IA/src/assistente_ia/`. `sugerir(meta, objetivo)` recebe só a descrição da meta e o título do objetivo e devolve `Sugestao`:

| Campo | Conteúdo |
|---|---|
| `texto` | Nova redação, ou `None`: o texto original permanece |
| `origem` | `groq`, `gemini` ou `sistema`, quando nenhum provedor respondeu |
| `gatilhos`, `latencia_ms`, `consumos` | Iguais aos do `Atendimento` |

Medida, prazo, responsável, atas, atendimentos e dados da conta não entram na função. O pacote não grava nada.

## Caminho

1. Meta ou objetivo com e-mail, telefone ou CPF: nada é enviado. `texto` é `None`, com G8.
2. Groq, depois Gemini, uma tentativa em cada, até 8 segundos por provedor, com os gatilhos G1 a G7. É o mesmo fluxo do assistente, com outras instruções.
3. Se os dois falharem, `texto` é `None`. Nenhum erro é levantado, e a entrevista segue (CA7.3).

## Validação

A sugestão reprovada conta como G7 e passa ao próximo provedor:

- **Número ou data que não está na meta original** (CA7.2). Número que só aparece no objetivo também reprova. Número por extenso e a mesma data em outro formato valem como iguais.
- Mais de 500 caracteres, o limite do campo (RN2).
- E-mail, telefone ou CPF.

Sugestão igual ao original não é erro: `texto` é `None`, sem gatilho e sem chamar o outro provedor. Quebras de linha viram espaços.

**O que a validação não vê:** número retirado, "dobro" ou "metade", e lugar, pessoa ou compromisso inventado. As instruções pedem para não fazer isso, mas a garantia é a pessoa comparar os dois textos antes de aceitar.

## O que espera a rota e a tela

- **Rota** `POST /metas/{id}/sugestao`: exige `plano:editar`; 404 se a meta não existir; lê meta e objetivo e **fecha a transação** antes de chamar `sugerir`; devolve `{"sugestao": texto}` e não altera a meta. Espera o login e as rotas do plano.
- **Tela Matriz:** mostra o que será enviado e o aviso de não incluir nomes nem informações de saúde; exibe os dois textos lado a lado; aceitar usa `PUT /metas/{id}` (CA7.1).
- **Registro (CA13.1), decidido pela equipe em 12/12/2026:** a sugestão é gravada em `interacoes_ia`, separada das perguntas pela coluna `tipo`, com `pergunta` (padrão) ou `sugestao`. A coluna e os repositórios estão prontos; bancos antigos a recebem quando a API inicia, sem perder dados. A rota grava `Interacao` com `tipo=SUGESTAO`. `fontes` recebe só o identificador da meta, e nenhum texto é gravado. `GET /ia/metricas` conta só perguntas, e sugestão não recebe avaliação.

## Critérios e testes, sem internet

| ID | Critério |
|---|---|
| MS7.1 | Groq responde bem: devolve a sugestão, e o Gemini não é chamado |
| MS7.2 | Cada gatilho de G1 a G7 no Groq leva ao Gemini |
| MS7.3 | Os dois falham, por qualquer gatilho: `texto` é `None`, sem erro |
| MS7.4 | Número novo, por extenso, só do objetivo ou data nova reprovam; os do original passam |
| MS7.5 | Dado pessoal na meta ou no objetivo: nenhum provedor é chamado |
| MS7.6 | Sugestão igual ao original devolve `None`, sem gatilho |
| MS7.7 | O provedor recebe só a meta e o objetivo; nenhum texto vai para o log |
| MS7.8 | Com servidores HTTP locais falsos, o Groq fora do ar leva ao Gemini |
| MS7.9 | Os testes do assistente continuam passando sem alteração |
