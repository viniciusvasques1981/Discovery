# Discovery

Repositório de agentes e skills de Product Discovery e Design Thinking, organizados segundo a **Esteira de Produto AI-Enhanced (Feature Frame)**.

A esteira encadeia oito módulos e três etapas opcionais. Cada módulo recebe o resumo do anterior, de modo que o propósito definido com o sponsor no início esteja presente nos critérios de aceite e no contexto entregue ao assistente de código no final.

## Módulos

Tabela gerada a partir de `esteira.json`.

<!-- gerado:modulos-readme -->
| Módulo / Etapa | Framework | Entrega principal | Skill | Agente | Artefato |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 — Entrada de insumos | Documentação de insumos | Texto citável de cada material bruto, com origem, método e validação | [`source-intake-documentation`](skills/source-intake-documentation/SKILL.md) | [`source-documentalist`](agents/source-documentalist.md) | `00-insumos/*.md`, `00-insumos/INVENTARIO.md` |
| 1 — Discovery | Design Thinking (Empatia) | Base de evidências, Matriz CSD e dores validadas | [`discovery-product-strategy`](skills/discovery-product-strategy/SKILL.md) | [`discovery-strategist`](agents/discovery-strategist.md) | `evidencias.md`, `01-discovery.md` |
| 2 — Estratégia | Golden Circle, Lean UX | Visão de Produto, hipóteses e OKRs | [`discovery-product-strategy`](skills/discovery-product-strategy/SKILL.md) | [`discovery-strategist`](agents/discovery-strategist.md) | `02-estrategia.md` |
| 2B — Validação de Hipóteses (opcional) | Lean UX | Plano e resultado de validação | [`hypothesis-validation-research`](skills/hypothesis-validation-research/SKILL.md) | [`discovery-strategist`](agents/discovery-strategist.md) | `02b-validacao-hipoteses.md` |
| 3 — Modelagem | UCD | Protopersona, Mapa de Empatia e Jornada To-Be | [`behavioral-modeling-feature-framing`](skills/behavioral-modeling-feature-framing/SKILL.md) | [`experience-modeler`](agents/experience-modeler.md) | `03-modelagem.md` |
| 3B — Árvore de Oportunidades (opcional) | Opportunity Solution Tree | Oportunidades e soluções comparadas | [`behavioral-modeling-feature-framing`](skills/behavioral-modeling-feature-framing/SKILL.md) | [`experience-modeler`](agents/experience-modeler.md) | `03b-arvore-oportunidades.md` |
| 4 — Feature Frame | Feature Frame, Lean Inception | Escopo delimitado, viabilidade técnica e recorte de MVP | [`behavioral-modeling-feature-framing`](skills/behavioral-modeling-feature-framing/SKILL.md), [`technical-feasibility-check`](skills/technical-feasibility-check/SKILL.md) | [`experience-modeler`](agents/experience-modeler.md), [`handoff-tech-lead`](agents/handoff-tech-lead.md) | `04-feature-frames.md` |
| 5 — Prototipação | Agile Prototyping | Fluxo de telas, componentes e guia de UI | [`systemic-ui-interaction-design`](skills/systemic-ui-interaction-design/SKILL.md) | [`interface-designer`](agents/interface-designer.md) | `05-prototipacao.md` |
| 5B — Teste de Usabilidade (opcional) | Teste baseado em tarefas | Roteiro, achados e ajustes | [`prototype-usability-testing`](skills/prototype-usability-testing/SKILL.md) | [`interface-designer`](agents/interface-designer.md) | `05b-teste-usabilidade.md` |
| 6 — Handoff | Agile Handoff | Issues, BDD, plano de instrumentação e System Prompt | [`technical-handoff-prompt-engineering`](skills/technical-handoff-prompt-engineering/SKILL.md) | [`handoff-tech-lead`](agents/handoff-tech-lead.md) | `06-handoff.md` |
| 7 — Medição | Heurísticas de usabilidade | Diagnóstico comportamental e correções de UX | [`behavioral-analytics-ux-fixes`](skills/behavioral-analytics-ux-fixes/SKILL.md) | [`growth-analyst`](agents/growth-analyst.md) | `07-diagnostico-comportamental.md` |
| 8 — Experimentação | Experimentação A/B/n | Plano de experimento com métricas guardiãs | [`behavioral-experimentation-cro`](skills/behavioral-experimentation-cro/SKILL.md) | [`growth-analyst`](agents/growth-analyst.md) | `08-experimentos.md` |
<!-- /gerado:modulos-readme -->

