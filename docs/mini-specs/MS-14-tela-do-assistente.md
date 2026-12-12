# MS-14. Tela do assistente

**Tarefa:** FE-07, executada por IA e Dados em apoio ao Frontend.
**Atende:** RF6, RF8 e RNF5; histórias H8 e H13; RN30 a RN33 da [especificação](../spec.md). **Usa:** [MS-5](MS-5-rota-e-registro-do-assistente.md), com as regras da API.

## Fluxo principal

1. A pessoa lê o aviso de que a pergunta e trechos do plano podem ir a um serviço de IA e de que não deve escrever nomes, contatos nem informações de saúde.
2. Ela escreve a pergunta ou escolhe um dos três exemplos, e envia.
3. A tela mostra a resposta, as fontes, a origem e o aviso de conferir antes de usar.
4. Ela marca "Útil" ou "Não útil".

## Acesso

Os três papéis têm `assistente:usar`. O que cada um recebe é decidido pela API: para Consulta, sem atas nem relatórios (CA8.6).

## Contrato consumido

| Operação | Uso |
|---|---|
| `POST /assistente` | `{"pergunta"}`; devolve `id`, `resposta`, `fontes` e `origem`. Falhas: 422 `texto_obrigatorio` e `texto_longo`, com `campo` igual a `pergunta` |
| `POST /assistente/{id}/avaliacao` | `{"util": true}` ou `{"util": false}`; responde 204. Falha: 404 |

| `origem` | Na tela |
|---|---|
| `groq` | Groq |
| `gemini` | Gemini |
| `sistema` | Sistema, sem IA |

## Estados

| Estado | Comportamento |
|---|---|
| Vazio | Três exemplos, que preenchem o campo |
| Esperando | Diz que está respondendo e desativa o botão. A API pode levar 16 segundos |
| Resposta de um provedor | Texto, fontes, origem e aviso |
| Resposta determinística | Igual, com a origem "Sistema, sem IA". Não é erro |
| "Não encontrei" | Mostra a resposta, sem lista de fontes |
| Erro no campo | Mensagem junto ao campo, com o texto mantido |
| API fora do ar | "Tentar de novo", sem perder a pergunta |

A resposta entra como texto, nunca como HTML, e é anunciada ao leitor de tela. A tela diz que o assistente só consulta e não guarda histórico.

## Critérios e testes

| ID | Como a tela atende | Teste previsto |
|---|---|---|
| CA8.1, CA8.2 | Mostra as fontes recebidas, com tipo e título | Resposta com fontes |
| CA8.3 | "Não encontrei" sem fontes | Com a API real |
| CA8.5 | Mostra a resposta do sistema como resposta normal | Com a API real, sem chaves |
| CA8.8 | Origem e aviso em toda resposta | Resposta com origem e aviso |
| CA13.2 | Envia a avaliação e confirma a marca | Avaliação enviada |

CA8.4, CA8.6, CA8.7 e a troca de provedor são da API e de `IA/`. Teclado e largura de 360 px são conferidos no navegador, na FE-08.

## Dependências

BE-02 e IA-04, já na `develop` local. O item no menu é a única mudança em `App.tsx`. O login é da FE-01.
