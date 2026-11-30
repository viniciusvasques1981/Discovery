---
name: pocket-feature-frame
description: "Versão pocket da Esteira de Produto AI-Enhanced, para ajustes pequenos em produto existente: correção de usabilidade, mudança de microcopy, novo estado de tela, campo ou regra simples. Produz um único documento curto com triagem, problema e evidência, resultado esperado, Feature Frame, mudança de interface, uma issue com BDD e verificação pós-entrega. Use quando a demanda couber em uma única issue; se a triagem falhar, encaminha para a trilha expressa."
---

# Pocket Feature Frame

Trilha pocket da Esteira de Produto AI-Enhanced. Condensa os Módulos 1 a 7 em um único artefato, para demandas em que o processo completo custaria mais do que o ajuste.

| | |
| :--- | :--- |
| **Entradas** | A descrição do ajuste e ao menos uma evidência do problema; `contexto.md` da iniciativa relacionada, se existir |
| **Saída** | Um arquivo `AJ-NN-<slug>.md` em `iniciativas/<slug>/ajustes/` ou, sem iniciativa relacionada, em `ajustes/` |
| **Agentes** | Nenhum. A skill é executada na conversa principal |
| **Aprovação** | Uma pessoa, uma vez, ao final |

## O que a trilha pocket preserva e o que dispensa

| Elemento da esteira | Na trilha pocket |
| :--- | :--- |
| Separação entre fato e suposição | Preservada: evidência obrigatória e suposição declarada |
| Out of Scope | Preservado, transcrito literalmente na issue |
| BDD | Preservado, com mínimo de três cenários |
| Medição | Preservada: uma métrica e uma verificação pós-entrega |
| Matriz CSD completa, Golden Circle, OKRs | Dispensados; o ajuste se vincula a um Key Result existente, se houver |
| Protopersona, Mapa de Empatia, Jornada To-Be | Dispensados; usa-se o que já existe na iniciativa |
| Catálogo e priorização de Feature Frames | Dispensados: há um único Feature Frame |
| Especificação completa de telas e Design System | Reduzida ao que muda |
| Contratos de arquitetura e System Prompt | Dispensados: ajuste que os exija não é pocket |
| Revisão independente por agente | Substituída pela autoverificação em seis portas e pela conferência por script |
| Aprovação por módulo | Substituída por uma aprovação única |

## Regras de execução

1. Executar a triagem antes de qualquer outro item. Um único "Não" interrompe a skill e encaminha a demanda para `esteira-orchestration`, na trilha expressa.
2. Sem evidência, não há ajuste pocket. Pedido sem dado, gravação, chamado, relato ou achado de teste volta ao solicitante com a pergunta: "o que mostra que isso é um problema?".
3. Não estimar números. Valor atual ausente recebe `[pendente de dados]`.
4. Havendo iniciativa relacionada, ler `contexto.md` e o campo Out of Scope de cada Feature Frame em `04-feature-frames.md`. O ajuste não pode contrariar um Out of Scope vigente; se contrariar, é mudança de escopo e segue para a trilha expressa. Sem iniciativa relacionada, declarar na triagem que não há Out of Scope a conferir.
5. Não propor melhorias além do pedido. Ideias adjacentes são listadas ao final como "fora deste ajuste", sem entrar no escopo.
6. O documento deve ser curto: cada item cabe em um parágrafo ou em uma tabela pequena. Item que exija mais do que isso é sinal de que a demanda não é pocket.

## Algoritmo de Execução

### 0. Triagem

Aplicar os sete critérios:

