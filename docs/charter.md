# Project Charter

**Projeto:** protótipo de planejamento e gestão para a ONG Juntas Somos Mais Fortes, do Recife (Desafio 1).
**Situação em 12/12/2026, às 13h10:** em desenvolvimento, ainda sem função completa de ponta a ponta. **Pronto:** base da web e da API, banco de dados, cenário fictício, consulta aos modelos de plano e partes internas do assistente. **Falta:** login, entrevista, matriz, semana, painel, assistente nas telas e teste com os provedores de IA. Detalhes: [README](../README.md) e [especificação](spec.md).

## Problema

A ONG declara processos estratégicos "ainda pouco estruturados". O desafio aponta falta de planejamento estratégico e pouca prática em gestão de projetos. Falta um caminho simples entre o que a organização quer alcançar e o que precisa ser feito nesta semana.

## Beneficiários

- **Diretos:** quem faz a gestão da ONG, com pouca familiaridade com tecnologia, e as pessoas voluntárias que acompanham as ações.
- **Indiretos:** crianças autistas e suas famílias, pela continuidade das ações.

## Solução

Um sistema web em que a gestão responde a perguntas simples e sai com um plano que diz o que fazer nesta semana:

- **Entrevista e matriz:** missão, visão, objetivos e metas, com aviso do que falta em cada meta.
- **Semana:** tarefas com prazo, geradas de modelos de feira, palestra e campanha.
- **Painel:** metas, atas e relatórios de atendimento em um só lugar.
- **Acesso:** login com três papéis (Administração, Gestão e Consulta).
- **Assistente com IA:** responde com base nos dados salvos e mostra as fontes. Se os provedores de IA falharem, o próprio sistema responde por regras.

## Premissas

- O protótipo usa somente dados fictícios.
- Funciona em um computador, sem serviço pago: software aberto e camadas gratuitas de IA. Hospedagem e suporte ficam fora desta etapa e terão custo a estimar.
- A gestão consegue reservar um momento por semana para atualizar as tarefas (a validar).
- Perguntas, modelos de plano e papéis são propostas da equipe, a validar com a ONG.

## Riscos

| Risco | Resposta |
|---|---|
| A equipe da ONG não adotar o sistema | Uma pergunta por vez, linguagem simples e início por uma única ação real |
| Dado pessoal chegar à IA | Só dados fictícios, aviso na tela, bloqueio de perguntas com e-mail, telefone ou CPF e limite por papel |
| IA errar ou ficar indisponível | Fontes visíveis, aviso para conferir e resposta por regras |
| Prazo curto para o escopo | Cortar primeiro a sugestão de redação com IA, que é opcional |

## Próximos passos

1. Validar com a ONG as perguntas, os modelos de plano e os papéis.
2. Escolher uma pessoa de referência na ONG e orientar o uso com uma ação real, como uma feira.
3. Fazer um piloto de 30 dias, medindo metas completas, tarefas concluídas no prazo e tempo gasto no planejamento, com registro da situação inicial.
4. Antes de usar dados reais, rever proteção de dados, provedor de IA, cópia de segurança e hospedagem.
5. Com o resultado do piloto, estimar o custo de manutenção e decidir a continuidade.
