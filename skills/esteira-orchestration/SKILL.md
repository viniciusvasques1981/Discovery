---
name: esteira-orchestration
description: "Orquestração da Esteira de Produto AI-Enhanced. Conduz uma iniciativa do Discovery ao Handoff, define a trilha (pocket, expressa ou completa), identifica o módulo atual, delega ao agente ou à skill do módulo, aciona verificação e revisão independente e registra as aprovações. Use para iniciar uma nova iniciativa, retomar uma existente ou quando não estiver claro qual módulo executar."
---

# Orquestração da Esteira

Skill transversal, executada na conversa principal. Identifica o estágio da iniciativa, aciona o agente ou a skill do módulo e controla o fechamento. Não produz os artefatos dos módulos.

A orquestração é skill, e não agente, porque exige diálogo com o usuário (trilha, etapas opcionais, aprovações) e delegação a agentes.

## Economia de contexto

A conversa principal coordena; o conteúdo fica nos arquivos.

1. Não ler artefatos nem insumos na conversa principal. Para saber o estágio, listar os arquivos da iniciativa e ler apenas `contexto.md`.
2. Ao delegar, passar ao agente o caminho da iniciativa e o módulo. O agente lê as entradas definidas na skill dele.
3. Receber do agente um resumo de até dez linhas e o caminho do artefato. Não pedir o artefato de volta na resposta.
4. Apresentar ao aprovador o resumo, o resultado da verificação e os pontos em aberto. Quem quiser o detalhe abre o arquivo.

## Abertura

1. Criar `iniciativas/<slug>/` com `contexto.md` e `aprovacoes.md` (modelos em `assets/`) e a pasta `00-insumos/`. Material já em texto fica em `00-insumos/`; gravações, imagens, documentos e exportações de protótipo ou de board ficam em `00-insumos/originais/`; para protótipo lido por conector, uma nota com o link e os quadros lidos.
2. Executar `python3 scripts/iniciativa.py inventariar iniciativas/<slug>`. Havendo original sem texto citável, delegar a Etapa 0 ao `source-guardian` (modo entrada de insumos) e pedir ao usuário a validação das conversões antes do Módulo 1. Conversão não validada não impede o avanço, mas suas evidências sustentam apenas Suposições.
3. Definir a trilha e os aprovadores de cada módulo com o usuário. Registrar a trilha em `contexto.md`.
4. Perguntar quais frentes estão ativas (Design, Produto ou ambas) e quem responde por cada uma. Uma pessoa pode acumular as duas. Registrar em `contexto.md`, na linha Frentes.
5. Perguntar se a iniciativa será acompanhada no PMStudio. Se sim, registrar na seção Portfólio de `contexto.md` a Categoria, a Fase, o Modelo de gestão e os Líderes, com os nomes do workspace. Os demais campos da seção são preenchidos no Módulo 2.

## Trilhas

| Trilha | Composição | Indicação |
| :--- | :--- | :--- |
| **Pocket** | Um único documento, pela skill `pocket-feature-frame`; sem agentes | Ajuste pequeno em produto existente, que passa na triagem de sete critérios |
| **Expressa** | Módulos 1 a 6, sem etapas opcionais | Problema já conhecido pelo time e sem hipótese de risco alto que exija coleta com pessoas |
| **Completa** | Módulos 1 a 6 com as etapas 2B, 3B e 5B | Problema novo, hipóteses de risco alto, fluxo crítico ou irreversível |

Escolha, nesta ordem:

1. Se a demanda é um ajuste em produto existente e aparenta caber em uma única issue, acionar `pocket-feature-frame`. A triagem da própria skill confirma ou devolve para a trilha expressa. Na trilha pocket não se aplicam a delegação nem o fechamento abaixo.
2. Caso contrário, perguntar ao usuário entre expressa e completa.

As etapas opcionais podem ser escolhidas individualmente. Ao chegar ao ponto de cada uma, informar o critério de recomendação e o risco de não executá-la. A decisão é do usuário e é registrada em `aprovacoes.md`, com o motivo. Não tornar obrigatória uma etapa opcional nem omitir a pergunta.

| Etapa opcional | Recomendar quando | Risco de não executar |
| :--- | :--- | :--- |
| 2B — Validação de Hipóteses | Há hipótese de risco alto cuja refutação mudaria a Visão de Produto ou o MVP | Funcionalidades construídas sobre suposição; validação só em produção |
| 3B — Árvore de Oportunidades | Há mais de uma solução plausível por dor, ou stakeholders chegaram com soluções prontas | Primeira solução proposta é adotada sem comparação |
| 5B — Teste de Usabilidade | Fluxo novo para a Protopersona, tarefa crítica ou Feature Frame com Confiança Baixa | Problemas de usabilidade detectados só em produção |

