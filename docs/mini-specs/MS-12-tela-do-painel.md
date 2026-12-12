# MS-12. Tela do painel

**Tarefa:** FE-05, executada por IA e Dados em apoio ao Frontend.
**Atende:** RF5, RF6 e RNF5; histórias H5 e H6; RN2, RN16, RN18 a RN21, RN23 e RN24 da [especificação](../spec.md). **Usa:** [MS-9](MS-9-registros-e-painel.md), com as regras da API.

## Fluxo principal

1. A pessoa abre o Painel e vê o total de atendimentos, o avanço de cada objetivo e as metas.
2. Ela lê os registros, do mais recente ao mais antigo, e filtra por Todos, Atas ou Atendimentos.
3. Ela registra uma ata ou um atendimento em um só formulário, com escolha de tipo. O painel é lido de novo, e o total muda.

## Acesso

| Papel | O que vê |
|---|---|
| Administração e Gestão (`registros:ler`, `registros:criar`) | Tudo, com o formulário |
| Consulta (só `plano:ler`) | Metas, avanço e total. No lugar da lista, a explicação de que o papel vê só os totais. Sem formulário |

A API já devolve `registros` vazio para Consulta; a tela não recebe o conteúdo.

## Contrato consumido

| Operação | Uso |
|---|---|
| `GET /sessao` | Permissões |
| `GET /painel` | Objetivos, registros e `total_atendimentos` |
| `POST /registros` | Ata ou atendimento. Falhas: 403 e os códigos 422 da MS-9, com `campo` |

A soma vem da API. O filtro é feito na tela, como define a especificação, sobre os registros recebidos.

## Estados

| Estado | Comportamento |
|---|---|
| Carregando ou enviando | Texto "Carregando" ou botão desativado |
| Vazio | Explica o que aparecerá ali |
| Filtro sem resultado | Diz que não há registros desse tipo |
| Erro em um campo | Mensagem junto ao campo, sem apagar o que foi digitado |
| API fora do ar | "Tentar de novo" |

Antes do texto da ata, a tela traz o aviso da RN21. A meta mostra situação e lacunas em palavras e o resultado alcançado ao lado da medida, sem comparar os dois.

## Critérios e testes

| ID | Como a tela atende | Teste previsto |
|---|---|---|
| CA5.1 | A ata aparece após salvar e continua no filtro "Atas" | Filtro por atas |
| CA5.2 | Total inválido é recusado junto ao campo, sem envio; a API também recusa | Total inválido no campo |
| CA5.3 | Total 30, metas com situação e avanço | Painel com `fetch` falso |
| CA10.1 | Consulta vê totais, sem formulário nem registros | Sessão de Consulta |

Teclado e largura de 360 px são conferidos no navegador, na FE-08.

## Dependências

BE-02, BE-03 e BE-05, já na `develop` local. O blueprint previa usar o cartão de meta da FE-03, que ainda não existe; a FE-05 mostra as metas por conta própria. A entrada pelo login e o menu são da FE-01.
