#!/usr/bin/env python3
"""Operações determinísticas sobre uma iniciativa da esteira.

Tira do modelo de linguagem o trabalho mecânico: numerar insumos, localizar
trechos citados, copiar Out of Scope e Por quê para o handoff e conferir a
consistência dos artefatos.

Uso (o diretório é a pasta da iniciativa, ex.: iniciativas/portal-fornecedores):
    iniciativa.py iniciar   <dir> [--nome "Nome"]  cria a iniciativa e as pastas de insumos (entrevistas, documentos, videos, imagens)
    iniciativa.py inventariar <dir>               relaciona originais e textos citáveis em 00-insumos/INVENTARIO.md
    iniciativa.py numerar   <dir>                 numera as linhas de 00-insumos/ em 00-insumos/numerados/
    iniciativa.py citar     <dir> D1:L0012 ...    exibe as linhas citadas (aceita faixas: D1:L0012-L0015)
    iniciativa.py citar     <dir> --evidencias    exibe cada evidência ao lado das linhas de origem
    iniciativa.py citar     <dir> --nao-citadas   exibe as linhas dos insumos que nenhuma evidência cita
    iniciativa.py montar    <dir> [--checar]      preenche os blocos derivados de 06-handoff.md
    iniciativa.py verificar <dir> [--parado-dias N]  confere os artefatos; sai com código 1 se houver erro. Avisa módulo sem aprovação há mais de N dias (padrão 14) e lista as lacunas de dado por etapa, sem bloquear
    iniciativa.py escalonar <dir> <AJ.md> --gatilho <código> --por <nome> --motivo <texto>
                                                  promove um ajuste pocket interrompido a insumo da trilha expressa
    iniciativa.py carimbar  <dir> <doc> [fontes]  grava em um documento de produto/ ou design/ a versão (hash) dos artefatos de que deriva
    iniciativa.py exportar-pmstudio <dir> [--saida <pasta>] [--checar]
                                                  gera pmstudio/export.json e CSVs para importar a iniciativa no PMStudio (docs/integracao-pmstudio.md)

Imersão com mais de um produto (o tronco é a iniciativa no repositório da imersão):
    iniciativa.py derivar   <tronco> <produto> <destino>   cria a instância do produto a partir do tronco
    iniciativa.py publicar  <dir> [--checar]               gera interface.md, o resumo lido pelos produtos vizinhos
    iniciativa.py vizinhos  <dir>                          lê as interfaces dos vizinhos e cruza dependências
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

TEXT_EXT = {".md", ".txt", ".vtt", ".srt", ".csv", ".tsv", ".log"}
REF_RE = re.compile(r"D(\d+):L(\d+)(?:-L?(\d+))?")
PARADO_DIAS = 14
EVID_RE = re.compile(r"\bE\d{3}\b")
MAX_LINE = 320
BASE_RE = re.compile(r"^> \*\*Base:\*\*[ \t]*(.*)$", re.M)
FONTE_RE = re.compile(r"([\w./-]+\.md)@([0-9a-f]{8})")
DATA_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b[TQ][1-4]\b")
FONTE_VALOR_RE = re.compile(r"E\d{3}|\[(?:pendente de dados|inferência|informado[^\]]*)\]|\b0\d[a-z]?-[a-z-]+\.md")

PLACEHOLDERS = re.compile(
    r"\[(?:título|nome|slug|iniciativa|limite(?: verificável)?|estado inicial|ação|resultado observável|objetivo|n"
    r"|leitor|decisão ou ação|extensão|texto|decisor|critério|opção [A-Z]|responsável|item em disputa|personas?)\]"
    r"|\b(?:KR|FF-|J|P|S|H|T-|AJ-)_(?![A-Za-z0-9])|(?<![=\w])AAAA-MM-DD|\[NN\]"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---------------------------------------------------------------- numerar

def _split(line: str) -> list[str]:
    """Divide linhas longas em frases, para que a citação aponte um trecho curto."""
    if len(line) <= MAX_LINE:
        return [line]
    parts, cur = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+", line):
        if cur and len(cur) + len(sentence) + 1 > MAX_LINE:
            parts.append(cur)
            cur = sentence
        else:
            cur = f"{cur} {sentence}".strip()
    if cur:
        parts.append(cur)
    return parts


def numerar(root: Path) -> int:
    src = root / "00-insumos"
    out = src / "numerados"
    if not src.is_dir():
        print(f"Pasta não encontrada: {src}", file=sys.stderr)
        return 1
    out.mkdir(exist_ok=True)
    index_path = out / "indice.json"
    index: dict[str, str] = json.loads(read(index_path)) if index_path.exists() else {}
    files = sorted(p for p in src.iterdir() if p.is_file() and p.suffix.lower() in TEXT_EXT and p.name != "INVENTARIO.md")
    skipped = sorted(p.name for p in src.iterdir() if p.is_file() and p.suffix.lower() not in TEXT_EXT)
    next_id = max([int(v[1:]) for v in index.values()] + [0]) + 1
    rows = []
    for f in files:
        if f.name not in index:
            index[f.name] = f"D{next_id}"
            next_id += 1
        doc = index[f.name]
        lines: list[str] = []
        for raw in read(f).splitlines():
            raw = raw.strip()
            if raw:
                lines.extend(_split(raw))
        body = "\n".join(f"{doc}:L{i:04d} | {text}" for i, text in enumerate(lines, start=1))
        (out / f"{doc}-{f.stem}.md").write_text(f"# {doc} — {f.name}\n\n{body}\n", encoding="utf-8")
        chars = sum(len(t) for t in lines)
        rows.append((doc, f.name, len(lines), chars))
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    table = ["# Índice dos insumos numerados", "",
             "| Documento | Arquivo | Linhas | Caracteres | Tokens (aprox.) |", "| :--- | :--- | ---: | ---: | ---: |"]
    table += [f"| {d} | {n} | {l} | {c} | {round(c / 3.3)} |" for d, n, l, c in sorted(rows, key=lambda r: int(r[0][1:]))]
    (out / "INDICE.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    for d, n, l, c in rows:
        print(f"{d}  {n}: {l} linhas, ~{round(c / 3.3)} tokens")
    for name in skipped:
        print(f"AVISO  {name}: formato não textual, não numerado (mova para 00-insumos/originais/ e gere o texto citável pela etapa de entrada)")
    return 0


# ---------------------------------------------------------------- citar

def _load_numbered(root: Path) -> dict[tuple[int, int], str]:
    lines: dict[tuple[int, int], str] = {}
    folder = root / "00-insumos" / "numerados"
    if folder.is_dir():
        for f in folder.glob("D*-*.md"):
            for m in re.finditer(r"^D(\d+):L(\d+) \| (.*)$", read(f), re.M):
                lines[(int(m.group(1)), int(m.group(2)))] = m.group(3)
    return lines


def _expand(ref: str) -> list[tuple[int, int]]:
    out = []
    for m in REF_RE.finditer(ref):
        doc, a = int(m.group(1)), int(m.group(2))
        b = int(m.group(3)) if m.group(3) else a
        out += [(doc, n) for n in range(a, b + 1)]
    return out


def _evidence_rows(root: Path) -> list[tuple[str, str]]:
    path = root / "evidencias.md"
    if not path.exists():
        return []
    return [(m.group(1), m.group(0)) for m in re.finditer(r"^\|\s*(E\d{3})\s*\|.*$", read(path), re.M)]


def _docs_nao_validados(root: Path) -> dict[int, str]:
    """Documentos numerados (Dn) que são conversão de original e não foram validados por uma pessoa."""
    idx = root / "00-insumos" / "numerados" / "indice.json"
    if not idx.is_file():
        return {}
    index = json.loads(read(idx))
    return {int(index[d["arquivo"]][1:]): d["arquivo"] for d in insumos(root)["docs"]
            if d["origens"] and not d["validacao"].lower().startswith("validad") and d["arquivo"] in index}


def citar(root: Path, args: list[str]) -> int:
    numbered = _load_numbered(root)
    if not numbered:
        print("Insumos não numerados. Execute: iniciativa.py numerar <dir>", file=sys.stderr)
        return 1
    fmt = lambda k: f"D{k[0]}:L{k[1]:04d} | {numbered.get(k, '*** LINHA INEXISTENTE ***')}"
    if args == ["--evidencias"]:
        nao_validados = _docs_nao_validados(root)
        for eid, row in _evidence_rows(root):
            print(row)
            chaves = _expand(row)
            for key in chaves:
                print("    " + fmt(key))
            docs = sorted({k[0] for k in chaves} & set(nao_validados))
            if docs:
                print("    [conversão não validada: " + ", ".join(f"D{d} ({nao_validados[d]})" for d in docs) + "]")
        return 0
    if args == ["--nao-citadas"]:
        cited = {k for _, row in _evidence_rows(root) for k in _expand(row)}
        rest = sorted(set(numbered) - cited)
        print(f"{len(rest)} de {len(numbered)} linhas não citadas por nenhuma evidência")
        for key in rest:
            print(fmt(key))
        return 0
    if not args:
        print(__doc__)
        return 2
    for key in _expand(" ".join(args)):
        print(fmt(key))
    return 0


# ---------------------------------------------------------------- leitura dos artefatos

def feature_frames(root: Path) -> list[dict]:
    path = root / "04-feature-frames.md"
    if not path.exists():
        return []
    text = read(path)
    frames = []
    heads = list(re.finditer(r"^### (FF-\d+) — (.+)$", text, re.M))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        nxt = re.search(r"^## ", text[h.end():end], re.M)
        block = text[h.end():h.end() + nxt.start()] if nxt else text[h.end():end]
        field = lambda name: (re.search(rf"^\|\s*\*\*{re.escape(name)}[^|]*\*\*\s*\|\s*(.*?)\s*\|\s*$", block, re.M) or [None, ""])[1]
        oos = re.search(r"\*\*Out of Scope[^\n]*\n\n((?:- .+\n?)+)", block)
        frames.append({
            "id": h.group(1), "nome": h.group(2).strip(),
            "solucao": field("Solução"), "kr": field("Key Result relacionado"),
            "estagio": field("Estágio da jornada"), "mvp": field("MVP").lower().startswith("sim"),
            "tipo": field("Tipo de entrega"),
            "oos": [l[2:].strip() for l in oos.group(1).splitlines()] if oos else [],
        })
    return frames


def strategy(root: Path) -> dict:
    path = root / "02-estrategia.md"
    if not path.exists():
        return {"proposito": "", "visao": "", "krs": {}}
    text = read(path)
    clean_refs = lambda s: re.sub(r"\s*\((?:[A-Z]+\d+(?:,\s*)?)+\)", "", s).strip()
    prop = re.search(r"\*\*Por quê \(Propósito\):\*\*\s*(.+)", text)
    vis = re.search(r"^## Declaração de Visão de Produto\s*\n+> (.+)$", text, re.M)
    krs = {m.group(1): m.group(2).strip() for m in re.finditer(r"^\|\s*(KR\d+)\s*—\s*([^|]+)\|", text, re.M)}
    return {
        "proposito": clean_refs(prop.group(1)) if prop else "",
        "visao": vis.group(1).replace("**", "").strip() if vis else "",
        "krs": krs,
    }


# ---------------------------------------------------------------- montar

def _fill(text: str, name: str, content: str, style: str) -> tuple[str, int]:
    if style == "html":
        pat = re.compile(rf"(<!-- montar:{name} -->\n)(.*?)(<!-- /montar:{name} -->)", re.S)
    else:
        pat = re.compile(rf"(# >>> montar:{name}\n)(.*?)(# <<< montar:{name})", re.S)
    return pat.subn(lambda m: m.group(1) + content.rstrip("\n") + "\n" + m.group(3), text)


def montar_texto(root: Path) -> tuple[str, str, list[str]]:
    """Devolve (texto atual, texto montado, avisos) de 06-handoff.md."""
    path = root / "06-handoff.md"
    text = read(path)
    frames = {f["id"]: f for f in feature_frames(root)}
    strat = strategy(root)
    notes: list[str] = []
    out = text
    heads = list(re.finditer(r"^### ISSUE (FF-\d+) — .+$", text, re.M))
    pieces, cursor = [], 0
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        nxt = re.search(r"^## ", text[h.end():end], re.M)
        stop = h.end() + nxt.start() if nxt else end
        block = text[h.start():stop]
        ff = frames.get(h.group(1))
        if not ff:
            notes.append(f"ERRO  issue {h.group(1)}: Feature Frame inexistente em 04-feature-frames.md")
        else:
            kr_ids = re.findall(r"KR\d+", ff["kr"])
            kr_txt = ", ".join(f"{k} ({strat['krs'][k]})" if k in strat["krs"] else k for k in kr_ids) or "nenhum Key Result informado"
            fills = {
                "por-que": f"**Por quê:** {strat['proposito']} Contribui para {kr_txt}.",
                "escopo": f"**Escopo:** {ff['solucao']}",
                "out-of-scope": "**Out of Scope** (transcrito do Feature Frame):\n\n" + "\n".join(f"- {l}" for l in ff["oos"]),
            }
            for name, content in fills.items():
                block, n = _fill(block, name, content, "html")
                if n == 0:
                    notes.append(f"ERRO  issue {h.group(1)}: marcador montar:{name} ausente")
        pieces.append(text[cursor:h.start()] + block)
        cursor = stop
    out = "".join(pieces) + text[cursor:]
    mvp = [f for f in frames.values() if f["mvp"]]
    limites = "\n".join(f"{f['id']} — {f['nome']}:\n" + "\n".join(f"- {l}" for l in f["oos"]) for f in mvp)
    produto = f"Por quê: {strat['proposito']}\nVisão: {strat['visao']}"
    for name, content in (("contexto-produto", produto), ("limites", limites)):
        out, n = _fill(out, name, content, "hash")
        if n == 0:
            notes.append(f"ERRO  System Prompt: marcador montar:{name} ausente")
    return text, out, notes


def montar(root: Path, check: bool) -> int:
    if not (root / "06-handoff.md").exists():
        print("06-handoff.md não encontrado.", file=sys.stderr)
        return 1
    old, new, notes = montar_texto(root)
    for n in notes:
        print(n)
    if check:
        if old != new:
            print("ERRO  06-handoff.md: blocos derivados desatualizados (execute: iniciativa.py montar)")
        return 1 if (old != new or notes) else 0
    if old != new:
        (root / "06-handoff.md").write_text(new, encoding="utf-8")
        print("montado  06-handoff.md")
    else:
        print("ok  06-handoff.md já está montado")
    return 1 if notes else 0


# ---------------------------------------------------------------- verificar

def _num(s: str) -> float | None:
    m = re.search(r"-?\d+(?:[.,]\d+)?", s)
    return float(m.group(0).replace(",", ".")) if m else None


def _section(text: str, title: str) -> str:
    m = re.search(rf"^## {re.escape(title)}.*?$", text, re.M)
    if not m:
        return ""
    nxt = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end():m.end() + nxt.start()] if nxt else text[m.end():]


def verificar(root: Path, parado_dias: int = PARADO_DIAS) -> int:
    err: list[str] = []
    warn: list[str] = []
    lacunas: list[str] = []
    done: list[str] = []
    exists = lambda n: (root / n).exists()

    artefatos = sorted(p for p in root.glob("*.md") if re.match(r"\d\d", p.name) or p.name in ("contexto.md", "evidencias.md"))
    artefatos += sorted((root / "produto").rglob("*.md")) if (root / "produto").is_dir() else []
    artefatos += sorted((root / "design").rglob("*.md")) if (root / "design").is_dir() else []
    artefatos += sorted((root / "ajustes").glob("AJ-*.md")) if (root / "ajustes").is_dir() else []
    artefatos += [root / "arbitragens.md"] if (root / "arbitragens.md").is_file() else []
    rel = lambda p: str(p.relative_to(root))
    for p in artefatos:
        hits = sorted(set(PLACEHOLDERS.findall(read(p))))
        if hits:
            err.append(f"{rel(p)}: campos do modelo não preenchidos: {', '.join(hits[:6])}")
    done.append(f"campos de modelo em {len(artefatos)} artefatos")

    # evidências
    evid_ids = {e for e, _ in _evidence_rows(root)}
    numbered = _load_numbered(root)
    if exists("evidencias.md"):
        for eid, row in _evidence_rows(root):
            keys = _expand(row)
            if not keys:
                err.append(f"evidencias.md: {eid} sem referência de origem (D<n>:L<n>)")
            elif numbered:
                missing = [f"D{d}:L{l:04d}" for d, l in keys if (d, l) not in numbered]
                if missing:
                    err.append(f"evidencias.md: {eid} cita linha inexistente: {', '.join(missing[:3])}")
        if not numbered and not exists("origem.json"):
            warn.append("insumos não numerados: referências D:L não puderam ser conferidas")
        for p in artefatos:
            if p.name == "evidencias.md":
                continue
            unknown = sorted(set(EVID_RE.findall(read(p))) - evid_ids)
            if unknown:
                err.append(f"{rel(p)}: cita evidência inexistente: {', '.join(unknown[:6])}")
        done.append(f"{len(evid_ids)} evidências e suas referências")
    elif exists("01-discovery.md"):
        warn.append("evidencias.md ausente: a origem dos itens não pôde ser conferida")

    if exists("01-discovery.md"):
        for m in re.finditer(r"^\|\s*([CSP]\d+)\s*\|.*$", read(root / "01-discovery.md"), re.M):
            if not EVID_RE.search(m.group(0)) and "[inferência]" not in m.group(0):
                err.append(f"01-discovery.md: {m.group(1)} sem evidência citada nem marca [inferência]")
        done.append("origem dos itens da Matriz CSD e das dores")

    # feature frames
    frames = feature_frames(root)
    mvp = {f["id"] for f in frames if f["mvp"]}
    if exists("04-feature-frames.md"):
        text04 = read(root / "04-feature-frames.md")
        for f in frames:
            if not f["oos"]:
                err.append(f"04-feature-frames.md: {f['id']} sem Out of Scope")
            if not re.search(r"J\d+", f["estagio"]):
                err.append(f"04-feature-frames.md: {f['id']} sem estágio da jornada")
            if not re.search(r"KR\d+", f["kr"]):
                err.append(f"04-feature-frames.md: {f['id']} sem Key Result relacionado")
        viab = _section(text04, "Checagem de viabilidade técnica")
        checked = set(re.findall(r"^\|\s*(FF-\d+)\s*\|", viab, re.M))
        for fid in sorted({f["id"] for f in frames} - checked):
            err.append(f"04-feature-frames.md: {fid} sem checagem de viabilidade técnica")
        for m in re.finditer(r"^\|\s*(FF-\d+)\s*\|.*Inviável.*$", viab, re.M):
            if m.group(1) in mvp:
                err.append(f"04-feature-frames.md: {m.group(1)} está no MVP com parecer Inviável")
        prio = _section(text04, "Matriz de priorização")
        header = next((l for l in prio.splitlines() if l.startswith("|") and "Índice" in l), None)
        if header:
            cols = [c.strip() for c in header.strip("|").split("|")]
            ix = {n: cols.index(n) for n in ("Valor", "Confiança", "Esforço", "Índice") if n in cols}
            weight = {"alta": 1.0, "média": 0.7, "media": 0.7, "baixa": 0.4}
            for line in prio.splitlines():
                cells = [c.strip() for c in line.strip("|").split("|")]
                fid = next((c for c in cells if re.fullmatch(r"FF-\d+", c)), None)
                if not fid or len(ix) < 4 or len(cells) < len(cols):
                    continue
                v, e, shown = _num(cells[ix["Valor"]]), _num(cells[ix["Esforço"]]), _num(cells[ix["Índice"]])
                w = weight.get(cells[ix["Confiança"]].lower())
                if None in (v, e, shown, w) or not e:
                    warn.append(f"04-feature-frames.md: índice de {fid} não pôde ser recalculado")
                elif abs(v * w / e - shown) > 0.006:
                    err.append(f"04-feature-frames.md: índice de {fid} é {shown:.2f}; o cálculo dá {v * w / e:.2f}")
        done.append(f"{len(frames)} Feature Frames: campos, viabilidade e índice")

    # prototipação
    if exists("05-prototipacao.md") and frames:
        for m in re.finditer(r"^### (T-\d+).*?\n(.*?)(?=^### |^## |\Z)", read(root / "05-prototipacao.md"), re.M | re.S):
            ffs = set(re.findall(r"FF-\d+", (re.search(r"^\|\s*\*\*Feature Frame\*\*\s*\|(.*)$", m.group(2), re.M) or [None, ""])[1]))
            if not ffs:
                err.append(f"05-prototipacao.md: {m.group(1)} sem Feature Frame vinculado")
            for fid in sorted(ffs - mvp):
                err.append(f"05-prototipacao.md: {m.group(1)} vinculada a {fid}, que não está no MVP")
        done.append("vínculo de cada tela com Feature Frame do MVP")

    # handoff
    if exists("06-handoff.md"):
        text06 = read(root / "06-handoff.md")
        issues = {}
        heads = list(re.finditer(r"^### ISSUE (FF-\d+) — .+$", text06, re.M))
        for i, h in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text06)
            issues[h.group(1)] = text06[h.end():end]
        for fid in sorted(mvp - set(issues)):
            err.append(f"06-handoff.md: Feature Frame {fid} do MVP sem issue")
        for fid in sorted(set(issues) - mvp):
            err.append(f"06-handoff.md: issue {fid} não corresponde a Feature Frame do MVP")
        for fid, body in issues.items():
            n = len(re.findall(r"^\s*Cenário:", body.split("\n## ")[0], re.M))
            if n < 3:
                err.append(f"06-handoff.md: issue {fid} tem {n} cenário(s); o mínimo é 3")
        _, _, notes = montar_texto(root)
        old, new, _ = montar_texto(root)
        err += [n[6:] for n in notes if n.startswith("ERRO")]
        if old != new:
            err.append("06-handoff.md: blocos derivados desatualizados (execute: iniciativa.py montar)")
        plano = _section(text06, "Plano de Instrumentação")
        for kr in sorted(strategy(root)["krs"]):
            if not re.search(rf"\b{kr}\b", plano):
                err.append(f"06-handoff.md: {kr} sem evento ou medida no Plano de Instrumentação")
        done.append(f"{len(issues)} issues: cobertura do MVP, cenários, blocos derivados e instrumentação")

    verificar_insumos(root, err, warn, done)
    verificar_produtos(root, err, warn, done)
    verificar_documentos_produto(root, err, warn, done)
    verificar_documentos_design(root, err, warn, done)
    verificar_arbitragens(root, err, warn, done)
    verificar_ajustes(root, err, warn, done)
    verificar_portfolio(root, err, warn, done)
    verificar_andamento(root, warn, lacunas, done, parado_dias)

    if exists("contexto.md"):
        size = len(read(root / "contexto.md"))
        if size > 6000:
            warn.append(f"contexto.md com {size} caracteres: mova detalhes para os artefatos e mantenha apenas decisões e ponteiros")

    for w in warn:
        print(f"AVISO  {w}")
    for e in err:
        print(f"ERRO   {e}")
    for l in lacunas:
        print(f"LACUNA {l}")
    for d in done:
        print(f"ok     {d}")
    print(f"\n{len(err)} erro(s), {len(warn)} aviso(s), {len(lacunas)} lacuna(s) de dado")
    return 1 if err else 0


# ---------------------------------------------------------------- ajustes da trilha pocket

VAGO_RE = re.compile(r"\b(?:corretamente|rapidamente|é rápido|adequadamente|funciona bem)\b", re.I)
GENERICO_RE = re.compile(r"\b(?:outras? melhorias|futur[ao]s?|etc|demais)\b", re.I)


def _bullets(trecho: str) -> list[str]:
    out = []
    for l in trecho.splitlines():
        if l.startswith("- "):
            out.append(re.sub(r"\s+", " ", l[2:].strip()))
        elif out and l.strip() and not l.startswith(("**", "```", "#", "|")):
            out[-1] += " " + l.strip()
        elif out and (l.startswith(("**", "```", "#"))):
            break
    return out


def _linha_campo(secao: str, nome: str) -> str:
    m = re.search(rf"\*\*{re.escape(nome)}[^*]*:?\*\*:?\s*(.*)", secao)
    return m.group(1).strip() if m else ""


def verificar_ajustes(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    """Confere os documentos da trilha pocket (ajustes/AJ-NN-<slug>.md): as portas da autoverificação que um script pode checar."""
    pasta = root / "ajustes"
    docs = sorted(pasta.glob("AJ-*.md")) if pasta.is_dir() else []
    if not docs:
        return
    for p in docs:
        r, text = str(p.relative_to(root)), read(p)
        m = re.match(r"(AJ-\d+)-[a-z0-9-]+\.md$", p.name)
        if not m:
            err.append(f"{r}: nome fora do padrão AJ-NN-<slug>.md")
            continue
        cab = text.split("\n## ", 1)[0]
        if _campo(cab, "Identificador") != m.group(1):
            err.append(f"{r}: Identificador difere do nome do arquivo ({m.group(1)})")
        situacao = _campo(cab, "Situação").lower()
        if situacao.startswith("escalonado"):
            ins = root / "00-insumos" / f"{m.group(1)}-escalonado.md"
            if not ins.is_file():
                err.append(f"{r}: escalonado, mas falta 00-insumos/{ins.name} (execute: iniciativa.py escalonar)")
            else:
                g = re.search(r"\*\*Gatilho:\*\*\s*`([^`]+)`", read(ins))
                if not g or g.group(1) not in GATILHOS:
                    err.append(f"{ins.relative_to(root)}: gatilho ausente ou fora da lista ({', '.join(GATILHOS)})")
            if not (root / "00-insumos" / "originais" / "documentos" / f"{m.group(1)}-parcial.md").is_file():
                err.append(f"{r}: escalonado, mas falta a cópia imutável 00-insumos/originais/documentos/{m.group(1)}-parcial.md")
            continue
        aprovado = situacao.startswith("aprovado") or (not situacao and bool(re.search(r"\d{4}-\d{2}-\d{2}", _campo(cab, "Aprovador"))))

        tri = [l.strip("| ").split("|") for l in _linhas_de_dados(_section(text, "0. Triagem"))]
        if len(tri) != 7:
            err.append(f"{r}: triagem com {len(tri)} critério(s); o modelo tem 7")
        for c in tri:
            if len(c) < 2 or not c[1].strip().lower().startswith("sim"):
                err.append(f"{r}: triagem com resposta diferente de Sim ('{c[0].strip()[:50]}…'); o ajuste não é pocket")

        evid = [l.strip("| ").split("|") for l in _linhas_de_dados(_section(text, "1. Problema e evidência"))]
        if not any(len(c) >= 3 and c[1].strip() and c[2].strip() for c in evid):
            err.append(f"{r}: sem evidência com descrição e fonte no item 1")

        res = _section(text, "2. Resultado esperado")
        if not _campo(res, "Métrica"):
            err.append(f"{r}: item 2 sem Métrica")
        valor = _campo(res, "Valor atual")
        if not (re.search(r"\d", valor) or "[pendente de dados]" in valor):
            err.append(f"{r}: Valor atual sem número com fonte e sem [pendente de dados]")

        oos3 = _bullets(text.split("**Out of Scope (Limites Rígidos):**", 1)[1]) if "**Out of Scope (Limites Rígidos):**" in text else []
        oos5 = _bullets(text.split("**Out of Scope** (transcrito do item 3):", 1)[1]) if "**Out of Scope** (transcrito do item 3):" in text else []
        if not oos3 or any("[" in b or not b.lower().startswith("não") for b in oos3):
            err.append(f"{r}: Out of Scope do item 3 vazio, com marcador por preencher ou sem o formato 'Não …'")
        elif oos3 != oos5:
            err.append(f"{r}: Out of Scope do item 5 não é idêntico ao do item 3")
        for b in oos3:
            if GENERICO_RE.search(b):
                warn.append(f"{r}: Out of Scope genérico ('{b[:60]}'); enumere o caso de borda que fica fora")

        itf = _section(text, "4. Interface")
        estados = _linha_campo(itf, "Estados afetados")
        if not estados:
            err.append(f"{r}: Interface sem 'Estados afetados'")
        else:
            faltam = [n for n, pad in (("carregando", r"carregando|loading"), ("vazio", r"vazio|empty"), ("erro", r"erro|error|validação"), ("sucesso", r"sucesso|padrão|default")) if not re.search(pad, estados, re.I)]
            if faltam and not re.search(r"apenas|somente|não se aplica|sem impacto", estados, re.I):
                warn.append(f"{r}: 'Estados afetados' não menciona {', '.join(faltam)} nem declara que não se aplicam")
        if not _linha_campo(itf, "Microcopy"):
            err.append(f"{r}: Interface sem 'Microcopy'")

        hand = _section(text, "5. Handoff")
        cenarios = re.split(r"^\s*Cenário:", hand, flags=re.M)[1:]
        if len(cenarios) < 3:
            err.append(f"{r}: {len(cenarios)} cenário(s) BDD; o mínimo é 3")
        if not re.search(r"Não regressão", hand):
            err.append(f"{r}: sem cenário de não regressão")
        for c in cenarios:
            cid = re.match(r"\s*\[([^\]]+)\]", c)
            if not all(re.search(rf"^\s*{k}\b", c, re.M) for k in ("Dado", "Quando", "Então")):
                err.append(f"{r}: cenário {cid.group(1) if cid else '?'} sem Dado, Quando e Então")
            if VAGO_RE.search(c):
                warn.append(f"{r}: cenário {cid.group(1) if cid else '?'} com termo vago ('{VAGO_RE.search(c).group(0)}'); use resultado observável")

        ver = _section(text, "6. Verificação pós-entrega")
        for campo in ("O que conferir", "Onde", "Quando"):
            if not _campo(ver, campo):
                err.append(f"{r}: Verificação pós-entrega sem '{campo}'")

        auto = [l.strip("| ").split("|") for l in _linhas_de_dados(_section(text, "Autoverificação"))]
        reprov = [c[0].strip() for c in auto if len(c) < 2 or c[1].strip().lower() != "passa"]
        if len(auto) != 6:
            err.append(f"{r}: autoverificação com {len(auto)} item(ns); o modelo tem 6")
        elif aprovado and reprov:
            err.append(f"{r}: aprovado com autoverificação sem 'Passa' em: {'; '.join(x[:40] for x in reprov)}")
        elif any(len(c) >= 2 and c[1].strip().lower() == "falha" for c in auto):
            warn.append(f"{r}: autoverificação com item em Falha; não gere nem entregue a issue antes de corrigir")
    done.append(f"{len(docs)} ajuste(s) pocket: triagem, evidência, Out of Scope, interface, BDD, verificação e autoverificação")


GATILHOS = ("triagem-reprovada", "segunda-issue-ou-tela", "esforco-acima-de-5", "dado-pessoal", "integracao-ou-modelo-de-dados",
            "permissoes-ou-regra-condicional", "evidencia-maior-que-o-ajuste", "requisito-acrescentado", "conflito-out-of-scope")


def escalonar(root: Path, args: list[str]) -> int:
    """Promove um ajuste pocket interrompido a insumo da trilha expressa, sem copiar suposição como evidência."""
    def opcao(nome: str) -> str:
        return args[args.index(nome) + 1] if nome in args and args.index(nome) + 1 < len(args) else ""
    gatilho, por, motivo = opcao("--gatilho"), opcao("--por"), opcao("--motivo")
    alvo = args[0] if args and not args[0].startswith("--") else ""
    if not (alvo and gatilho and por and motivo):
        print("Uso: iniciativa.py escalonar <dir> <AJ-NN-slug.md> --gatilho <código> --por <nome> --motivo <texto>", file=sys.stderr)
        return 2
    if gatilho not in GATILHOS:
        print(f"Gatilho inválido. Use um de: {', '.join(GATILHOS)}", file=sys.stderr)
        return 2
    if not (root / "contexto.md").is_file():
        print("Iniciativa sem contexto.md: crie-a antes com iniciativa.py iniciar.", file=sys.stderr)
        return 1
    fonte = Path(alvo) if Path(alvo).is_file() else root / "ajustes" / alvo
    if not fonte.is_file():
        print(f"Ajuste não encontrado: {alvo}", file=sys.stderr)
        return 1
    m = re.match(r"(AJ-\d+)-[a-z0-9-]+\.md$", fonte.name)
    if not m:
        print("O arquivo deve se chamar AJ-NN-<slug>.md", file=sys.stderr)
        return 1
    aj = m.group(1)
    destino = root / "ajustes" / fonte.name
    if fonte.resolve() != destino.resolve():
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(read(fonte), encoding="utf-8")
    text = read(destino)
    cab = text.split("\n## ", 1)[0]
    if _campo(cab, "Situação").lower().startswith("escalonado"):
        print(f"{aj} já está escalonado.", file=sys.stderr)
        return 1
    copia = root / "00-insumos" / "originais" / "documentos" / f"{aj}-parcial.md"
    insumo = root / "00-insumos" / f"{aj}-escalonado.md"
    if copia.exists() or insumo.exists():
        print(f"{aj}: já existe cópia ou insumo escalonado; nada foi alterado.", file=sys.stderr)
        return 1
    hoje = date.today().isoformat()
    titulo = (re.match(r"# Ajuste Pocket:\s*(.+)", text) or [None, aj])[1].strip()

    copia.parent.mkdir(parents=True, exist_ok=True)
    copia.write_text(text, encoding="utf-8")

    evid = _section(text, "1. Problema e evidência")
    suposicao = [l for l in evid.splitlines() if l.startswith("- **O que é suposição:**")]
    fatos = "\n".join(l for l in evid.splitlines() if l not in suposicao).strip()
    feature = _section(text, "3. Feature Frame").split("**Out of Scope (Limites Rígidos):**")[0].strip()
    limites = "\n".join(f"- {b}" for b in _bullets(text.split("**Out of Scope (Limites Rígidos):**", 1)[1])) if "**Out of Scope (Limites Rígidos):**" in text else ""
    hipotese = "\n\n".join(x for x in ["\n".join(suposicao), _section(text, "2. Resultado esperado").strip(), feature, _section(text, "4. Interface").strip()] if x)
    insumo.write_text(f"""# {aj} escalonado de pocket: {titulo}