Os módulos 1 a 6 seguem o [Guia da Esteira](docs/guia-da-esteira.md). Os módulos 7 e 8 e as etapas opcionais estendem o guia.

Componentes transversais:

<!-- gerado:transversais-readme -->
| Componente | Tipo | Função | Skill | Agente |
| :--- | :--- | :--- | :--- | :--- |
| Revisão independente | Skill + agente | Confere a origem das afirmações ao fim de cada bloco (módulos 2, 4, 6 e 8) | [`artifact-evidence-review`](skills/artifact-evidence-review/SKILL.md) | [`artifact-reviewer`](agents/artifact-reviewer.md) |
| Preparação da imersão | Skill | Cria a iniciativa e as pastas de insumos: entrevistas, documentos, vídeos, imagens e textos | [`immersion-folder-setup`](skills/immersion-folder-setup/SKILL.md) | — |
| Ajuste pequeno (trilha pocket) | Skill | Ajuste pequeno em um único documento curto | [`pocket-feature-frame`](skills/pocket-feature-frame/SKILL.md) | — |
| Orquestração | Skill | Define a trilha, delega cada módulo, aciona verificação e revisão e registra as aprovações | [`esteira-orchestration`](skills/esteira-orchestration/SKILL.md) | — |
| Alinhamento entre produtos | Skill | Em imersões com mais de um produto: publica a interface do produto, lê a dos vizinhos e trata dependências e sobreposições | [`cross-product-alignment`](skills/cross-product-alignment/SKILL.md) | — |
| Painel de perspectivas | Skill | Painel de 3 a 5 pontos de vista para decisões | [`get-more-perspectives`](skills/get-more-perspectives/SKILL.md) | — |
| Estilo de escrita | Skill | Aplica o estilo de escrita do usuário a textos de comunicação | [`match-my-writing-style`](skills/match-my-writing-style/SKILL.md) | — |
| Brief do documento | Skill | Fixa leitor, decisão pedida e extensão antes de qualquer documento escrito para quem decide | [`doc-brief`](skills/doc-brief/SKILL.md) | — |
| Comunicação e decisão (frente de Design) | Skill | Justificativa das decisões de interface perante quem decide, com fundamento técnico e efeito em Key Result | [`interface-decision-rationale`](skills/interface-decision-rationale/SKILL.md) | [`interface-designer`](agents/interface-designer.md) |
| Comunicação e decisão (frente de Produto) | Skills + agente | Documentos para liderança, finanças e áreas vizinhas, derivados dos artefatos da esteira | [`product-one-pager`](skills/product-one-pager/SKILL.md), [`business-case`](skills/business-case/SKILL.md), [`decision-memo`](skills/decision-memo/SKILL.md), [`roadmap-narrative`](skills/roadmap-narrative/SKILL.md), [`executive-summary`](skills/executive-summary/SKILL.md) | [`product-communicator`](agents/product-communicator.md) |
<!-- /gerado:transversais-readme -->

## Frentes de Design e de Produto

A esteira atende duas funções em paralelo sobre a mesma iniciativa. O tronco (módulos 0 a 2) e os módulos 3, 4 e 6 são partilhados; a frente de Produto acrescenta documentos de comunicação e decisão (one-pager, business case, decision memo, roadmap, resumo executivo) e a de Design, a justificativa de decisão de interface (`design/decisoes/DI-NN`). A trilha (pocket, expressa, completa) mede o tamanho; a frente indica quem produz.

