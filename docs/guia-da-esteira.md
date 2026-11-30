# O Guia da Esteira de Produto AI-Enhanced

## Por que isso é importante?

Muitas vezes, uma imersão gera apenas documentos que ficam esquecidos. Com essa esteira, cada conversa vira um dado que alimenta a fase seguinte, garantindo que o que foi discutido com o *sponsor* no Módulo 1 esteja refletido no código gerado pelo Copilot no Módulo 6.

## A Inteligência Integrada: Por que acelerar com IA?

Trabalhar com modelos preparados para a IA significa que cada palavra escrita em uma imersão tem um destino técnico. O grande benefício é a continuidade do fluxo: a informação não morre em um post-it esquecido; ela evolui até virar código.

### Os principais benefícios

- **Consistência Inabalável:** A IA garante que o "Porquê" definido lá no início esteja presente em cada critério de aceitação escrito no final.
- **Velocidade de Handoff:** O que levava dias para documentar — como escrever dezenas de BDDs e critérios de aceitação — agora acontece em segundos, com base no contexto real da reunião.
- **Redução de Ruído:** Ao usar prompts estruturados, eliminamos interpretações erradas. O desenvolvedor recebe exatamente o que foi validado com o sponsor.
- **Foco no Estratégico:** Com a IA cuidando da "escrita braçal", você e seu time ganham tempo para o que importa: pensar na estratégia, no negócio e na experiência do usuário.

### Regra de Ouro

Sempre que for pular de um módulo para o outro, você pode dizer: "Aqui está o resumo do módulo anterior para você usar como contexto". Isso mantém o fio da meada e garante que o Porquê lá do início chegue intacto ao código no final.

## Descrição resumida dos módulos

### Módulo 1: O Mergulho (Discovery)

- **Objetivo:** Limpar o ruído e nivelar o conhecimento de todos.
- **Framework:** Design Thinking (Fase de Empatia).
- **Resultado:** Matriz CSD (Certezas, Suposições e Dúvidas) e lista de dores validadas.

### Módulo 2: O Propósito (Estratégia)

- **Objetivo:** Definir o "Norte" e o valor real para o negócio.
- **Framework:** Golden Circle e Lean UX.
- **Resultado:** Visão do Produto consolidada e Matriz de Hipóteses.

### Módulo 3: O Olhar do Usuário (Modelagem)

- **Objetivo:** Humanizar os dados e desenhar a jornada ideal.
- **Framework:** User Centered Design (UCD).
- **Resultado:** Mapa visual da Jornada To-Be com pontos de fricção resolvidos.

### Módulo 4: Definição (Feature Frame)

- **Objetivo:** Delimitar o escopo técnico e funcional, evitando o scope creep.
- **Framework:** Feature Frame e Lean Inception.
- **Resultado:** Matriz de Feature Frames priorizada e recorte de MVP.

### Módulo 5: Do Mapa à Tela (Prototipação)

- **Objetivo:** Tangibilizar as ideias antes do desenvolvimento pesado.
- **Framework:** Agile Prototyping.
- **Resultado:** Wireframes funcionais e diretrizes de UI para o Copilot.

### Módulo 6: A Entrega (Handoff Técnico)

- **Objetivo:** Traduzir a estratégia para a linguagem do desenvolvedor e da IA.
- **Framework:** Agile Handoff.
- **Resultado:** Issues no GitHub prontas e contexto de prompt para o Copilot gerar código.

## Detalhamento dos módulos

### Módulo 1: O Mergulho (Discovery)

Este é o momento de "arrumar a casa". O objetivo é fazer um Download completo de tudo o que sabemos sobre o problema.

- **Framework:** Design Thinking (Fase de Empatia).
- **Na prática:** Usamos a Matriz CSD para separar o que é certeza do que é apenas "achismo".

**Prompt Sugerido:** "Atue como um Especialista em Produto. Analise a transcrição/documento anexo desta imersão e realize o 'Download do Problema'. Identifique o cenário atual, liste as dores reais e organize a Matriz CSD. Liste as premissas e limitações técnicas citadas."

### Módulo 2: O Propósito (Estratégia)

Definimos o "Norte". Não adianta construir algo incrível se não soubermos para que serve.