| Critério | Por que desqualifica |
| :--- | :--- |
| Altera uma única etapa de interação (tela, modal ou componente) de uma jornada existente, sem efeito colateral em outros fluxos ou perfis | Mais de uma etapa, ou uma regra que outros fluxos consomem, exige rever a jornada (Módulo 3) |
| Cabe em uma única issue, com esforço até 5 na escala do time | Acima disso há decomposição e priorização (Módulo 4). Havendo dúvida técnica, o Tech Lead confirma a estimativa antes da triagem |
| Não coleta dado pessoal novo, não expõe dado pessoal existente a novos perfis ou telas e não altera finalidade nem retenção | Exige a análise de conformidade (Módulos 1 e 6) |
| Não exige integração externa, nova entidade no modelo de dados nem alteração de contrato de API existente (aceita apenas novo parâmetro ou campo opcional retrocompatível) | Exige especificação de arquitetura (Módulo 6) |
| Pode ser desfeito por rollback de deploy ou feature flag, sem script de limpeza nem migração reversa dos registros gravados | Mudança irreversível exige aprovação de sponsor e Tech Lead |
| Não altera a Visão de Produto, os OKRs nem um Out of Scope vigente, conferido antes de aprovar a triagem | É decisão estratégica ou de escopo (Módulos 2 e 4) |
| Tem ao menos uma evidência rastreável: telemetria, chamado de suporte, gravação ou achado de teste, ou feedback documentado de usuário | Pedido de stakeholder ou impressão sem registro é hipótese a validar (Etapa 2B) |

Em caso de dúvida em qualquer critério, responder "Não". O esforço é medido em pontos, e não em dias: a trilha não impõe prazo.

### 1. Problema e evidência

Descrever o que acontece hoje e quem é afetado. Registrar a evidência com tipo e fonte. Separar o que é suposição: normalmente a causa presumida e o efeito esperado do ajuste.

### 2. Resultado esperado

Uma métrica, o valor atual com fonte e a direção esperada. Vincular a um Key Result da iniciativa, se houver. Não criar OKR novo.

### 3. Feature Frame

Contexto, Problema, Solução, esforço e Out of Scope, com os mesmos critérios da skill `behavioral-modeling-feature-framing`: limites verificáveis, nunca vazios.

### 4. Interface

Tabela "antes e depois" apenas dos elementos alterados, estados afetados e microcopy. Mensagens de erro seguem a regra: o que aconteceu + por que aconteceu + como resolver. Indicar o que precisa ser conferido em acessibilidade (contraste 4.5:1 para texto e 3:1 para componentes, foco visível, área de toque de 44×44px, rótulos para leitor de tela) ou declarar "sem impacto".

### 5. Handoff

Uma issue no padrão `### ISSUE AJ-NN — título`, compatível com `scripts/criar_issues.py`, contendo Por quê, Escopo, Out of Scope transcrito e ao menos três cenários em Gherkin:

1. caminho feliz;
2. exceção ou borda;
3. não regressão: o comportamento vizinho que deve permanecer igual.

### 6. Verificação pós-entrega

O que conferir, onde e quando. O resultado é preenchido depois da publicação; se a métrica não se mover, o ajuste retorna como insumo do Módulo 7 ou de um experimento (Módulo 8).

### 7. Autoverificação e aprovação

A autoverificação são seis portas binárias, cada uma com "Passa" ou "Falha":

1. **Evidência:** há fonte rastreável; valor ausente está como `[pendente de dados]`; suposição está como `[inferência]`. Falha se a justificativa for só opinião de stakeholder ou pedido sem dado.
2. **Escopo técnico:** uma issue, esforço até 5, sem dado pessoal novo, sem alteração de contrato de API e sem sinal de escalonamento. Falha se o desenho cresceu durante o detalhamento: escalonar.
3. **Histórico:** não contraria Out of Scope, OKR nem decisão registrada na iniciativa. Havendo iniciativa e nenhuma consulta aos artefatos vigentes, falha. Conflito encaminha para a trilha expressa.
4. **Limites:** Out of Scope específico, com casos de borda nomeados e idêntico nos itens 3 e 5. Vazio ou genérico ("outras melhorias futuras") falha.
5. **Interface:** antes e depois, estados aplicáveis (padrão, carregando, vazio, erro), microcopy literal e acessibilidade. Só o caminho feliz falha.
6. **Verificação:** ao menos três cenários (feliz, exceção, não regressão) em Dado/Quando/Então, sem termo vago ("funciona corretamente", "é rápido"), e uma métrica com fonte e momento de medição.

