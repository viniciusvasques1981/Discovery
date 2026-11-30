# Ajuste Pocket: [título]

| | |
| :--- | :--- |
| **Identificador** | AJ-[NN] |
| **Data** | AAAA-MM-DD |
| **Solicitante** | |
| **Iniciativa relacionada** | `iniciativas/[slug]/` ou "nenhuma" |
| **Aprovador** | [nome e papel] — [data] |
| **Situação** | Em elaboração / Aprovado / Escalonado para a trilha expressa |

## 0. Triagem

Todas as respostas devem ser "Sim". Um "Não" encaminha o ajuste para a trilha expressa.

| Critério | Sim / Não |
| :--- | :--- |
| Altera uma única etapa de interação (tela, modal ou componente) de uma jornada existente, sem efeito colateral em outros fluxos ou perfis | |
| Cabe em uma única issue, com esforço até 5 na escala do time | |
| Não coleta dado pessoal novo, não expõe dado pessoal existente a novos perfis ou telas e não altera finalidade nem retenção | |
| Não exige integração externa, nova entidade no modelo de dados nem alteração de contrato de API existente (aceita novo parâmetro ou campo opcional retrocompatível) | |
| Pode ser desfeito por rollback ou feature flag, sem script de limpeza nem migração reversa | |
| Não altera a Visão de Produto, os OKRs nem um Out of Scope vigente (conferido em `04-feature-frames.md`) | |
| Tem ao menos uma evidência rastreável (item 1) | |

## 1. Problema e evidência

- **O que acontece hoje:**
- **Quem é afetado:**
- **Evidência** (ao menos uma):

| Tipo | Descrição | Fonte |
| :--- | :--- | :--- |
| Dado de uso / Gravação de sessão / Chamado de suporte / Relato de usuário / Achado de teste | | |

- **O que é suposição:** [causa presumida ou efeito esperado ainda não comprovado]

## 2. Resultado esperado

| | |
| :--- | :--- |
| **Métrica** | |
| **Valor atual** | [número com fonte, ou `[pendente de dados]`] |
| **Direção esperada** | Aumentar / Diminuir / Eliminar |
| **Key Result relacionado** | KR_ da iniciativa, ou "nenhum" |

## 3. Feature Frame

| | |
| :--- | :--- |
| **Contexto** | Momento exato e gatilho em que o ajuste entra em ação. |
| **Problema** | A dor específica resolvida. |
| **Solução** | O comportamento funcional e visual após o ajuste. |
| **Esforço (Fibonacci)** | 1 / 2 / 3 / 5 |

**Out of Scope (Limites Rígidos):**

- Não [limite verificável].

## 4. Interface

Somente o que muda.

| Tela / elemento | Antes | Depois |
| :--- | :--- | :--- |
| | | |

- **Estados afetados** (carregando, vazio, erro, sucesso):
- **Microcopy:**
- **Acessibilidade** (contraste, foco, área de toque, leitor de tela): [o que precisa ser conferido neste ajuste, ou "sem impacto"]

## 5. Handoff

### ISSUE AJ-[NN] — [título]

**Por quê:** [problema e evidência em uma frase] — [métrica esperada].

**Escopo:** [solução do Feature Frame]

**Out of Scope** (transcrito do item 3):

- Não [limite].

**Critérios de aceite:**

```gherkin
# language: pt
Funcionalidade: [nome]

  Cenário: [AJ-NN-C1] Caminho feliz — [objetivo]
    Dado que [estado inicial]
    Quando [ação]
    Então [resultado observável]

  Cenário: [AJ-NN-C2] Exceção ou borda — [objetivo]
    Dado que [estado inicial]
    Quando [ação]
    Então [resultado observável]

  Cenário: [AJ-NN-C3] Não regressão — [comportamento que deve permanecer]
    Dado que [estado inicial]
    Quando [ação]
    Então [resultado observável]
```

## 6. Verificação pós-entrega

| | |
| :--- | :--- |
| **O que conferir** | [a métrica do item 2] |
| **Onde** | [ferramenta ou relatório] |
| **Quando** | [prazo após a publicação] |
| **Resultado** | [preencher após a conferência] |

## Autoverificação

| Verificação | Resultado |
| :--- | :--- |
| 1. Evidência: fonte rastreável citada, valor ausente marcado `[pendente de dados]` e suposição marcada `[inferência]` | |
| 2. Escopo técnico: cabe em uma issue com esforço até 5, sem dado pessoal novo, sem alteração de contrato de API e sem sinal de escalonamento | |
| 3. Histórico: não contraria Out of Scope, OKR nem decisão vigente da iniciativa; sem iniciativa, declarado na triagem | |
| 4. Limites: Out of Scope específico, idêntico nos itens 3 e 5 | |
| 5. Interface: antes e depois, estados aplicáveis (padrão, carregando, vazio, erro), microcopy literal e acessibilidade | |
| 6. Verificação: ao menos três cenários BDD (feliz, exceção, não regressão) sem termo vago e uma métrica com fonte e momento de medição | |

Cada item recebe "Passa" ou "Falha". Item em "Falha" impede a emissão da issue (item 5) e a aprovação.