- **Framework:** Golden Circle e Lean UX.
- **Na prática:** Criamos a Visão do Produto e propomos OKRs.

**Prompt Sugerido:** "Com base no resumo do Módulo 1, aplique o framework do Círculo Dourado para definir a missão (Por quê), diferencial (Como) e entrega (O quê). Preencha o template de Visão: 'Para [cliente], cujo [problema], o [produto] é um [categoria] que [benefício]'. Proponha 3 OKRs."

### Módulo 3: O Olhar do Usuário (Modelagem)

Vamos olhar para quem vai usar a ferramenta no dia a dia.

- **Framework:** User Centered Design (UCD).
- **Na prática:** Criamos Protopersonas e a Jornada To-Be.

**Prompt Sugerido:** "Atue como um UX Designer. Modele a experiência criando uma Protopersona (problemas, motivos, medos), Mapa de Empatia e Jornada To-Be destacando a eliminação das dores atuais."

### Módulo 4: Mãos à Obra (Feature Frame)

Momento de delimitar o escopo técnico e funcional através do enquadramento rigoroso de funcionalidades.

- **Framework:** Feature Frame & Lean Inception.
- **Pilar do Enquadramento:** Contexto, Problema, Solução e Limites (Out of Scope).

**Prompt Sugerido:** "Atue como um Product Leader. Transforme a jornada do Módulo 3 em uma estrutura de **Feature Frame** detalhando Contexto, Problema, Solução e Limites (Out of Scope). Realize o 'Recorte do MVP' e atribua esforço em Fibonacci."

### Módulo 5: Prototipação Inteligente (Do Mapa à Tela)

Ponte entre o enquadramento estratégico e a tangibilização visual.

- **Framework:** Agile Prototyping.
- **Input Necessário:** Feature Frames do Módulo 4 e Design System da empresa.

**Prompt Sugerido:** "Atue como um UI/UX Designer. Com base nos Feature Frames e limites de escopo, descreva o fluxo de telas necessário. Liste componentes obrigatórios e gere um guia para o Copilot criar o código React usando nosso Design System."

### Módulo 6: O Handoff (Entrega Técnica)

O momento de "passar o bastão" falando a língua do robô (Copilot) e do desenvolvedor.

- **Framework:** Agile Handoff.
- **Na prática:** Usamos BDD (Dado que... Quando... Então...) e Planos de Arquitetura.

**Prompt Sugerido:** "Atue como um Tech Lead. Prepare o handoff técnico: transforme os Feature Frames em BDDs; descreva APIs e infraestrutura; crie o parágrafo de contexto para o Copilot respeitar as regras complexas e os limites de escopo."

## Resumo: Frameworks e Entregáveis

| Módulo | Framework | Entrega Principal   |
| :---- | :---- | :---- |
| 1. Discovery | Design Thinking | Matriz CSD e Dores validadas |
| 2. Estratégia | Golden Circle | Missão e OKRs de negócio |
| 3. Modelagem | UCD | Persona e Jornada To-Be |
| **4. Definição** | **Feature Frame** | **Escopo delimitado e Recorte de MVP** |
| 5. Protótipo | Agile Prototyping | Fluxos de tela e Guia UI |
| 6. Handoff | Agile Handoff | Issues GitHub e BDDs |

## Correspondência com o Double Diamond

O Double Diamond é um modelo de processo de design popularizado pelo Design Council britânico em 2005, adaptado do modelo de divergência e convergência de Béla Bánáthy (1996). Tem quatro fases, que alternam abrir (divergir) e fechar (convergir): o primeiro diamante trata do problema e o segundo, da solução. A esteira não o implementa; a tabela é uma leitura por aproximação (inferência), e não faz parte do modelo original.

| Fase | Tipo | Módulos da esteira | Saída | Validação na esteira |
| :---- | :---- | :---- | :---- | :---- |
| Descobrir | Divergir | 0 e 1 | Evidências numeradas, Matriz CSD e dores | Cada afirmação cita a evidência; o que vai além recebe `[inferência]` |
| Definir | Convergir | 2, 2B (opcional) e 3 | Visão, OKRs, persona e Jornada To-Be | Revisão independente ao fim do Módulo 2; a 2B testa hipóteses de risco alto |
| Desenvolver | Divergir | 3B (opcional), 5 e 5B (opcional) | Opções de solução, fluxos de tela e componentes | A 5B testa o protótipo com pessoas, com resultados informados pelo usuário |
| Entregar | Convergir | 4, 6, 7 e 8 | Recorte de MVP, issues com BDD, diagnóstico e experimentos | Revisão independente nos módulos 4, 6 e 8; Key Results medidos após a entrega |

