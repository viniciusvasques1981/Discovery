---
name: divergence-arbitration
description: "Organiza uma divergência entre agentes-persona (product-manager, product-designer, technical-reference) em posições, opções, critérios e recomendação, para decisão humana. Use quando duas personas sustentam posições incompatíveis sobre o mesmo item (escopo, tela, viabilidade, prioridade) e a evidência sozinha não resolve."
---

# Arbitragem de Divergências

Skill transversal da Esteira de Produto AI-Enhanced, executada pelo `source-guardian`. As personas olham a iniciativa por ângulos diferentes (valor e escopo, usabilidade, viabilidade) e podem discordar. Esta skill transforma a discordância em um registro que uma pessoa consegue decidir: o que cada persona sustenta, quais são as opções, o que cada uma sacrifica e qual critério favorece qual.

| | |
| :--- | :--- |
| **Entradas** | O item em disputa; a posição de cada persona, escrita pela própria persona; os artefatos e evidências que elas citam |
| **Saída** | Nova seção `ARB-NN` em `arbitragens.md` (modelo em `assets/arbitragem.md`) |
| **Quem arbitra** | `source-guardian`, em nível de modelo avançado |

## Quando acionar

- Duas personas dão respostas incompatíveis sobre o mesmo item: tela que exige algo marcado como inviável; funcionalidade do MVP que o Out of Scope exclui; prioridade que muda o recorte.
- Divergência que a evidência resolve (um fato verificável) **não** vai para arbitragem: corrige-se o artefato.
- Divergência sobre o que a equipe real quer vai direto à pessoa responsável, sem arbitragem.

## Regras de execução

1. **Recomenda, não decide.** A situação nasce "Proposta". A decisão humana, a pessoa e a data só são preenchidas por uma pessoa, com linha em `aprovacoes.md` (tabela Decisões de produto, código ARB-NN). O script acusa arbitragem decidida sem esse registro.
2. **Posição vem da persona.** A conversa principal pede a cada persona envolvida sua posição, em até dez linhas, com a evidência ou o artefato que a sustenta. O árbitro não escreve nem completa a posição de uma persona: o que faltar é `[posição não informada]`.
3. **Persona não representa pessoa.** Uma posição de persona é uma hipótese de como aquele papel veria o item. Não substitui a posição do Tech Lead, do Product Designer ou do Product Manager reais.
4. **Árbitro independente.** O `source-guardian` só arbitra item que não produziu. A arbitragem não altera os artefatos em disputa.
5. **Critérios verificáveis.** Cada critério cita fonte: Key Result de `02-estrategia.md`, restrição de `04-feature-frames.md` ou de `contexto.md`, requisito de acessibilidade, custo de reversão informado. Preferência sem critério não é critério.
6. **Sacrifício explícito.** Cada opção declara o que sacrifica. A recomendação declara o que não pôde ser avaliado e por quê.
7. **Sem dado, sem estimativa.** Custo, prazo e impacto sem dado informado ficam `[pendente de dados]`.
8. **Pelo menos duas opções**, incluindo "manter como está" quando viável.

## Algoritmo de Execução

1. Numerar a arbitragem (`ARB-NN`, sequência de `arbitragens.md`). Se o arquivo não existir, criá-lo a partir de `assets/arbitragem.md`, mantendo o cabeçalho.
2. Registrar o item em disputa, as personas envolvidas e o decisor nomeado pelo usuário.
3. Copiar cada posição para a tabela Posições, sem reescrever, com fundamento e fonte.
4. Derivar as opções das posições, sem ordená-las por preferência do árbitro.
5. Definir os critérios e a fonte de cada um.
6. Recomendar a opção que os critérios favorecem e declarar o que não pôde ser avaliado.
7. Deixar a Decisão humana em "Pendente".

## Fechamento

1. Acrescentar a linha da arbitragem à seção do módulo em `contexto.md`, como Dúvida em aberto.
2. Executar `python3 scripts/iniciativa.py verificar iniciativas/<slug>`.
3. Devolver à conversa principal o item, as opções, a recomendação e o critério, em até dez linhas.
