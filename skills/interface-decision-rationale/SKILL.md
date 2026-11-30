---
name: interface-decision-rationale
description: "Registra e justifica uma decisão de interface perante quem decide (liderança, PM, Tech Lead), com opções, fundamento, efeito esperado em Key Result e o que se perde. Use quando uma escolha de tela, fluxo ou componente precisar ser defendida, aprovada ou revista fora do time de Design."
---

# Justificativa de Decisão de Interface

Documento da frente de Design que leva uma escolha de interface a quem decide. Equivale, para Design, ao Decision Memo da frente de Produto: opções, escolha, decisor, o que se perde e como validar. O fundamento é técnico (heurística, WCAG, Design System, achado de teste) e a ligação com o negócio é o Key Result afetado.

| | |
| :--- | :--- |
| **Entradas** | `05-prototipacao.md`, `04-feature-frames.md`, `evidencias.md` (só as evidências citadas) e `05b-teste-usabilidade.md`, se existir |
| **Saída** | `design/decisoes/DI-NN-<slug>.md` (modelo em `assets/design-decisao.md`) |
| **Antecedente** | `doc-brief` |
| **Apoio** | `get-more-perspectives`, quando houver dúvida sobre as opções; `match-my-writing-style` |
| **Frente** | Design lidera; Produto participa quando a decisão altera escopo, prazo ou Key Result |

## Regras de execução

1. Pelo menos duas opções. Incluir "manter como está" quando for alternativa viável.
2. O decisor é nomeado pelo usuário. O agente propõe e registra; não decide.
3. Cada linha de Fundamento cita a fonte: evidência (E001…), achado de `05b-teste-usabilidade.md` ou critério técnico nomeado. O que vai além recebe `[inferência]`. Preferência estética sem fundamento não é fundamento.
4. Efeito esperado liga a decisão a um Key Result de `02-estrategia.md`. Sem linha de base ou sem estimativa de efeito, registrar `[pendente de dados]`; não estimar.
5. "O que se perde" é obrigatório. Inclui o custo para o usuário final e para o desenvolvimento, quando houver.
6. A decisão não amplia o escopo. Opção que exija item do Out of Scope do Feature Frame volta ao `experience-modeler` e deixa de ser decisão de interface.
7. Situação "Proposta" passa a "Aprovada" somente com a aprovação de uma pessoa, registrada na tabela Decisões de produto de `aprovacoes.md` com o código DI-NN. O script acusa documento aprovado sem registro.
8. Teste de usabilidade e dados de uso são informados pelo usuário. O agente não simula participantes.

## Algoritmo de Execução

1. Numerar a decisão (`DI-NN`, sequência própria de `design/decisoes/`) e aplicar `doc-brief`. O leitor é o decisor.
2. Contexto: Feature Frame, tela ou fluxo, e o problema que exige escolha, em poucas linhas.
3. Opções: descrever cada uma com o que ganha e o que perde, sem ordenar por preferência do agente.
4. Decisão: escolha, decisor e critério verificável (heurística, requisito de acessibilidade, restrição do Design System, Key Result).
5. Fundamento e Efeito esperado, nesta ordem.
6. O que se perde e Como validar: o teste da Etapa 5B ou o evento do Plano de Instrumentação, e o sinal que desfaria a escolha.
7. Consequências: próximos passos com responsável.

## Fechamento

1. `python3 scripts/iniciativa.py carimbar iniciativas/<slug> design/decisoes/DI-NN-<slug>.md 05-prototipacao.md 04-feature-frames.md`.
2. Acrescentar a decisão à lista da seção Interface de `contexto.md`.
3. Após a aprovação, registrar em `aprovacoes.md`. Executar `iniciativa.py verificar`.
