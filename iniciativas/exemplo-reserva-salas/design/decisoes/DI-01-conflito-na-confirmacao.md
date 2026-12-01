# DI-01: Como a confirmação de reserva trata o conflito de horário

> **Base:** 04-feature-frames.md@a11408b7, 05-prototipacao.md@68f3a942

## Brief

| | |
| :--- | :--- |
| **Leitor** | Helena (sponsor) e Bianca (tech lead), que decidem o escopo do MVP |
| **O que o leitor já sabe** | O MVP inclui FF-02 e o bloqueio de conflito; o time tem três desenvolvedores (E011) |
| **Decisão ou ação pedida** | Escolher, antes do Módulo 6, como a tela T-02 se comporta quando dois membros escolhem o mesmo horário |
| **Extensão** | Uma página, cerca de 2 minutos de leitura |
| **Fora deste documento** | Regra de negócio do bloqueio (FF-02) e política de cancelamento (FF-03) |

## Contexto

FF-02 exige que a reserva nunca gere conflito (KR1, 41 conflitos em outubro, E003). Hoje o membro perde a sala sem aviso (E005). Em T-02, o conflito é detectado só no clique em "Confirmar reserva", e o membro volta a T-01 com o horário perdido. A escolha define quando o membro descobre o conflito.

## Opções

| Opção | Descrição | Ganha | Perde | Evidências |
| :--- | :--- | :--- | :--- | :--- |
| A — Detectar na confirmação | Mantém T-02 como especificada: o conflito aparece ao clicar e o membro retorna a T-01 | Nenhum estado novo; cabe no prazo (E012) e no time de três desenvolvedores (E011) | O membro descobre o conflito no último passo e refaz a escolha | E005, E012 |
| B — Reter o horário durante a confirmação | Ao abrir T-02, o horário fica retido para o membro por tempo curto; outro membro o vê como indisponível | O conflito deixa de ocorrer no último passo | Exige expiração da retenção e novo estado em T-01; mais esforço no back-end | E003, E011 |

## Decisão

| | |
| :--- | :--- |
| **Escolha** | A — Detectar na confirmação, com a mensagem de erro e o retorno a T-01 já atualizada |
| **Decisor** | Helena e Bianca |
| **Critério** | Cabe no prazo do trimestre sem aumentar o esforço do FF-02; o KR1 é protegido pelo bloqueio no servidor, não pela interface |
| **Situação** | Proposta |

Situação "Aprovada" exige linha em `aprovacoes.md`, tabela Decisões de produto, com o código DI-NN.

## Fundamento

| Fundamento | Aplicação nesta decisão | Fonte |
| :--- | :--- | :--- |
| Prevenção de erro (heurística de usabilidade) | B previne o erro; A o recupera com mensagem clara. O bloqueio no servidor impede o conflito em ambas | 05-prototipacao.md (T-02, estado Erro) [inferência] |
| Restrição de prazo e de equipe | B acrescenta expiração e um estado em T-01 | E011, E012 |
| Frequência do conflito de horário simultâneo | Não há dado sobre quantas vezes dois membros escolhem o mesmo horário ao mesmo tempo | [inferência] |

## Efeito esperado

| Key Result | Evento ou medida | Linha de base | Efeito esperado |
| :--- | :--- | :--- | :--- |
| KR1 | Conflitos de reserva por mês | 41 em outubro/2026 (E003) | 0, pelo bloqueio no servidor (FF-02); a escolha de interface não altera a meta |

## O que se perde

O membro que perde a disputa descobre no último passo e refaz a seleção. Para o membro, é um retrabalho de alguns toques; para o time, evita-se o esforço de retenção e expiração.

## Como validar

Medir, após o lançamento, quantos membros retornam a T-01 por conflito (evento a incluir no Plano de Instrumentação, junto com o KR1). Se a proporção superar um limite a definir [pendente de dados], a opção B volta como decisão nova.

## Consequências e próximos passos

- Manter T-02 como especificada em `05-prototipacao.md`.
- Incluir o evento de retorno por conflito no Plano de Instrumentação (Módulo 6).
