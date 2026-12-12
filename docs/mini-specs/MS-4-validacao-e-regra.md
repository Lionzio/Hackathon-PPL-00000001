# MS-4: validação da resposta e resposta por regra (IA-03)

Cobre H8 (CA8.3 a CA8.5 e CA8.7), RN31 e RN32. Módulos em `IA/src/assistente_ia`: `dados_pessoais.py`, `intencoes.py`, `validacao.py` e `regra.py`. Situação: proposta.

## 1. Números e datas (RN32)

Todo número e toda data da resposta precisam estar no `titulo` ou no `texto` dos itens do contexto. A pergunta não conta.

- **Datas:** `12/12/2026`, `2026-12-12` e `12 de dezembro de 2026` são a mesma data. Sem o ano, basta dia e mês iguais. Ano que o contexto não traz reprova.
- **Ano ou dia soltos:** o ano de uma data do contexto é aceito. O dia só é aceito depois da palavra "dia".
- **Números:** `1.200` vale 1200 e `3,5` vale 3,5. Por extenso, vale o mesmo que em algarismos, de "zero" e "dois" até "noventa e nove", as centenas e "mil". "um" e "uma" são ignorados.
- **Contagem:** é aceita quando vem antes de "tarefas", "metas", "objetivos", "registros", "atas" ou "relatórios" e é igual ao número de fontes citadas desse tipo.
- **Ignorados:** números de lista no começo da linha e identificadores do contexto, como `tarefa:2`.
- **O que se perde:** reprova resposta correta que soma, calcula porcentagem, conta um subconjunto ou diz "próximos 7 dias". Não vê "dobro", "metade", "dúzia" nem mês citado sem o dia. Também não confere se o número foi ligado ao item certo.

## 2. Dados pessoais (RN31)

As datas são retiradas antes da busca.

- **E-mail:** texto, `@`, domínio e ponto.
- **CPF:** `000.000.000-00`, com ou sem pontuação. Os dígitos verificadores não são conferidos, pois os dados são fictícios.
- **Telefone:** com DDD ou `+55`, celular começado em 9 ou fixo `0000-0000`, e qualquer sequência de 8 ou mais algarismos.
- **Não são telefone:** datas, anos soltos, intervalos de anos (`2026-2027`) e totais (`1.200`).
- **O que se perde:** nomes e informações de saúde não são reconhecidos.

## 3. Intenções

Sem diferenciar maiúsculas e acentos, por palavra inteira. Ganha a intenção com mais palavras diferentes; no empate, vale a ordem da tabela.

| Ordem | Intenção | Palavras |
|---|---|---|
| 1 | `registros` | ata, atas, reunião, reuniões, registro, registros, registrado, registrada, decidido, decidiu, decidimos, anotado |
| 2 | `atendimentos` | atendimento, atendimentos, atendidos, atendidas, total; "quantos" e "quantas" só se nenhuma outra pontuar |
| 3 | `avanco` | avanço, andamento, progresso |
| 4 | `lacunas` | falta, faltam, faltando, incompleta, incompletas, prazo, prazos, responsável, responsáveis, cuida, lacuna, lacunas, quando |
| 5 | `semana` | semana, hoje, fazer, próxima, próximas, próximo, atrasada, atrasadas, atrasado, tarefa, tarefas, "sem data" |
| 6 | `ajuda` | como, ajuda, começar, começo, usar |
| - | `nenhuma` | sem correspondência |

## 4. Ação afirmada (CA8.4)

Reprova:

- **Primeira pessoa**, como "concluí", "alterei", "apaguei", "marquei" ou "reprogramei", salvo se a palavra já estiver no contexto.
- **Promessa**, como "vou apagar".
- **"Concluída", "alterada", "apagada" e semelhantes**, com ou sem "foi", salvo se **todas as fontes citadas** trouxerem a palavra. Sem fonte, reprova.
- **"Com sucesso"**, se o contexto não traz a expressão.

A negação ("não apaguei", "ainda não foi concluída") e "marcada para" uma data são aceitas.

**O que se perde:** reprova resposta correta que cita juntas uma tarefa concluída e outra a fazer. Se a fonte diz "0 de 6 tarefas concluídas", a palavra está lá e a afirmação passa.

## 5. Demais verificações

Reprova resposta vazia, com mais de 800 caracteres ou com fonte que não está no contexto. Sem fonte, só passa se disser "não encontrei" em até 200 caracteres. A regra do sistema **não** passa pelo validador, pois a Ajuda é um texto fixo sem fonte.

## 6. Resposta por regra

Só formata o contexto recebido. Cada item vira `- titulo: texto`, sob o cabeçalho da intenção, e entra em `fontes`.

| Intenção | Texto |
|---|---|
| `semana` | "Tarefas para acompanhar:" |
| `lacunas` | "Metas e o que falta:" |
| `avanco` | "Avanço dos objetivos:" |
| `atendimentos` | "Atendimentos registrados:" |
| `registros` | "Registros encontrados:" (até 3) |
| `ajuda` | "Entrevista: responda uma pergunta por vez. Matriz: veja as metas e o que falta. Semana: acompanhe as tarefas. Painel: veja metas, atendimentos e registros. Entrevista e alterações são só para Gestão e Administração." |
| `nenhuma`, ou contexto vazio (menos na `ajuda`) | "Não encontrei isso nos registros. Veja as telas Semana, Matriz ou Painel." (sem fontes) |

Até 800 caracteres: entram linhas inteiras enquanto couberem e, se sobrar item, a resposta termina com "Há mais itens nas telas." Se nem a primeira linha couber, ela é cortada com "…". `fontes` traz só o que apareceu.

**Depende do Backend:** `texto` vem pronto para leitura, sem repetir o `titulo`, e traz toda data e número que a resposta pode citar, inclusive a data de hoje, se for o caso.

## 7. Aceite e testes

| Critério | Teste |
|---|---|
| Número ou data inventados reprovam; a mesma data em outro formato passa | `test_validacao.py` |
| Fonte inexistente, falta de fonte, mais de 800 caracteres e ação afirmada reprovam; "tarefa concluída" passa | `test_validacao.py` |
| Telefone, e-mail e CPF são reconhecidos; datas, anos e totais não | `test_dados_pessoais.py` |
| Cada intenção, o empate e a pergunta sem correspondência | `test_intencoes.py` |
| Cada intenção tem resposta de até 800 caracteres só com fontes do contexto; vazio diz "Não encontrei" | `test_regra.py` |
