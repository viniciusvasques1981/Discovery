---
name: product-one-pager
description: "Resume em uma página a aposta de produto para quem decide investir: problema, público, proposta, Key Results, riscos e decisão pedida, derivados do Discovery e da Estratégia. Use após o Módulo 2 para obter um sim ou não do sponsor ou da liderança antes de detalhar escopo."
---

# One-Pager de Produto

Documento da frente de Produto. Deriva de artefatos já aprovados; não cria conteúdo novo.

| | |
| :--- | :--- |
| **Entradas** | `contexto.md`, `01-discovery.md` (dores), `02-estrategia.md` (Visão, hipóteses, KRs) |
| **Saída** | `produto/one-pager.md` (modelo em `assets/produto-one-pager.md`) |
| **Antecedente** | `doc-brief` |
| **Frente** | Produto lidera; Design revisa o problema e o público |

## Regras de execução

1. Aplicar `doc-brief` primeiro. O leitor é quem decide investir.
2. Uma página: até 350 palavras fora do Brief. O script avisa quando excede.
3. Cada afirmação cita dor (P#), Key Result (KR#) ou evidência (E###). O que vai além recebe `[inferência]`; hipótese sem teste recebe `[não validada]`; dado ausente, `[pendente de dados]`.
4. Não copia a Matriz CSD, a Matriz de Hipóteses nem o Out of Scope. Aponta para eles.
5. Não pede aprovação de escopo: o recorte de MVP é decidido no Módulo 4, e este documento pede a decisão de investir.

## Algoritmo de Execução

1. Selecionar até três dores validadas e até três Key Results. Descartar as demais, sem justificar no texto.
2. Escrever, nesta ordem: Problema, Para quem, Proposta, Como saberemos que funcionou, Riscos e o que ainda não sabemos, Decisão pedida.
3. Em Riscos, incluir as hipóteses de risco Alto não validadas e as Dúvidas abertas que mudariam a decisão.
4. Em Decisão pedida, informar o que o leitor decide, até quando e o que acontece se não decidir. As restrições de equipe e de prazo vêm das evidências.

## Fechamento

1. Carimbar a base: `python3 scripts/iniciativa.py carimbar iniciativas/<slug> produto/one-pager.md 01-discovery.md 02-estrategia.md`.
2. Atualizar a linha do One-Pager na seção Produto de `contexto.md`.
3. Executar `iniciativa.py verificar`. A aprovação é de quem decide, registrada em `aprovacoes.md`.
