"""Testes de fumaça dos comandos de `scripts/iniciativa.py`: caso válido e caso inválido de cada regra.

Executar: python3 -m unittest discover -s tests -v
Cada teste trabalha em uma cópia temporária da iniciativa de exemplo; nada no repositório é alterado.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "iniciativa.py"
EXEMPLO = RAIZ / "iniciativas" / "exemplo-reserva-salas"
AJ = "AJ-01-celula-ocupada.md"
DI = "DI-01-conflito-na-confirmacao.md"


def rodar(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-I", str(SCRIPT), *args], capture_output=True, text=True, timeout=120)


class Base(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name) / "exemplo-reserva-salas"
        shutil.copytree(EXEMPLO, self.dir)

    def editar(self, rel: str, antigo: str, novo: str) -> None:
        p = self.dir / rel
        t = p.read_text(encoding="utf-8")
        self.assertIn(antigo, t, f"trecho não encontrado em {rel}: {antigo[:50]}")
        p.write_text(t.replace(antigo, novo, 1), encoding="utf-8")

    def verificar(self, *extra: str) -> subprocess.CompletedProcess:
        return rodar("verificar", str(self.dir), *extra)


class Exemplo(Base):
    def test_exemplo_sem_erros_nem_avisos(self):
        r = self.verificar()
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("0 erro(s), 0 aviso(s)", r.stdout)

    def test_lacunas_nao_contam_como_aviso(self):
        r = self.verificar()
        self.assertRegex(r.stdout, r"LACUNA \d\d-")
        self.assertNotRegex(r.stdout, r"AVISO .*pendência")


class Ajustes(Base):
    def erros(self) -> str:
        r = self.verificar()
        return r.stdout

    def test_triagem_com_nao(self):
        self.editar(f"ajustes/{AJ}", "| Sim — esforço 2 |", "| Não |")
        self.assertIn("triagem com resposta diferente de Sim", self.erros())

    def test_out_of_scope_diferente(self):
        self.editar(f"ajustes/{AJ}", "**Out of Scope** (transcrito do item 3):\n\n- Não exibe quem reservou o horário.", "**Out of Scope** (transcrito do item 3):\n\n- Não exibe outra coisa.")
        self.assertIn("Out of Scope do item 5 não é idêntico", self.erros())

    def test_out_of_scope_generico(self):
        self.editar(f"ajustes/{AJ}", "- Não exibe quem reservou o horário.\n", "- Não inclui outras melhorias futuras.\n")
        self.assertIn("Out of Scope genérico", self.erros())

    def test_cenario_com_termo_vago(self):
        self.editar(f"ajustes/{AJ}", "Então sou levado à tela de confirmação da reserva", "Então funciona corretamente")
        self.assertIn("termo vago", self.erros())

    def test_aprovado_com_autoverificacao_em_falha(self):
        self.editar(f"ajustes/{AJ}", "| 4. Limites: Out of Scope específico, idêntico nos itens 3 e 5 | Passa |", "| 4. Limites: Out of Scope específico, idêntico nos itens 3 e 5 | Falha |")
        self.assertIn("aprovado com autoverificação sem 'Passa'", self.erros())

    def test_sem_evidencia(self):
        t = (self.dir / "ajustes" / AJ).read_text(encoding="utf-8")
        linhas = [l for l in t.splitlines() if l.startswith("| ") and "Gravação" in l or "Dado de uso" in l]
        self.assertTrue(linhas)
        p = self.dir / "ajustes" / AJ
        p.write_text(re.sub(r"(## 1\. Problema e evidência.*?\| :--- \| :--- \| :--- \|\n)(.*?)(\n\n)", r"\1| | | |\3", t, count=1, flags=re.S), encoding="utf-8")
        self.assertIn("sem evidência com descrição e fonte", self.erros())


class Escalonamento(Base):
    def escalonar(self, *extra: str) -> subprocess.CompletedProcess:
        return rodar("escalonar", str(self.dir), AJ, *extra)

    ARGS = ("--gatilho", "permissoes-ou-regra-condicional", "--por", "Helena", "--motivo", "A regra passou a variar por tipo de contrato")

    def test_fluxo_completo(self):
        r = self.escalonar(*self.ARGS)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.dir / "00-insumos/originais/documentos/AJ-01-parcial.md").is_file())
        insumo = (self.dir / "00-insumos/AJ-01-escalonado.md").read_text(encoding="utf-8")
        self.assertIn("**Gatilho:** `permissoes-ou-regra-condicional`", insumo)
        self.assertIn("**Validação:** Pendente", insumo)
        self.assertIn("## Fatos e evidências observadas", insumo)
        self.assertNotIn("O que é suposição", insumo.split("## Hipótese")[0])
        self.assertIn("Escalonado para a trilha expressa", (self.dir / "ajustes" / AJ).read_text(encoding="utf-8"))
        self.assertIn("decidido por Helena", (self.dir / "aprovacoes.md").read_text(encoding="utf-8"))
        self.assertIn("Expressa (escalonado de AJ-01)", (self.dir / "contexto.md").read_text(encoding="utf-8"))
        v = self.verificar()
        self.assertEqual(v.returncode, 0, v.stdout)

    def test_segunda_execucao_nao_altera(self):
        self.assertEqual(self.escalonar(*self.ARGS).returncode, 0)
        r = self.escalonar(*self.ARGS)
        self.assertEqual(r.returncode, 1)
        self.assertIn("já está escalonado", r.stderr)

    def test_exige_decisor(self):
        r = self.escalonar("--gatilho", "dado-pessoal", "--motivo", "x")
        self.assertEqual(r.returncode, 2)

    def test_gatilho_invalido(self):
        r = self.escalonar("--gatilho", "qualquer", "--por", "Helena", "--motivo", "x")
        self.assertEqual(r.returncode, 2)
        self.assertIn("Gatilho inválido", r.stderr)

    def test_verificar_acusa_insumo_ausente(self):
        self.escalonar(*self.ARGS)
        (self.dir / "00-insumos/AJ-01-escalonado.md").unlink()
        v = self.verificar()
        self.assertEqual(v.returncode, 1)
        self.assertIn("falta 00-insumos/AJ-01-escalonado.md", v.stdout)


class DecisaoDeInterface(Base):
    def test_kr_inexistente(self):
        self.editar(f"design/decisoes/{DI}", "| KR1 |", "| KR9 |")
        self.assertIn("cita KR9", self.verificar().stdout)

    def test_uma_opcao(self):
        self.editar(f"design/decisoes/{DI}", "| B — Reter o horário", "| Opção B — Reter o horário")
        self.assertIn("1 opção(ões); o mínimo é 2", self.verificar().stdout)

    def test_aprovada_sem_registro(self):
        self.editar(f"design/decisoes/{DI}", "| **Situação** | Proposta |", "| **Situação** | Aprovada |")
        self.assertIn("DI-01 não consta em aprovacoes.md", self.verificar().stdout)

    def test_fundamento_sem_fonte(self):
        self.editar(f"design/decisoes/{DI}", "| E011, E012 |", "| sem fonte |")
        self.assertIn("sem evidência, arquivo de origem ou marca", self.verificar().stdout)


class Andamento(Base):
    def test_modulo_sem_aprovacao_parado(self):
        self.editar("aprovacoes.md", "| 3 — Modelagem | Product Manager | Helena (acumula o papel) | 2026-11-04 |", "| 3 — Modelagem | Product Manager | Helena (acumula o papel) | |")
        antigo = time.time() - 60 * 86400
        os.utime(self.dir / "03-modelagem.md", (antigo, antigo))
        r = self.verificar("--parado-dias", "14")
        self.assertRegex(r.stdout, r"AVISO\s+03-modelagem\.md: sem aprovação registrada há \d+ dias")
        self.assertEqual(r.returncode, 0, "aviso de módulo parado não deve gerar erro")

    def test_modulo_seguinte_nao_iniciado(self):
        (self.dir / "04-feature-frames.md").unlink()
        r = self.verificar("--parado-dias", "0")
        self.assertIn("Módulo 3 aprovado em 2026-11-04 e o Módulo 4 não foi iniciado", r.stdout)

    def test_aprovado_com_pendencia_nao_registrada(self):
        self.editar("aprovacoes.md", "| Esforço de FF-02 a confirmar com o esquema do banco |", "| — |")
        r = self.verificar()
        self.assertIn("aprovado com", r.stdout)
        self.assertIn("sem registro em 'Pendências aceitas'", r.stdout)

    def test_parametro_invalido(self):
        self.assertEqual(rodar("verificar", str(self.dir), "--parado-dias", "x").returncode, 2)


class PMStudio(Base):
    """Exportação para o PMStudio e checagem de aderência (docs/integracao-pmstudio.md)."""

    def exportar(self, *extra: str) -> subprocess.CompletedProcess:
        return rodar("exportar-pmstudio", str(self.dir), *extra)

    def test_exporta_exemplo(self):
        import json
        saida = Path(self._tmp.name) / "saida"
        r = self.exportar("--saida", str(saida))
        self.assertEqual(r.returncode, 0, r.stdout)
        dados = json.loads((saida / "export.json").read_text(encoding="utf-8"))
        self.assertEqual(dados["schema"], "pmstudio-import/0.1")
        self.assertEqual(dados["initiative"]["external_ref"], "discovery:exemplo-reserva-salas")
        krs = {k["code"]: k for o in dados["objectives"] for k in o["key_results"]}
        self.assertEqual(krs["KR1"]["direction"], "decrease")
        self.assertEqual(krs["KR1"]["target_value"], 0.0)
        self.assertEqual(krs["KR2"]["unit"], "percent")
        self.assertIsNone(krs["KR3"]["target_value"], "KR de Instrumentação entra sem meta")
        entregas = {d["code"]: d for d in dados["deliveries"]}
        self.assertEqual(entregas["FF-01"]["horizon"], "now")
        self.assertEqual(entregas["FF-04"]["horizon"], "next")
        self.assertEqual(entregas["FF-01"]["delivery_type"], "milestone")
        for nome in ("initiatives.csv", "objectives.csv", "key_results.csv", "deliveries.csv", "lever_values.csv"):
            self.assertTrue((saida / nome).is_file(), nome)

    def test_checar_nao_grava(self):
        r = self.exportar("--checar")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertFalse((self.dir / "pmstudio").exists())

    def test_alavanca_fora_da_secao_portfolio(self):
        self.editar("02-estrategia.md", "| Mensal | Confiabilidade da reserva |", "| Mensal | Alavanca inexistente |")
        self.assertEqual(self.exportar("--checar").returncode, 1)
        r = self.verificar()
        self.assertEqual(r.returncode, 1)
        self.assertIn("aponta a alavanca 'Alavanca inexistente'", r.stdout)

    def test_direcao_invalida(self):
        self.editar("02-estrategia.md", "| Menor é melhor | contagem |", "| Para baixo | contagem |")
        self.assertIn("Direção 'Para baixo'", self.exportar("--checar").stdout)

    def test_direcao_inferida(self):
        self.editar("02-estrategia.md", "| Menor é melhor | contagem |", "| — | contagem |")
        r = self.exportar("--checar")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("KR1 sem Direção; inferida como decrease", r.stdout)

    def test_tipo_de_entrega_invalido(self):
        self.editar("04-feature-frames.md", "| **Tipo de entrega** | Melhoria |", "| **Tipo de entrega** | Épico |")
        self.assertIn("Tipo de entrega 'Épico'", self.exportar("--checar").stdout)

    def test_sem_secao_portfolio(self):
        p = self.dir / "contexto.md"
        t = p.read_text(encoding="utf-8")
        p.write_text(t[:t.index("## Portfólio (PMStudio)")], encoding="utf-8")
        self.assertEqual(self.exportar("--checar").returncode, 1)
        self.assertEqual(self.verificar().returncode, 0, "sem a seção, verificar não confere o PMStudio")

    def test_campo_obrigatorio_vazio(self):
        self.editar("contexto.md", "- **Fase:** Em produção", "- **Fase:**")
        self.assertIn("'Fase' vazio", self.exportar("--checar").stdout)

    def test_valor_por_alavanca(self):
        import json
        self.editar("contexto.md", "- **Tipo de valor:** A definir", "- **Tipo de valor:** Monetário")
        self.editar("produto/business-case.md", "## Custo",
                    "## Valor por alavanca\n\n| Alavanca | Ano | Potencial | Meta | Fonte |\n| :--- | :--- | :--- | :--- | :--- |\n"
                    "| Eficiência da recepção | 2027 | 120.000 | 90.000 | [informado por Helena] |\n\n## Custo")
        saida = Path(self._tmp.name) / "saida"
        r = self.exportar("--saida", str(saida))
        self.assertEqual(r.returncode, 0, r.stdout)
        valores = json.loads((saida / "export.json").read_text(encoding="utf-8"))["lever_values"]
        self.assertEqual(valores, [{"lever": "Eficiência da recepção", "year": 2027, "potential": 120000.0, "target": 90000.0, "captured": None}])

    def test_valor_com_tipo_nao_monetario(self):
        self.editar("produto/business-case.md", "## Custo",
                    "## Valor por alavanca\n\n| Alavanca | Ano | Potencial | Meta | Fonte |\n| :--- | :--- | :--- | :--- | :--- |\n"
                    "| Eficiência da recepção | 2027 | 120.000 | 90.000 | [informado por Helena] |\n\n## Custo")
        self.assertIn("o Tipo de valor não é Monetário", self.exportar("--checar").stdout)


ARB_VALIDA = """# Arbitragens

