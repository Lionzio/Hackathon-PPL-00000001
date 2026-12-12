# MS-1. Contrato do assistente

**Situação:** aprovada em 12/12/2026, com as três decisões do fim. **Atende:** H8, RN30 a RN33, CA8.4, CA8.5, CA8.7 e CA13.1. **Código:** [`contrato.py`](../../IA/src/assistente_ia/contrato.py).

## Escopo

Define o que o fluxo, as regras e o Backend trocam entre si, e como o fluxo reage a cada falha. Ficam fora: palavras de cada intenção e regras de validação (IA-03), busca do contexto (IA-02), rota e gravação (IA-04).

## Caminho da pergunta

1. O Backend confere a permissão e o limite de 500 caracteres.
2. `identificar_intencao(pergunta)` é chamada uma só vez.
3. O Backend busca os itens dessa intenção, conforme o papel, e **fecha a transação**: a próxima etapa pode levar 16 segundos.
4. `atender(Pedido(pergunta, intencao, contexto))` devolve um `Atendimento`.
5. O Backend grava só metadados e monta a `Resposta` da API, com os títulos das fontes tirados do contexto.

Dentro de `atender`, nesta ordem:

1. Pergunta com dado pessoal: G8, nenhum provedor é chamado e a resposta pede para refazer.
2. Item com dado pessoal no título ou no texto não sai do computador: o provedor e o validador recebem o contexto sem ele. Se não sobrar item, a regra responde, sem chamar provedor e sem gatilho.
3. Groq, depois Gemini, uma tentativa em cada. Cada texto é lido como JSON `{"resposta", "fontes"}` (senão, G6) e validado (senão, G7).
4. Se os dois falharem, a regra responde com o contexto completo, pois é local.

## Tipos e funções

| Nome | Conteúdo |
|---|---|
| `ItemDeContexto` | `id` (`tarefa:2`), `tipo`, `titulo`, `texto` |
| `Pedido` | `pergunta`, `intencao`, `contexto` |
| `RespostaGerada` | `resposta`, `fontes` (identificadores) |
| `Atendimento` | `resposta`, `fontes`, `origem`, `gatilhos`, `latencia_ms`, `consumos` |
| `Consumo` | `origem`, `modelo`, `tokens_entrada`, `tokens_saida`; inclui resposta reprovada |
| `ProvedorDeTexto` | `gerar(instrucoes, conteudo) -> TextoGerado`, ou levanta `FalhaDoProvedor(gatilho, consumo, detalhe, alerta)` |
| `ConfiguracaoDaIA` | Chaves, modelos e limite, lidos pelo Backend |

- `texto` é uma frase pronta para exibir, com datas em DD/MM/AAAA e o grupo quando houver: "Atrasada. Prazo: 10/12/2026.". A regra só junta essas frases, e o validador compara números e datas com elas.
- `gatilhos` segue a ordem dos provedores: `(G4, G7)` quer dizer Groq no limite e Gemini reprovado.
- O total de atendimentos precisa de uma fonte, mas não é um registro. Usa o identificador `painel:0`, do tipo `painel`.

## Onde fica cada parte

| Arquivo em `IA/src/assistente_ia/` | Conteúdo | Tarefa |
|---|---|---|
| `contrato.py` | Tipos, limites e assinaturas | IA-01 |
| `provedores.py` | `criar_provedores(configuracao) -> tuple[ProvedorDeTexto, ...]` | IA-01 |
| `fluxo.py` | `criar_atendente(provedores, tem_dado_pessoal, resposta_para_dado_pessoal, validar, responder_por_regra) -> Atender` | IA-01 |
| `dados_pessoais.py` | `tem_dado_pessoal(texto) -> bool` e a constante `RESPOSTA_PARA_DADO_PESSOAL`, uma `RespostaGerada` | IA-03 |
| `intencoes.py` | `identificar_intencao(pergunta) -> Intencao` | IA-03 |
| `validacao.py` | `validar(resposta, pedido) -> bool` | IA-03 |
| `regra.py` | `responder_por_regra(pedido) -> RespostaGerada` | IA-03 |

