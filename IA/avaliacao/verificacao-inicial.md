# Verificação inicial das exigências do edital (só leitura)

Feita em 12/12/2026, por volta das 12h50, no commit `e8a3caf`. Nada foi corrigido.

## Conferido sem falha

- `docs/spec.md`, `docs/prompts.md` e `docs/charter.md` existem; o charter tem as seis seções do item 7.1.
- `LICENSE` (MIT) e `docs/LICENSE` (CC BY 4.0) existem.
- Os 11 commits são de 12/12, das 9h40 às 12h44, sem linhas de coautoria.
- Repositório público, com `develop` como branch padrão.
- `gitleaks` nos 11 commits: nenhum segredo. Só arquivos `.env.example` no histórico, sem valores de senha ou chave. Nomes de integrantes conhecidos pelo blueprint não aparecem em arquivos nem mensagens.

Não conferido agora: o charter em uma página (o P16 registra conversão em A4 com uma página; não refiz).

## Falhas e pendências

| # | Onde | O que há | Quem resolve |
|---|---|---|---|
| 1 | `docs/prompts.md:3` | "Em elaboração"; faltam os registros das sessões posteriores ao P16 | Coordenação |
| 2 | `docs/spec.md:3` | Diz que H1 a H13 não foram implementadas e que a spec aguarda validação; revisar antes das 15h | Coordenação |
| 3 | `docs/charter.md:4` | "Em desenvolvimento"; remete ao README, que hoje só mostra a base | Coordenação |
| 4 | `README.md:3`, `README.md:24`, `IA/README.md:5` | Situação "em construção" e "ainda sem código"; vale hoje, fica errado após a integração | BE-07 / Coordenação |
| 5 | `README.md:39-67`, `Backend/.env.example` | Sem `SENHA_DEMO` e sem instrução de uso das chaves de IA; `semear.py` ainda não cria as contas que `docs/spec.md:583` descreve | DAD-04 / BE-07 |
| 6 | branch remota `main` | Parada em `ea553b1` (só documentos), 8 commits atrás de `develop` | Coordenação |
| 7 | `docs/prompts.md:356` | Repositório não criado a partir do modelo oficial (item 7.2); a equipe decidiu seguir assim. Risco residual | Equipe |
| 8 | `LICENSE:3`, `docs/LICENSE:3` | Titular cita o nome antigo do repositório. Cosmético | Coordenação |
| 9 | `README.md:128` | A licença dos documentos cita o README da raiz e `docs/`; `IA/README.md` e os arquivos de `IA/avaliacao/` ficam sem indicação clara. Menor | Coordenação |
