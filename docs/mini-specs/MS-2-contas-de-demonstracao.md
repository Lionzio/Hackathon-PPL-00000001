# MS-2. Contas de demonstração e módulo de senha

**Situação:** aprovada em 12/12/2026. **Tarefa:** DAD-04. **Afeta:** BE-02 (login) e BE-06 (painel de acesso), que usam o mesmo módulo de senha.
**Base:** RN25, RNF2, RNF4, RNF7, CA9.1, CA12.1 e a seção "Dados sintéticos" da [especificação](../spec.md).

## Resultado

Um comando recria o cenário e uma conta por papel. O hash de senha é gerado e conferido em um só lugar.

## Módulo de senha: `Backend/src/planejamento/aplicacao/senha.py`

| Função | Comportamento |
|---|---|
| `gerar_hash(senha) -> str` | Recusa senha fora de 10 a 128 caracteres com `ErroDeNegocio("valor_invalido", ..., "senha")`. Cada chamada usa um sal novo |
| `conferir(senha, senha_hash) -> bool` | Compara com `hmac.compare_digest`. Com `senha_hash=None` (usuário inexistente), faz o mesmo cálculo e devolve `False`. Hash em outro formato levanta `ValueError`, porque é dado corrompido |

- Texto guardado em `usuarios.senha_hash`: `scrypt$16384$8$5$<sal>$<hash>`. Sal de 16 bytes e hash de 32 bytes, em base64.
- Só a biblioteca padrão: `hashlib.scrypt` com n=2^14, r=8, p=5.
- A senha é a única exceção à RN1: os espaços das pontas são mantidos. Ela passa por normalização Unicode NFC, para que "é" valha igual em qualquer teclado.
- O módulo não registra nada em log, e nenhuma mensagem de erro traz a senha.
- Fora do módulo, a cargo da BE-02: contagem de falhas, bloqueio, conta desativada e sessão.

## Carga do cenário

- `cenario.json` recebe `contas`, só com usuário e papel: `administracao.demo`, `gestao.demo` e `consulta.demo`, nessa ordem, com `id` 1, 2 e 3.
- As três usam a senha de `SENHA_DEMO`, lida de `Backend/.env`. Ela é opcional na configuração: a API inicia sem ela.
- A senha é conferida **antes de abrir o banco**. Se faltar, ou tiver menos de 10 ou mais de 128 caracteres, o comando termina com código 1 e uma mensagem que diz o que corrigir.
- Apagar e recarregar ocorrem em uma só transação (RN22).
- `.env.example` traz `SENHA_DEMO=` vazio. O README explica como definir a senha e não sugere nenhuma.
- A carga não gera auditoria: não há autor. O esquema do banco não muda.

## Critérios e testes

| ID | Critério | Teste |
|---|---|---|
| MS2.1 | A senha certa confere; a errada, a vazia e a que só muda maiúsculas, não | `test_senha.py` |
| MS2.2 | A mesma senha gera dois textos diferentes, no formato definido e sem a senha | `test_senha.py` |
| MS2.3 | 9 e 129 caracteres são recusados; 10 e 128 são aceitos | `test_senha.py` |
| MS2.4 | Usuário inexistente devolve `False` e executa `scrypt` uma vez, com os mesmos parâmetros | `test_senha.py`, contando as chamadas, sem medir tempo |
| MS2.5 | Sem `SENHA_DEMO`, ou com senha curta, a carga é recusada e os dados já salvos continuam iguais | `test_semear.py` |
| MS2.6 | Duas cargas dão o mesmo estado: 3 contas ativas, sem falhas, sessões nem auditoria, e 18 atendimentos. Só o sal e o hash mudam | `test_semear.py` |
| MS2.7 | Depois da carga, a senha confere nas três contas, cada uma com seu papel | `test_semear.py` |
| MS2.8 | `SENHA_DEMO` não aparece no `repr` da configuração nem na saída do comando | `test_semear.py` |

O custo real do cálculo foi de cerca de 1 s por senha no computador da equipe, com o Python instalado pelo uv. Testes que criam contas usam a fixture `scrypt_rapido`; um deles mantém o custo real.

Os testes geram a senha na hora; nenhuma fica escrita no repositório.
