---
name: doc-brief
description: "Define leitor, decisão ou ação pedida e extensão antes de escrever qualquer documento de comunicação ou decisão (one-pager, memo, business case, roadmap, resumo). Use antes de redigir um documento para outra pessoa ler, ou quando um documento está longo, difuso ou sem pedido claro."
---

# Brief do Documento

Skill de apoio da frente de Produto da esteira. Antecede as demais skills de `produto/` e serve também a qualquer documento escrito fora da esteira.

| | |
| :--- | :--- |
| **Entradas** | O pedido do usuário; `contexto.md`, se o documento pertence a uma iniciativa |
| **Saída** | Bloco `## Brief` no início do documento (modelo em `assets/produto-brief.md`) |
| **Frente** | Produto. A frente de Design também a usa ao escrever para liderança |

## Por que existe

Documento sem leitor definido tende a incluir o que o autor sabe, e não o que o leitor precisa para decidir. O brief fixa três limites antes da redação: quem lê, o que se pede e quanto cabe.

## Regras de execução

1. Leitor e decisão pedida vêm do usuário. Não são presumidos. Se o usuário não sabe qual decisão o documento deve provocar, o documento ainda não é o passo seguinte: registrar como Dúvida em `contexto.md` e parar.
2. Havendo mais de um leitor, o brief nomeia o que decide. Os demais são atendidos por link para o artefato, e não por mais texto.
3. Texto escrito em nome do usuário aplica `match-my-writing-style`.

## Algoritmo de Execução

### 1. Perguntar o que falta

No máximo três perguntas, só as que o pedido não responde:

- Quem decide ou age com este documento e o que essa pessoa já sabe?
- Qual é a decisão ou ação pedida? Verbo, objeto e prazo.
- Quanto tempo essa pessoa dedica à leitura?

### 2. Converter tempo de leitura em extensão

Referência de trabalho: 200 palavras por minuto. É convenção, não medida; ajustar ao leitor. Um minuto de leitura equivale a cerca de 200 palavras, e uma página a cerca de 350.

### 3. Definir o que fica de fora

O que o leitor não precisa para decidir vai para outro artefato, citado por link.

### 4. Escolher o documento

| Decisão pedida | Documento | Skill |
| :--- | :--- | :--- |
| Investir ou não nesta aposta | One-Pager | `product-one-pager` |
| Justificar o custo diante do benefício | Business Case | `business-case` |
| Escolher entre opções | Decision Memo | `decision-memo` |
| Alinhar ordem de entrega e expectativa de prazo | Roadmap Narrative | `roadmap-narrative` |
| Informar a conclusão a quem tem pouco tempo | Resumo Executivo | `executive-summary` |

### 5. Gravar e usar o brief

Gravar o bloco no início do documento. Ao redigir cada seção, voltar ao brief: o que não serve ao leitor nem à decisão pedida sai ou vira link.