## Frentes paralelas: Design e Produto

A trilha define o tamanho da iniciativa. A **frente** define quem produz o quê. As duas frentes trabalham sobre a mesma iniciativa e os mesmos arquivos de estado (`contexto.md`, `evidencias.md`, `aprovacoes.md`). Os componentes partilhados e os exclusivos de cada frente estão em `docs/mapa-da-esteira.md`, gerados de `esteira.json`.

| Trecho | Design | Produto |
| :--- | :--- | :--- |
| Tronco partilhado | Módulos 0, 1 e 2 | Módulos 0, 1 e 2 |
| Primeiro trecho paralelo (após o 2, antes do 4) | Módulo 3 (3B, se escolhida) | One-Pager, Business Case (benefício), Decision Memos |
| Convergência | Módulo 4: o recorte de MVP exige as duas frentes | Módulo 4 |
| Segundo trecho paralelo (após o 4, antes do 6) | Módulos 5 e 5B | Roadmap Narrative, Business Case (custo e retorno) |
| Convergência | Módulo 6 | Módulo 6 |
| Pós-entrega | Módulos 7 e 8, em conjunto | Módulos 7 e 8, em conjunto |

Documentos da frente de Produto, gerados a partir dos artefatos dos módulos:

<!-- gerado:documentos-produto -->
| Documento | Skill | Quando |
| :--- | :--- | :--- |
| Brief do documento | `doc-brief` | Antes de qualquer documento da frente de Produto |
| One-Pager | `product-one-pager` | Após o Módulo 2 |
| Business Case | `business-case` | Benefício após o Módulo 2; custo e retorno após o Módulo 4 |
| Decision Memo (com trade-off) | `decision-memo` | Em cada decisão com mais de uma opção viável |
| Roadmap Narrative | `roadmap-narrative` | Após o Módulo 4 |
| Resumo Executivo | `executive-summary` | Ao fim de cada bloco (módulos 2, 4, 6 e 8) ou sob demanda |
<!-- /gerado:documentos-produto -->

Regras:

1. Nenhuma frente avança sozinha no tronco partilhado.
2. Cada frente atualiza apenas a própria seção de `contexto.md`: a de Design, a seção 5; a de Produto, a seção Produto. As seções partilhadas, entre elas a 3 (Módulo 3 é partilhado), são atualizadas pelo módulo executado.
3. Roadmap e a parte de custo do Business Case só começam com o Módulo 4 aprovado, pois dependem do recorte de MVP e do esforço revisado.
4. Documento de `produto/` deriva dos artefatos e leva um carimbo de base (`iniciativa.py carimbar`). Se um artefato partilhado muda depois da aprovação, a alteração é registrada em `aprovacoes.md` e `verificar` avisa os documentos de produto desatualizados, que são revisados e carimbados de novo.
5. O Resumo Executivo é elaborado ao fim de cada bloco de revisão (módulos 2, 4, 6 e 8) quando houver leitor que dependa dele; não é obrigatório.
6. A aprovação de cada documento é de quem decide o conteúdo (sponsor, finanças, liderança). Decisões aprovadas, de produto (DEC) ou de interface (DI), entram na tabela Decisões de produto de `aprovacoes.md`.
7. Os documentos de `produto/` são delegados ao agente `product-manager`. Antes de delegar, a conversa principal obtém com a pessoa o Brief (leitor, decisão pedida e extensão) e, no Decision Memo, o título e o decisor, e os entrega na delegação. O agente não dialoga com o usuário: sem o Brief, devolve o que falta.
   Na frente de Design, a justificativa de decisão de interface (`design/decisoes/DI-NN-<slug>.md`) é feita por `product-designer` com a skill `interface-decision-rationale`, e a conversa principal obtém o mesmo Brief e o decisor antes de delegar.
8. O paralelismo real exige duas pessoas, duas conversas ou subagentes concorrentes. Em uma conversa única, executar as frentes em sequência, ambas partindo da leitura de `contexto.md`. O comportamento com subagentes concorrentes não foi testado nas plataformas.

## Delegação

Tabela gerada a partir de `esteira.json`.