Registro cumulativo das divergências entre agentes-persona levadas ao `source-guardian`.

## ARB-01 — Retenção do horário na confirmação

| | |
| :--- | :--- |
| **Item em disputa** | Comportamento de T-02 quando dois membros escolhem o mesmo horário (FF-02) |
| **Personas** | product-designer, technical-reference |
| **Decisor** | Helena e Bianca |
| **Situação** | Proposta |

### Posições

| Persona | Posição | Fundamento | Fonte |
| :--- | :--- | :--- | :--- |
| product-designer | Reter o horário ao abrir T-02 | Prevenção de erro; E005 | E005 |
| technical-reference | Detectar na confirmação | Retenção exige expiração e novo estado; time de três pessoas | E011, E012 |

### Opções

| Opção | Ganha | Sacrifica | Quem sustenta |
| :--- | :--- | :--- | :--- |
| A — Detectar na confirmação | Cabe no prazo | O membro descobre o conflito no último passo | technical-reference |
| B — Reter o horário | Conflito não ocorre no último passo | Mais esforço no back-end | product-designer |

### Critérios

Prazo do trimestre (E012) e proteção do KR1 pelo bloqueio no servidor (FF-02).

### Recomendação

Opção A: o KR1 é protegido no servidor em ambas; B acrescenta esforço sem alterar a meta. Não foi possível avaliar a frequência de escolhas simultâneas.