Agentes e skills, com as frentes que os usam. Tabela gerada a partir de `esteira.json`.

<!-- gerado:partilha-readme -->
| Componente | Tipo | Design | Produto | Situação |
| :--- | :--- | :--- | :--- | :--- |
| [`source-documentalist`](agents/source-documentalist.md) | Agente | ● | ● | Partilhado |
| [`discovery-strategist`](agents/discovery-strategist.md) | Agente | ● | ● | Partilhado |
| [`experience-modeler`](agents/experience-modeler.md) | Agente | ● | ● | Partilhado |
| [`handoff-tech-lead`](agents/handoff-tech-lead.md) | Agente | ● | ● | Partilhado |
| [`growth-analyst`](agents/growth-analyst.md) | Agente | ● | ● | Partilhado |
| [`artifact-reviewer`](agents/artifact-reviewer.md) | Agente | ● | ● | Partilhado |
| [`source-intake-documentation`](skills/source-intake-documentation/SKILL.md) | Skill | ● | ● | Partilhado |
| [`discovery-product-strategy`](skills/discovery-product-strategy/SKILL.md) | Skill | ● | ● | Partilhado |
| [`hypothesis-validation-research`](skills/hypothesis-validation-research/SKILL.md) | Skill | ● | ● | Partilhado |
| [`behavioral-modeling-feature-framing`](skills/behavioral-modeling-feature-framing/SKILL.md) | Skill | ● | ● | Partilhado |
| [`technical-feasibility-check`](skills/technical-feasibility-check/SKILL.md) | Skill | ● | ● | Partilhado |
| [`technical-handoff-prompt-engineering`](skills/technical-handoff-prompt-engineering/SKILL.md) | Skill | ● | ● | Partilhado |
| [`behavioral-analytics-ux-fixes`](skills/behavioral-analytics-ux-fixes/SKILL.md) | Skill | ● | ● | Partilhado |
| [`behavioral-experimentation-cro`](skills/behavioral-experimentation-cro/SKILL.md) | Skill | ● | ● | Partilhado |
| [`artifact-evidence-review`](skills/artifact-evidence-review/SKILL.md) | Skill | ● | ● | Partilhado |
| [`immersion-folder-setup`](skills/immersion-folder-setup/SKILL.md) | Skill | ● | ● | Partilhado |
| [`pocket-feature-frame`](skills/pocket-feature-frame/SKILL.md) | Skill | ● | ● | Partilhado |
| [`esteira-orchestration`](skills/esteira-orchestration/SKILL.md) | Skill | ● | ● | Partilhado |
| [`cross-product-alignment`](skills/cross-product-alignment/SKILL.md) | Skill | ● | ● | Partilhado |
| [`get-more-perspectives`](skills/get-more-perspectives/SKILL.md) | Skill | ● | ● | Partilhado |
| [`match-my-writing-style`](skills/match-my-writing-style/SKILL.md) | Skill | ● | ● | Partilhado |
| [`doc-brief`](skills/doc-brief/SKILL.md) | Skill | ● | ● | Partilhado |
| [`interface-designer`](agents/interface-designer.md) | Agente | ● | — | Exclusivo de Design |
| [`systemic-ui-interaction-design`](skills/systemic-ui-interaction-design/SKILL.md) | Skill | ● | — | Exclusivo de Design |
| [`prototype-usability-testing`](skills/prototype-usability-testing/SKILL.md) | Skill | ● | — | Exclusivo de Design |
| [`interface-decision-rationale`](skills/interface-decision-rationale/SKILL.md) | Skill | ● | — | Exclusivo de Design |
| [`product-communicator`](agents/product-communicator.md) | Agente | — | ● | Exclusivo de Produto |
| [`product-one-pager`](skills/product-one-pager/SKILL.md) | Skill | — | ● | Exclusivo de Produto |
| [`business-case`](skills/business-case/SKILL.md) | Skill | — | ● | Exclusivo de Produto |
| [`decision-memo`](skills/decision-memo/SKILL.md) | Skill | — | ● | Exclusivo de Produto |
| [`roadmap-narrative`](skills/roadmap-narrative/SKILL.md) | Skill | — | ● | Exclusivo de Produto |
| [`executive-summary`](skills/executive-summary/SKILL.md) | Skill | — | ● | Exclusivo de Produto |
<!-- /gerado:partilha-readme -->