Três diferenças em relação ao modelo:

1. **O escopo fecha antes do protótipo.** O Módulo 4 converge para o recorte de MVP antes da prototipação (ordem 3, 4, 5). No Double Diamond, prototipar e testar fazem parte de Desenvolver.
2. **O ciclo continua após a entrega.** Os módulos 7 e 8 medem o comportamento real e planejam experimentos. O Double Diamond termina em Entregar.
3. **Rastreabilidade e aprovação.** O modelo descreve fases. A esteira acrescenta artefatos com evidência citada, Out of Scope imutável, duas frentes (Design e Produto) e aprovação humana a cada módulo.

Fonte: [Design Council, história do Double Diamond](https://www.designcouncil.org.uk/our-resources/the-double-diamond/history-of-the-double-diamond/).

## Sequência dos módulos

O guia original organizava os módulos em uma imersão presencial de 2 dias, com períodos fixos. Neste repositório o processo é assíncrono: não há duração, horário nem sessão por módulo, e cada módulo é concluído quando a pessoa responsável o aprova.

| Ordem | Módulo / Atividade |
| :---- | :---- |
| 1 | Módulo 1 - O Mergulho (Discovery) |
| 2 | Módulo 2 - O Propósito (Estratégia) |
| 3 | Módulo 3 (Usuário) |
| 4 | **Módulo 4 (Feature Frame)** |
| 5 | Módulo 5 (Prototipação) |
| 6 | Módulo 6 (Handoff Técnico) |

O guia original conduzia o Módulo 5 antes do Módulo 4 por causa do cronograma. Aqui a ordem é 3 → 4 → 5, pois a prototipação depende dos Feature Frames.

---

## Extensões deste repositório

O texto acima reproduz o guia original. O repositório acrescenta:

| Acréscimo | Tipo | Dependência |
| :---- | :---- | :---- |
| Preparação da imersão (`iniciativa.py iniciar`: cria a iniciativa e as pastas de entrevistas, documentos, vídeos e imagens) | No início de toda imersão, antes de receber material | Nenhuma; um comando, sem leitura do modelo |
| Etapa 0 — Entrada de insumos (áudio, vídeo, imagens, documentos, protótipos e boards) | Quando há material que não está em texto | Depende do volume do material |
| Módulo 7 — Medição e Módulo 8 — Experimentação | Ciclo pós-entrega | Dados de uso reais, após a entrega |
| Etapa 2B — Validação de Hipóteses | Opcional | Coleta com pessoas ou dados; o avanço aguarda o resultado |
| Etapa 3B — Árvore de Oportunidades | Opcional | Nenhuma externa |
| Etapa 5B — Teste de Usabilidade | Opcional | Coleta com pessoas ou dados; o avanço aguarda o resultado |
| Checagem de viabilidade técnica, valor e confiança no Módulo 4 | Obrigatório | Nenhuma externa |
| Plano de instrumentação e dados pessoais nos Módulos 1 e 6 | Obrigatório | Nenhuma externa |
| Revisão independente e aprovador por módulo | Obrigatório | Nenhuma externa |
| Vários produtos por imersão, com separação na entrada do Módulo 4 | Quando aplicável | Nenhuma; cada produto segue em repositório próprio |
| Frentes paralelas de Design e de Produto, com documentos de comunicação e decisão (one-pager, business case, decision memo, roadmap, resumo executivo, na frente de Produto; justificativa de decisão de interface, na de Design) | Opcional, pela frente de Produto ou de Design | Nenhuma; os documentos derivam dos módulos e são elaborados entre eles |

A trilha expressa (Módulos 1 a 6, sem etapas opcionais) mantém a sequência do guia, sem o cronograma. Detalhes em [mapa-da-esteira.md](mapa-da-esteira.md).