### Decisão humana

| | |
| :--- | :--- |
| **Decisão** | DECISAO |
| **Pessoa** | PESSOA |
| **Data** | DATA |
"""


class Arbitragem(Base):
    def escrever(self, decisao="Pendente", pessoa="", data=""):
        texto = ARB_VALIDA.replace("DECISAO", decisao).replace("PESSOA", pessoa).replace("DATA", data)
        (self.dir / "arbitragens.md").write_text(texto, encoding="utf-8")

    def test_arbitragem_valida_com_decisao_pendente(self):
        self.escrever()
        r = self.verificar()
        self.assertIn("1 arbitragens", r.stdout)
        self.assertNotRegex(r.stdout, r"ERRO\s+arbitragens")

    def test_uma_posicao(self):
        self.escrever()
        self.editar("arbitragens.md", "| technical-reference | Detectar na confirmação | Retenção exige expiração e novo estado; time de três pessoas | E011, E012 |\n", "")
        self.assertIn("1 posição(ões); o mínimo é 2", self.verificar().stdout)

    def test_posicao_sem_fonte(self):
        self.escrever()
        self.editar("arbitragens.md", "| product-designer | Reter o horário ao abrir T-02 | Prevenção de erro; E005 | E005 |",
                    "| product-designer | Reter o horário ao abrir T-02 | Prevenção de erro | sem fonte |")
        self.assertIn("posição de 'product-designer' sem evidência", self.verificar().stdout)

    def test_posicao_nao_informada_e_aceita(self):
        self.escrever()
        self.editar("arbitragens.md", "| technical-reference | Detectar na confirmação | Retenção exige expiração e novo estado; time de três pessoas | E011, E012 |",
                    "| technical-reference | [posição não informada] | | [posição não informada] |")
        self.assertNotRegex(self.verificar().stdout, r"ERRO\s+arbitragens")

    def test_decisao_sem_registro_em_aprovacoes(self):
        self.escrever("A — Detectar na confirmação", "Helena", "2026-11-04")
        self.assertIn("ARB-01 não consta em aprovacoes.md", self.verificar().stdout)

    def test_decisao_registrada(self):
        self.escrever("A — Detectar na confirmação", "Helena", "2026-11-04")
        self.editar("aprovacoes.md", "| DEC-01 | Recorte do MVP: FF-01, FF-02 e FF-03 (opção A) | Helena e Bianca | 2026-11-04 |",
                    "| DEC-01 | Recorte do MVP: FF-01, FF-02 e FF-03 (opção A) | Helena e Bianca | 2026-11-04 |\n| ARB-01 | T-02 detecta o conflito na confirmação (opção A) | Helena e Bianca | 2026-11-04 |")
        self.assertNotRegex(self.verificar().stdout, r"ERRO\s+arbitragens")

    def test_decisao_sem_pessoa_e_data(self):
        self.escrever("A — Detectar na confirmação")
        saida = self.verificar().stdout
        self.assertIn("decisão registrada sem 'Pessoa'", saida)
        self.assertIn("decisão registrada sem 'Data'", saida)

    def test_modelo_nao_preenchido(self):
        shutil.copy(RAIZ / "templates" / "arbitragem.md", self.dir / "arbitragens.md")
        self.assertIn("arbitragens.md: campos do modelo não preenchidos", self.verificar().stdout)


class ConversaoNaoValidada(Base):
    def test_citar_marca_evidencia_de_conversao_nao_validada(self):
        ins = self.dir / "00-insumos"
        (ins / "originais").mkdir(exist_ok=True)
        (ins / "originais" / "gravacao.mp3").write_bytes(b"x")
        (ins / "conversao.md").write_text(
            "# Conversão da gravação\n\n> **Origem:** `originais/gravacao.mp3` · **Tipo:** Áudio · **Método:** transcrição · **Validação:** Pendente\n\nFala literal da gravação.\n",
            encoding="utf-8")
        self.assertEqual(rodar("numerar", str(self.dir)).returncode, 0)
        self.editar("evidencias.md", "| D2:L0007 |", "| D2:L0007, D3:L0001 |")
        saida = rodar("citar", str(self.dir), "--evidencias").stdout
        self.assertIn("[conversão não validada: D3 (conversao.md)]", saida)

    def test_citar_sem_conversao_nao_marca(self):
        self.assertNotIn("conversão não validada", rodar("citar", str(self.dir), "--evidencias").stdout)


if __name__ == "__main__":
    unittest.main()
