#!/usr/bin/env python3
"""Interface local da Esteira de Produto.

Uso: python3 scripts/interface.py [--porta 8765] [--providers interface/providers.json] [--sem-navegador]

Servidor HTTP em 127.0.0.1 (biblioteca padrão). Mostra a jornada de cada iniciativa (etapas, status,
pendências), recebe insumos e aciona os CLIs de IA já autenticados na máquina (Claude Code, Gemini CLI,
Codex CLI, Copilot CLI). Não guarda credenciais. A aprovação de módulo é sempre uma ação da pessoa na tela.
Cada execução fica em `iniciativas/<slug>/historico.jsonl` (log completo em `.ia-logs/`).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
INIC = ROOT / "iniciativas"
UI = ROOT / "interface"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,60}$")
LEITURA_EXT = {".md", ".json", ".jsonl", ".txt", ".log"}
ESTATICOS = {".css": "text/css", ".ttf": "font/ttf", ".woff2": "font/woff2", ".js": "text/javascript"}
PENDENCIA_RE = re.compile(r"\[(pendente de dados|a validar com o time técnico|não validada)\]", re.I)
BLOCOS = {"2": ["0", "1", "2", "2B"], "4": ["3", "3B", "4"], "6": ["5", "5B", "6"], "8": ["7", "8"]}
FAMILIAS = {"claude": "anthropic", "gemini": "google", "codex": "openai", "copilot": "github"}
MAX_UPLOAD = 50 * 1024 * 1024

REG = json.loads((ROOT / "esteira.json").read_text(encoding="utf-8"))
MODULOS = {m["id"]: m for m in REG["modulos"]}
DOCS_PRODUTO = {
    "one-pager": ("product-one-pager", "One-pager", "produto/one-pager.md", ["01-discovery.md", "02-estrategia.md"]),
    "business-case": ("business-case", "Business case", "produto/business-case.md", ["02-estrategia.md", "04-feature-frames.md"]),
    "roadmap": ("roadmap-narrative", "Roadmap narrado", "produto/roadmap.md", ["02-estrategia.md", "04-feature-frames.md"]),
    "resumo-executivo": ("executive-summary", "Resumo executivo", "produto/resumo-executivo.md", None),
    "decisao": ("decision-memo", "Decision memo", None, None),
}
CONFIG: dict = {"providers": {}, "timeout_s": 1800, "token": "", "porta": 8765}
LOCK = threading.Lock()
RUNS: dict[str, dict] = {}
_VERIF_CACHE: dict[str, tuple[float, dict]] = {}
_VERSAO: dict[str, str] = {}


# ----------------------------------------------------------------------------- utilidades

def hoje() -> str:
    return date.today().isoformat()


def agora() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def ler(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def pasta(slug: str) -> Path:
    if not SLUG_RE.match(slug or ""):
        raise ApiErro(400, "slug inválido")
    p = INIC / slug
    if not p.is_dir():
        raise ApiErro(404, "iniciativa não encontrada")
    return p


class ApiErro(Exception):
    def __init__(self, code: int, msg: str, extra: dict | None = None):
        super().__init__(msg)
        self.code, self.msg, self.extra = code, msg, extra or {}


def carregar_providers(caminho: Path) -> None:
    cfg = json.loads(caminho.read_text(encoding="utf-8"))
    CONFIG["timeout_s"] = int(cfg.get("timeout_s", 1800))
    CONFIG["providers"] = cfg["ias"]


def ias() -> list[dict]:
    out = []
    for pid, p in CONFIG["providers"].items():
        exe = shutil.which(p["exe"])
        if exe and pid not in _VERSAO:
            try:
                r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=8, stdin=subprocess.DEVNULL)
                _VERSAO[pid] = (r.stdout or r.stderr).strip().splitlines()[0][:60] if (r.stdout or r.stderr).strip() else ""
            except (OSError, subprocess.SubprocessError):
                _VERSAO[pid] = ""
        out.append({"id": pid, "nome": p["nome"], "familia": p.get("familia", pid), "instalada": bool(exe), "versao": _VERSAO.get(pid, "")})
    return out


def snapshot(base: Path) -> dict[str, str]:
    snap = {}
    for f in base.rglob("*"):
        if f.is_file() and ".ia-logs" not in f.parts and f.name not in ("historico.jsonl", "ia.json"):
            try:
                snap[str(f.relative_to(base))] = hashlib.sha256(f.read_bytes()).hexdigest()[:12]
            except OSError:
                pass
    return snap


def git_sujos() -> set[str]:
    try:
        r = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True, timeout=15)
        return {l[3:].strip() for l in r.stdout.splitlines()} if r.returncode == 0 else set()
    except (OSError, subprocess.SubprocessError):
        return set()


# ----------------------------------------------------------------------------- roteamento e histórico

def roteamento(slug: str) -> dict:
    try:
        return json.loads(ler(pasta(slug) / "ia.json") or "{}")
    except json.JSONDecodeError:
        return {}


def ia_padrao() -> str:
    for i in ias():
        if i["instalada"]:
            return i["id"]
    return next(iter(CONFIG["providers"]), "claude")


def historico(slug: str) -> list[dict]:
    linhas = []
    for l in ler(pasta(slug) / "historico.jsonl").splitlines():
        try:
            linhas.append(json.loads(l))
        except json.JSONDecodeError:
            continue
    return linhas


def registrar(slug: str, ev: dict) -> None:
    with LOCK, (pasta(slug) / "historico.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(ev, ensure_ascii=False) + "\n")


# ----------------------------------------------------------------------------- estado da jornada

def tabela(secao: str) -> list[list[str]]:
    rows = []
    for l in secao.splitlines():
        if l.startswith("|") and not re.match(r"^\|[\s:|-]+\|?$", l):
            cel = [c.strip() for c in l.strip().strip("|").split("|")]
            rows.append(cel)
    return rows[1:] if rows else []


def secao(texto: str, titulo: str) -> str:
    m = re.search(rf"^## {re.escape(titulo)}.*?$(.*?)(?=^## |\Z)", texto, re.M | re.S)
    return m.group(1) if m else ""


def aprovacoes(base: Path) -> dict:
    t = ler(base / "aprovacoes.md")
    ap = {}
    for r in tabela(secao(t, "Aprovações")):
        if len(r) < 7 or not r[0]:
            continue
        mid = r[0].split()[0].upper()
        nome, data = r[2], r[3]
        ok = bool(nome) and nome.lower() != "pendente" and bool(re.match(r"^\d{4}-\d{2}-\d{2}$", data or ""))
        ap[mid] = {"aprovada": ok, "aprovador": r[1], "nome": nome, "data": data, "verificacao": r[4], "revisao": r[5], "pendencias_aceitas": r[6]}
    opc = {}
    for r in tabela(secao(t, "Etapas opcionais")):
        if len(r) >= 4 and r[0]:
            opc[r[0].split()[0].upper()] = {"executada": r[1].strip().lower(), "decisao": r[2], "motivo": r[3]}
    decs = {}
    for r in tabela(secao(t, "Decisões de produto")):
        if len(r) >= 4 and r[0].startswith(("DEC", "DI")):
            decs[r[0]] = {"decisao": r[1], "decisor": r[2], "data": r[3]}
    return {"modulos": ap, "opcionais": opc, "decisoes": decs}


def pareceres(base: Path) -> dict:
    out = {}
    t = ler(base / "revisoes.md")
    for m in re.finditer(r"^## Revisão do bloco do Módulo (\d+) — (\S+)\s*$(.*?)(?=^## |\Z)", t, re.M | re.S):
        p = re.search(r"### Parecer\s*\n+\s*(.+)", m.group(3))
        out[m.group(1)] = {"data": m.group(2), "parecer": p.group(1).strip() if p else ""}
    return out


def verificar(slug: str, forcar: bool = False) -> dict:
    base = pasta(slug)
    marca = max((f.stat().st_mtime for f in base.rglob("*") if f.is_file() and ".ia-logs" not in f.parts and f.name != "historico.jsonl"), default=0)
    c = _VERIF_CACHE.get(slug)
    if c and c[0] == marca and not forcar:
        return c[1]
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "iniciativa.py"), "verificar", str(base)],
                       capture_output=True, text=True, timeout=120, cwd=ROOT)
    res = {"erros": [], "avisos": [], "lacunas": [], "ok": [], "codigo": r.returncode}
    for l in r.stdout.splitlines():
        if l.startswith("ERRO"):
            res["erros"].append(l[7:].strip())
        elif l.startswith("AVISO"):
            res["avisos"].append(l[7:].strip())
        elif l.startswith("LACUNA"):
            res["lacunas"].append(l[7:].strip())
        elif l.startswith("ok"):
            res["ok"].append(l[7:].strip())
    _VERIF_CACHE[slug] = (marca, res)
    return res


def arquivo_do_modulo(mid: str) -> list[str]:
    return [a for a in MODULOS[mid]["artefatos"] if "*" not in a and a != "00-insumos/INVENTARIO.md"] if mid != "0" else ["00-insumos/INVENTARIO.md"]


def pendencias_arquivo(base: Path, rel: str) -> list[dict]:
    out = []
    for n, l in enumerate(ler(base / rel).splitlines(), 1):
        m = PENDENCIA_RE.search(l)
        if m:
            out.append({"arquivo": rel, "linha": n, "tipo": m.group(1), "texto": l.strip()[:200]})
    return out


def atribuir(msg: str, mapa: dict[str, str]) -> str:
    for arq, alvo in mapa.items():
        if msg.startswith(arq) or f"`{arq}`" in msg[:80]:
            return alvo
    return "geral"


def estado(slug: str) -> dict:
    base = pasta(slug)
    ap, pareceres_ = aprovacoes(base), pareceres(base)
    ver = verificar(slug)
    hist = historico(slug)
    mapa = {}
    for mid in MODULOS:
        for a in arquivo_do_modulo(mid):
            mapa[a] = "m:" + mid
    for chave, (_, _, arq, _) in DOCS_PRODUTO.items():
        if arq:
            mapa[arq] = "d:" + chave
    mapa["produto/decisoes/"] = "d:decisao"
    rota = roteamento(slug)
    padrao = ia_padrao()
    insu = {}
    if (base / "00-insumos").is_dir():
        orig = base / "00-insumos" / "originais"
        insu = {"textos": len([p for p in (base / "00-insumos").glob("*.md") if p.name != "INVENTARIO.md"]),
                "originais": len([p for p in orig.rglob("*") if p.is_file()]) if orig.is_dir() else 0}
    etapas = []
    for mid, m in MODULOS.items():
        arqs = arquivo_do_modulo(mid)
        existentes = [a for a in arqs if (base / a).is_file()]
        if mid == "0":
            existentes = ["00-insumos/INVENTARIO.md"] if (base / "00-insumos/INVENTARIO.md").is_file() else []
        a = ap["modulos"].get(mid)
        opc = ap["opcionais"].get(mid) or {}
        if m["opcional"] and opc.get("executada", "").startswith("n"):
            status = "dispensada"
        elif a and a["aprovada"]:
            status = "concluido"
        elif mid == "0" and not insu.get("originais") and insu.get("textos"):
            status = "nao_necessario"
        elif [x for x in existentes if x != "evidencias.md"] or (mid == "0" and insu.get("originais")):
            status = "andamento"
        else:
            status = "nao_iniciado"
        pend = [p for a_ in existentes for p in pendencias_arquivo(base, a_)]
        vtag = "m:" + mid
        erros = [e for e in ver["erros"] if atribuir(e, mapa) == vtag]
        avisos = [e for e in ver["avisos"] if atribuir(e, mapa) == vtag]
        lacunas = [e for e in ver["lacunas"] if atribuir(e, mapa) == vtag]
        ex_hist = [h for h in hist if h.get("tipo") == "ia" and h.get("alvo") == vtag]
        etapas.append({
            "id": mid, "chave": vtag, "nome": m["nome"], "opcional": m["opcional"], "frentes": m["frentes"], "status": status,
            "skills": m["skills"], "agentes": m["agentes"], "aprovador": m["aprovador"], "papel_sugerido": "" if "(qualquer um)" in m["aprovador"] else m["aprovador"], "lacunas": lacunas, "fecha_bloco": m["revisao"],
            "artefatos": existentes, "esperados": arqs, "pendencias": pend, "erros": erros, "avisos": avisos,
            "aprovacao": a, "ia": rota.get(vtag, padrao), "ultima_execucao": ex_hist[-1] if ex_hist else None,
            "parecer": pareceres_.get(mid),
        })
    docs = []
    for chave, (skill, nome, arq, _) in DOCS_PRODUTO.items():
        if chave == "decisao":
            existentes = sorted(str(p.relative_to(base)) for p in (base / "produto" / "decisoes").glob("DEC-*.md")) if (base / "produto" / "decisoes").is_dir() else []
        else:
            existentes = [arq] if (base / arq).is_file() else []
        decs = []
        for e in existentes:
            did = e.split("/")[-1][:6]
            sit = re.search(r"\*\*Situação:\*\*\s*(\S+)", ler(base / e))
            aprovada = did in ap["decisoes"]
            decs.append({"arquivo": e, "id": did, "situacao": sit.group(1) if sit else "", "aprovada": aprovada})
        vtag = "d:" + chave
        status = "nao_iniciado" if not existentes else (("concluido" if all(d["aprovada"] for d in decs) else "andamento") if chave == "decisao" else "gerado")
        docs.append({
            "id": chave, "chave": vtag, "nome": nome, "skill": skill, "frentes": ["produto"], "status": status,
            "artefatos": existentes, "decisoes": decs if chave == "decisao" else [],
            "pendencias": [p for e in existentes for p in pendencias_arquivo(base, e)],
            "erros": [e for e in ver["erros"] if atribuir(e, mapa) == vtag], "avisos": [e for e in ver["avisos"] if atribuir(e, mapa) == vtag],
            "ia": rota.get(vtag, padrao), "ultima_execucao": next((h for h in reversed(hist) if h.get("tipo") == "ia" and h.get("alvo") == vtag), None),
        })
    geral_e = [e for e in ver["erros"] if atribuir(e, mapa) == "geral"]
    geral_a = [e for e in ver["avisos"] if atribuir(e, mapa) == "geral"]
    ctx = ler(base / "contexto.md")
    nome = (re.match(r"# Contexto: (.+)", ctx) or [None, slug])[1]
    run = RUNS.get(slug)
    return {"slug": slug, "nome": nome, "etapas": etapas, "documentos": docs, "geral": {"erros": geral_e, "avisos": geral_a, "lacunas": [e for e in ver["lacunas"] if atribuir(e, mapa) == "geral"]},
            "verificacao": {"erros": len(ver["erros"]), "avisos": len(ver["avisos"])}, "insumos": insu,
            "execucao": publico(run) if run else None, "pareceres": pareceres_}


def publico(run: dict) -> dict:
    return {k: v for k, v in run.items() if k not in ("proc", "thread", "argv")}


# ----------------------------------------------------------------------------- iniciativas e insumos

def listar_iniciativas() -> list[dict]:
    out = []
    if INIC.is_dir():
        for p in sorted(INIC.iterdir()):
            if p.is_dir() and SLUG_RE.match(p.name):
                ctx = ler(p / "contexto.md")
                out.append({"slug": p.name, "nome": (re.match(r"# Contexto: (.+)", ctx) or [None, p.name])[1]})
    return out


def criar_iniciativa(nome: str, slug: str) -> dict:
    nome = (nome or "").strip()
    if not nome or not SLUG_RE.match(slug or ""):
        raise ApiErro(400, "informe um nome e um slug (minúsculas, números e hífen)")
    dest = INIC / slug
    if dest.exists():
        raise ApiErro(409, "já existe uma iniciativa com esse slug")
    import importlib
    sys.path.insert(0, str(ROOT / "scripts"))
    ini = importlib.import_module("iniciativa")
    if ini.iniciar(dest, nome) != 0:
        raise ApiErro(500, "não foi possível criar a iniciativa")
    registrar(slug, {"id": uuid.uuid4().hex[:8], "ts": agora(), "tipo": "config", "alvo": "iniciativa", "resumo": f"Iniciativa criada: {nome}"})
    return {"slug": slug, "nome": nome}


def nome_seguro(n: str) -> str:
    n = Path(n or "arquivo").name
    n = re.sub(r"[^\w.\- ]", "_", n, flags=re.U).strip(". ") or "arquivo"
    return n[:120]


def salvar_texto(slug: str, titulo: str, texto: str) -> dict:
    base = pasta(slug)
    if not (texto or "").strip():
        raise ApiErro(400, "texto vazio")
    t = re.sub(r"[^a-z0-9]+", "-", (titulo or "insumo").lower()).strip("-")[:40] or "insumo"
    ins = base / "00-insumos"
    ins.mkdir(exist_ok=True)
    nome = f"{datetime.now():%Y%m%d-%H%M%S}-{t}.md"
    (ins / nome).write_text(f"# {titulo or 'Insumo'}\n\n> Texto colado na interface em {hoje()}.\n\n{texto.strip()}\n", encoding="utf-8")
    inv = subprocess.run([sys.executable, str(ROOT / "scripts" / "iniciativa.py"), "inventariar", str(base)], capture_output=True, text=True, cwd=ROOT)
    registrar(slug, {"id": uuid.uuid4().hex[:8], "ts": agora(), "tipo": "insumo", "alvo": "00-insumos/" + nome, "resumo": "Texto colado"})
    return {"arquivo": "00-insumos/" + nome, "inventario": inv.stdout.strip()}


def salvar_arquivo(slug: str, nome: str, dados: bytes) -> dict:
    base = pasta(slug)
    nome = nome_seguro(nome)
    texto = Path(nome).suffix.lower() in (".md", ".txt")
    destino = base / "00-insumos" / ("" if texto else "originais") / nome
    destino.parent.mkdir(parents=True, exist_ok=True)
    if destino.exists():
        destino = destino.with_name(f"{destino.stem}-{datetime.now():%H%M%S}{destino.suffix}")
    destino.write_bytes(dados)
    inv = subprocess.run([sys.executable, str(ROOT / "scripts" / "iniciativa.py"), "inventariar", str(base)], capture_output=True, text=True, cwd=ROOT)
    rel = str(destino.relative_to(base))
    registrar(slug, {"id": uuid.uuid4().hex[:8], "ts": agora(), "tipo": "insumo", "alvo": rel, "resumo": "Arquivo enviado" + ("" if texto else " (original; precisa de conversão na Etapa 0)")})
    return {"arquivo": rel, "inventario": inv.stdout.strip(), "precisa_conversao": not texto}


def inventario(slug: str) -> dict:
    import importlib
    sys.path.insert(0, str(ROOT / "scripts"))
    ini = importlib.import_module("iniciativa")
    base = pasta(slug)
    if not (base / "00-insumos").is_dir():
        return {"textos": [], "originais": [], "pendentes": []}
    i = ini.insumos(base)
    return {"textos": i["docs"], "originais": [str(p.relative_to(i["dir"])) for p in i["originais"]],
            "pendentes": [str(p.relative_to(i["dir"])) for p in i["pendentes"]]}


# ----------------------------------------------------------------------------- aprovação

def aprovar(slug: str, corpo: dict) -> dict:
    base = pasta(slug)
    alvo, nome = corpo.get("alvo", ""), (corpo.get("nome") or "").strip()
    if not nome:
        raise ApiErro(400, "informe o nome de quem aprova")
    arq = base / "aprovacoes.md"
    t = ler(arq)
    if not t:
        raise ApiErro(404, "aprovacoes.md ausente")
    ver = verificar(slug, True)
    resumo_ver = "Sem erros" if not ver["erros"] else f"{len(ver['erros'])} erro(s)"
    if alvo.startswith("m:"):
        mid = alvo[2:]
        m = MODULOS.get(mid)
        if not m:
            raise ApiErro(400, "módulo desconhecido")
        if ver["erros"] and not corpo.get("aceitar_erros"):
            raise ApiErro(409, "a verificação tem erros; corrija ou confirme a aprovação com erros", {"erros": ver["erros"][:10], "codigo": "erros_verificacao"})
        linha = f"| {mid} — {m['nome']} | {corpo.get('papel') or m['aprovador']} | {nome} | {hoje()} | {resumo_ver} | {corpo.get('revisao') or '—'} | {corpo.get('pendencias_aceitas') or '—'} |"
        vazio = "| | | | | | | |"
        if vazio in t:
            t = t.replace(vazio, linha, 1)
        else:
            sec = re.search(r"(## Aprovações.*?)(\n## )", t, re.S)
            t = t[:sec.end(1)].rstrip("\n") + "\n" + linha + "\n" + t[sec.end(1):] if sec else t + "\n" + linha + "\n"
        reg = {"alvo": alvo, "nome": nome}
    elif alvo.startswith("d:decisao:"):
        did = alvo.split(":")[2]
        memo = next(iter((base / "produto" / "decisoes").glob(f"{did}-*.md")), None)
        if not memo:
            raise ApiErro(404, "memo não encontrado")
        titulo = (re.match(r"# (.+)", ler(memo)) or [None, did])[1]
        linha = f"| {did} | {titulo[:90]} | {nome} | {hoje()} |"
        vazio = "| | | | |"
        sec = secao(t, "Decisões de produto")
        if vazio in sec:
            t = t.replace(vazio, linha, 1)
        else:
            s = re.search(r"(## Decisões de produto.*?)(\n## |\Z)", t, re.S)
            t = t[:s.end(1)].rstrip("\n") + "\n" + linha + "\n" + t[s.end(1):]
        mt = ler(memo)
        memo.write_text(re.sub(r"(\*\*Situação:\*\*\s*)\S+", r"\1Aprovada", mt, count=1), encoding="utf-8")
        reg = {"alvo": alvo, "nome": nome}
    else:
        raise ApiErro(400, "alvo de aprovação inválido")
    arq.write_text(t, encoding="utf-8")
    registrar(slug, {"id": uuid.uuid4().hex[:8], "ts": agora(), "tipo": "aprovacao", "resumo": f"Aprovado por {nome}", **reg})
    return {"ok": True}


# ----------------------------------------------------------------------------- execução

def instrucao_modulo(slug: str, mid: str, extra: str) -> str:
    m = MODULOS[mid]
    skill = m["skills"][0]
    ags = [a for a in m["agentes"] if (ROOT / "agents" / f"{a}.md").is_file()]
    partes = [
        f"Você executa o Módulo {mid} — {m['nome']} da Esteira de Produto, na iniciativa `iniciativas/{slug}`.",
        "Leia primeiro `AGENTS.md` e `iniciativas/%s/contexto.md`." % slug,
        f"Siga `skills/{skill}/SKILL.md`" + "".join(f" e `agents/{a}.md`" for a in ags[:1]) + (f" (também `skills/{m['skills'][1]}/SKILL.md`)" if len(m["skills"]) > 1 else "") + ". Leia apenas as entradas que a skill lista.",
        f"Artefato esperado: {', '.join('`'+a+'`' for a in m['artefatos'])}, no modelo em `templates/`.",
    ]
    return _fecho(partes, slug, mid, extra)


def _fecho(partes: list[str], slug: str, mid: str, extra: str) -> str:
    partes += [
        "Regras: não escreva em `aprovacoes.md` (a aprovação é de uma pessoa, feita na interface); não simule entrevistas, testes ou dados de uso; "
        "dado ausente fica como `[pendente de dados]`; atualize em `contexto.md` apenas a seção deste módulo.",
        f"Ao terminar, rode `python3 scripts/iniciativa.py verificar iniciativas/{slug}` se puder executar comandos e corrija o que for do seu módulo.",
        "Responda com resumo de até dez linhas e o caminho do artefato, sem repetir o conteúdo.",
    ]
    if extra.strip():
        partes.append("Instrução da pessoa responsável: " + extra.strip())
    return "\n".join(partes)


def instrucao_documento(slug: str, chave: str, corpo: dict) -> str:
    skill, nome, arq, _ = DOCS_PRODUTO[chave]
    leitor, decisao = (corpo.get("leitor") or "").strip(), (corpo.get("decisao") or "").strip()
    if not leitor or not decisao:
        raise ApiErro(400, "informe o leitor e a decisão ou ação pedida: o Brief não é inventado pela IA")
    partes = [f"Você atua como o agente `product-manager` (`agents/product-manager.md`, seção Documentos de `produto/`) e produz o documento da frente de Produto: {nome}, na iniciativa `iniciativas/{slug}`.",
              "Leia primeiro `AGENTS.md` e `iniciativas/%s/contexto.md`." % slug,
              f"Siga `skills/doc-brief/SKILL.md` e `skills/{skill}/SKILL.md`.",
              f"Brief informado pela pessoa — Leitor: {leitor}. Decisão ou ação pedida: {decisao}. Extensão: {(corpo.get('extensao') or 'a do modelo').strip()}."]
    if chave == "decisao":
        t, d = (corpo.get("titulo") or "").strip(), (corpo.get("decisor") or "").strip()
        if not t or not d:
            raise ApiErro(400, "informe o título e o decisor do memo")
        partes.append(f"Memo sobre: {t}. Decisor: {d}. Use o próximo número DEC-NN livre em `produto/decisoes/`. Situação inicial: Proposta.")
    else:
        partes.append(f"Arquivo: `iniciativas/{slug}/{arq}`. Valores financeiros e datas só com fonte ou confirmação; sem dado, `[pendente de dados]`.")
    return _fecho(partes, slug, chave, corpo.get("instrucao", ""))


def instrucao_revisao(slug: str, bloco: str, extra: str) -> str:
    mods = BLOCOS[bloco]
    arqs = [a for m in mods for a in arquivo_do_modulo(m) if (INIC / slug / a).is_file()]
    partes = [f"Você faz a revisão independente do bloco do Módulo {bloco} na iniciativa `iniciativas/{slug}`.",
              "Leia `AGENTS.md`, `skills/artifact-evidence-review/SKILL.md` e `agents/source-guardian.md` (modo Revisão independente).",
              "Artefatos do bloco: " + ", ".join(f"`{a}`" for a in arqs) + ".",
              f"Registre o parecer em `iniciativas/{slug}/revisoes.md`, em nova seção `## Revisão do bloco do Módulo {bloco} — {hoje()}`. Não altere os artefatos revisados nem `aprovacoes.md`.",
              "Responda com resumo de até dez linhas."]
    if extra.strip():
        partes.append("Instrução da pessoa responsável: " + extra.strip())
    return "\n".join(partes)


def produtores_do_bloco(slug: str, bloco: str) -> set[str]:
    fam = set()
    ultimo: dict[str, dict] = {}
    for h in historico(slug):
        if h.get("tipo") == "ia" and h.get("status") == "concluida" and str(h.get("alvo", "")).startswith("m:") and h["alvo"][2:] in BLOCOS[bloco]:
            ultimo[h["alvo"]] = h
    for h in ultimo.values():
        fam.add(h.get("familia", ""))
    return fam


def executar(slug: str, corpo: dict) -> dict:
    base = pasta(slug)
    alvo, ia_id = corpo.get("alvo", ""), corpo.get("ia") or ia_padrao()
    prov = CONFIG["providers"].get(ia_id)
    if not prov:
        raise ApiErro(400, "IA desconhecida")
    if not shutil.which(prov["exe"]):
        raise ApiErro(400, f"{prov['nome']} não encontrado no PATH desta máquina")
    with LOCK:
        if slug in RUNS and RUNS[slug]["status"] == "executando":
            raise ApiErro(409, "já existe uma execução em andamento nesta iniciativa", {"codigo": "ocupada"})
    extra = corpo.get("instrucao", "")
    if alvo.startswith("m:"):
        mid = alvo[2:]
        if mid not in MODULOS:
            raise ApiErro(400, "módulo desconhecido")
        prompt = instrucao_modulo(slug, mid, extra)
    elif alvo.startswith("d:"):
        chave = alvo[2:]
        if chave not in DOCS_PRODUTO:
            raise ApiErro(400, "documento desconhecido")
        prompt = instrucao_documento(slug, chave, corpo)
    elif alvo.startswith("r:"):
        bloco = alvo[2:]
        if bloco not in BLOCOS:
            raise ApiErro(400, "bloco desconhecido")
        fam = FAMILIAS.get(ia_id, prov.get("familia", ia_id))
        if fam in produtores_do_bloco(slug, bloco) and not corpo.get("confirmar_mesma_familia"):
            raise ApiErro(409, "O revisor é da mesma família de modelos que produziu o bloco; a revisão perde independência.",
                          {"codigo": "mesma_familia", "familia": fam})
        prompt = instrucao_revisao(slug, bloco, extra)
    else:
        raise ApiErro(400, "alvo inválido")
    argv = [prov["exe"]] + [a.replace("{prompt}", prompt) for a in prov["args"]]
    rid = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
    logdir = base / ".ia-logs"
    logdir.mkdir(exist_ok=True)
    run = {"id": rid, "alvo": alvo, "ia": ia_id, "familia": prov.get("familia", ia_id), "status": "executando", "inicio": agora(), "log": f".ia-logs/{rid}.log", "argv": argv}
    with LOCK:
        RUNS[slug] = run
    th = threading.Thread(target=_rodar, args=(slug, run, prompt, corpo), daemon=True)
    run["thread"] = th
    th.start()
    return publico(run)


def _rodar(slug: str, run: dict, prompt: str, corpo: dict) -> None:
    base = INIC / slug
    antes, sujos0 = snapshot(base), git_sujos()
    ap0 = aprovacoes(base)
    t0 = time.time()
    log = base / run["log"]
    status = "concluida"
    try:
        with log.open("wb") as f:
            proc = subprocess.Popen(run["argv"], cwd=ROOT, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
            run["proc"] = proc
            try:
                proc.wait(timeout=CONFIG["timeout_s"])
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGTERM)
                status = "tempo_esgotado"
            if run.get("cancelada"):
                status = "cancelada"
            elif proc.returncode not in (0, None) and status == "concluida":
                status = "falhou"
    except OSError as e:
        status = "falhou"
        log.write_text(f"Não foi possível iniciar o CLI: {e}\n", encoding="utf-8")
    pos = []
    try:
        if status == "concluida":
            if run["alvo"] == "m:6":
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "iniciativa.py"), "montar", str(base)], capture_output=True, text=True, cwd=ROOT)
                pos.append("montar: " + (r.stdout.strip().splitlines() or [""])[-1])
            if run["alvo"].startswith("d:") and run["alvo"] != "d:decisao":
                _, _, arq, fontes = DOCS_PRODUTO[run["alvo"][2:]]
                if arq and (base / arq).is_file() and not re.search(r"^> \*\*Base:\*\*", ler(base / arq), re.M):
                    if fontes is None:
                        fontes = [next((a for a in ("08-experimentos.md", "06-handoff.md", "04-feature-frames.md", "02-estrategia.md") if (base / a).is_file()), None)]
                    fontes = [x for x in fontes if x and (base / x).is_file()]
                    if fontes:
                        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "iniciativa.py"), "carimbar", str(base), arq, *fontes], capture_output=True, text=True, cwd=ROOT)
                        pos.append((r.stdout or r.stderr).strip())
    except (OSError, subprocess.SubprocessError) as e:
        pos.append(f"pós-processamento falhou: {e}")
    depois = snapshot(base)
    novos = sorted(k for k in depois if k not in antes)
    alt = sorted(k for k in depois if k in antes and depois[k] != antes[k])
    rem = sorted(k for k in antes if k not in depois)
    alertas = []
    if "aprovacoes.md" in novos + alt + rem:
        alertas.append("A IA alterou aprovacoes.md; a aprovação é humana. Confira o arquivo.")
    for mid, a in ap0["modulos"].items():
        if a["aprovada"] and mid in MODULOS:
            tocados = [x for x in alt + rem if x in arquivo_do_modulo(mid)]
            if tocados:
                alertas.append(f"Artefato de módulo já aprovado foi alterado ({mid}): {', '.join(tocados)}. Registre em 'Alterações em artefatos já aprovados'.")
    fora = sorted(x for x in git_sujos() - sujos0 if not x.startswith(f"iniciativas/{slug}/") and not x.startswith("iniciativas/" + slug))
    if fora:
        alertas.append("Arquivos fora da iniciativa foram alterados: " + ", ".join(fora[:8]))
    ver = verificar(slug, True)
    saida = ler(log).strip().splitlines()
    resumo = "\n".join(saida[-10:])[:1500]
    ev = {"id": run["id"], "ts": run["inicio"], "tipo": "ia", "alvo": run["alvo"], "provider": run["ia"], "familia": run["familia"],
          "status": status, "duracao_s": round(time.time() - t0, 1),
          "argv": [a if i == 0 or not a.startswith(("Você", "Leia")) else "<prompt>" for i, a in enumerate(run["argv"])],
          "prompt_sha": hashlib.sha256(prompt.encode()).hexdigest()[:12], "criados": novos, "alterados": alt, "removidos": rem,
          "alertas": alertas, "pos": pos, "verificacao": {"erros": len(ver["erros"]), "avisos": len(ver["avisos"])},
          "resumo": resumo, "log": run["log"]}
    registrar(slug, ev)
    run.update(status=status, fim=agora(), alertas=alertas, criados=novos, alterados=alt, verificacao=ev["verificacao"])
    run.pop("proc", None)


def cancelar(slug: str) -> dict:
    run = RUNS.get(slug)
    if not run or run["status"] != "executando" or "proc" not in run:
        raise ApiErro(409, "nenhuma execução em andamento")
    run["cancelada"] = True
    try:
        os.killpg(run["proc"].pid, signal.SIGTERM)
    except OSError:
        pass
    return {"ok": True}


# ----------------------------------------------------------------------------- HTTP

class H(BaseHTTPRequestHandler):
    server_version = "EsteiraLocal"

    def log_message(self, *a):
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0]
        if host not in ("127.0.0.1", "localhost"):
            return False
        org = self.headers.get("Origin")
        return not org or urlparse(org).hostname in ("127.0.0.1", "localhost")

    def _json(self, code: int, obj) -> None:
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _corpo(self, limite=MAX_UPLOAD) -> bytes:
        n = int(self.headers.get("Content-Length") or 0)
        if n > limite:
            raise ApiErro(413, "arquivo grande demais (máximo 50 MB)")
        return self.rfile.read(n)

    def _json_corpo(self) -> dict:
        try:
            return json.loads(self._corpo(2_000_000) or b"{}")
        except json.JSONDecodeError:
            raise ApiErro(400, "JSON inválido")

    def _estatico(self, rel: str) -> None:
        arq = (UI / rel).resolve()
        if UI.resolve() not in arq.parents or not arq.is_file() or arq.suffix not in ESTATICOS:
            raise ApiErro(404, "não encontrado")
        b = arq.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ESTATICOS[arq.suffix])
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "max-age=300")
        self.end_headers()
        self.wfile.write(b)

    def _tratar(self, metodo: str) -> None:
        try:
            if not self._host_ok():
                raise ApiErro(403, "host não permitido")
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            p = u.path
            if metodo == "GET" and p == "/":
                html = ler(UI / "index.html").replace("__TOKEN__", CONFIG["token"]).encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(html)
                return
            if p == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
                return
            if metodo == "GET" and p.startswith("/fonts/"):
                return self._estatico(p[1:])
            if not p.startswith("/api/"):
                raise ApiErro(404, "não encontrado")
            if not secrets.compare_digest(self.headers.get("X-Token", ""), CONFIG["token"]):
                raise ApiErro(403, "token inválido")
            self._json(200, self._api(metodo, p[5:], q))
        except ApiErro as e:
            self._json(e.code, {"erro": e.msg, **e.extra})
        except Exception as e:  # noqa: BLE001 - devolve erro legível em vez de derrubar a conexão
            self._json(500, {"erro": f"{type(e).__name__}: {e}"})

    def _api(self, metodo: str, rota: str, q: dict):
        slug = q.get("slug", "")
        if rota == "iniciativas":
            if metodo == "POST":
                c = self._json_corpo()
                return criar_iniciativa(c.get("nome", ""), c.get("slug", ""))
            return listar_iniciativas()
        if rota == "ias":
            return ias()
        if rota == "estado":
            return estado(slug)
        if rota == "verificar":
            pasta(slug)
            r = verificar(slug, True)
            return {"erros": r["erros"], "avisos": r["avisos"], "ok": r["ok"]}
        if rota == "inventario":
            return inventario(slug)
        if rota == "historico":
            return list(reversed(historico(slug)))
        if rota == "arquivo":
            base = pasta(slug)
            f = (base / q.get("caminho", "")).resolve()
            if base.resolve() not in f.parents or not f.is_file() or f.suffix.lower() not in LEITURA_EXT:
                raise ApiErro(404, "arquivo não disponível")
            return {"caminho": str(f.relative_to(base)), "texto": ler(f)[:400_000]}
        if rota == "roteamento" and metodo == "PUT":
            base = pasta(slug)
            c = self._json_corpo()
            ch, ia_id = c.get("chave", ""), c.get("ia", "")
            if not re.match(r"^[mdr]:[A-Za-z0-9-]+$", ch) or ia_id not in CONFIG["providers"]:
                raise ApiErro(400, "roteamento inválido")
            r = roteamento(slug)
            r[ch] = ia_id
            (base / "ia.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
            return r
        if rota == "insumo/texto" and metodo == "POST":
            c = self._json_corpo()
            return salvar_texto(slug, c.get("titulo", ""), c.get("texto", ""))
        if rota == "insumo/arquivo" and metodo == "POST":
            nome = requests_unquote(self.headers.get("X-Filename", "arquivo"))
            return salvar_arquivo(slug, nome, self._corpo())
        if rota == "executar" and metodo == "POST":
            return executar(slug, self._json_corpo())
        if rota == "cancelar" and metodo == "POST":
            return cancelar(slug)
        if rota == "aprovar" and metodo == "POST":
            return aprovar(slug, self._json_corpo())
        raise ApiErro(404, "rota desconhecida")

    def do_GET(self):
        self._tratar("GET")

    def do_POST(self):
        self._tratar("POST")

    def do_PUT(self):
        self._tratar("PUT")


def requests_unquote(s: str) -> str:
    from urllib.parse import unquote
    return unquote(s)


def main() -> int:
    ap = argparse.ArgumentParser(description="Interface local da Esteira de Produto")
    ap.add_argument("--porta", type=int, default=8765)
    ap.add_argument("--providers", default=str(UI / "providers.json"))
    ap.add_argument("--sem-navegador", action="store_true")
    a = ap.parse_args()
    carregar_providers(Path(a.providers))
    CONFIG["token"] = secrets.token_urlsafe(24)
    CONFIG["porta"] = a.porta
    srv = ThreadingHTTPServer(("127.0.0.1", a.porta), H)
    url = f"http://127.0.0.1:{a.porta}/"
    print(f"Interface da Esteira em {url}  (Ctrl+C para encerrar)")
    for i in ias():
        print(f"  {i['nome']}: {'encontrado ' + i['versao'] if i['instalada'] else 'não encontrado no PATH'}")
    print("  O login de cada CLI não é verificado aqui: abra o CLI uma vez no terminal para autenticar.")
    if not a.sem_navegador:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        for r in RUNS.values():
            if r.get("status") == "executando" and "proc" in r:
                try:
                    os.killpg(r["proc"].pid, signal.SIGTERM)
                except OSError:
                    pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