Em `Backend/`: `aplicacao/contexto.py` (IA-02), que respeita 8 itens e 4.000 caracteres, somando título e texto; e caso de uso, rota, gravação e custo (IA-04). `IA/` nunca importa `planejamento`.

**Instalação**, feita em IA-04: em `Backend/`, `uv add --editable ../IA`. Um `uv sync` passa a instalar os dois. O pacote aceita Python 3.12 ou mais novo, como o Backend.

## Limite de tempo e erros

- **8 segundos por provedor**, contados do início ao fim da chamada, e não só entre partes da resposta. Esgotado o tempo, é G2, e uma resposta atrasada é descartada. O consumo dela não é conhecido. Quem conta o tempo é o adaptador, com `limite_segundos` da configuração.
- **Uma tentativa:** `max_retries=0` no Groq e `1` no Gemini, em que `0` ativa as 5 tentativas padrão do Google.
- **Prazo no servidor do Google:** a biblioteca envia o limite local no cabeçalho `X-Server-Timeout`. Como ele pode ter mínimo acima de 8 segundos, o valor enviado é fixo em 10, separado do limite local. Falta confirmar em teste real.

| Falha fora da tabela H8 | Gatilho |
|---|---|
| 400 do Gemini com motivo `API_KEY_INVALID` | G5, com alerta |
| 400 do Groq com código `json_validate_failed` | G6 |
| Outro 4xx (400, 404, 413) ou erro inesperado do adaptador | G3, com alerta: indica configuração errada, como modelo inexistente |
| Erro de programação no validador | G7, com alerta: texto não conferido nunca é exibido |
| Erro de programação na regra | Sobe para a API como erro 500 |

**Registro (log):** só provedor, gatilho e o código HTTP ou o tipo do erro. Nunca chave, pergunta, contexto, resposta ou mensagem original do erro. O envio de dados ao LangSmith fica desligado no código.

## Critérios de aceite e testes

Sem internet. Os adaptadores são testados contra um servidor HTTP local falso.

| Critério | Teste |
|---|---|
| **MS1.1** Groq responde bem: origem `groq`, nenhum gatilho, Gemini não é chamado | Fluxo com provedores falsos |
| **MS1.2** Cada gatilho de G1 a G7 no Groq leva ao Gemini e fica registrado | Um teste por gatilho |
| **MS1.3** Queda dos dois: a regra responde, com dois gatilhos na ordem | Fluxo com provedores falsos |
| **MS1.4** G8 e contexto vazio não chamam provedor | Provedor falso que conta as chamadas |
| **MS1.5** Resposta reprovada entra em `consumos` | Groq reprovado e Gemini aprovado |
| **MS1.6** Cada adaptador para no limite, mesmo se o servidor enviar a resposta aos poucos | Servidor lento, com limite reduzido |
| **MS1.7** Cada adaptador faz uma só requisição, inclusive em 429 e 5xx | Servidor que conta as requisições |
| **MS1.8** Chave, pergunta e resposta não aparecem no log | Captura de log em sucesso e falha |
| **MS1.9** O pacote não importa o Backend, e a chave não aparece na configuração impressa | `tests/test_contrato.py` |
| **MS1.10** Item com dado pessoal não chega ao provedor nem ao validador; a regra recebe todos | Dado no título e no texto, com e sem outros itens |

## Decisões aprovadas

1. `painel` é um tipo de fonte na API. É um acréscimo ao contrato, com efeito na web. Sem ele, o total de atendimentos ficaria sem fonte válida para o papel Consulta.
2. Com contexto vazio, a regra responde sem chamar provedor. Evita gasto e resposta inventada.
3. Itens de contexto com dado pessoal não são enviados a provedor. O filtro fica no fluxo, e não em IA-02, para valer em toda chamada e manter o item na resposta da regra. A RN31 cobre só a pergunta.
