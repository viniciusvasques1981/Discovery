# Business Case: Reserva de salas (exemplo fictício)

> **Base:** 02-estrategia.md@de51cdf8, 04-feature-frames.md@c3b6f9f2

## Brief

| | |
| :--- | :--- |
| **Leitor** | Helena, que aprova o investimento do trimestre. |
| **O que o leitor já sabe** | O problema e a meta de 70% de reservas por autoatendimento. |
| **Decisão ou ação pedida** | Informar os dados que faltam para monetizar o benefício e calcular o retorno. |
| **Extensão** | Até duas páginas. |
| **Fora deste documento** | Escopo e Out of Scope: ver `04-feature-frames.md`. |

## Pergunta

O benefício esperado do autoatendimento justifica o esforço do MVP? Horizonte analisado: o das janelas dos Key Results, até o 2º mês após o lançamento.

## Benefício

| Key Result | Mudança esperada | Valor monetário | Fonte |
| :--- | :--- | :--- | :--- |
| KR1 — conflitos por mês | 41 → 0 | `[pendente de dados]`: o custo de um conflito não foi informado | E003, E004 |
| KR2 — reservas por autoatendimento | 0% → 70% | `[pendente de dados]`: o tempo da recepção por reserva nunca foi medido; a estimativa de duas horas por dia por unidade é declaração | E002, E007, E009 |
| KR3 — medição de não comparecimento | inexistente → ativa | não monetizável neste ciclo; habilita a decisão sobre o registro de comparecimento (FF-05) | E008 |

Benefícios não monetários: confiança do membro de que a sala reservada estará disponível (E004, E005). Não convertido em valor.

## Custo

| Item | Quantidade | Valor | Fonte |
| :--- | :--- | :--- | :--- |
| Construção do MVP | FF-01 (3) + FF-03 (2) + FF-02 (8) = 13 pontos | `[pendente de dados]`: custo por ponto não informado | 04-feature-frames.md |
| Equipe | 3 desenvolvedores até o fim do trimestre | `[pendente de dados]`: custo da equipe não informado | E011, E012 |
| Operação e manutenção | `[pendente de dados]` | `[pendente de dados]` | — |

## Retorno

Não calculado. Retorno líquido, ROI e payback exigem o valor monetário do benefício e o custo de construção, ambos `[pendente de dados]`. Dados necessários: custo de um conflito de reserva; tempo medido da recepção por reserva; custo mensal da equipe de desenvolvimento.

## Sensibilidade

Sem valores, não há cálculo a variar. A premissa que mais pesa na conclusão é a adesão de 70% ao autoatendimento (E009), que é declaração da sponsor e não foi validada `[inferência]`: o benefício operacional de KR2 depende dela.

## Premissas e lacunas

| # | Premissa ou dado ausente | Quem pode informar |
| :--- | :--- | :--- |
| 1 | Custo de um conflito de reserva | Helena |
| 2 | Tempo da recepção por reserva, medido | Rui |
| 3 | Custo mensal da equipe de desenvolvimento | Bianca e Helena |
| 4 | Custo de operação e manutenção | Bianca |
