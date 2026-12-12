# Hackathon: Juntas Somos Mais Fortes

> **Situação: protótipo funcional.** A web tem login, menu por papel, entrevista, matriz, semana, painel, assistente e contas de acesso, ligados à API e ao PostgreSQL. A sugestão de redação por IA ainda não está disponível na tela.

## Propósito

Desenvolver um protótipo que apoie o planejamento estratégico e a gestão de projetos da ONG Juntas Somos Mais Fortes, do Recife.

## Desafio

Desafio 1, "Planejamento estratégico e gestão de projetos", do Hackathon de Impacto Social: IA & Gestão de Projetos, realizado em 12 de dezembro de 2026.

## Para quem

O protótipo é para quem trabalha na gestão da ONG e tem pouco tempo ou pouca prática com tecnologia. As crianças autistas e suas famílias são beneficiadas de forma indireta e não têm dados no sistema.

A equipe descreveu cinco [personas](docs/business-model/personas.md). Três trabalham na ONG:

| Persona | O que busca | Papel previsto no protótipo |
|---|---|---|
| Liderança | Ver em pouco tempo o que está atrasado ou pendente, inclusive pelo celular | Administração |
| Coordenação de projetos | Acompanhar metas e tarefas sem cruzar planilhas | Gestão |
| Apoio administrativo-contábil | Organizar a prestação de contas | A decidir |

As outras duas, a fiscalização de editais e o investimento social privado, consultam resultados de fora da ONG. Elas não têm acesso próprio nesta versão.

O arquivo também descreve funções que **não fazem parte deste protótipo**, como controle financeiro, notas fiscais, dossiê de prestação de contas e painel para financiadores. O que entra está na [especificação](docs/spec.md#escopo).

## Como funciona

1. Entrar com uma conta, cujo papel define as telas.
2. Responder a sete perguntas simples, uma por vez.
3. Conferir na matriz o que falta em cada meta.
4. Gerar as tarefas a partir de um modelo de feira, palestra ou campanha.
5. Ver o que fazer na semana e concluir ou reprogramar tarefas.
6. Acompanhar metas, atas e atendimentos no painel e fazer perguntas ao assistente.

Após o login, a entrevista retoma no ponto salvo pela API. Da entrevista saem a matriz e o plano de ação, que a tela Semana mostra por prazo. A situação de cada parte e as verificações pendentes estão no [acompanhamento](docs/blueprint-mvp.md#situação-por-tarefa).

## Tecnologias

- Backend: Python, FastAPI e PostgreSQL 17
- Frontend: React, Vite e TypeScript
- IA: LangChain e LangGraph, com Groq e Gemini e resposta por regra quando eles falham

## Estrutura

| Pasta | Conteúdo |
|---|---|
| `Frontend/` | Aplicação web: telas, componentes e estilos |
| `Backend/` | API: regras, casos de uso, rotas e modelos de plano de ação |
| `IA/` | Integração com os provedores de IA, fluxo do assistente, sugestão de redação e casos de avaliação |
| `Database/` | Esquema do PostgreSQL e cenário fictício |
| `docs/` | Especificação, mini-specs, personas, blueprint, histórico de prompts e Project Charter |

`compose.yaml` fica na raiz para que o banco possa ser iniciado de qualquer pasta do projeto.

## Como executar

Requisitos: [uv](https://docs.astral.sh/uv/), Node.js 24 e Docker com Compose. O uv instala o Python 3.13, se for preciso.

### Banco de dados

Em `Backend`, copie o arquivo de configuração:

```sh
cp .env.example .env
```

Abra `Backend/.env`, preencha `POSTGRES_PASSWORD` com uma senha criada só para este projeto, com letras e números, e inicie o banco:

```sh
docker compose --env-file .env up -d --wait
```

O banco usa a porta 15432 e só aceita conexões deste computador. Se ela estiver ocupada, troque `POSTGRES_PORTA` no mesmo arquivo. A senha vale a partir da primeira inicialização; para trocá-la depois, recrie o banco com `docker compose --env-file .env down -v`, que **apaga os dados locais**.

### Demonstração

Com o banco ligado, compile a web e inicie a API, que serve as duas em um só endereço:

```sh
cd Frontend
npm ci
npm run build
cd ../Backend
uv run uvicorn --factory planejamento.principal:criar_app
```

Abra <http://127.0.0.1:8000>. O sistema inicia vazio e sem contas. Para entrar, carregue o cenário fictício.

Para carregar o cenário fictício e as contas de demonstração, preencha `SENHA_DEMO` em `Backend/.env` com uma senha criada por você, de 10 a 128 caracteres, com letras e números. O projeto não tem senha padrão: sem ela, a carga é recusada e nada é apagado.

Depois, execute em `Backend`. **O comando apaga os dados locais:**

```sh
uv run python -m planejamento.semear
```

Ele cria três contas, todas com a senha que você definiu:

| Usuário | Papel |
|---|---|
| `administracao.demo` | Administração |
| `gestao.demo` | Gestão |
| `consulta.demo` | Consulta |

Para trocar a senha, altere `SENHA_DEMO` e execute o comando de novo.

### Desenvolvimento

Use dois terminais. No primeiro, em `Backend`:

```sh
uv run uvicorn --factory planejamento.principal:criar_app --reload
```

No segundo, em `Frontend`:

```sh
npm ci
npm run dev
```

Abra <http://localhost:5173>. As chamadas a `/api` são repassadas à porta 8000.

Ao mudar uma rota, atualize os tipos da web com a API ligada, em `Frontend`:

```sh
npm run tipos
```

### Testes

Os testes da API exigem o banco ligado. Eles usam esquemas temporários e não alteram os dados da demonstração. Os de `IA/` não usam internet nem chaves.

```sh
cd Backend
uv run pytest
cd ../IA
uv run pytest
cd ../Frontend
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
- [Personas](docs/business-model/personas.md)
- [Blueprint e acompanhamento das tarefas](docs/blueprint-mvp.md)
- [Regras para atualizar o blueprint](AGENTS.md)
- [Histórico de prompts](docs/prompts.md)
- [Project Charter](docs/charter.md)

## Aviso

Este é um protótipo de hackathon, **não um canal oficial da ONG**. O projeto usa somente dados sintéticos: não inclua dados pessoais reais, senhas nem chaves de acesso.

## Licenças

- Código, configurações e scripts: [MIT](LICENSE)
- Documentos (este README e a pasta `docs/`): [CC BY 4.0](docs/LICENSE)
