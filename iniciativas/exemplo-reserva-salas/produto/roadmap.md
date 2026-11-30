# Roadmap Narrative: Reserva de salas (exemplo fictício)

> **Base:** 02-estrategia.md@a999a8f2, 04-feature-frames.md@ceec6d01

## Brief

| | |
| :--- | :--- |
| **Leitor** | Rui, coordenador de operações, que organiza a recepção para o lançamento. |
| **O que o leitor já sabe** | O problema atual de reservas pelo WhatsApp. |
| **Decisão ou ação pedida** | Preparar a recepção para o MVP e saber o que não muda neste ciclo. |
| **Extensão** | Uma página. |
| **Fora deste documento** | Out of Scope: ver `04-feature-frames.md`. |

## Narrativa

A aposta é tornar a reserva confiável e autônoma para o membro (KR1, KR2). O primeiro ciclo entrega consulta, reserva com bloqueio de conflito e cancelamento (FF-01, FF-02, FF-03), porque sem a reserva a jornada não se completa. O saldo de créditos (FF-04) vem em seguida e o registro de comparecimento (FF-05) depende da medição manual do KR3 `[inferência]`. Se a adesão de 70% não ocorrer (H1, E009), a recepção continua recebendo reservas e a ordem seguinte é revista.

## Horizontes

| Horizonte | Feature Frame | Key Result | Por que nesta ordem | Confiança |
| :--- | :--- | :--- | :--- | :--- |
| Agora | FF-01 | KR2 | Maior índice da matriz (1,33) | Alta |
| Agora | FF-03 | KR1 | Segundo índice (1,05) | Média |
| Agora | FF-02 | KR1, KR2 | Índice menor (0,63), mas fecha a jornada | Alta |
| Próximo | FF-04 | KR2 | Índice 0,26 | Média |
| Depois | FF-05 | KR3 | Índice 0,24; depende da medição manual do KR3 `[inferência]` | Baixa |

## Marcos com data

- Nenhum marco com data confirmada. Há um prazo declarado: produção até o fim do trimestre (E012).

## Dependências e riscos de ordem

- FF-02 depende da restrição de não sobreposição no banco e da carga inicial da planilha `[a validar com o time técnico]`.
- FF-05 depende de uma linha de base de não comparecimento, hoje inexistente (E008).
