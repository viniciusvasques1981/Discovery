---
name: business-case
description: "Compara benefício e custo de uma iniciativa a partir dos Key Results e do esforço dos Feature Frames, sem estimar o que não foi informado: benefício por KR, custo, retorno, sensibilidade e lacunas de dados. Use para justificar investimento a finanças ou liderança, após o Módulo 2 (benefício) e após o Módulo 4 (custo e retorno)."
---

# Business Case

Documento da frente de Produto. Registra valores informados; não os estima.

| | |
| :--- | :--- |
| **Entradas** | `contexto.md`, `02-estrategia.md` (KRs e linhas de base), `04-feature-frames.md` (MVP e esforço) |
| **Saída** | `produto/business-case.md` (modelo em `assets/produto-business-case.md`) |
| **Antecedente** | `doc-brief` |
| **Frente** | Produto lidera; Design informa o esforço e o que o MVP não cobre |

## Regras de execução

1. Valor monetário, custo por ponto, custo de equipe, preço e receita por unidade vêm do usuário ou de evidência citada. Sem dado, registrar `[pendente de dados]` e listar em Premissas e lacunas, com quem pode informar.
2. Esforço em pontos do `04-feature-frames.md` é unidade relativa. Converter em horas ou reais exige dado informado.
3. Retorno líquido, ROI e payback só são calculados com valores que têm fonte. Sem eles, a seção Retorno lista os dados necessários e não apresenta número.
4. Faixas e cenários só existem se o usuário fornecer os limites. Não inventar cenário conservador, base ou otimista.
5. Cada linha de Benefício, Valor por alavanca, Custo e Retorno cita evidência (E###), arquivo de origem ou traz `[pendente de dados]`, `[inferência]` ou `[informado por <nome>]`. O script confere.
6. Benefício não monetário é listado à parte e não é convertido em valor.

## Algoritmo de Execução

### Primeira versão (após o Módulo 2)

1. Aplicar `doc-brief`. O leitor costuma ser quem aprova orçamento.
2. Em Benefício, uma linha por Key Result: mudança esperada (linha de base → meta) e valor monetário, quando houver dado.
3. Registrar em Premissas e lacunas cada dado que falta para monetizar.

### Versão completa (após o Módulo 4)

1. Em Custo, listar os Feature Frames do MVP com o esforço revisado e a soma. Acrescentar equipe e operação com os dados informados.
2. Calcular Retorno com as fórmulas do modelo, apenas onde há valores com fonte.
3. Se o Tipo de valor da seção Portfólio de `contexto.md` for Monetário, preencher Valor por alavanca: potencial e meta por alavanca e por ano, somente com dado citado. A soma do potencial de um ano não pode diferir do benefício anual sem explicação em Premissas e lacunas.
4. Em Sensibilidade, apontar a premissa que mais pesa na conclusão, em geral a de adesão ou de volume. Variar uma por vez, só com faixas informadas.
5. Reclassificar a conclusão se uma hipótese de risco alto foi refutada (`02b-validacao-hipoteses.md`, quando existir).

## Fechamento

1. `python3 scripts/iniciativa.py carimbar iniciativas/<slug> produto/business-case.md 02-estrategia.md 04-feature-frames.md`.
2. Atualizar a linha do Business Case na seção Produto de `contexto.md`.
3. Executar `iniciativa.py verificar`.