> **Origem:** `originais/documentos/{aj}-parcial.md` · **Tipo:** Documento pocket escalonado · **Método:** iniciativa.py escalonar · **Validação:** Pendente

**Gatilho:** `{gatilho}` · **Escalonado em:** {hoje} · **Decidido por:** {por} · **Iniciativa destino:** {root.name} · **Trilha destino:** expressa

**Limites desta conversão:** as seções do ajuste foram apenas reagrupadas, sem reescrita. O que está em "Hipótese e solução tentada" e em "Limites" não é evidência: o Módulo 1 confirma cada item antes de usá-lo.

---

## Motivo da interrupção

- Gatilho: `{gatilho}`.
- Motivo: {motivo}

## Fatos e evidências observadas

{fatos}

## Hipótese e solução tentada

{hipotese}

## Limites e restrições identificadas (Out of Scope tentado)

{limites or "- Nenhum limite registrado."}
""", encoding="utf-8")

    novo = re.sub(r"^(\| \*\*Situação\*\* \|).*$", r"\1 Escalonado para a trilha expressa |", text, count=1, flags=re.M)
    if novo == text:
        novo = text.replace("\n## 0. Triagem", f"\n| **Situação** | Escalonado para a trilha expressa |\n\n## 0. Triagem", 1) if "| **Aprovador**" not in text else re.sub(r"^(\| \*\*Aprovador\*\*.*)$", r"\1\n| **Situação** | Escalonado para a trilha expressa |", text, count=1, flags=re.M)
    destino.write_text(novo, encoding="utf-8")

    ap = root / "aprovacoes.md"
    if ap.is_file():
        t = read(ap)
        linha = f"| {hoje} | {destino.relative_to(root)} | Escalonado de pocket para a trilha expressa (gatilho: {gatilho}); decidido por {por} | {motivo} |"
        sec = re.search(r"^## Alterações em artefatos já aprovados.*?$", t, re.M)
        if sec:
            resto = t[sec.end():]
            vazia = re.search(r"^\| \| \| \| \|\s*$", resto, re.M)
            t = t[:sec.end()] + (resto[:vazia.start()] + linha + resto[vazia.end():] if vazia else resto.rstrip("\n") + "\n" + linha + "\n")
        else:
            t = t.rstrip("\n") + "\n\n## Alterações em artefatos já aprovados\n\n| Data | Artefato | O que mudou | Motivo |\n| :--- | :--- | :--- | :--- |\n" + linha + "\n"
        ap.write_text(t, encoding="utf-8")

    cx = read(root / "contexto.md")
    cx2 = re.sub(r"^(\| \*\*Trilha\*\* \|).*$", rf"\1 Expressa (escalonado de {aj}) |", cx, count=1, flags=re.M)
    cx2 = re.sub(r"^(\| \*\*Última atualização\*\* \|).*$", rf"\1 {hoje} |", cx2, count=1, flags=re.M)
    (root / "contexto.md").write_text(cx2, encoding="utf-8")

    print(f"escalonado  {aj} -> trilha expressa (gatilho: {gatilho}; decidido por {por})")
    print(f"  cópia imutável  {copia.relative_to(root)}")
    print(f"  insumo citável  {insumo.relative_to(root)}")
    print("Próximo: iniciativa.py inventariar e numerar; depois, Módulo 1 (nenhuma issue sai do documento escalonado).")
    return 0


# ---------------------------------------------------------------- andamento e lacunas de dado

LACUNA_RE = re.compile(r"\[(pendente de dados|não validada|a validar com o time técnico)\]")
MODULOS_ARQ = [("1", "01-discovery.md"), ("2", "02-estrategia.md"), ("2B", "02b-validacao-hipoteses.md"),
               ("3", "03-modelagem.md"), ("3B", "03b-arvore-oportunidades.md"), ("4", "04-feature-frames.md"),
               ("5", "05-prototipacao.md"), ("5B", "05b-teste-usabilidade.md"), ("6", "06-handoff.md"),
               ("7", "07-diagnostico-comportamental.md"), ("8", "08-experimentos.md")]
SEQUENCIA = ["1", "2", "3", "4", "5", "6"]


def _ultima_alteracao(root: Path, rel: str) -> date:
    """Data do último commit que tocou o arquivo; sem Git, a data de modificação."""
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=root, capture_output=True, text=True, timeout=20)
        if r.returncode == 0 and r.stdout.strip():
            return date.fromisoformat(r.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        pass
    return date.fromtimestamp((root / rel).stat().st_mtime)


def _aprovacoes_registradas(root: Path) -> dict[str, tuple[date | None, str]]:
    """Módulo aprovado (com data) -> (data, pendências aceitas), lidos da tabela Aprovações."""
    arq = root / "aprovacoes.md"
    out: dict[str, tuple[date | None, str]] = {}
    if not arq.exists():
        return out
    for linha in _linhas_de_dados(_section(read(arq), "Aprovações")):
        c = [x.strip() for x in linha.strip("|").split("|")]
        m = re.match(r"(\d+B?)\b", c[0]) if c else None
        if not m:
            continue
        d = re.search(r"\d{4}-\d{2}-\d{2}", c[3]) if len(c) > 3 else None
        if d:  # sem data, a aprovação ainda não ocorreu
            out[m.group(1).upper()] = (date.fromisoformat(d.group()), c[6] if len(c) > 6 else "")
    return out


def verificar_andamento(root: Path, warn: list[str], lacunas: list[str], done: list[str], parado_dias: int) -> None:
    """Aponta módulo parado e dado ausente. O processo é assíncrono: nada aqui bloqueia, só informa."""
    aprov = _aprovacoes_registradas(root)
    hoje = date.today()
    presentes = {mid: nome for mid, nome in MODULOS_ARQ if (root / nome).is_file()}
    if not presentes:
        return

    for mid, nome in presentes.items():
        achados: dict[str, list[int]] = {}
        for i, linha in enumerate(read(root / nome).splitlines(), 1):
            for marca in LACUNA_RE.findall(linha):
                achados.setdefault(marca, []).append(i)
        if achados:
            total = sum(len(v) for v in achados.values())
            detalhe = ", ".join(f"[{k}] ×{len(v)}" for k, v in achados.items())
            linhas = sorted({n for v in achados.values() for n in v})
            lacunas.append(f"{nome}: {total} pendência(s) de dado ({detalhe}; linha(s) {', '.join(map(str, linhas[:8]))}{'…' if len(linhas) > 8 else ''})")
            if mid in aprov and aprov[mid][1].strip(" —-") == "":
                warn.append(f"{nome}: aprovado com {total} pendência(s) de dado e sem registro em 'Pendências aceitas' de aprovacoes.md")

    ctx = root / "contexto.md"
    if ctx.exists():
        duvidas = [l for l in _linhas_de_dados(_section(read(ctx), "Dúvidas abertas")) if l.strip("| ").split("|")[0].strip()]
        if duvidas:
            lacunas.append(f"contexto.md: {len(duvidas)} dúvida(s) aberta(s)")

    for mid in SEQUENCIA:
        nome = presentes.get(mid)
        if nome and mid not in aprov:
            dias = (hoje - _ultima_alteracao(root, nome)).days
            if dias > parado_dias:
                warn.append(f"{nome}: sem aprovação registrada há {dias} dias (limite de aviso: {parado_dias}). Processo assíncrono: o aviso não bloqueia")
    if aprov:
        for ant, prox in zip(SEQUENCIA, SEQUENCIA[1:]):
            if ant in aprov and prox not in presentes and aprov[ant][0]:
                dias = (hoje - aprov[ant][0]).days
                if dias > parado_dias:
                    warn.append(f"Módulo {ant} aprovado em {aprov[ant][0].isoformat()} e o Módulo {prox} não foi iniciado ({dias} dias; limite de aviso: {parado_dias})")
                break
    done.append(f"andamento: aprovação pendente há mais de {parado_dias} dias e lacunas de dado por etapa (avisos, sem bloqueio)")


# ---------------------------------------------------------------- documentos de produto (frente de Produto)

def _hash8(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


def carimbar(root: Path, args: list[str]) -> int:
    """Grava no documento a linha `> **Base:**` com o hash de cada artefato de origem."""
    if not args:
        print("Uso: iniciativa.py carimbar <dir> <documento> [artefato-de-origem ...]", file=sys.stderr)
        return 2
    doc = root / args[0]
    if not doc.is_file():
        print(f"Documento não encontrado: {doc}", file=sys.stderr)
        return 1
    text = read(doc)
    atual = BASE_RE.search(text)
    fontes = args[1:] or (sorted({f for f, _ in FONTE_RE.findall(atual.group(1))}) if atual else [])
    if not fontes:
        print("Informe os artefatos de origem na primeira vez (ex.: 02-estrategia.md 04-feature-frames.md).", file=sys.stderr)
        return 2
    faltam = [f for f in fontes if not (root / f).is_file()]
    if faltam:
        print(f"Artefato de origem inexistente: {', '.join(faltam)}", file=sys.stderr)
        return 1
    linha = "> **Base:** " + ", ".join(f"{f}@{_hash8(root / f)}" for f in fontes)
    if atual:
        text = BASE_RE.sub(lambda _: linha, text, count=1)
    else:
        text = re.sub(r"^(# .+\n)", lambda m: m.group(1) + "\n" + linha + "\n", text, count=1, flags=re.M)
    doc.write_text(text, encoding="utf-8")
    print(f"carimbado  {args[0]}: {', '.join(fontes)}")
    return 0


def _palavras(text: str) -> int:
    """Palavras do corpo: exclui título, linha Base, seção Brief e linhas de tabela vazia."""
    text = BASE_RE.sub("", text)
    brief = _section(text, "Brief")
    if brief:
        text = text.replace(brief, "")
    text = re.sub(r"^#+ .*$|^\|[\s:|-]+\|$", "", text, flags=re.M)
    return len(re.findall(r"\w+", text))


def _linhas_de_dados(secao: str) -> list[str]:
    """Linhas de tabela que não são cabeçalho nem separador."""
    linhas = secao.splitlines()
    out = []
    for i, l in enumerate(linhas):
        if not l.startswith("|") or re.fullmatch(r"\|[\s:|-]+\|", l):
            continue
        if i + 1 < len(linhas) and re.fullmatch(r"\|[\s:|-]+\|", linhas[i + 1]):
            continue
        out.append(l)
    return out


def _campo(secao: str, nome: str) -> str:
    m = re.search(rf"\|\s*\*\*{re.escape(nome)}\*\*\s*\|\s*(.*?)\s*\|\s*$", secao, re.M)
    return m.group(1).strip() if m else ""


def verificar_documentos_produto(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    pasta = root / "produto"
    docs = sorted(pasta.rglob("*.md")) if pasta.is_dir() else []
    if not docs:
        return
    krs = set(strategy(root)["krs"])
    frames = feature_frames(root)
    ffs, mvp = {f["id"] for f in frames}, {f["id"] for f in frames if f["mvp"]}
    aprov = read(root / "aprovacoes.md") if (root / "aprovacoes.md").exists() else ""

    for p in docs:
        r, text = str(p.relative_to(root)), read(p)

        brief = _section(text, "Brief")
        for campo in ("Leitor", "Decisão ou ação pedida", "Extensão"):
            if not _campo(brief, campo):
                err.append(f"{r}: Brief sem '{campo}'")

        base = BASE_RE.search(text)
        fontes = FONTE_RE.findall(base.group(1)) if base else []
        if not fontes:
            err.append(f"{r}: sem carimbo de base (execute: iniciativa.py carimbar {root} {r} <artefatos de origem>)")
        for f, h in fontes:
            if not (root / f).is_file():
                err.append(f"{r}: artefato de base inexistente: {f}")
            elif _hash8(root / f) != h:
                warn.append(f"{r}: {f} mudou depois do carimbo; revise o documento e execute: iniciativa.py carimbar")

        if krs:
            for k in sorted(set(re.findall(r"\bKR\d+\b", text)) - krs):
                err.append(f"{r}: cita {k}, que não existe em 02-estrategia.md")
        if ffs:
            for f in sorted(set(re.findall(r"\bFF-\d+\b", text)) - ffs):
                err.append(f"{r}: cita {f}, que não existe em 04-feature-frames.md")

        nome = p.name
        if nome == "one-pager.md":
            for s in ("Problema", "Para quem", "Proposta", "Como saberemos que funcionou", "Riscos e o que ainda não sabemos", "Decisão pedida"):
                if not _section(text, s).strip():
                    err.append(f"{r}: seção '{s}' vazia ou ausente")
            n = _palavras(text)
            if n > 350:
                warn.append(f"{r}: {n} palavras fora do Brief; uma página tem cerca de 350")

        elif nome == "business-case.md":
            for s in ("Benefício", "Valor por alavanca", "Custo", "Retorno"):
                for linha in _linhas_de_dados(_section(text, s)):
                    if not FONTE_VALOR_RE.search(linha):
                        celula = linha.strip("| ").split("|")[0].strip()
                        err.append(f"{r}: '{celula}' em {s} sem evidência, arquivo de origem ou marca [pendente de dados]/[inferência]/[informado por …]")

        elif nome == "roadmap.md":
            for i, linha in enumerate(text.splitlines(), 1):
                if BASE_RE.match(linha):
                    continue
                if DATA_RE.search(linha) and "[data confirmada por" not in linha:
                    err.append(f"{r}: linha {i} traz data sem '[data confirmada por <nome>]'")
            agora: set[str] = set()
            for linha in _linhas_de_dados(_section(text, "Horizontes")):
                if re.match(r"\|\s*Agora\s*\|", linha):
                    agora |= set(re.findall(r"FF-\d+", linha))
            if mvp:
                for f in sorted(mvp - agora):
                    err.append(f"{r}: {f} está no MVP e não aparece em 'Agora'")
                for f in sorted(agora - mvp):
                    err.append(f"{r}: {f} está em 'Agora' e não está no MVP")

        elif nome == "resumo-executivo.md":
            resumo = _section(text, "Resumo")
            for marca in ("**Conclusão:**", "**Decisão pedida:**"):
                if marca not in resumo:
                    err.append(f"{r}: Resumo sem {marca}")
            n = len(re.findall(r"\w+", resumo))
            if n > 250:
                warn.append(f"{r}: Resumo com {n} palavras; o limite é 250")
            if not (EVID_RE.search(resumo) or re.search(r"\b(?:KR\d+|FF-\d+)\b", resumo)):
                warn.append(f"{r}: Resumo sem evidência, Key Result ou Feature Frame citado")

        elif p.parent.name == "decisoes":
            m = re.match(r"(DEC-\d+)-[a-z0-9-]+\.md$", nome)
            if not m:
                err.append(f"{r}: nome fora do padrão DEC-NN-<slug>.md")
                continue
            opcoes = [l for l in _linhas_de_dados(_section(text, "Opções")) if re.match(r"\|\s*[A-Z]\s*—", l)]
            if len(opcoes) < 2:
                err.append(f"{r}: {len(opcoes)} opção(ões); o mínimo é 2")
            decisao = _section(text, "Decisão")
            for campo in ("Escolha", "Decisor", "Critério"):
                if not _campo(decisao, campo):
                    err.append(f"{r}: Decisão sem '{campo}'")
            if not re.sub(r"\s", "", _section(text, "O que se perde")):
                err.append(f"{r}: 'O que se perde' vazio; o trade-off é obrigatório")
            rev = _section(text, "Reversibilidade")
            for campo in ("Reversível?", "Como saberemos que errou"):
                if not _campo(rev, campo):
                    err.append(f"{r}: Reversibilidade sem '{campo}'")
            if _campo(decisao, "Situação").lower().startswith("aprovada") and m.group(1) not in aprov:
                err.append(f"{r}: situação Aprovada, mas {m.group(1)} não consta em aprovacoes.md")

    done.append(f"{len(docs)} documentos de produto: brief, carimbo, referências e regras de cada tipo")


def verificar_documentos_design(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    """Confere as justificativas de decisão de interface (design/decisoes/DI-NN-<slug>.md)."""
    pasta = root / "design"
    docs = sorted(pasta.rglob("*.md")) if pasta.is_dir() else []
    if not docs:
        return
    krs = set(strategy(root)["krs"])
    ffs = {f["id"] for f in feature_frames(root)}
    aprov = read(root / "aprovacoes.md") if (root / "aprovacoes.md").exists() else ""

    for p in docs:
        r, text = str(p.relative_to(root)), read(p)
        m = re.match(r"(DI-\d+)-[a-z0-9-]+\.md$", p.name)
        if p.parent.name != "decisoes" or not m:
            err.append(f"{r}: fora do padrão design/decisoes/DI-NN-<slug>.md")
            continue

        brief = _section(text, "Brief")
        for campo in ("Leitor", "Decisão ou ação pedida", "Extensão"):
            if not _campo(brief, campo):
                err.append(f"{r}: Brief sem '{campo}'")

        base = BASE_RE.search(text)
        fontes = FONTE_RE.findall(base.group(1)) if base else []
        if not fontes:
            err.append(f"{r}: sem carimbo de base (execute: iniciativa.py carimbar {root} {r} <artefatos de origem>)")
        for f, h in fontes:
            if not (root / f).is_file():
                err.append(f"{r}: artefato de base inexistente: {f}")
            elif _hash8(root / f) != h:
                warn.append(f"{r}: {f} mudou depois do carimbo; revise o documento e execute: iniciativa.py carimbar")

        if krs:
            for k in sorted(set(re.findall(r"\bKR\d+\b", text)) - krs):
                err.append(f"{r}: cita {k}, que não existe em 02-estrategia.md")
        if ffs:
            for f in sorted(set(re.findall(r"\bFF-\d+\b", text)) - ffs):
                err.append(f"{r}: cita {f}, que não existe em 04-feature-frames.md")

        opcoes = [l for l in _linhas_de_dados(_section(text, "Opções")) if re.match(r"\|\s*[A-Z]\s*—", l)]
        if len(opcoes) < 2:
            err.append(f"{r}: {len(opcoes)} opção(ões); o mínimo é 2")
        decisao = _section(text, "Decisão")
        for campo in ("Escolha", "Decisor", "Critério"):
            if not _campo(decisao, campo):
                err.append(f"{r}: Decisão sem '{campo}'")
        for linha in _linhas_de_dados(_section(text, "Fundamento")):
            if not (EVID_RE.search(linha) or re.search(r"\.md\b|\[inferência\]|\[informado por", linha)):
                celula = linha.strip("| ").split("|")[0].strip()
                err.append(f"{r}: Fundamento '{celula}' sem evidência, arquivo de origem ou marca [inferência]")
        if not _linhas_de_dados(_section(text, "Efeito esperado")):
            err.append(f"{r}: 'Efeito esperado' vazio; ligue a decisão a um Key Result")
        if not re.sub(r"\s", "", _section(text, "O que se perde")):
            err.append(f"{r}: 'O que se perde' vazio; o trade-off é obrigatório")
        if not re.sub(r"\s", "", _section(text, "Como validar")):
            err.append(f"{r}: 'Como validar' vazio")
        if _campo(decisao, "Situação").lower().startswith("aprovada") and m.group(1) not in aprov:
            err.append(f"{r}: situação Aprovada, mas {m.group(1)} não consta em aprovacoes.md")

    done.append(f"{len(docs)} justificativas de interface: brief, carimbo, opções, fundamento e trade-off")


def _subsecao(bloco: str, titulo: str) -> str:
    m = re.search(rf"^### {re.escape(titulo)}.*?$", bloco, re.M)
    if not m:
        return ""
    nxt = re.search(r"^### ", bloco[m.end():], re.M)
    return bloco[m.end():m.end() + nxt.start()] if nxt else bloco[m.end():]


def verificar_arbitragens(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    """Confere arbitragens.md: posições, opções, critérios, recomendação e decisão humana registrada."""
    path = root / "arbitragens.md"
    if not path.is_file():
        return
    text = read(path)
    krs = set(strategy(root)["krs"])
    ffs = {f["id"] for f in feature_frames(root)}
    aprov = read(root / "aprovacoes.md") if (root / "aprovacoes.md").exists() else ""
    blocos = list(re.finditer(r"^## (ARB-\d+) — (.+)$", text, re.M))
    if not blocos:
        err.append("arbitragens.md: nenhuma seção '## ARB-NN — título'")
        return
    ids = [b.group(1) for b in blocos]
    for dup in sorted({i for i in ids if ids.count(i) > 1}):
        err.append(f"arbitragens.md: {dup} repetido")

    for i, b in enumerate(blocos):
        fim = blocos[i + 1].start() if i + 1 < len(blocos) else len(text)
        bloco, aid = text[b.start():fim], b.group(1)
        r = f"arbitragens.md {aid}"
        topo = bloco.split("\n### ", 1)[0]
        for campo in ("Item em disputa", "Personas", "Decisor"):
            if not _campo(topo, campo):
                err.append(f"{r}: sem '{campo}'")

        posicoes = _linhas_de_dados(_subsecao(bloco, "Posições"))
        if len(posicoes) < 2:
            err.append(f"{r}: {len(posicoes)} posição(ões); o mínimo é 2 (posição ausente entra como [posição não informada])")
        for linha in posicoes:
            if not (EVID_RE.search(linha) or re.search(r"\.md\b|\[inferência\]|\[posição não informada\]", linha)):
                celula = linha.strip("| ").split("|")[0].strip()
                err.append(f"{r}: posição de '{celula}' sem evidência, arquivo de origem ou marca [inferência]")

        opcoes = [l for l in _linhas_de_dados(_subsecao(bloco, "Opções")) if re.match(r"\|\s*[A-Z]\s*—", l)]
        if len(opcoes) < 2:
            err.append(f"{r}: {len(opcoes)} opção(ões); o mínimo é 2")
        if not re.sub(r"\s", "", _subsecao(bloco, "Critérios")):
            err.append(f"{r}: 'Critérios' vazio")
        if not re.sub(r"\s", "", _subsecao(bloco, "Recomendação")):
            err.append(f"{r}: 'Recomendação' vazia")

        if krs:
            for k in sorted(set(re.findall(r"\bKR\d+\b", bloco)) - krs):
                err.append(f"{r}: cita {k}, que não existe em 02-estrategia.md")
        if ffs:
            for f in sorted(set(re.findall(r"\bFF-\d+\b", bloco)) - ffs):
                err.append(f"{r}: cita {f}, que não existe em 04-feature-frames.md")

        decisao = _subsecao(bloco, "Decisão humana")
        escolha = _campo(decisao, "Decisão")
        if not escolha:
            err.append(f"{r}: 'Decisão humana' sem o campo Decisão (use Pendente enquanto uma pessoa não decidir)")
        elif not escolha.lower().startswith("pendente"):
            for campo in ("Pessoa", "Data"):
                if not _campo(decisao, campo):
                    err.append(f"{r}: decisão registrada sem '{campo}'")
            if aid not in aprov:
                err.append(f"{r}: decisão registrada, mas {aid} não consta em aprovacoes.md")

    done.append(f"{len(blocos)} arbitragens: posições, opções, critérios e decisão humana registrada")


# ---------------------------------------------------------------- entrada de insumos

TIPOS_ORIGINAL = {
    "Áudio": {".mp3", ".m4a", ".wav", ".ogg", ".aac", ".flac", ".wma"},
    "Vídeo": {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"},
    "Imagem": {".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic", ".bmp", ".svg", ".tif", ".tiff"},
    "Documento": {".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx", ".odt", ".odp", ".ods", ".rtf", ".key", ".pages"},
    "Exportação": {".json", ".csv", ".tsv", ".rtb", ".zip", ".html", ".jsx", ".tsx"},
    "Protótipo": {".fig", ".penpot", ".url", ".webloc"},
}
CAMPO_RE = lambda nome: re.compile(rf"\*\*{nome}:\*\*\s*([^·\n]+)")


def _tipo_original(path: Path) -> str:
    ext = path.suffix.lower()
    return next((t for t, exts in TIPOS_ORIGINAL.items() if ext in exts), "Outro")


def insumos(root: Path) -> dict:
    """Relaciona os originais de 00-insumos/originais/ com os textos citáveis derivados deles."""
    src = root / "00-insumos"
    orig_dir = src / "originais"
    originais = sorted(p for p in orig_dir.rglob("*") if p.is_file()) if orig_dir.is_dir() else []
    textos = sorted(p for p in src.iterdir() if p.is_file() and p.suffix.lower() in TEXT_EXT and p.name != "INVENTARIO.md") if src.is_dir() else []
    docs = []
    cobertos: set[str] = set()
    for t in textos:
        head = "\n".join(read(t).splitlines()[:12])
        campo = lambda n: (CAMPO_RE(n).search(head) or [None, ""])[1].strip() if CAMPO_RE(n).search(head) else ""
        origens = re.findall(r"`([^`]+)`", campo("Origem"))
        docs.append({"arquivo": t.name, "origens": origens, "tipo": campo("Tipo") or "Texto recebido",
                     "metodo": campo("Método"), "validacao": campo("Validação") or ("—" if not origens else "não informada")})
        cobertos.update(o.replace("originais/", "") for o in origens)
    pendentes = [p for p in originais if str(p.relative_to(orig_dir)) not in cobertos]
    return {"originais": originais, "docs": docs, "pendentes": pendentes, "dir": orig_dir}


def inventariar(root: Path) -> int:
    src = root / "00-insumos"
    if not src.is_dir():
        print(f"Pasta não encontrada: {src}", file=sys.stderr)
        return 1
    inv = insumos(root)
    L = ["# Inventário de insumos", "",
         "> Gerado por `iniciativa.py inventariar`. Não editar: os dados vêm do cabeçalho de cada insumo.", "",
         "## Textos citáveis", "",
         "| Insumo | Tipo | Origem | Método | Validação |", "| :--- | :--- | :--- | :--- | :--- |"]
    for d in inv["docs"]:
        L.append(f"| `{d['arquivo']}` | {d['tipo']} | {', '.join(f'`{o}`' for o in d['origens']) or '—'} | {d['metodo'] or '—'} | {d['validacao']} |")
    L += ["", "## Originais sem texto citável", ""]
    if inv["pendentes"]:
        L += ["| Original | Tipo | Guia |", "| :--- | :--- | :--- |"]
        guia = {"Áudio": "audio-video", "Vídeo": "audio-video", "Imagem": "wireframes, prototipos ou miro", "Documento": "documentos",
                "Exportação": "miro, prototipos ou documentos", "Protótipo": "prototipos"}
        L += [f"| `originais/{p.relative_to(inv['dir'])}` | {_tipo_original(p)} | {guia.get(_tipo_original(p), 'documentos')} |" for p in inv["pendentes"]]
    else:
        L.append("Nenhum.")
    (src / "INVENTARIO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(inv['docs'])} texto(s) citável(is), {len(inv['originais'])} original(is), {len(inv['pendentes'])} sem texto citável")
    for p in inv["pendentes"]:
        print(f"PENDENTE  originais/{p.relative_to(inv['dir'])} ({_tipo_original(p)})")
    for d in inv["docs"]:
        if d["origens"] and not d["validacao"].lower().startswith("validad"):
            print(f"A VALIDAR {d['arquivo']} ({d['tipo']}): {d['validacao']}")
    return 0


def verificar_insumos(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    if not (root / "00-insumos").is_dir():
        return
    inv = insumos(root)
    if not inv["originais"] and not any(d["origens"] for d in inv["docs"]):
        return
    for p in inv["pendentes"]:
        warn.append(f"00-insumos/originais/{p.relative_to(inv['dir'])}: original sem texto citável; seu conteúdo não entra nas evidências")
    nomes = {str(p.relative_to(inv["dir"])) for p in inv["originais"]}
    for d in inv["docs"]:
        for o in d["origens"]:
            if o.replace("originais/", "") not in nomes:
                err.append(f"00-insumos/{d['arquivo']}: cita o original '{o}', que não existe em originais/")
        if d["origens"] and not d["validacao"].lower().startswith("validad"):
            warn.append(f"00-insumos/{d['arquivo']} ({d['tipo']}): conversão não validada por uma pessoa; evidências derivadas devem sustentar apenas Suposições")
    done.append(f"insumos: {len(inv['originais'])} originais, {len(inv['docs'])} textos citáveis")


# ---------------------------------------------------------------- vários produtos

PROD_RE = re.compile(r"^## Produto: `([a-z0-9-]+)` — (.+)$", re.M)
ABERTO_RE = re.compile(r"`([a-z0-9-]+)`")


def partilha(root: Path) -> dict | None:
    """Lê partilha.md: produtos, ponto de separação, partilha de itens e donos dos estágios."""
    path = root / "partilha.md"
    if not path.exists():
        return None
    text = read(path)
    sep = re.search(r"\*\*Ponto de separação:\*\*\s*Módulo\s*(\d)", text)
    produtos = {}
    for line in _section(text, "Produtos").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        m = ABERTO_RE.fullmatch(cells[0]) if cells else None
        if m and len(cells) >= 3:
            produtos[m.group(1)] = {"nome": cells[1], "repo": cells[2].strip("`")}
    itens = {}
    for m in re.finditer(r"^\|\s*([PSD]\d+)\s*\|(.*)$", _section(text, "Partilha"), re.M):
        cells = [c.strip() for c in m.group(2).strip("|").split("|")]
        itens[m.group(1)] = {"produtos": ABERTO_RE.findall(cells[1]) if len(cells) > 1 else [],
                             "situacao": cells[2] if len(cells) > 2 else ""}
    estagios = {}
    for m in re.finditer(r"^\|\s*(J\d+)\s*\|(.*)$", _section(text, "Estágios da jornada"), re.M):
        cells = [c.strip() for c in m.group(2).strip("|").split("|")]
        estagios[m.group(1)] = {"dono": ABERTO_RE.findall(cells[0]) if cells else [],
                                "passagem": ABERTO_RE.findall(cells[1]) if len(cells) > 1 else []}
    return {"separacao": int(sep.group(1)) if sep else None, "produtos": produtos, "itens": itens, "estagios": estagios}


def _sha(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def _git(root: Path, *args: str) -> str:
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def estrategia_do_produto(text: str, slug: str, nome: str) -> str | None:
    """Converte a estratégia de vários produtos na estratégia de um produto, no formato padrão."""
    heads = list(PROD_RE.finditer(text))
    if not heads:
        return None
    comum = text[:heads[0].start()]
    comum = re.sub(r"^# .*$", f"# Módulo 2 — Estratégia: {nome}", comum, count=1, flags=re.M)
    for i, h in enumerate(heads):
        if h.group(1) != slug:
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        bloco = re.sub(r"^###(?!#)", "##", text[h.end():end].strip("\n"), flags=re.M)
        nota = (f"> Derivado da estratégia da imersão para o produto `{slug}`. As seções comuns vêm do tronco; "
                "as seções deste produto estão no formato padrão da esteira.\n")
        return f"{comum.rstrip()}\n\n{nota}\n{bloco}\n"
    return None


APROVACOES_VAZIO = """# Aprovações e Registro: {nome}

