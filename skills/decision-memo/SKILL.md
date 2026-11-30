---
name: decision-memo
description: "Registra uma decisão de produto com opções, escolha, decisor, o que se perde (trade-off) e reversibilidade. Use quando houver mais de uma opção viável: recorte de MVP, etapa opcional, prioridade entre Feature Frames, escolha entre soluções ou quando for preciso defender o que não será construído."
---

# Decision Memo

Documento da frente de Produto que cobre decisão e trade-off em um único registro. Formato adaptado do registro de decisão de arquitetura (contexto, decisão, consequências), com opções e reversibilidade explícitas.

| | |
| :--- | :--- |
| **Entradas** | O artefato que originou a decisão (por exemplo, a Matriz de priorização, a Matriz de Hipóteses ou `aprovacoes.md`) e as evidências citadas |
| **Saída** | `produto/decisoes/DEC-NN-<slug>.md` (modelo em `assets/produto-decisao.md`) |
| **Antecedente** | `doc-brief` |
| **Apoio** | `get-more-perspectives`, quando houver dúvida sobre as opções |
| **Frente** | Produto lidera; Design participa quando a decisão afeta jornada ou interface |

## Regras de execução

1. Pelo menos duas opções. Incluir "não fazer" quando for alternativa viável.
2. O decisor é nomeado pelo usuário. O agente propõe e registra; não decide.
3. "O que se perde" é obrigatório e descreve o que a escolha abandona ou adia. Memo sem trade-off declarado é incompleto.
4. Reversibilidade informa se a decisão pode ser desfeita, o custo de desfazer e o sinal que indicaria erro, com Key Result e prazo.
5. Situação "Proposta" passa a "Aprovada" somente com a aprovação de uma pessoa, registrada na tabela Decisões de produto de `aprovacoes.md`. O script acusa memo aprovado sem registro.
6. Cada opção cita a evidência que a sustenta. O que vai além recebe `[inferência]`.

## Algoritmo de Execução

1. Numerar a decisão (`DEC-NN`) e aplicar `doc-brief`. O leitor é o decisor.
2. Contexto: a situação, o artefato de origem e as evidências, em poucas linhas.
3. Opções: descrever cada uma com o que ganha e o que perde, sem ordenar por preferência do agente.
4. Decisão: escolha, decisor e critério. O critério é verificável (índice da matriz, Key Result, restrição citada).
5. Preencher O que se perde e Reversibilidade a partir da opção escolhida.
6. Consequências: próximos passos com responsável.

## Fechamento

1. `python3 scripts/iniciativa.py carimbar iniciativas/<slug> produto/decisoes/DEC-NN-<slug>.md <artefato de origem>`.
2. Acrescentar a decisão à lista da seção Produto de `contexto.md`.
3. Após a aprovação, registrar em `aprovacoes.md`. Executar `iniciativa.py verificar`.
