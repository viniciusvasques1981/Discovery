---
name: roadmap-narrative
description: "Escreve a narrativa de ordem de entrega em horizontes (Agora, Próximo, Depois) ligando cada Feature Frame a um Key Result, sem prometer datas. Use após o Módulo 4 para alinhar liderança e áreas vizinhas sobre a sequência e as dependências, ou quando um roadmap está sendo lido como compromisso de prazo."
---

# Roadmap Narrative

Documento da frente de Produto. A ordem vem da priorização do Módulo 4; esta skill a comunica.

| | |
| :--- | :--- |
| **Entradas** | `contexto.md`, `02-estrategia.md` (Visão e KRs), `04-feature-frames.md` (matriz, MVP, `Depende de` e `Fornece para`) |
| **Saída** | `produto/roadmap.md` (modelo em `assets/produto-roadmap.md`) |
| **Antecedente** | `doc-brief` |
| **Frente** | Produto lidera; Design confirma que a ordem respeita a jornada |

## Regras de execução

1. "Agora" é exatamente o MVP do `04-feature-frames.md`. O script acusa Feature Frame do MVP fora de "Agora" e Feature Frame em "Agora" fora do MVP.
2. A ordem segue o índice da Matriz de priorização. Desvio é permitido e justificado na coluna "Por que nesta ordem".
3. Nenhuma data entra sem confirmação de uma pessoa, na forma `[data confirmada por <nome>]`. Esforço em pontos não é prazo. Prazo declarado em evidência (por exemplo, "até o fim do trimestre") é citado como declaração, sem converter em data.
4. Cada linha liga um Feature Frame a um Key Result.
5. Não copia o Out of Scope: aponta para `04-feature-frames.md`.
6. Dependências entre produtos (`Depende de`) entram em "Dependências e riscos de ordem".

## Algoritmo de Execução

1. Aplicar `doc-brief`. O leitor costuma ser quem planeja capacidade ou depende da entrega.
2. Montar Horizontes: MVP em "Agora"; Feature Frames de ciclos seguintes em "Próximo" e "Depois", por índice e dependência.
3. Escrever a Narrativa: problema, aposta, ordem e o que muda se uma hipótese falhar (a hipótese e o Key Result correspondentes).
4. Registrar Marcos com data somente se houver confirmação; caso contrário, "Nenhum marco com data confirmada".
5. Em Dependências, incluir pendências `[a validar com o time técnico]` que podem alterar a ordem.

## Fechamento

1. `python3 scripts/iniciativa.py carimbar iniciativas/<slug> produto/roadmap.md 02-estrategia.md 04-feature-frames.md`.
2. Atualizar a linha do Roadmap na seção Produto de `contexto.md`.
3. Executar `iniciativa.py verificar`.
