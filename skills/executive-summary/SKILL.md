---
name: executive-summary
description: "Condensa um bloco da esteira em até 250 palavras com a conclusão e a decisão pedida no início, para quem tem pouco tempo. Use ao fim dos módulos 2, 4, 6 e 8, ou quando um documento enterra a conclusão e o leitor precisa decidir sem abrir os artefatos."
---

# Resumo Executivo

Documento da frente de Produto. Resume o que já está nos artefatos; não acrescenta fatos.

| | |
| :--- | :--- |
| **Entradas** | `contexto.md` e o artefato do bloco (`02-estrategia.md`, `04-feature-frames.md`, `06-handoff.md` ou `08-experimentos.md`) |
| **Saída** | `produto/resumo-executivo.md` (modelo em `assets/produto-resumo-executivo.md`) |
| **Antecedente** | `doc-brief` |
| **Frente** | Produto lidera; Design valida o trecho sobre usuário e interface |

## Regras de execução

1. Conclusão e decisão pedida abrem o documento. O leitor não precisa chegar ao fim para saber o que se pede.
2. Até 250 palavras na seção Resumo. O script avisa quando excede.
3. Nada novo: toda afirmação vem de um artefato e cita ID (E###, KR#, FF-##). O que não está nos artefatos não entra.
4. Riscos aceitos e pendências vêm de `aprovacoes.md` e das Dúvidas de `contexto.md`, sem suavizar.
5. Número sem evidência ou Key Result de origem não entra.
6. O arquivo é regravado a cada bloco. O carimbo de base indica quando o resumo ficou desatualizado em relação aos artefatos.

## Algoritmo de Execução

1. Aplicar `doc-brief`. O leitor é quem decide com pouco tempo.
2. Ler `contexto.md` e o artefato do bloco. Não reler insumos.
3. Escrever: Conclusão em uma frase; Decisão pedida; até três razões com ID; riscos aceitos e pendências; próximo passo com responsável.
4. Cortar o que não muda a decisão do leitor.

## Fechamento

1. `python3 scripts/iniciativa.py carimbar iniciativas/<slug> produto/resumo-executivo.md <artefato do bloco>`.
2. Atualizar a linha do Resumo na seção Produto de `contexto.md`.
3. Executar `iniciativa.py verificar`.
