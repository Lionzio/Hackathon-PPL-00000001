# Histórico de prompts

> **Em elaboração.** Novos registros entram ao longo do evento.

Os prompts são transcritos como foram enviados. Trechos entre colchetes, como `[pasta do hackathon]`, substituem caminhos locais e detalhes da conta, omitidos porque este repositório é público.

As mensagens de commit não trazem linhas de coautoria de IA. O uso de IA no projeto é registrado aqui.

## Ferramentas de IA utilizadas

| Ferramenta | Modelo | Uso |
|---|---|---|
| Claude Code | Claude Opus 5.5 | Repositório e estrutura mínima (P01), registro de prompts (P02), hook e configuração dos commits (P03) |

## Registro de prompts

### P01: criação do repositório e da estrutura mínima

- **Data:** 12/12/2026, commit às 9h40 (horário de Brasília)
- **Origem:** a equipe pediu a criação do repositório público em uma sessão separada. O texto abaixo foi redigido por outra sessão do Claude Code a partir desse pedido e enviado à sessão que executou a tarefa.

````text
Background (from the session that started this one):
Hoje, 12/12/2026, a equipe do usuário participa do Hackathon de Impacto Social: IA & Gestão de Projetos (edital em `[pasta do hackathon]\Edital_Hackathon_Impacto_Social_IA_GP_2026.docx_assinado_assinado.pdf`; para ler, use `pdftotext -layout -enc UTF-8`). A entrega é até as 15h. A equipe escolheu o Desafio 1 (planejamento estratégico e gestão de projetos) para a ONG Juntas Somos Mais Fortes, do Recife. A stack será monorrepositório com Python/FastAPI no backend e React/Vite/TypeScript no frontend. O usuário pediu, em palavras próprias, para criar o repositório na conta dele do GitHub, de forma pública, e que isso fosse feito em sessão separada. A sessão de origem está gerando o PDF de planejamento na pasta `Hackathon` ao mesmo tempo.

Regras do edital que importam aqui: item 6.1, todo código, configuração e script é gerado por IA; 6.3, o repositório precisa de `docs/spec.md`, `docs/prompts.md` e commits feitos durante o evento; 6.4, nada de código preparado antes; 7.1 e 7.2, repositório público, `docs/charter.md` de uma página, código sob MIT e documentos sob CC BY 4.0, e repositório "obrigatoriamente criado a partir do modelo oficial disponibilizado no Kit do Participante"; 5.3, só dados sintéticos.

O link do modelo oficial NÃO foi recebido. Uma busca no GitHub achou `nucleo-ia-gp/kit-hackathon` (público, marcado como template), mas não há confirmação de que seja o oficial deste edital, e ele diverge: usa Apache-2.0 em vez de MIT, põe `CHARTER.md` na raiz em vez de `docs/charter.md`, não tem `spec.md` nem `prompts.md` e fala em "Demo Day". O `gh` está autenticado como `Lionzio`, [permissões da conta omitidas].

Task:
Crie o repositório público do hackathon na conta `Lionzio` do GitHub e deixe um clone local pronto para a equipe.

1. Confirme que `gh` está logado como `Lionzio` e que não existe repositório com o nome `hackathon-juntas-somos-mais-fortes`. Se existir, não sobrescreva: pergunte ao usuário.
2. Procure na pasta `[pasta do hackathon]` se apareceu o link do modelo oficial. Se houver um link confirmado pelo usuário ou por material oficial, crie com `gh repo create ... --public --template <modelo>`. Se não houver, crie um repositório público comum, sem usar `nucleo-ia-gp/kit-hackathon` nem copiar arquivos dele.
3. Clone em `[pasta do hackathon]\hackathon-juntas-somos-mais-fortes`. Atenção: a pasta de usuário inteira é um repositório Git, então confirme com `git rev-parse --show-toplevel` que está dentro do clone antes de qualquer `git add`.
4. Sem modelo, faça um primeiro commit na `main` só com a estrutura mínima: `README.md` curto (propósito, desafio, situação "em construção", licenças, e aviso de que é protótipo de hackathon, não um canal oficial da ONG), `LICENSE` (MIT), `docs/LICENSE` (CC BY 4.0, texto curto com link oficial), `docs/spec.md`, `docs/prompts.md` e `docs/charter.md` com os títulos das seções e a marca "em elaboração", e `.gitignore` para Python, Node e `.env`. No charter, use as seções do item 7.1: problema, beneficiários, solução, premissas, riscos e próximos passos. Com modelo, preserve a estrutura dele e acrescente apenas o que faltar do item 7.2.
5. Envie e confira no GitHub que o repositório está público, que a branch padrão é `main` e que os arquivos estão lá.

Limites: não crie código de aplicação, não convide colaboradores, não publique o PDF nem outros arquivos da pasta `Hackathon`, não inclua nomes, e-mails, telefones, endereço da ONG, chaves ou dados reais. Mexa somente dentro da pasta do clone. Não afirme como pronto o que não existe.

Pronto quando: o repositório público estiver no ar e o clone local estiver limpo e sincronizado. No relatório final, informe a URL, o caminho do clone, se foi criado a partir do modelo oficial ou não e, se não foi, avise que o item 7.2 pode exigir recriá-lo quando o link aparecer.

[caminho da pasta local de notas entre sessões omitido]
````

### P02: registro do primeiro prompt

- **Data:** 12/12/2026
- **Origem:** pedido da equipe, na mesma sessão do P01.

```text
registre em docs/prompts.md o prompt que gerou esta estrutura
```

### P03: commits sem linhas de coautoria

- **Data:** 12/12/2026
- **Origem:** pergunta da equipe, seguida da aprovação da proposta feita pela IA: um hook para qualquer ferramenta, a configuração do Claude Code e a reescrita dos dois commits já publicados.

```text
Como retirar o "Lionzio and Claude" aplicado para qualquer colaborador e qualquer IA?
```

```text
Sim, pode fazer as duas partes
```

## Resultados e evidências

### P01

- **Resultado:** commit `ac1fb79`, com `README.md`, `LICENSE`, `.gitignore`, `docs/LICENSE`, `docs/spec.md`, `docs/prompts.md` e `docs/charter.md`. Nenhum código de aplicação foi criado.
- **Conferido:** repositório público, branch padrão `main`, sete arquivos presentes no GitHub e clone local sincronizado. O `gitleaks` não encontrou segredos nos arquivos do commit.
- **Pendência:** o link do modelo oficial não foi encontrado nos materiais disponíveis, e o repositório foi criado sem ele. O item 7.2 do edital pode exigir recriá-lo.

### P02

- **Resultado:** commit `0207882`, com o registro P01 neste arquivo.

### P03

- **Resultado:** hook `.githooks/commit-msg`, configuração `.claude/settings.json` e instrução de ativação no `README.md`. Os dois primeiros commits foram reescritos sem a linha de coautoria, com autor, datas e arquivos preservados; só o código do commit citado no P01 mudou, de `4aac5e3` para `ac1fb79`.
- **Conferido:** em um repositório temporário, o hook retirou as linhas de Claude, Copilot, Cursor e de um coautor humano, manteve texto comum que cita essas expressões e o Git recusou uma mensagem que só tinha coautoria.
- **Limites:** o hook precisa ser ativado em cada clone e não atua em commits feitos pelo site do GitHub nem com `--no-verify`.
