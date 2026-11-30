# One-Pager: Reserva de salas (exemplo fictício)

> **Base:** 01-discovery.md@9899665e, 02-estrategia.md@a999a8f2

## Brief

| | |
| :--- | :--- |
| **Leitor** | Helena, Diretora de Operações e sponsor. Conhece o problema, não leu as matrizes. |
| **O que o leitor já sabe** | As reclamações de conflito de sala e o volume de mensagens da recepção. |
| **Decisão ou ação pedida** | Confirmar o investimento do ciclo no autoatendimento de reservas, antes de detalhar o escopo. |
| **Extensão** | Uma página, até 350 palavras. |
| **Fora deste documento** | Matriz CSD, hipóteses e Out of Scope: ver `01-discovery.md`, `02-estrategia.md` e `04-feature-frames.md`. |

## Problema

Toda reserva chega pelo WhatsApp da recepção e é anotada em uma planilha compartilhada pelas três unidades (E002). Em outubro de 2026 houve 612 reservas e 41 conflitos, dois membros com a mesma sala no mesmo horário (E003); no último mês, um membro perdeu duas vezes uma sala reservada (E005). O membro só descobre se há sala livre perguntando (E006). A recepção gasta cerca de duas horas por dia por unidade com mensagens de reserva; é uma estimativa, o tempo nunca foi medido (E007).

## Para quem

Membros da Nimbo Coworking, que tem 3 unidades e 14 salas de reunião (E001) e reservam quase sempre no mesmo dia (E022).

## Proposta

Um módulo de autoatendimento no sistema de membros existente (E010) que mostra a disponibilidade das 14 salas e impede duas reservas no mesmo horário `[inferência]`, a partir das dores P1 e P2.

## Como saberemos que funcionou

| Key Result | Linha de base | Meta | Evidência |
| :--- | :--- | :--- | :--- |
| KR1 — conflitos de reserva por mês | 41 em outubro de 2026 | 0 | E003, E004 |
| KR2 — reservas por autoatendimento | 0%: todas passam pela recepção | 70% | E002, E009 |
| KR3 — medição de não comparecimento | inexistente | ativa, com 4 semanas de dados | E008 |

## Riscos e o que ainda não sabemos

- H1 — a recepção será desonerada se 70% das reservas forem por autoatendimento; a meta é declaração da sponsor (E009) `[não validada]`.
- A linha de base do KR1 cobre um único mês (E003).
- O tempo da recepção nunca foi medido (E007) `[pendente de dados]`.
- Não há regra escrita de cancelamento (E020).

## Decisão pedida

Confirmar a aposta com três desenvolvedores (E011) e produção até o fim do trimestre (E012). Sem a confirmação, o detalhamento de escopo do Módulo 4 não começa. A cobrança automática de excedente fica fora deste ciclo (E014).