> Arquivo de registro. Recebe linhas novas; linhas existentes não são reescritas. As aprovações dos módulos herdados estão no repositório da imersão.

## Aprovações

| Módulo | Aprovador (papel) | Nome | Data | Verificação | Revisão independente | Pendências aceitas |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |

## Etapas opcionais

| Etapa | Executada | Decisão de quem | Motivo / risco aceito |
| :--- | :--- | :--- | :--- |

## Decisões de produto

| DEC | Decisão | Decisor | Data |
| :--- | :--- | :--- | :--- |

## Alterações em artefatos já aprovados

| Data | Artefato | O que mudou | Motivo |
| :--- | :--- | :--- | :--- |
"""


def _interface_url(repo: str, slug: str) -> str:
    m = re.match(r"https://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", repo)
    if m:
        return f"https://raw.githubusercontent.com/{m.group(1)}/{m.group(2)}/main/iniciativas/{slug}/interface.md"
    return f"{repo.rstrip('/')}/iniciativas/{slug}/interface.md" if repo and repo != "—" else ""


def derivar(tronco: Path, slug: str, destino: Path) -> int:
    from datetime import date
    mapa = partilha(tronco)
    if not mapa:
        print("partilha.md não encontrado no tronco.", file=sys.stderr)
        return 1
    if slug not in mapa["produtos"]:
        print(f"Produto '{slug}' não consta em partilha.md. Produtos: {', '.join(mapa['produtos']) or 'nenhum'}", file=sys.stderr)
        return 1
    sep = mapa["separacao"]
    if sep not in (3, 4):
        print("partilha.md: informe '**Ponto de separação:** Módulo 3' ou 'Módulo 4'.", file=sys.stderr)
        return 1
    herdar = ["evidencias.md", "01-discovery.md", "partilha.md"] + (["03-modelagem.md"] if sep == 4 else [])
    faltam = [f for f in herdar + ["02-estrategia.md"] if not (tronco / f).exists()]
    if faltam:
        print(f"Tronco incompleto para a separação no Módulo {sep}: falta {', '.join(faltam)}", file=sys.stderr)
        return 1
    if destino.exists() and any(destino.iterdir()):
        print(f"Destino já existe e não está vazio: {destino}", file=sys.stderr)
        return 1
    nome = mapa["produtos"][slug]["nome"]
    estr = estrategia_do_produto(read(tronco / "02-estrategia.md"), slug, nome)
    if estr is None:
        print(f"02-estrategia.md do tronco não tem a seção '## Produto: `{slug}` — ...'.", file=sys.stderr)
        return 1
    destino.mkdir(parents=True, exist_ok=True)
    for f in herdar:
        (destino / f).write_bytes((tronco / f).read_bytes())
    (destino / "02-estrategia.md").write_text(estr, encoding="utf-8")
    if (tronco / "contexto.md").exists():
        ctx = read(tronco / "contexto.md")
        ctx = re.sub(r"(\*\*Slug\*\* \| )`[^`]*`", rf"\1`{slug}`", ctx, count=1)
        (destino / "contexto.md").write_text(ctx, encoding="utf-8")
    (destino / "aprovacoes.md").write_text(APROVACOES_VAZIO.format(nome=nome), encoding="utf-8")
    herdados = herdar + ["02-estrategia.md"]
    origem = {
        "produto": slug, "nome": nome, "separacao": sep, "data": date.today().isoformat(),
        "tronco": {"repositorio": _git(tronco, "config", "--get", "remote.origin.url"),
                   "commit": _git(tronco, "rev-parse", "--short", "HEAD"), "iniciativa": tronco.resolve().name},
        "herdados": {f: _sha(destino / f) for f in herdados},
    }
    (destino / "origem.json").write_text(json.dumps(origem, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    viz = [{"produto": s, "interface": _interface_url(p["repo"], s)} for s, p in mapa["produtos"].items() if s != slug]
    (destino / "vizinhos.json").write_text(json.dumps(viz, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meus = sorted(k for k, v in mapa["itens"].items() if slug in v["produtos"])
    estagios = sorted(k for k, v in mapa["estagios"].items() if slug in v["dono"])
    print(f"derivado  {slug} -> {destino}")
    print(f"herdados  {', '.join(herdados)} (somente leitura; alterações são feitas no tronco)")
    print(f"itens     {', '.join(meus) or 'nenhum atribuído'}")
    if sep == 4:
        print(f"estágios  {', '.join(estagios) or 'nenhum atribuído'}")
    print(f"vizinhos  {', '.join(v['produto'] for v in viz) or 'nenhum'} (confira os caminhos em vizinhos.json)")
    print(f"próximo   Módulo {sep}")
    return 0


# ---------------------------------------------------------------- interface e vizinhança

def _ff_extra(root: Path) -> dict[str, dict]:
    """Campos do Feature Frame usados na interface: dor, situação, dependências."""
    path = root / "04-feature-frames.md"
    out: dict[str, dict] = {}
    if not path.exists():
        return out
    text = read(path)
    heads = list(re.finditer(r"^### (FF-\d+) — (.+)$", text, re.M))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
        block = text[h.end():end]
        field = lambda name: (re.search(rf"^\|\s*\*\*{re.escape(name)}[^|]*\*\*\s*\|\s*(.*?)\s*\|\s*$", block, re.M) or [None, ""])[1]
        out[h.group(1)] = {
            "dor": ", ".join(re.findall(r"\bP\d+\b", field("Dor atendida"))) or "—",
            "situacao": field("Situação"),
            "depende": re.findall(r"([a-z0-9-]+):(FF-\d+)", field("Depende de")),
            "fornece": re.findall(r"([a-z0-9-]+)(?::(FF-\d+))?", field("Fornece para").replace("`", "")) if field("Fornece para") not in ("", "—") else [],
        }
    return out


def interface_texto(root: Path) -> str:
    origem = json.loads(read(root / "origem.json")) if (root / "origem.json").exists() else {}
    slug = origem.get("produto", root.name)
    frames = feature_frames(root)
    extra = _ff_extra(root)
    t06 = read(root / "06-handoff.md") if (root / "06-handoff.md").exists() else ""
    t07 = read(root / "07-diagnostico-comportamental.md") if (root / "07-diagnostico-comportamental.md").exists() else ""
    issues = set(re.findall(r"^### ISSUE (FF-\d+)", t06, re.M))
    L = [f"# Interface do produto: `{slug}`", "",
         "> Gerado por `iniciativa.py publicar`. Não editar: altere os artefatos e gere de novo. "
         "É o único arquivo deste produto que os produtos vizinhos leem.", "",
         f"- **Tronco:** {origem.get('tronco', {}).get('iniciativa') or '—'}, versão {origem.get('tronco', {}).get('commit') or 'não registrada'}", "",
         "## Feature Frames", "",
         "| ID | Nome | MVP | Situação | Dor | Estágio | Depende de | Fornece para |", "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |"]
    for f in frames:
        e = extra.get(f["id"], {})
        sit = e.get("situacao") or ("Especificado" if f["id"] in issues else "Proposto")
        dep = ", ".join(f"{p}:{i}" for p, i in e.get("depende", [])) or "—"
        forn = ", ".join(f"{p}:{i}" if i else p for p, i in e.get("fornece", []) if p) or "—"
        L.append(f"| {f['id']} | {f['nome']} | {'Sim' if f['mvp'] else 'Não'} | {sit} | {e.get('dor', '—')} | "
                 f"{', '.join(re.findall(r'J[0-9]+', f['estagio'])) or '—'} | {dep} | {forn} |")
    L += ["", "## Out of Scope", "", "| Feature Frame | Limite |", "| :--- | :--- |"]
    L += [f"| {f['id']} | {l} |" for f in frames for l in f["oos"]]
    eventos = sorted(set(re.findall(r"`([a-z][a-z0-9]*(?:_[a-z0-9]+)+)`", _section(t06, "Plano de Instrumentação"))))
    L += ["", "## Eventos instrumentados", ""] + ([f"- `{e}`" for e in eventos] or ["Nenhum registrado."])
    apis = re.findall(r"^\|\s*(GET|POST|PUT|PATCH|DELETE)\s*\|\s*`([^`]+)`\s*\|\s*([^|]*)\|", t06, re.M)
    L += ["", "## Contratos de API", ""]
    L += (["| Método | Caminho | Descrição |", "| :--- | :--- | :--- |"] + [f"| {m} | `{p}` | {d.strip()} |" for m, p, d in apis]) if apis else ["Nenhum registrado."]
    m_dados = re.search(r"^### Estrutura de Dados\s*\n(.*?)(?=^#{2,3} |\Z)", t06, re.M | re.S)
    entidades = sorted(set(re.findall(r"^\|\s*([A-ZÀ-Ú][\wÀ-ú]+)\s*\|\s*`", m_dados.group(1) if m_dados else "", re.M)))
    L += ["", "## Entidades de dados", ""] + ([f"- {e}" for e in entidades] or ["Nenhuma registrada."])
    recl = re.findall(r"^\|\s*([SC]\d+)[^|]*\|\s*([^|]+)\|\s*([^|]+)\|", _section(t07, "Revisão da Matriz CSD"), re.M)
    L += ["", "## Itens do tronco reclassificados por este produto", ""]
    L += (["| Item | De | Para |", "| :--- | :--- | :--- |"] + [f"| {i} | {a.strip()} | {b.strip()} |" for i, a, b in recl]) if recl else ["Nenhum."]
    return "\n".join(L) + "\n"


def publicar(root: Path, check: bool) -> int:
    if not (root / "04-feature-frames.md").exists():
        print("04-feature-frames.md não encontrado: não há o que publicar.", file=sys.stderr)
        return 1
    new = interface_texto(root)
    path = root / "interface.md"
    old = read(path) if path.exists() else ""
    if check:
        if old != new:
            print("ERRO  interface.md desatualizado (execute: iniciativa.py publicar)")
        return 0 if old == new else 1
    if old != new:
        path.write_text(new, encoding="utf-8")
        print("publicado  interface.md")
    else:
        print("ok  interface.md já está atualizado")
    return 0


def _ler_interface(text: str) -> dict:
    ffs = {}
    for m in re.finditer(r"^\|\s*(FF-\d+)\s*\|(.*)$", _section(text, "Feature Frames"), re.M):
        c = [x.strip() for x in m.group(2).strip("|").split("|")]
        if len(c) >= 7:
            ffs[m.group(1)] = {"nome": c[0], "mvp": c[1] == "Sim", "situacao": c[2], "dor": re.findall(r"P\d+", c[3]),
                               "depende": re.findall(r"([a-z0-9-]+):(FF-\d+)", c[5])}
    return {
        "ffs": ffs,
        "eventos": set(re.findall(r"^- `([^`]+)`", _section(text, "Eventos instrumentados"), re.M)),
        "entidades": set(re.findall(r"^- (.+)$", _section(text, "Entidades de dados"), re.M)),
        "recl": re.findall(r"^\|\s*([SC]\d+)\s*\|\s*([^|]+)\|\s*([^|]+)\|", _section(text, "Itens do tronco reclassificados"), re.M),
        "tronco": (re.search(r"\*\*Tronco:\*\*\s*(.+)", text) or [None, ""])[1].strip(),
    }


def vizinhos(root: Path) -> int:
    import difflib
    import urllib.request
    cfg_path = root / "vizinhos.json"
    if not cfg_path.exists():
        print("vizinhos.json não encontrado: esta iniciativa não tem produtos vizinhos registrados.")
        return 0
    if publicar(root, False):
        return 1
    meu_slug = json.loads(read(root / "origem.json")).get("produto", root.name) if (root / "origem.json").exists() else root.name
    eu = _ler_interface(read(root / "interface.md"))
    cache = root / "vizinhos"
    cache.mkdir(exist_ok=True)
    err, warn = [], []
    for v in json.loads(read(cfg_path)):
        slug, src = v["produto"], v.get("interface", "")
        try:
            if src.startswith(("http://", "https://")):
                with urllib.request.urlopen(src, timeout=30) as resp:
                    novo = resp.read().decode("utf-8")
            else:
                p = Path(src) if Path(src).is_absolute() else (root / src)
                novo = read(p)
        except Exception as exc:  # leitura do vizinho é melhor esforço
            warn.append(f"{slug}: interface não acessível em '{src}' ({type(exc).__name__}); usando a última cópia, se houver")
            novo = None
        arq = cache / f"{slug}.md"
        antigo = read(arq) if arq.exists() else ""
        if novo is None:
            if not antigo:
                continue
            novo = antigo
        elif novo != antigo:
            diff = [l for l in difflib.unified_diff(antigo.splitlines(), novo.splitlines(), lineterm="", n=0)
                    if l[:1] in "+-" and l[:3] not in ("+++", "---")]
            if antigo:
                print(f"MUDOU  {slug}: {len(diff)} linha(s) desde a última leitura")
                for l in diff[:40]:
                    print(f"    {l}")
                if len(diff) > 40:
                    print(f"    ... mais {len(diff) - 40} linha(s); veja vizinhos/{slug}.md")
            else:
                print(f"NOVO   {slug}: primeira leitura da interface, gravada em vizinhos/{slug}.md")
            arq.write_text(novo, encoding="utf-8")
        else:
            print(f"igual  {slug}: sem mudanças desde a última leitura")
        ele = _ler_interface(novo)
        for fid, f in eu["ffs"].items():
            for prod, dep in f["depende"]:
                if prod != slug:
                    continue
                alvo = ele["ffs"].get(dep)
                if not alvo:
                    err.append(f"{fid} depende de {slug}:{dep}, que não existe na interface de {slug}")
                elif "remov" in alvo["situacao"].lower():
                    err.append(f"{fid} depende de {slug}:{dep}, marcado como removido")
                elif not alvo["mvp"]:
                    warn.append(f"{fid} depende de {slug}:{dep} ({alvo['nome']}), que está fora do MVP de {slug}")
        for fid, f in ele["ffs"].items():
            for prod, dep in f["depende"]:
                if prod == meu_slug and dep not in eu["ffs"]:
                    err.append(f"{slug}:{fid} depende de {meu_slug}:{dep}, que não existe neste produto")
        for fid, f in eu["ffs"].items():
            for oid, o in ele["ffs"].items():
                comuns = set(f["dor"]) & set(o["dor"])
                if comuns and f["mvp"] and o["mvp"]:
                    warn.append(f"sobreposição: {fid} e {slug}:{oid} atendem a mesma dor ({', '.join(sorted(comuns))})")
        norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
        for kind, a, b in (("evento", eu["eventos"], ele["eventos"]), ("entidade", eu["entidades"], ele["entidades"])):
            for x in sorted(a):
                for y in sorted(b):
                    if x != y and (norm(x) == norm(y) or difflib.SequenceMatcher(None, norm(x), norm(y)).ratio() >= 0.85):
                        warn.append(f"vocabulário: {kind} '{x}' aqui e '{y}' em {slug} parecem a mesma coisa com nomes diferentes")
        for item, de, para in ele["recl"]:
            warn.append(f"{slug} reclassificou {item} do tronco: {de.strip()} → {para.strip()}; confira se este produto depende desse item")
        if eu["tronco"] and ele["tronco"] and eu["tronco"] != ele["tronco"]:
            warn.append(f"versões diferentes do tronco: aqui '{eu['tronco']}', em {slug} '{ele['tronco']}'")
    for w in warn:
        print(f"AVISO  {w}")
    for e in err:
        print(f"ERRO   {e}")
    print(f"\n{len(err)} erro(s), {len(warn)} aviso(s)")
    return 1 if err else 0


def verificar_produtos(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    mapa = partilha(root)
    origem_path = root / "origem.json"
    if origem_path.exists():
        origem = json.loads(read(origem_path))
        for f, h in origem.get("herdados", {}).items():
            if not (root / f).exists():
                err.append(f"{f}: artefato herdado do tronco ausente")
            elif _sha(root / f) != h:
                err.append(f"{f}: artefato herdado foi alterado neste produto; mudanças devem ser feitas no tronco e derivadas de novo")
        slug = origem["produto"]
        if mapa and mapa["estagios"]:
            for f in feature_frames(root):
                for j in re.findall(r"J\d+", f["estagio"]):
                    dono = mapa["estagios"].get(j, {}).get("dono", [])
                    if dono and slug not in dono:
                        warn.append(f"04-feature-frames.md: {f['id']} atua no estágio {j}, que pertence a {', '.join(dono)}")
        if (root / "04-feature-frames.md").exists():
            if not (root / "interface.md").exists() or read(root / "interface.md") != interface_texto(root):
                err.append("interface.md ausente ou desatualizado (execute: iniciativa.py publicar)")
        done.append(f"instância do produto {slug}: artefatos herdados íntegros, estágios e interface")
    elif mapa:
        if mapa["separacao"] not in (3, 4):
            err.append("partilha.md: ponto de separação ausente (Módulo 3 ou Módulo 4)")
        if len(mapa["produtos"]) < 2:
            warn.append("partilha.md: menos de dois produtos; o mapa de partilha só é necessário com mais de um")
        if (root / "01-discovery.md").exists():
            itens01 = set(re.findall(r"^\|\s*([PS]\d+)\s*\|", read(root / "01-discovery.md"), re.M))
            for i in sorted(itens01 - set(mapa["itens"]), key=lambda s: (s[0], int(s[1:]))):
                err.append(f"partilha.md: {i} não foi atribuído a nenhum produto nem marcado como sem dono")
        for i, v in sorted(mapa["itens"].items()):
            for p in v["produtos"]:
                if p not in mapa["produtos"]:
                    err.append(f"partilha.md: {i} atribuído a produto inexistente '{p}'")
            if i.startswith("P") and not v["produtos"]:
                warn.append(f"partilha.md: a dor {i} está sem dono")
        if (root / "02-estrategia.md").exists():
            secoes = {m[0] for m in PROD_RE.findall(read(root / "02-estrategia.md"))}
            for p in sorted(set(mapa["produtos"]) - secoes):
                err.append(f"02-estrategia.md: falta a seção '## Produto: `{p}` — ...' com Visão e OKRs")
        if mapa["separacao"] == 4 and (root / "03-modelagem.md").exists():
            estagios03 = set(re.findall(r"^\|\s*(J\d+)\s*\|", read(root / "03-modelagem.md"), re.M))
            for j in sorted(estagios03 - {k for k, v in mapa["estagios"].items() if v["dono"]}):
                err.append(f"partilha.md: estágio {j} da jornada sem produto dono")
        done.append(f"mapa de partilha: {len(mapa['produtos'])} produtos, {len(mapa['itens'])} itens, {len(mapa['estagios'])} estágios")


# ---------------------------------------------------------------- PMStudio

PMSTUDIO_SCHEMA = "pmstudio-import/0.1"
PORTFOLIO_SECAO = "Portfólio (PMStudio)"
PORTFOLIO_CAMPOS = ("Categoria", "Fase", "Modelo de gestão", "Líderes", "Tipo de valor", "Alavancas", "Ambições")
PORTFOLIO_OBRIGATORIOS = ("Categoria", "Fase", "Modelo de gestão", "Tipo de valor")
DIRECOES = {"maior é melhor": "increase", "menor é melhor": "decrease", "faixa alvo": "range"}
UNIDADES = {"%": "percent", "moeda": "currency", "tempo": "time", "contagem": "count", "score": "score"}
PERIODICIDADES = {"mensal": "monthly", "quinzenal": "biweekly", "trimestral": "quarterly"}
TIPOS_ENTREGA = {"marco": "milestone", "melhoria": "improvement", "operacional": "operational"}
TIPOS_VALOR = {"monetário": "monetary", "monetario": "monetary", "habilitadora": "enabler", "a definir": "tbd"}
HORIZONTES = {"agora": "now", "próximo": "next", "proximo": "next", "depois": "later"}
VAZIO = {"", "—", "-", "–"}
REF_EVID_RE = re.compile(r"\(?\bE\d{3}\b\)?|\[[^\]]*\]")


def _lista(valor: str) -> list[str]:
    return [v.strip() for v in valor.split(";") if v.strip() and v.strip() not in VAZIO]


def portfolio(root: Path) -> dict | None:
    """Campos da seção Portfólio (PMStudio) de contexto.md; None se a seção não existir."""
    path = root / "contexto.md"
    if not path.exists():
        return None
    sec = _section(read(path), PORTFOLIO_SECAO)
    if not sec:
        return None
    out = {}
    for c in PORTFOLIO_CAMPOS:
        m = re.search(rf"^- \*\*{re.escape(c)}:\*\*[ \t]*(.*)$", sec, re.M)
        out[c] = m.group(1).strip() if m else ""
    return out


def okrs(root: Path) -> list[dict]:
    """Objetivos e Key Results de 02-estrategia.md, com todas as colunas da Matriz de OKRs."""
    path = root / "02-estrategia.md"
    if not path.exists():
        return []
    objetivos: list[dict] = []
    atual: dict | None = None
    cols: list[str] = []
    for linha in read(path).splitlines():
        m = re.match(r"^\*\*Objetivo:\*\*\s*(.*)$", linha)
        if m:
            atual = {"titulo": m.group(1).strip(), "krs": []}
            objetivos.append(atual)
            cols = []
            continue
        if linha.startswith("|") and "Key Result" in linha and "Meta" in linha:
            cols = [c.strip().lower() for c in linha.strip().strip("|").split("|")]
            continue
        m = re.match(r"^\|\s*(KR\d+)\s*—\s*", linha)
        if m and cols:
            if atual is None:
                atual = {"titulo": "", "krs": []}
                objetivos.append(atual)
            cells = [c.strip() for c in linha.strip().strip("|").split("|")]
            get = lambda nome: cells[cols.index(nome)] if nome in cols and cols.index(nome) < len(cells) else ""
            atual["krs"].append({
                "id": m.group(1), "descricao": re.sub(r"^KR\d+\s*—\s*", "", cells[0]).strip(),
                "tipologia": get("tipologia de medição"), "linha_base": get("linha de base"), "meta": get("meta"),
                "janela": get("janela"), "direcao": get("direção"), "unidade": get("unidade"),
                "periodicidade": get("periodicidade"), "alavanca": get("alavanca"),
            })
    return [o for o in objetivos if o["krs"]]


def _limpo(s: str) -> str:
    return REF_EVID_RE.sub("", s).strip()


def _numero(s: str) -> float | None:
    """Número em formato brasileiro (1.234,5), com sufixos mi e mil."""
    s = _limpo(s).replace("R$", "")
    m = re.search(r"-?\d[\d.]*(?:,\d+)?", s)
    if not m:
        return None
    txt = m.group(0)
    txt = txt.replace(".", "").replace(",", ".") if ("," in txt or re.search(r"\.\d{3}\b", txt)) else txt
    v = float(txt)
    resto = s[m.end():].strip().lower()
    if resto.startswith("mi"):
        v *= 1_000_000
    elif resto.startswith("mil"):
        v *= 1_000
    return v


def _kr_pmstudio(slug: str, k: dict, alavancas: list[str], err: list[str], warn: list[str]) -> dict:
    ref = f"{k['id']}"
    tip = k["tipologia"].lower()
    instr = tip.startswith("instrumenta")
    meta = _limpo(k["meta"])
    direcao_txt = k["direcao"].strip().lower()
    if direcao_txt in DIRECOES:
        direcao = DIRECOES[direcao_txt]
    elif direcao_txt not in VAZIO:
        err.append(f"02-estrategia.md: {ref} com Direção '{k['direcao']}'; use Maior é melhor, Menor é melhor ou Faixa alvo")
        direcao = None
    elif instr:
        direcao = None
    else:
        if tip.startswith("faixa"):
            direcao = "range"
        elif re.search(r"[≤<]", meta):
            direcao = "decrease"
        elif re.search(r"[≥>]", meta):
            direcao = "increase"
        else:
            base, alvo = _numero(k["linha_base"]), _numero(meta)
            direcao = "decrease" if base is not None and alvo is not None and alvo < base else "increase"
        warn.append(f"02-estrategia.md: {ref} sem Direção; inferida como {direcao} a partir da tipologia, da meta e da linha de base")

    alvo = minimo = maximo = None
    if not instr:
        if direcao == "range":
            nums = re.findall(r"-?\d[\d.]*(?:,\d+)?", meta)
            if len(nums) >= 2:
                minimo, maximo = _numero(nums[0]), _numero(nums[1])
            else:
                err.append(f"02-estrategia.md: {ref} é de faixa alvo e a Meta não traz 'mín a máx'")
        else:
            alvo = _numero(meta)
            if alvo is None:
                warn.append(f"02-estrategia.md: {ref} sem meta numérica; entra no PMStudio como 'Sem meta'")

    un_txt = k["unidade"].strip().lower()
    if un_txt in UNIDADES:
        unidade = UNIDADES[un_txt]
    elif un_txt not in VAZIO:
        err.append(f"02-estrategia.md: {ref} com Unidade '{k['unidade']}'; use %, moeda, tempo, contagem ou score")
        unidade = None
    else:
        unidade = "percent" if "%" in meta else None
        if not instr:
            warn.append(f"02-estrategia.md: {ref} sem Unidade" + ("; inferida como %" if unidade else ""))

    per_txt = k["periodicidade"].strip().lower()
    periodicidade = PERIODICIDADES.get(per_txt)
    if per_txt not in VAZIO and not periodicidade:
        err.append(f"02-estrategia.md: {ref} com Periodicidade '{k['periodicidade']}'; use Mensal, Quinzenal ou Trimestral")
    elif not periodicidade:
        warn.append(f"02-estrategia.md: {ref} sem Periodicidade; o PMStudio não calcula a dimensão Medição sem ela")

    alavanca = k["alavanca"].strip()
    if alavanca in VAZIO:
        alavanca = None
    elif alavanca not in alavancas:
        err.append(f"02-estrategia.md: {ref} aponta a alavanca '{alavanca}', que não está na seção Portfólio de contexto.md")

    return {
        "external_ref": f"discovery:{slug}#{k['id']}", "code": k["id"], "description": k["descricao"],
        "measurement_type": k["tipologia"], "baseline": _limpo(k["linha_base"]), "window": _limpo(k["janela"]),
        "direction": direcao, "unit": unidade, "target_value": alvo, "target_min": minimo, "target_max": maximo,
        "periodicity": periodicidade, "lever": alavanca,
    }


def _horizontes_roadmap(root: Path) -> dict[str, str]:
    path = root / "produto" / "roadmap.md"
    out: dict[str, str] = {}
    if not path.exists():
        return out
    for linha in _linhas_de_dados(_section(read(path), "Horizontes")):
        cells = [c.strip() for c in linha.strip().strip("|").split("|")]
        h = HORIZONTES.get(cells[0].lower()) if cells else None
        if h:
            for f in re.findall(r"FF-\d+", linha):
                out.setdefault(f, h)
    return out


def _valores_alavanca(root: Path, alavancas: list[str], err: list[str], warn: list[str]) -> list[dict]:
    path = root / "produto" / "business-case.md"
    if not path.exists():
        return []
    out = []
    for linha in _linhas_de_dados(_section(read(path), "Valor por alavanca")):
        cells = [c.strip() for c in linha.strip().strip("|").split("|")]
        if len(cells) < 4 or not cells[0]:
            continue
        nome, ano = cells[0], _numero(cells[1])
        if nome not in alavancas:
            err.append(f"produto/business-case.md: alavanca '{nome}' não está na seção Portfólio de contexto.md")
        if ano is None:
            err.append(f"produto/business-case.md: ano ausente na linha da alavanca '{nome}'")
            continue
        pot, meta = _numero(cells[2]), _numero(cells[3])
        if pot is None:
            warn.append(f"produto/business-case.md: potencial de '{nome}' em {int(ano)} pendente de dados")
        out.append({"lever": nome, "year": int(ano), "potential": pot, "target": meta, "captured": None})
    return out


def pmstudio_dados(root: Path) -> tuple[dict | None, list[str], list[str]]:
    """Monta o pacote de importação do PMStudio. Devolve (dados, erros, avisos)."""
    err: list[str] = []
    warn: list[str] = []
    slug = root.name
    port = portfolio(root)
    if port is None:
        return None, [f"contexto.md sem a seção '{PORTFOLIO_SECAO}' (modelo em templates/contexto.md)"], warn
    for c in PORTFOLIO_OBRIGATORIOS:
        if port[c] in VAZIO:
            err.append(f"contexto.md: '{c}' vazio na seção {PORTFOLIO_SECAO}")
    tv_txt = port["Tipo de valor"].strip().lower()
    tipo_valor = TIPOS_VALOR.get(tv_txt)
    if tv_txt not in VAZIO and not tipo_valor:
        err.append(f"contexto.md: Tipo de valor '{port['Tipo de valor']}'; use Monetário, Habilitadora ou A definir")
    alavancas, ambicoes = _lista(port["Alavancas"]), _lista(port["Ambições"])
    lideres = []
    for item in _lista(port["Líderes"]):
        papel, _, nome = item.partition("—")
        if not nome.strip():
            err.append(f"contexto.md: líder '{item}' fora do formato 'papel — nome'")
        else:
            lideres.append({"role": papel.strip(), "name": nome.strip()})
    if not (root / "02-estrategia.md").exists():
        err.append("02-estrategia.md ausente: o PMStudio precisa de objetivos e Key Results")
    elif "## Produto:" in read(root / "02-estrategia.md"):
        err.append("02-estrategia.md é de imersão com vários produtos: exporte a partir da instância de cada produto (iniciativa.py derivar)")

    ctx = read(root / "contexto.md")
    titulo = re.search(r"^# Contexto:\s*(.+)$", ctx, re.M)
    strat = strategy(root)
    objetivos = []
    for i, o in enumerate(okrs(root), 1):
        objetivos.append({
            "external_ref": f"discovery:{slug}#O{i}", "title": o["titulo"], "cycle_label": None, "lifecycle": "active",
            "key_results": [_kr_pmstudio(slug, k, alavancas, err, warn) for k in o["krs"]],
        })
    if not objetivos and (root / "02-estrategia.md").exists():
        err.append("02-estrategia.md sem Key Results na Matriz de OKRs")

    horizontes = _horizontes_roadmap(root)
    entregas = []
    for f in feature_frames(root):
        tipo_txt = f["tipo"].strip().lower()
        tipo = TIPOS_ENTREGA.get(tipo_txt)
        if tipo_txt in VAZIO:
            warn.append(f"04-feature-frames.md: {f['id']} sem Tipo de entrega; o PMStudio pedirá o tipo na importação")
        elif not tipo:
            err.append(f"04-feature-frames.md: {f['id']} com Tipo de entrega '{f['tipo']}'; use Marco, Melhoria ou Operacional")
        entregas.append({
            "external_ref": f"discovery:{slug}#{f['id']}", "code": f["id"], "title": f["nome"], "description": f["solucao"],
            "delivery_type": tipo, "status": "planned", "mvp": f["mvp"],
            "horizon": "now" if f["mvp"] else horizontes.get(f["id"], "later"),
            "key_results": re.findall(r"KR\d+", f["kr"]),
        })

    valores = _valores_alavanca(root, alavancas, err, warn)
    if tipo_valor == "monetary" and not valores:
        warn.append("Tipo de valor Monetário sem 'Valor por alavanca' em produto/business-case.md; o valor será cadastrado no PMStudio")
    if tipo_valor in ("enabler", "tbd") and valores:
        err.append("produto/business-case.md traz Valor por alavanca, mas o Tipo de valor não é Monetário")

    dados = {
        "schema": PMSTUDIO_SCHEMA,
        "source": {"tool": "discovery", "initiative": slug, "generated_on": date.today().isoformat()},
        "initiative": {
            "external_ref": f"discovery:{slug}", "name": titulo.group(1).strip() if titulo else slug,
            "description": strat["visao"], "category": port["Categoria"] or None, "stage": port["Fase"] or None,
            "governance_model": port["Modelo de gestão"] or None, "valuation_type": tipo_valor,
            "leaders": lideres, "levers": alavancas, "ambitions": ambicoes,
        },
        "objectives": objetivos,
        "deliveries": entregas,
        "lever_values": valores,
    }
    return dados, err, warn


def _csvs(dados: dict) -> dict[str, list[dict]]:
    ini = dados["initiative"]
    ref = ini["external_ref"]
    tabelas = {
        "initiatives.csv": [{**{k: v for k, v in ini.items() if k not in ("leaders", "levers", "ambitions")},
                             "leaders": "; ".join(f"{l['role']} — {l['name']}" for l in ini["leaders"]),
                             "levers": "; ".join(ini["levers"]), "ambitions": "; ".join(ini["ambitions"])}],
        "objectives.csv": [], "key_results.csv": [], "deliveries.csv": [], "lever_values.csv": [],
    }
    for o in dados["objectives"]:
        tabelas["objectives.csv"].append({"initiative_ref": ref, **{k: v for k, v in o.items() if k != "key_results"}})
        for k in o["key_results"]:
            tabelas["key_results.csv"].append({"objective_ref": o["external_ref"], **k})
    for d in dados["deliveries"]:
        tabelas["deliveries.csv"].append({"initiative_ref": ref, **d, "key_results": "; ".join(d["key_results"])})
    for v in dados["lever_values"]:
        tabelas["lever_values.csv"].append({"initiative_ref": ref, **v})
    return tabelas


def exportar_pmstudio(root: Path, args: list[str]) -> int:
    checar = "--checar" in args
    saida = root / "pmstudio"
    if "--saida" in args:
        i = args.index("--saida")
        if i + 1 >= len(args):
            print("Uso: iniciativa.py exportar-pmstudio <dir> [--saida <pasta>] [--checar]", file=sys.stderr)
            return 2
        saida = Path(args[i + 1])
    dados, err, warn = pmstudio_dados(root)
    for w in warn:
        print(f"AVISO  {w}")
    for e in err:
        print(f"ERRO   {e}")
    if err or dados is None:
        print(f"\n{len(err)} erro(s), {len(warn)} aviso(s): nada exportado")
        return 1
    n_kr = sum(len(o["key_results"]) for o in dados["objectives"])
    resumo = (f"{len(dados['objectives'])} objetivo(s), {n_kr} Key Result(s), "
              f"{len(dados['deliveries'])} entrega(s), {len(dados['lever_values'])} valor(es) por alavanca")
    if checar:
        print(f"ok     pronto para exportar: {resumo}")
        print(f"\n0 erro(s), {len(warn)} aviso(s)")
        return 0
    import csv
    saida.mkdir(parents=True, exist_ok=True)
    (saida / "export.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for nome, linhas in _csvs(dados).items():
        campos = list(linhas[0].keys()) if linhas else []
        with (saida / nome).open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=campos)
            if campos:
                w.writeheader()
                for l in linhas:
                    w.writerow({k: ("" if v is None else v) for k, v in l.items()})
    print(f"exportado  {saida}/export.json e 5 CSVs: {resumo}")
    print(f"\n0 erro(s), {len(warn)} aviso(s)")
    return 0


def verificar_portfolio(root: Path, err: list[str], warn: list[str], done: list[str]) -> None:
    """Confere a aderência ao PMStudio quando a seção Portfólio de contexto.md tem algum campo preenchido."""
    port = portfolio(root)
    if not port or all(v in VAZIO for v in port.values()):
        return
    _, e, w = pmstudio_dados(root)
    err += e
    warn += w
    done.append("aderência ao PMStudio: seção Portfólio, colunas de OKR, tipos de entrega e valor por alavanca")


# ---------------------------------------------------------------- iniciar

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}$")
PASTAS_ORIGINAIS = ("entrevistas", "documentos", "videos", "imagens")
MODELOS_INICIAIS = ("contexto.md", "aprovacoes.md", "evidencias.md", "revisoes.md")


def _pasta_modelos() -> Path | None:
    aqui = Path(__file__).resolve().parent
    for c in (aqui.parent / "templates", aqui.parent / "assets"):
        if all((c / m).is_file() for m in MODELOS_INICIAIS):
            return c
    return None


def iniciar(root: Path, nome: str = "") -> int:
    """Cria a pasta de uma iniciativa com os modelos iniciais e a estrutura de 00-insumos/."""
    slug = root.name
    if not SLUG_RE.match(slug):
        print("O nome da pasta deve ter minúsculas, números e hífen (ex.: portal-fornecedores).", file=sys.stderr)
        return 2
    modelos = _pasta_modelos()
    if modelos is None:
        print("Modelos não encontrados (templates/ ou assets/ ao lado de scripts/).", file=sys.stderr)
        return 1
    nome = nome.strip() or slug.replace("-", " ").capitalize()
    from datetime import date
    hoje = date.today().isoformat()
    criados: list[str] = []
    root.mkdir(parents=True, exist_ok=True)
    for m in MODELOS_INICIAIS:
        dest = root / m
        if dest.exists():
            continue
        t = read(modelos / m)
        for a, b in (("[nome]", nome), ("[iniciativa]", nome), ("[slug]", slug), ("[responsável]", "a definir"), ("AAAA-MM-DD", hoje)):
            t = t.replace(a, b)
        dest.write_text(t, encoding="utf-8")
        criados.append(m)
    for pasta in PASTAS_ORIGINAIS:
        d = root / "00-insumos" / "originais" / pasta
        d.mkdir(parents=True, exist_ok=True)
        if not (d / ".gitkeep").exists():
            (d / ".gitkeep").write_text("", encoding="utf-8")
            criados.append(f"00-insumos/originais/{pasta}/")
    if not criados:
        print(f"Nada a criar: {root} já tem a estrutura.")
        return 0
    for c in criados:
        print(f"criado  {c}")
    print()
    print("Onde colocar o material:")
    print("  00-insumos/originais/entrevistas/   gravações de entrevista (áudio e vídeo) e transcrições brutas")
    print("  00-insumos/originais/documentos/    PDF, Word, apresentações, planilhas")
    print("  00-insumos/originais/videos/        vídeos de workshop, de sessões e de demonstração")
    print("  00-insumos/originais/imagens/       fotos de quadro, wireframes, desenhos de tela")
    print("  00-insumos/<nome>.md                texto citável (insumo já em texto ou derivado de um original)")
    print("Depois: iniciativa.py inventariar " + str(root))
    return 0


def main() -> int:
    args = sys.argv[1:]
    comandos = ("iniciar", "inventariar", "numerar", "citar", "montar", "verificar", "derivar", "publicar", "vizinhos", "carimbar", "escalonar", "exportar-pmstudio")
    if len(args) < 2 or args[0] not in comandos:
        print(__doc__)
        return 2
    root = Path(args[1])
    if args[0] == "iniciar":
        nome = args[args.index("--nome") + 1] if "--nome" in args and args.index("--nome") + 1 < len(args) else ""
        return iniciar(root, nome)
    if not root.is_dir():
        print(f"Iniciativa não encontrada: {root}", file=sys.stderr)
        return 1
    if args[0] == "inventariar":
        return inventariar(root)
    if args[0] == "numerar":
        return numerar(root)
    if args[0] == "citar":
        return citar(root, args[2:])
    if args[0] == "montar":
        return montar(root, "--checar" in args[2:])
    if args[0] == "derivar":
        if len(args) != 4:
            print("Uso: iniciativa.py derivar <tronco> <produto> <destino>", file=sys.stderr)
            return 2
        return derivar(root, args[2], Path(args[3]))
    if args[0] == "publicar":
        return publicar(root, "--checar" in args[2:])
    if args[0] == "vizinhos":
        return vizinhos(root)
    if args[0] == "carimbar":
        return carimbar(root, args[2:])
    if args[0] == "escalonar":
        return escalonar(root, args[2:])
    if args[0] == "exportar-pmstudio":
        return exportar_pmstudio(root, args[2:])
    dias = PARADO_DIAS
    if "--parado-dias" in args[2:]:
        i = args.index("--parado-dias")
        if i + 1 >= len(args) or not args[i + 1].isdigit():
            print("Uso: iniciativa.py verificar <dir> [--parado-dias N]", file=sys.stderr)
            return 2
        dias = int(args[i + 1])
    return verificar(root, dias)


if __name__ == "__main__":
    sys.exit(main())