## Interface local

`python3 scripts/interface.py` abre uma interface em `127.0.0.1` com a jornada de cada iniciativa (status e pendências por etapa, atalhos para os artefatos), entrada de insumos, escolha da IA por etapa entre os CLIs já autenticados (Claude Code, Gemini CLI, Codex CLI, Copilot CLI) e histórico do que cada IA fez. Detalhes e limites: `docs/interface.md`.

## Trilhas

| Trilha | Composição | Indicação |
| :--- | :--- | :--- |
| **Pocket** | Um documento curto ([`pocket-feature-frame`](skills/pocket-feature-frame/SKILL.md)) | Ajuste pequeno em produto existente, que caiba em uma única issue |
| **Expressa** | Módulos 1 a 6 | Problema já conhecido pelo time; sem etapas que dependam de coleta com pessoas |
| **Completa** | Módulos 1 a 6 com as etapas 2B, 3B e 5B | Problema novo, hipóteses de risco alto, fluxo crítico |

A trilha pocket tem uma triagem de sete critérios; um "Não" encaminha a demanda para a trilha expressa. As etapas opcionais dependem de coleta com pessoas ou dados; o avanço aguarda o resultado. Quando não executadas, o risco aceito fica registrado em `contexto.md`.

## Vários produtos da mesma imersão

Uma imersão pode originar mais de um produto. A imersão tem repositório próprio, com as evidências, a Matriz CSD e a estratégia; cada produto segue em seu repositório.

| Etapa | Onde | Resultado |
| :--- | :--- | :--- |
| Módulos 1 e 2 | Repositório da imersão | Origem comum, Visão e OKRs por produto, mapa de partilha |
| Módulo 3 | Repositório da imersão (padrão) | Jornada conjunta, com produto dono em cada estágio |
| Derivação | `iniciativa.py derivar` | Instância do produto, com os artefatos herdados |
| Módulos 4 a 8 | Repositório de cada produto | Escopo, interface e handoff próprios |

A separação padrão é na entrada do Módulo 4. Produtos sem usuário nem jornada em comum podem se separar na entrada do Módulo 3. Depois de separados, cada produto publica um `interface.md` gerado por script, e `iniciativa.py vizinhos` cruza dependências, sobreposições e vocabulário entre eles. Detalhes em [docs/mapa-da-esteira.md](docs/mapa-da-esteira.md).

## Integração com o PMStudio

A esteira decide o que construir e por quê; o PMStudio acompanha o portfólio: alavancas de valor, Key Results, entregas, saúde e valor. A iniciativa passa da esteira para o PMStudio por arquivo, sem credenciais nem escrita direta.

| Esteira | PMStudio |
| :--- | :--- |
| Seção Portfólio de `contexto.md` | Categoria, fase, modelo de gestão, líderes, tipo de valor, alavancas, ambições |
| Matriz de OKRs de `02-estrategia.md` (com Direção, Unidade, Periodicidade e Alavanca) | Objetivos e Key Results |
| Feature Frames de `04-feature-frames.md` (com Tipo de entrega) e horizontes de `produto/roadmap.md` | Entregas do roadmap |
| Valor por alavanca de `produto/business-case.md` | Potencial e meta por alavanca e ano |