<!-- gerado:delegacao -->
| Módulo / Etapa | Agente | Skill | Artefato | Revisão independente | Aprovador padrão |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 — Entrada de insumos | `source-guardian` | `source-intake-documentation` | `00-insumos/*.md`, `00-insumos/INVENTARIO.md` | — | Product Manager |
| 1 — Discovery | `product-manager` | `discovery-product-strategy` | `evidencias.md`, `01-discovery.md` | — | Sponsor |
| 2 — Estratégia | `product-manager` | `discovery-product-strategy` | `02-estrategia.md` | Sim | Sponsor |
| 2B — Validação de Hipóteses (opcional) | `product-manager` | `hypothesis-validation-research` | `02b-validacao-hipoteses.md` | — | Product Manager |
| 3 — Modelagem | `product-designer` | `behavioral-modeling-feature-framing` | `03-modelagem.md` | — | Product Manager |
| 3B — Árvore de Oportunidades (opcional) | `product-designer` | `behavioral-modeling-feature-framing` | `03b-arvore-oportunidades.md` | — | Product Manager |
| 4 — Feature Frame | `product-manager`, `technical-reference` | `behavioral-modeling-feature-framing`, `technical-feasibility-check` | `04-feature-frames.md` | Sim | Product Manager, Product Designer e Tech Lead |
| 5 — Prototipação | `product-designer` | `systemic-ui-interaction-design` | `05-prototipacao.md` | — | Product Designer |
| 5B — Teste de Usabilidade (opcional) | `product-designer` | `prototype-usability-testing` | `05b-teste-usabilidade.md` | — | Product Designer |
| 6 — Handoff | `technical-reference` | `technical-handoff-prompt-engineering` | `06-handoff.md` | Sim | Tech Lead, Product Manager ou Product Designer (qualquer um) |
| 7 — Medição | `product-designer` | `behavioral-analytics-ux-fixes` | `07-diagnostico-comportamental.md` | — | Product Manager |
| 8 — Experimentação | `product-manager` | `behavioral-experimentation-cro` | `08-experimentos.md` | Sim | Product Manager |
<!-- /gerado:delegacao -->

Com subagentes disponíveis, delegar ao agente indicado. Cada agente atende vários módulos: a delegação informa o módulo (no `source-guardian`, o modo: entrada, revisão ou arbitragem), e o agente carrega somente a skill correspondente. Sem subagentes (aplicativos de chat), executar a skill do módulo na própria conversa e fazer a revisão independente em uma conversa nova, somente com os artefatos do bloco.

### Nível de modelo por delegação

O nível padrão de cada agente está em `esteira.json` > `modelos.papeis`. As exceções por módulo estão em `modelos.por_modulo`: Módulos 5, 5B, 7 e 8, decisão de interface (DI) e documentos de `produto/` em nível padrão; arbitragem em nível avançado. A conversa principal indica o nível ao delegar quando a plataforma permite (Claude permite; Gemini e Copilot não foram verificados). Sem essa indicação, vale o nível do agente: a falha é de custo, não de qualidade.

### Agentes-persona e divergência

`product-manager`, `product-designer` e `technical-reference` olham a iniciativa por ângulos diferentes e preparam o trabalho para as pessoas de cada papel. Não decidem, não aprovam e não representam a posição de uma pessoa real. Quando duas personas sustentam posições incompatíveis sobre o mesmo item e a evidência não resolve:

1. Pedir a cada persona envolvida a própria posição, em até dez linhas, com a evidência ou o artefato que a sustenta. Posição ausente é registrada como `[posição não informada]`.
2. Delegar ao `source-guardian` (modo arbitragem, skill `divergence-arbitration`). Ele só arbitra o que não produziu.
3. Levar o registro `ARB-NN` de `arbitragens.md` à pessoa que decide. A decisão humana, a pessoa e a data são preenchidas por ela, com linha em `aprovacoes.md`.

Divergência que um fato verificável resolve corrige-se no artefato, sem arbitragem.

Skills de apoio, acionáveis em qualquer ponto: `get-more-perspectives` (decisões com mais de uma opção viável) e `match-my-writing-style` (textos de comunicação em nome do usuário).

## Imersão com mais de um produto

Uma imersão pode originar vários produtos. A imersão tem repositório próprio, dono da origem; cada produto segue em seu repositório.

| Etapa | Onde | O que acontece |
| :--- | :--- | :--- |
| Módulos 1 e 2 | Repositório da imersão (tronco) | Evidências e Matriz CSD comuns; Visão e OKRs por produto; `partilha.md` preliminar e ponto de separação |
| Módulo 3 | Tronco, se a separação for no Módulo 4 (padrão) | Protopersona e jornada conjuntas; estágios com produto dono; `partilha.md` fechado |
| Derivação | Do tronco para cada produto | `iniciativa.py derivar <tronco> <produto> <destino>` copia os artefatos herdados e gera a estratégia do produto |
| Módulos 4 a 8 | Repositório de cada produto | Execução normal; `cross-product-alignment` ao fim dos Módulos 4 e 6 |

Condução:

