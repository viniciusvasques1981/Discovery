# DEC-01: Recorte do MVP

> **Base:** 04-feature-frames.md@c3b6f9f2

## Brief

| | |
| :--- | :--- |
| **Leitor** | Helena e Bianca, que aprovam o Módulo 4. |
| **O que o leitor já sabe** | As cinco funcionalidades candidatas e a restrição de três desenvolvedores. |
| **Decisão ou ação pedida** | Aprovar o recorte de MVP antes do Módulo 5. |
| **Extensão** | Uma página. |
| **Fora deste documento** | Out of Scope de cada funcionalidade: ver `04-feature-frames.md`. |

## Contexto

A Matriz de priorização ordena cinco Feature Frames. A equipe tem três desenvolvedores (E011) e a sponsor precisa da solução em produção até o fim do trimestre (E012). Cobrança automática de excedente está fora do trimestre (E014).

## Opções

| Opção | Descrição | Ganha | Perde | Evidências |
| :--- | :--- | :--- | :--- | :--- |
| A — MVP de três funcionalidades | FF-01, FF-02 e FF-03: 13 pontos | Jornada completa de consulta, reserva e cancelamento; move KR1 e KR2 | Saldo de créditos (FF-04) e registro de comparecimento (FF-05) ficam para depois | E003, E009 |
| B — A mais saldo de créditos | FF-01, FF-02, FF-03 e FF-04: 21 pontos | Controle de créditos dos planos sem planilha | 8 pontos a mais no mesmo prazo; o gateway de cobrança segue fora (E014) | E013, E014 |
| C — Somente consulta | FF-01: 3 pontos | Entrega rápida de disponibilidade visível | Sem reserva nova, KR1 e KR2 não se movem | E006 |

## Decisão

| | |
| :--- | :--- |
| **Escolha** | Opção A |
| **Decisor** | Helena e Bianca |
| **Critério** | Índice da Matriz de priorização e fechamento da jornada: FF-02 tem índice menor que FF-03, mas sem ele a jornada não se completa e KR1 não se move |
| **Situação** | Aprovada |

## O que se perde

O saldo de créditos (FF-04) e o registro de comparecimento (FF-05) não chegam neste ciclo. O excedente dos planos segue controlado manualmente na planilha (E013), e o KR3 depende de registro manual até que FF-05 entre.

## Reversibilidade

| | |
| :--- | :--- |
| **Reversível?** | Parcial |
| **Custo de reverter** | Incluir FF-04 ou FF-05 depois exige novo ciclo de Feature Frame e handoff `[inferência]` |
| **Como saberemos que errou** | KR2 abaixo da meta no 2º mês após o lançamento, ou KR1 acima de zero no 1º mês |

## Consequências e próximos passos

- Bianca confirma o esforço de FF-02 com o esquema do banco, pendência aceita na aprovação do Módulo 4.
- FF-04 e FF-05 entram no horizonte "Próximo" do roadmap.
