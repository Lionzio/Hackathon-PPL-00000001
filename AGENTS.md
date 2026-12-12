# Instruções gerais do projeto

Valem para as pessoas da equipe e para as sessões de IA que trabalham no Hackathon. Os caminhos partem da pasta deste arquivo.

## Atualizar o blueprint ao terminar uma tarefa

**Quem executou a tarefa atualiza [`docs/blueprint-mvp.md`](docs/blueprint-mvp.md) assim que concluir o trabalho, antes de marcar ou comunicar a tarefa como concluída.** Se uma sessão de IA executou, ela mesma faz o registro, em nome da função responsável.

Envie a atualização junto com o código da tarefa, na mesma branch.

### Como registrar

1. Em [Registros](docs/blueprint-mvp.md#registros), acrescente um registro no início, com o [modelo](docs/blueprint-mvp.md#modelo-de-registro).
2. Em [Situação por tarefa](docs/blueprint-mvp.md#situação-por-tarefa), ajuste o status e a data da linha da tarefa.

### O que preencher

| Campo | Conteúdo |
| --- | --- |
| Tarefa | Identificador do blueprint, como `BE-02` |
| Responsável | A função de quem executou: Negócios, Frontend, Backend ou IA e Dados |
| Data | Dia e hora de Brasília |
| Status | Um dos [status do blueprint](docs/blueprint-mvp.md#status-usados) |
| O que foi feito | O resultado entregue |
| Como foi feito | A abordagem usada e as decisões que ajudam quem continuar |
| Evidência | A validação realizada: commit, teste com resultado, arquivo ou captura |
| Bloqueio e próximo passo | Quando houver |

### Se a tarefa parou no meio

Registre mesmo assim, com o status "Parcial" ou "Bloqueada". Informe em que ponto parou, qual é a pendência, quem pode resolvê-la e o próximo passo.

### Cuidados

- Registre como validado só o que foi executado. Teste previsto não é evidência.
- Acrescente o seu registro sem apagar nem reescrever os de outras pessoas.
- Não altere o planejamento, do "Resumo executivo" em diante. Se algo mudou, anote em [Mudanças desde o PDF](docs/blueprint-mvp.md#mudanças-desde-o-pdf).
- O repositório é público: não escreva nomes de pessoas, senhas, chaves nem dados pessoais da ONG ou de famílias.
- Se houver conflito de Git em "Registros", mantenha os dois registros.

## Registro de iterações do Frontend

- **FE-02, 12/12/2026 às 14h38.** O fluxo aprovado da entrevista foi implementado e conferido com 24 testes, compilação e abertura da prévia com API simulada. O aceite da interface e a validação com PostgreSQL seguem pendentes. [Registro da FE-02](docs/blueprint-mvp.md#fe-02--parcial--12122026-14h38)
- **FE-02, 12/12/2026 às 14h31.** A equipe aprovou criar `FE2-TelaDaEntrevista` a partir de `origin/develop` e reaplicar a FE-01. A base foi verificada com os testes e a compilação do Frontend. A próxima revisão é sobre o fluxo da entrevista. [Registro da FE-02](docs/blueprint-mvp.md#fe-02--em-andamento--12122026-14h31)
