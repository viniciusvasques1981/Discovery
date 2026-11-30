# Integração com o PMStudio

A esteira produz o conhecimento e as decisões de cada iniciativa: evidências, estratégia, escopo e handoff. O PMStudio governa o portfólio: liga as iniciativas às alavancas de valor, acompanha Key Results e entregas e mostra saúde e valor do conjunto. Este documento define o que passa de um para o outro e em que formato.

O fluxo é de mão única, da esteira para o PMStudio, por arquivo. A esteira não escreve no PMStudio e não guarda credenciais. A importação corresponde ao Feature Frame FF-14 (importação CSV/Excel) do roadmap do PMStudio; a leitura contínua de status fica para FF-18 e FF-19.

## O que cada artefato alimenta

| Esteira | PMStudio | Regra |
| :--- | :--- | :--- |
| Pasta `iniciativas/<slug>` | Iniciativa | Uma para uma; `external_ref` = `discovery:<slug>` |
| `contexto.md`, seção Portfólio (PMStudio) | Categoria, fase, modelo de gestão, líderes, tipo de valor, alavancas e ambições da iniciativa | Os nomes devem existir na configuração do workspace |
| `02-estrategia.md`, Declaração de Visão | Descrição da iniciativa | Cópia do texto |
| `02-estrategia.md`, Matriz de OKRs | Objetivos e Key Results | Conversão abaixo; `external_ref` = `…#O1`, `…#KR1` |
| `04-feature-frames.md`, catálogo | Entregas do roadmap | Uma entrega por Feature Frame; `external_ref` = `…#FF-01` |
| `produto/roadmap.md`, Horizontes | Horizonte da entrega | MVP = `now`; Próximo = `next`; Depois ou sem horizonte = `later` |
| `produto/business-case.md`, Valor por alavanca | Potencial e meta por par iniciativa × alavanca e ano | Só com Tipo de valor Monetário e módulo financeiro ativo |

Hipóteses, evidências, jornada, protótipos e Out of Scope não são exportados: continuam na esteira, e o PMStudio aponta para eles pela `external_ref`.

## Seção Portfólio de `contexto.md`

| Campo | Obrigatório | Valores |
| :--- | :--- | :--- |
| Categoria | Sim | Uma categoria do workspace (ex.: Produto, Projeto) |
| Fase | Sim | Uma fase do pipeline do workspace |
| Modelo de gestão | Sim | Um modelo do workspace (ex.: Dedicado, Compartilhado, Habilitador) |
| Líderes | Não | `papel — nome`, separados por `;` |
| Tipo de valor | Sim | Monetário, Habilitadora ou A definir |
| Alavancas | Não | Nomes separados por `;` |
| Ambições | Não | Nomes separados por `;` |

Quem preenche: a orquestração, na abertura, registra Categoria, Fase, Modelo de gestão e Líderes; o Módulo 2 registra Tipo de valor, Alavancas e Ambições. A Fase é atualizada a cada exportação.

## Conversão dos Key Results

As colunas Direção, Unidade, Periodicidade e Alavanca da Matriz de OKRs existem para o PMStudio. Tipologia, Linha de Base e Janela seguem no pacote como texto (`measurement_type`, `baseline`, `window`).

| Coluna da esteira | Campo no PMStudio | Valores aceitos |
| :--- | :--- | :--- |
| Direção | `direction` | Maior é melhor → `increase`; Menor é melhor → `decrease`; Faixa alvo → `range` |
| Meta | `target_value`, ou `target_min` e `target_max` | Número; em faixa alvo, `mín a máx` |
| Unidade | `unit` | `%`, moeda, tempo, contagem, score |
| Periodicidade | `periodicity` | Mensal, Quinzenal, Trimestral |
| Alavanca | `lever` | Uma das alavancas da seção Portfólio |

Quando a Direção está vazia, o exportador infere e avisa: Faixa → `range`; meta com `≤` → `decrease`; com `≥` → `increase`; senão, meta menor que a linha de base → `decrease`, e o resto → `increase`. KR de Instrumentação não tem direção nem meta e entra no PMStudio como "Sem meta" (RN-07 do PRD), fora da média de progresso.

## Comando

```bash
python3 scripts/iniciativa.py exportar-pmstudio iniciativas/<slug> --checar          # confere, não grava
python3 scripts/iniciativa.py exportar-pmstudio iniciativas/<slug>                   # grava em iniciativas/<slug>/pmstudio/
python3 scripts/iniciativa.py exportar-pmstudio iniciativas/<slug> --saida <pasta>   # grava em outra pasta
```

Saída: `export.json` (esquema `pmstudio-import/0.1`) e um CSV por tabela: `initiatives.csv`, `objectives.csv`, `key_results.csv`, `deliveries.csv` e `lever_values.csv`. A pasta `pmstudio/` não é versionada: é derivada dos artefatos.

Erros impedem a exportação: seção Portfólio ausente ou com campo obrigatório vazio, valor fora das listas acima, KR que aponta alavanca não listada, faixa alvo sem `mín a máx`, valor por alavanca com Tipo de valor não Monetário, estratégia de imersão com vários produtos (exporte cada instância derivada). Avisos não impedem: direção ou unidade inferidas, KR sem periodicidade, Feature Frame sem tipo de entrega, Tipo de valor Monetário sem valor por alavanca.

`iniciativa.py verificar` faz as mesmas conferências quando a seção Portfólio tem algum campo preenchido. Sem a seção, nada muda na verificação.

## Quando exportar

Depois das aprovações dos Módulos 2 (objetivos e KRs), 4 (entregas e MVP) e 6 (instrumentação e periodicidade definitivas). A orquestração lembra a exportação quando a seção Portfólio está preenchida.

## Regras de importação esperadas do PMStudio

Estas regras cabem ao PMStudio e estão registradas aqui para que os dois lados usem o mesmo contrato.

1. `external_ref` identifica o registro: reimportar atualiza, não duplica.
2. A reimportação atualiza textos, metas, direção, unidade, periodicidade, alavanca, tipo de entrega e horizonte. Não altera medições, status de prazo, ajustes manuais, valor capturado nem período escolhido no PMStudio.
3. Entregas chegam com status Previsto e com horizonte, sem data. O período na matriz é definido no PMStudio, coerente com a regra de datas confirmadas de `produto/roadmap.md`.
4. Nome de categoria, fase, modelo de gestão, alavanca ou ambição que não exista no workspace é apontado na importação, sem criação automática.

## Lado do PMStudio

O PRD do PMStudio registra este contrato desde 30/11/2026: `external_ref` em iniciativas, objetivos, Key Results e entregas; `measurement_type`, `baseline` e `window` nos Key Results; `horizon` nas entregas; e as regras RN-20 a RN-22, que correspondem às regras de importação acima. A importação entra no R2, com o FF-14.