`python3 scripts/iniciativa.py exportar-pmstudio iniciativas/<slug>` gera `pmstudio/export.json` e um CSV por tabela, com identificador estável (`external_ref`) em cada registro. Contrato, conversões e regras: [docs/integracao-pmstudio.md](docs/integracao-pmstudio.md).

## Estrutura

```text
.
├── esteira.json              fonte única: módulos, skills, agentes, modelos e scripts
├── AGENTS.md                 regras de execução (lidas por Copilot, Gemini CLI e Claude Code)
├── CLAUDE.md / GEMINI.md     importam AGENTS.md
├── .claude-plugin/           manifesto de plugin do Claude Code
├── gemini-extension.json     manifesto de extensão do Gemini CLI
├── skills/                   skills (SKILL.md + assets/ + scripts/)
├── agents/                   agentes
├── templates/                modelos de artefato (fonte única)
├── scripts/                  manutenção do repositório e operações de iniciativa
├── iniciativas/              artefatos por iniciativa; inclui um exemplo fictício completo
└── docs/                     guia, mapa da esteira, instalação, manutenção e página de apresentação
```

## Uso

1. Instale conforme a plataforma: [docs/instalacao.md](docs/instalacao.md).
2. Crie `iniciativas/<slug>/`. Coloque textos e transcrições em `00-insumos/` e o que não está em texto (gravações, imagens, PDFs, exportações de protótipo ou de board) em `00-insumos/originais/`; a Etapa 0 converte esse material em texto citável.
3. Acione a skill `esteira-orchestration`, ou a skill do módulo desejado.
4. Ao fim de cada módulo, um script confere o artefato e uma pessoa aprova. Ao fim dos módulos 2, 4, 6 e 8, um agente revisor independente confere a sustentação das afirmações. O arquivo `contexto.md` carrega as decisões para o módulo seguinte.

Exemplo de solicitação inicial:

```text
Inicie a iniciativa "portal-fornecedores" com as transcrições em
iniciativas/portal-fornecedores/00-insumos/, na trilha expressa, e execute o Módulo 1.
```

Para um ajuste pequeno:

```text
Use a trilha pocket: os usuários clicam nos horários ocupados da grade e nada acontece.
Evidência: 21% das sessões com dead click nessa tela, segundo o Clarity.
```

Referência de preenchimento: [iniciativas/exemplo-reserva-salas](iniciativas/exemplo-reserva-salas/README.md).

## Documentação

| Documento | Conteúdo |
| :--- | :--- |
| [docs/guia-da-esteira.md](docs/guia-da-esteira.md) | Processo de referência, prompts sugeridos e sequência dos módulos |
| [docs/mapa-da-esteira.md](docs/mapa-da-esteira.md) | Módulos, skills, agentes e artefatos; critério skill ou agente; extensões ao guia |
| [docs/instalacao.md](docs/instalacao.md) | Instalação em Claude Code, Gemini CLI, GitHub Copilot e aplicativos de chat; automações |
| [docs/manutencao.md](docs/manutencao.md) | Fonte única, comandos e rotinas de manutenção |
| [AGENTS.md](AGENTS.md) | Regras gerais seguidas pelos agentes |

## Uso de tokens

O desenho evita que o modelo releia ou copie o que um script pode fazer:

- o material bruto é lido uma vez; os módulos seguintes usam a base de evidências, com referência de linha;
- Out of Scope e Por quê são copiados para o handoff por script;
- conferências mecânicas são feitas por script, e a revisão por agente ocorre por bloco;
- `contexto.md` guarda decisões e ponteiros, sem tabelas copiadas.

Detalhes em [docs/mapa-da-esteira.md](docs/mapa-da-esteira.md).

## Manutenção

```bash
python3 scripts/esteira.py sync       # gera tabelas e copia modelos e scripts para as skills
python3 scripts/esteira.py validate   # valida registro, referências, cópias e links
python3 scripts/esteira.py package    # gera dist/<skill>.zip para upload
```

Rotinas e detalhes em [docs/manutencao.md](docs/manutencao.md).
