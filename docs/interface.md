# Interface local

Aplicação local (Python, biblioteca padrão) que mostra a jornada de cada iniciativa, recebe insumos e aciona as IAs já instaladas e autenticadas na sua máquina. Tudo roda em `127.0.0.1`; nada é enviado a um servidor da esteira.

```bash
python3 scripts/interface.py            # abre http://127.0.0.1:8765
python3 scripts/interface.py --porta 9000 --sem-navegador
```

## O que a interface faz

| Área | Função |
| :--- | :--- |
| Jornada | Trilho com todas as etapas e um cartão por etapa: status (concluída, em andamento, não iniciada, dispensada, sem originais a converter), selo de opcional e de frente, pendências com arquivo e linha, erros e avisos de `iniciativa.py verificar`, atalhos para os artefatos e botões Processar, Revisar bloco e Aprovar |
| Frente de Produto | Um cartão por documento (one-pager, business case, roadmap, resumo executivo, decision memo). O Brief (leitor e decisão pedida) é preenchido por você antes de gerar |
| Insumos | Campo para colar texto e envio de arquivos. Texto vira insumo citável; áudio, vídeo, imagem e PDF vão para `00-insumos/originais/` e aparecem como pendentes de conversão |
| Histórico | Registro de cada execução: quem (IA e família), alvo, resultado, duração, arquivos criados, alterados e removidos, alertas, resultado da verificação e log completo |

Status e pendências são calculados dos arquivos da iniciativa: aprovação em `aprovacoes.md` (nome e data), existência dos artefatos, marcadores `[pendente de dados]`, `[a validar com o time técnico]` e `[não validada]`, e a saída de `iniciativa.py verificar`.

## IAs

`interface/providers.json` define, por IA, o executável e os argumentos. Padrões: Claude Code (`claude -p`), Gemini CLI (`gemini -p`), Codex CLI (`codex exec`) e GitHub Copilot CLI (`copilot -p`). A interface não guarda credenciais: autentique cada CLI uma vez no terminal. Ela detecta se o executável está no `PATH`, mas **não verifica o login**.

- Cada etapa tem a sua IA (campo salvo em `iniciativas/<slug>/ia.json`).
- A revisão independente pede IA de família diferente da que produziu o bloco, conforme o histórico. Se for a mesma, a interface avisa e exige confirmação.
- Uma execução por vez em cada iniciativa. O CLI roda na raiz do repositório, sem entrada interativa, com limite de 30 minutos.
- Após o Módulo 6 a interface executa `iniciativa.py montar`; após um documento de Produto, `carimbar`; ao fim de toda execução, `verificar`.

## Regras da esteira preservadas

- **Aprovação humana.** Só a pessoa aprova, no botão Aprovar; a interface grava a linha em `aprovacoes.md`. Se uma IA alterar `aprovacoes.md`, o histórico registra o alerta.
- **Nada simulado.** A interface não cria entrevistas, testes ou dados; envia ao CLI um prompt que cita `AGENTS.md`, a skill e o agente do módulo.
- **Alertas no histórico:** `aprovacoes.md` alterado pela IA, artefato de módulo já aprovado alterado, e arquivos fora da iniciativa alterados (verificação por `git status`, melhor esforço).

## Segurança

Servidor só em `127.0.0.1`; token aleatório por execução, exigido em todas as chamadas `/api`; verificação de `Host` e `Origin`; leitura de arquivos restrita à pasta da iniciativa e às extensões `.md`, `.json`, `.jsonl`, `.txt` e `.log`.

`historico.jsonl`, `ia.json` e `.ia-logs/` ficam fora do versionamento (`.gitignore`), porque o resumo e o log podem conter conteúdo derivado de insumos confidenciais.

## Limites

- Os argumentos de permissão dos CLIs seguem a documentação de cada um, mas **não foram executados** contra os CLIs reais no desenvolvimento (testes com executáveis simulados). Confirme com `<cli> --help` e ajuste `providers.json`.
- Restringir quais arquivos a IA toca depende do CLI. A interface detecta alterações depois, não as impede.
- Os termos de cada fornecedor sobre acionar o CLI por um programa local não foram verificados: confira antes de uso em equipe.
- O Gemini CLI em `auto_edit` não aprova comandos de shell; por isso a interface roda os scripts no pós-processamento.
- Copilot pode usar modelos de outras famílias; a regra de revisor usa a família do fornecedor do CLI.

## Visual

A tela reproduz o visual do site do portfólio: tema escuro por padrão com alternância para claro (chave `theme` no `localStorage`, a mesma do site), fonte Outfit (pesos 300, 400, 500 e 600, em `interface/fonts/`), navegação flutuante em pílula, cartões de 24 px com contorno de 1 px, rótulos (`eyebrow`) nas cores de destaque laranja e ciano, trilho da jornada com uma parada por etapa e histórico em formato de agenda. Os tokens estão no `:root` de `interface/index.html`. Os ícones são SVG embutidos, sem dependência de rede. O estado de cada etapa não depende só da cor: cada um tem ícone e texto.
