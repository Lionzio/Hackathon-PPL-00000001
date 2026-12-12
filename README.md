# Hackathon: Juntas Somos Mais Fortes

> **Situação: em construção.** A base da API e da web funciona e mostra os modelos de plano de ação. Entrevista, matriz, semana e painel ainda não foram implementados.

## Propósito

Desenvolver um protótipo que apoie o planejamento estratégico e a gestão de projetos da ONG Juntas Somos Mais Fortes, do Recife.

## Desafio

Desafio 1, "Planejamento estratégico e gestão de projetos", do Hackathon de Impacto Social: IA & Gestão de Projetos, realizado em 12 de dezembro de 2026.

## Tecnologias

- Backend: Python, FastAPI e SQLite
- Frontend: React, Vite e TypeScript

## Como executar

Requisitos: [uv](https://docs.astral.sh/uv/) e Node.js 24. O uv instala o Python 3.13, se for preciso.

### Demonstração

Compile a web e inicie a API, que serve as duas em um só endereço:

```sh
cd apps/web
npm ci
npm run build
cd ../api
uv run uvicorn --factory planejamento.principal:criar_app
```

Abra <http://127.0.0.1:8000>. O sistema inicia vazio.

Para carregar o cenário fictício da demonstração, execute em `apps/api`. **O comando apaga os dados locais:**

```sh
uv run python -m planejamento.semear
```

### Desenvolvimento

Use dois terminais. No primeiro, em `apps/api`:

```sh
uv run uvicorn --factory planejamento.principal:criar_app --reload
```

No segundo, em `apps/web`:

```sh
npm ci
npm run dev
```

Abra <http://localhost:5173>. As chamadas a `/api` são repassadas à porta 8000.

Ao mudar uma rota, atualize os tipos da web com a API ligada, em `apps/web`:

```sh
npm run tipos
```

### Testes

```sh
cd apps/api
uv run pytest
cd ../web
npm test
npm run build
```

## Preparar o clone

Execute uma vez, dentro da pasta do clone:

```sh
git config core.hooksPath .githooks
```

Isso ativa o hook que retira as linhas de coautoria das mensagens de commit. O uso de IA é registrado no [histórico de prompts](docs/prompts.md).

## Documentos

- [Especificação e requisitos](docs/spec.md)
- [Histórico de prompts](docs/prompts.md)
- [Project Charter](docs/charter.md)

## Aviso

Este é um protótipo de hackathon, **não um canal oficial da ONG**. O projeto usa somente dados sintéticos: não inclua dados pessoais reais, senhas nem chaves de acesso.

## Licenças

- Código, configurações e scripts: [MIT](LICENSE)
- Documentos (este README e a pasta `docs/`): [CC BY 4.0](docs/LICENSE)