Executar as portas 1 a 4 e 5 antes de redigir a issue (item 5) e a porta 6 ao final. Item em "Falha" impede a emissão da issue e a aprovação: apontar qual porta falhou e o que falta. Depois, rodar `iniciativa.py verificar`, que confere por script o que é mecânico (triagem, evidência, Out of Scope idêntico, estados, cenários, verificação, tabela). As portas 1 (suposição), 3 e a qualidade do Out of Scope dependem de leitura. Apresentar o documento ao aprovador e registrar nome, papel e data. A skill não registra aprovação em nome do usuário.

## Gatilhos de escalonamento durante a execução

Interromper e encaminhar para a trilha expressa se, ao detalhar o ajuste, surgir qualquer um destes sinais:

- a solução passou a exigir uma tela ou fluxo não previsto, ou mais de uma issue (`segunda-issue-ou-tela`);
- ao detalhar as tarefas técnicas, o esforço passou de 5 ou a issue precisou ser dividida (`esforco-acima-de-5`);
- apareceu dado pessoal (`dado-pessoal`), integração ou mudança de modelo de dados (`integracao-ou-modelo-de-dados`);
- a regra passou a exigir matriz de permissões por perfil ou exceções condicionais entre segmentos de usuários, como tipo de contrato ou região (`permissoes-ou-regra-condicional`);
- a evidência aponta para um problema maior do que o ajuste resolve (`evidencia-maior-que-o-ajuste`);
- o solicitante acrescentou requisitos durante a conversa (`requisito-acrescentado`);
- o ajuste contraria um Out of Scope vigente (`conflito-out-of-scope`);
- a triagem teve um "Não" (`triagem-reprovada`).

Ao escalonar, parar de redigir a issue (item 5) e pedir à pessoa que decide o código do gatilho, o motivo em uma frase e o nome de quem decide a mudança de trilha. A skill não decide nem registra em nome dela. Sem iniciativa, criá-la antes com `iniciativa.py iniciar`. Depois:

```
python3 scripts/iniciativa.py escalonar iniciativas/<slug> AJ-NN-<slug>.md --gatilho <código> --por "<nome>" --motivo "<texto>"
```

O comando faz, nesta ordem:

1. Guarda uma cópia imutável do ajuste em `00-insumos/originais/documentos/AJ-NN-parcial.md`.
2. Gera o insumo citável `00-insumos/AJ-NN-escalonado.md`, no cabeçalho padrão dos insumos derivados (Origem, Tipo, Validação "Pendente") e com o gatilho, a data e quem decidiu. O conteúdo é apenas reagrupado em quatro blocos: Motivo da interrupção, Fatos e evidências observadas, Hipótese e solução tentada, e Limites (o Out of Scope tentado).
3. Marca a Situação do `AJ-NN` como "Escalonado para a trilha expressa".
4. Registra a decisão em "Alterações em artefatos já aprovados" de `aprovacoes.md` e atualiza a Trilha em `contexto.md`.

Em seguida, `inventariar` e `numerar` (Módulo 0) e o Módulo 1. Só os fatos e evidências observadas sustentam evidências; hipótese e limites do rascunho entram como suposição, e o Out of Scope tentado serve de referência ao Módulo 4, nunca de decisão. O `verificar` acusa ajuste escalonado sem a cópia, sem o insumo ou com gatilho fora da lista, e não valida a issue de um ajuste escalonado.

## Padrão de Entrega (Markdown)

Usar o modelo `assets/pocket.md`. Nome do arquivo: `AJ-NN-<slug>.md`, com numeração sequencial na pasta de ajustes.

## Fechamento

Havendo iniciativa relacionada, acrescentar uma linha a "Alterações em artefatos já aprovados" de `aprovacoes.md`: data, identificador do ajuste, o que mudou e a evidência. Após a verificação pós-entrega, registrar o resultado no próprio documento do ajuste.
