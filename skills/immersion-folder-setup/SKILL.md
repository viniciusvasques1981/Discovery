---
name: immersion-folder-setup
description: "Criar a iniciativa e a estrutura de pastas de uma imersão antes da entrada de insumos: pastas para entrevistas, documentos, vídeos e imagens, mais contexto, aprovações, evidências e revisões a partir dos modelos. Use quando o usuário for começar uma nova imersão ou iniciativa, pedir para organizar onde guardar o material bruto, ou disser que vai receber entrevistas, vídeos, documentos ou textos."
---

# Preparação da Imersão

Passo anterior à Etapa 0 da Esteira de Produto AI-Enhanced. Cria a pasta da iniciativa e as pastas onde o material bruto da imersão é guardado, por um script, sem gastar leitura do modelo.

| | |
| :--- | :--- |
| **Entradas** | Nome da iniciativa e o slug da pasta (minúsculas, números e hífen) |
| **Saídas** | `iniciativas/<slug>/` com `contexto.md`, `aprovacoes.md`, `evidencias.md`, `revisoes.md` e `00-insumos/originais/` com as subpastas abaixo |
| **Próxima skill** | `source-intake-documentation` |

## Estrutura criada

```text
iniciativas/<slug>/
├── contexto.md, aprovacoes.md, evidencias.md, revisoes.md    a partir dos modelos
└── 00-insumos/
    └── originais/
        ├── entrevistas/    gravações (áudio e vídeo) e transcrições brutas
        ├── documentos/     PDF, Word, apresentações, planilhas
        ├── videos/         vídeos de workshop, de sessões e de demonstração
        └── imagens/        fotos de quadro, wireframes, desenhos de tela
```

Os textos `.md` ficam na raiz de `00-insumos/`, não em subpasta: os scripts `numerar`, `inventariar` e `verificar` leem os textos citáveis só ali. Um texto que descreve um original cita o caminho dele na linha `Origem` do cabeçalho, por exemplo `originais/entrevistas/gestor.mp3`.

## Passos

1. **Conferir o slug.** Se a pasta `iniciativas/<slug>/` já existir, o script completa só o que falta e não sobrescreve nada. Se o usuário não informou o slug, pedir; não inventar.
2. **Criar a estrutura.** Rodar:

```text
python3 scripts/iniciativa.py iniciar iniciativas/<slug> --nome "<Nome da iniciativa>"
```

3. **Dizer onde colocar o material.** Repassar ao usuário as quatro pastas e a regra do `.md` na raiz. Não mover nem renomear arquivos que o usuário já tenha; só orientar.
4. **Encaminhar.** Com o material no lugar, a próxima etapa é `iniciativa.py inventariar iniciativas/<slug>` e a skill `source-intake-documentation`.
5. **Registrar.** Atualizar apenas a seção do módulo 0 de `contexto.md` com a data da criação, em uma linha. Não registrar aprovação.

## Versionamento

O material bruto pode conter dados confidenciais. O `.gitignore` do repositório versiona só as pastas vazias (por `.gitkeep`) e deixa de fora o conteúdo de `00-insumos/`. Não alterar essa regra sem pedido do usuário; textos com dado pessoal ou sigiloso não devem ir para o repositório. Exceção: a iniciativa de exemplo, que é fictícia.

## Regras de execução

1. **Script antes de modelo.** A criação é feita por `iniciativa.py iniciar`. Não montar as pastas à mão.
2. **Nada sobrescrito.** Arquivo ou pasta existente é preservado.
3. **Nada de conteúdo inventado.** Os modelos saem com os campos em branco; o preenchimento vem das etapas seguintes.
4. **Material não é lido aqui.** Esta skill não abre entrevistas, vídeos ou documentos. A leitura acontece no Módulo 1, uma única vez.
