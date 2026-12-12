# IA

Pacote `assistente_ia`: adaptadores do Groq e do Gemini e fluxo do assistente em LangGraph. O comportamento esperado está na história H8 da [especificação](../docs/spec.md), e o contrato com o Backend, na [MS-1](../docs/mini-specs/MS-1-contrato-do-assistente.md).

A ordem é Groq, Gemini e regra do sistema, com uma tentativa em cada provedor. Sem chaves, a regra responde. O pacote não lê `.env`: recebe as chaves do Backend.

O módulo `sugestao` sugere a redação de uma meta com os mesmos provedores, conforme a [MS-7](../docs/mini-specs/MS-7-sugestao-de-redacao.md). A rota e a tela ainda não existem.

Para rodar os testes, que não usam internet nem chaves:

```powershell
cd IA
uv run pytest
```

A chamada aos provedores reais ainda não foi testada.