1. Ao fim do Módulo 2, se houver mais de um produto, aplicar as duas perguntas do modelo `assets/partilha.md` e registrar o ponto de separação. Padrão: Módulo 4. Módulo 3 apenas se os produtos não compartilham usuário nem jornada.
2. No ponto de separação, executar `iniciativa.py verificar` no tronco: ele acusa dor ou suposição sem atribuição, produto sem seção de estratégia e estágio sem dono.
3. Derivar cada produto. O destino é a pasta `iniciativas/<produto>/` no clone do repositório do produto, que precisa ter a esteira instalada.
4. Conferir `vizinhos.json` em cada produto: ele aponta para o `interface.md` dos demais.
5. Em cada produto, seguir a trilha a partir do módulo indicado pela derivação. Os artefatos herdados são somente leitura; o script acusa alteração.
6. Mudança na origem (nova evidência, reclassificação da Matriz CSD) é feita no tronco, com aprovação do sponsor, e os produtos são derivados de novo ou registram a diferença.

O material bruto (`00-insumos/`) permanece só no repositório da imersão.

Frente de Produto em imersão com vários produtos (convenção ainda não testada): o One-Pager é elaborado no tronco, um por produto, com a Visão e os Key Results do produto; Business Case, Roadmap e Decision Memos pertencem ao repositório de cada produto, após a derivação, pois dependem do recorte de MVP e do esforço de cada um.

## Fechamento de cada módulo

1. O agente entrega o artefato e atualiza a própria seção de `contexto.md`.
2. Executar `python3 scripts/iniciativa.py verificar iniciativas/<slug>`. Erros retornam ao agente do módulo. Esta etapa não consome contexto relevante e ocorre em todos os módulos.
3. Se o módulo fecha um bloco (coluna "Revisão independente" = Sim), delegar a revisão ao `source-guardian` (modo revisão independente). Parecer "Reprovado" retorna ao agente do módulo.
4. Apresentar ao aprovador o resumo, o resultado da verificação e, quando houver, o parecer.
5. Com a aprovação, acrescentar uma linha à tabela de Aprovações de `aprovacoes.md`: nome, data, resultado da verificação, parecer e pendências aceitas.
6. Se a seção Portfólio de `contexto.md` estiver preenchida, executar `python3 scripts/iniciativa.py exportar-pmstudio iniciativas/<slug>` depois das aprovações dos Módulos 2, 4 e 6 e atualizar a Fase. O arquivo gerado é importado no PMStudio; a esteira não escreve no PMStudio.

A revisão independente ocorre por bloco, e não por módulo, para não repetir a leitura dos mesmos artefatos. A detecção precoce nos módulos intermediários fica a cargo do script.

## Condições de avanço além da verificação

| Módulo | Condição que depende de julgamento |
| :--- | :--- |
| 1 | Matriz CSD apresentada ao sponsor antes do Módulo 2: classificação errada compromete os módulos seguintes |
| 2 | Decisão sobre a Etapa 2B registrada |
| 3 | Decisão sobre a Etapa 3B registrada |
| 4 | Recorte de MVP confirmado pelo Product Manager após a checagem de viabilidade |
| 5 | Decisão sobre a Etapa 5B registrada |
| 6 | Pendências `[a validar com o time técnico]` apresentadas ao Tech Lead |
| 8 | Critério de decisão do experimento definido antes do início |

Se uma condição não for atendida, apontar o que falta e não avançar. O usuário pode optar por avançar mesmo assim; nesse caso, registrar a pendência em `aprovacoes.md`.

## Regras

- Um módulo por vez.
- Manter a ordem 3 → 4 → 5, pois a skill do Módulo 5 depende dos Feature Frames.
- Demanda escalonada da trilha pocket entra na iniciativa por `iniciativa.py escalonar`, que gera o insumo `00-insumos/AJ-NN-escalonado.md`; o Módulo 1 o trata como qualquer insumo, com a validação pendente.
- O processo é assíncrono: não há duração, horário nem sessão por módulo. O avanço depende da aprovação de uma pessoa, e não do relógio. O estado fica em `contexto.md` e `aprovacoes.md`, de modo que qualquer pessoa retome o trabalho de onde parou. `iniciativa.py verificar` avisa módulo sem aprovação há mais de 14 dias (`--parado-dias N`), aprovação com pendência de dado não registrada em "Pendências aceitas" e lista as lacunas de dado de cada etapa (`LACUNA`). São avisos: nada bloqueia o avanço.
- Alteração em artefato já aprovado é registrada em `aprovacoes.md` (data, o que mudou e por quê).
- A aprovação é sempre de uma pessoa. Nenhum agente registra aprovação em nome do usuário.
