# Módulo 4 — Feature Frames: sincronizacao-fabricacao-canteiro

**Entrada:** `contexto.md`, `03-modelagem.md` e, se executadas, `02b-validacao-hipoteses.md` e `03b-arvore-oportunidades.md`. A etapa 3B não foi executada.

> Simulação fictícia. As decisões e evidências são ilustrativas e não representam validação com clientes reais.

## Catálogo de Feature Frames

### FF-01 — Painel de Sincronização Fábrica x Canteiro

| | |
| :--- | :--- |
| **Estágio da jornada** | J3, J5 |
| **Key Result relacionado** | KR2 |
| **Dor atendida** | P1 |
| **Hipótese de origem e situação** | H1 — não validada `[não validada]` |
| **Contexto** | Planejamento e execução são geridos em sistemas distintos e pouco integrados. |
| **Problema** | As equipes não têm uma visão compartilhada e atualizada do cronograma, da liberação de elementos e do status operacional. |
| **Solução** | Painel gerencial com leitura consolidada da sincronização entre fábrica e canteiro e acesso ao status por frente. |
| **MVP** | Sim |
| **Valor (1–5)** | [pendente de dados] |
| **Confiança** | [pendente de dados] |
| **Esforço (Fibonacci)** | [pendente de dados] |
| **Depende de** | — |
| **Fornece para** | — |

**Out of Scope (Limites Rígidos):**

- Não substitui todas as fontes de dados.
- Não vai além de ingestão seletiva e visualização das informações disponíveis.

*Evidências: E002, E008, E011, E024.*

---
### FF-02 — Impacto de Alterações de Projeto

| | |
| :--- | :--- |
| **Estágio da jornada** | J1, J2 |
| **Key Result relacionado** | KR1 |
| **Dor atendida** | P2 |
| **Hipótese de origem e situação** | H1 — não validada `[não validada]` |
| **Contexto** | Alterações de projeto afetam a sequência de execução e hoje exigem coordenação manual. |
| **Problema** | Mudanças podem não chegar a tempo às equipes de campo. |
| **Solução** | Destacar as alterações registradas e seus impactos conhecidos em cronograma, materiais e frentes afetadas. |
| **MVP** | Sim |
| **Valor (1–5)** | [pendente de dados] |
| **Confiança** | [pendente de dados] |
| **Esforço (Fibonacci)** | [pendente de dados] |
| **Depende de** | — |
| **Fornece para** | — |

**Out of Scope (Limites Rígidos):**

- Não prevê alterações não registradas.
- Não automatiza decisões de replanejamento.

*Evidências: E003, E004, E015, E021.*

---
### FF-03 — Status de Componentes e Ferramental

| | |
| :--- | :--- |
| **Estágio da jornada** | J4 |
| **Key Result relacionado** | KR3 |
| **Dor atendida** | P3 |
| **Hipótese de origem e situação** | H3 — não validada `[não validada]` |
| **Contexto** | Materiais, formas e gabaritos não têm rastreio integrado ao processo de obra. |
| **Problema** | A indisponibilidade no momento de uso pode interromper a execução. |
| **Solução** | Apresentar o status disponível de componentes, formas e ferramental por frente, condicionado à existência e à qualidade dos dados de origem. |
| **MVP** | Sim |
| **Valor (1–5)** | [pendente de dados] |
| **Confiança** | [pendente de dados] |
| **Esforço (Fibonacci)** | [pendente de dados] |
| **Depende de** | — |
| **Fornece para** | — |

**Out of Scope (Limites Rígidos):**

- Não funciona sem identificadores consistentes e sem atualização das fontes.
- Não otimiza estoque automaticamente.

*Evidências: E005, E006, E007, E022.*

---

## Checagem de viabilidade técnica

Não preenchida: nenhuma checagem do Tech Lead consta na iniciativa. `[a validar com o time técnico]`

| Feature Frame | Esforço proposto | Esforço revisado | Dependências e restrições | Risco técnico | Parecer |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FF-01 | [pendente de dados] | [pendente de dados] | Integração seletiva com ERP e planilhas (E009, E018) | [pendente de dados] | [pendente de dados] |
| FF-02 | [pendente de dados] | [pendente de dados] | Identificadores de projeto e frente consistentes | [pendente de dados] | [pendente de dados] |
| FF-03 | [pendente de dados] | [pendente de dados] | Identificadores consistentes de material, forma e gabarito | [pendente de dados] | [pendente de dados] |

**Responsável pela checagem:** [pendente de dados]

## Matriz de priorização

Índice = Valor × Confiança ÷ Esforço revisado. Sem valor, confiança e esforço informados, o índice não é calculado.

| Ordem | Feature Frame | Estágio | Key Result | Valor | Confiança | Esforço | Índice | MVP |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| [pendente de dados] | FF-01 | J3, J5 | KR2 | [pendente de dados] | [pendente de dados] | [pendente de dados] | [pendente de dados] | Sim |
| [pendente de dados] | FF-02 | J1, J2 | KR1 | [pendente de dados] | [pendente de dados] | [pendente de dados] | [pendente de dados] | Sim |
| [pendente de dados] | FF-03 | J4 | KR3 | [pendente de dados] | [pendente de dados] | [pendente de dados] | [pendente de dados] | Sim |

## Recorte de MVP

- **Entra no MVP:** FF-01, FF-02 e FF-03.
- **Ciclos seguintes:** previsão avançada de demanda e otimização global de portfólio; integração profunda com ERPs e ferramentas de campo.
- **Candidatos fora do ciclo** (propostos na arquitetura de interface recebida, sem Feature Frame nem decisão de escopo): app mobile offline-first, autenticação RBAC, captura fotográfica obrigatória e fila de sincronização; gestão de roadmap e de roster de squad (confirmar se pertencem ao produto); indicadores com metas numéricas de exemplo ("80 → 15", "turnover -20%"), não tratados como baseline nem como meta.
