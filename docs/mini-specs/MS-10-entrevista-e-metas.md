# MS-10. Entrevista, objetivos e metas

**Situação:** correção da BE-03 pedida pela coordenação em 12/12/2026. **Tarefa:** BE-03.
**Atende:** H1 e H2, RN1 a RN8, RN22, RN23, CA1.1 a CA1.4 e CA2.1 a CA2.4 da [especificação](../spec.md).

## Objetivo e escopo

Deixar a entrevista e a matriz, já entregues pela BE-03, iguais à especificação, e provar isso no PostgreSQL, com login e por papel. Ficam fora: telas, plano de ação, semana, painel, sugestão de redação e qualquer mudança no banco.

## Interfaces

| Operação | Permissão | Falhas, além de 401 e 403 |
|---|---|---|
| `GET /plano` | `plano:ler` | Nenhuma |
| `PUT /entrevista/{pergunta}` | `plano:editar` | 404 `pergunta_inexistente`; 409 `pergunta_fora_de_ordem`; 422 |
| `POST /objetivos` | `plano:editar` | 409 `pergunta_fora_de_ordem`; 422 |
| `POST /objetivos/{id}/metas` | `plano:editar` | 404 `nao_encontrado`; 409 `pergunta_fora_de_ordem`; 422 |
| `PUT /metas/{id}` | `plano:editar` | 404 `nao_encontrado`; 422 |

Códigos 422 usados: `texto_obrigatorio`, `texto_longo`, `data_invalida`, `data_passada` e `valor_invalido`.

## Diferenças encontradas e decisões

| # | Como estava | Regra | Decisão |
|---|---|---|---|
| D1 | `texto_muito_longo`, `prazo_invalido`, `prazo_no_passado` | Códigos 422 | `texto_longo`, `data_invalida`, `data_passada` |
| D2 | `objetivo_inexistente`, `meta_inexistente`, com `campo` | Código 404 de item | `nao_encontrado`, com `campo` nulo: o erro não é de um campo |
| D3 | `pergunta_nao_pulavel` | RN4 | `texto_obrigatorio`: a pergunta exige texto |
| D4 | `entrevista_incompleta` | RN3 | Removido: a conferência da ordem acontece antes e impede o caso |
| D5 | Prazo malformado na meta respondia `valor_invalido` | Códigos 422 | `data_invalida`, com `campo` igual a `prazo` |
| D6 | `20270102`, `2027-W01-6` e números eram aceitos como data | Contrato: `AAAA-MM-DD` | Só o formato do contrato, na entrevista e na matriz |
| D7 | Objetivo e meta extras eram aceitos antes do fim da entrevista, e o primeiro virava o objetivo da entrevista | RN3 | 409 `pergunta_fora_de_ordem`, com `campo` nulo |
| D8 | Pular uma pergunta já respondida mantinha a resposta, sem criar lacuna | RN3, RN4 | O valor anterior é apagado e a lacuna aparece |
| D9 | Apagar na matriz a medida, o prazo ou o responsável da primeira meta reabria a entrevista | RN4, RN5 | O campo apagado passa a contar como pulado: vira lacuna, e a entrevista continua concluída |
| D10 | `lacunas` ignorava texto vazio | RN1, RN6 | Texto vazio ou só com espaços conta como lacuna |

Já estavam certos e não mudaram: ordem das perguntas, responder de novo (RN3), retomada (RN5), limite de 500 caracteres (RN2), prazo vencido mantido igual (RN7) e resultado sem efeito na situação (RN23). Uma lacuna preenchida na matriz some e não reabre a entrevista.

RN8 é orientação da tela: a API não tem como distinguir uma função de um nome.

## Arquivos compartilhados

Só mudam `dominio/plano.py`, `aplicacao/plano.py`, `rotas/plano.py` e `tests/test_plano.py`. A BE-04 e a BE-05 importam `_objetivo`, `_meta`, `ObjetivoMatriz`, `MetaMatriz`, `TarefaMatriz`, `AvancoMatriz`, `lacunas` e `proxima_pergunta`: nome, assinatura e retorno ficam iguais.

Para cumprir D5 sem mexer em `contrato.py` nem em `erros.py`, `rotas/plano.py` estende `MetaEntrada` e confere o formato do prazo antes do Pydantic. No OpenAPI, a entrada passa a se chamar `MetaRecebida`, com os mesmos campos.

## Critérios e testes

Em `tests/test_plano.py`. "PG" indica aplicação completa, com PostgreSQL em esquema temporário e login; os demais usam memória.

| ID | Critério | Ambiente |
|---|---|---|
| MS10.1 | CA1.1 a CA1.4; na CA1.3, com a aplicação criada de novo sobre o mesmo banco | PG |
| MS10.2 | CA2.1 a CA2.4 | PG |
| MS10.3 | Consulta lê o plano; cada escrita recebe 403 e nada muda. Sem sessão, 401 | PG |
| MS10.4 | Cada recusa (404, 409 e 422) deixa o plano igual (RN22) | PG |
| MS10.5 | D1 a D10, um teste ou mais para cada | Memória e PG |

## Limites conhecidos

- O 409 de D7 foi acrescentado ao contrato em [`spec.md`](../spec.md#contrato-da-api) depois desta correção. A tela precisa tratá-lo.
- Duas respostas enviadas ao mesmo tempo podem se sobrepor, pois a leitura do plano não reserva a linha. A tela desativa o botão durante o envio; resolver na API exigiria mudar o repositório.
