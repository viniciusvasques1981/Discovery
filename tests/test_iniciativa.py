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


if __name__ == "__main__":
    unittest.main()
