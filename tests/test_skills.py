"""Pruebas de las skills, los diagramas y el script de renderizado.

Uso (desde la raíz del repositorio):

    python3 -m unittest discover -s tests -v

Las pruebas que necesitan Mermaid CLI o PlantUML se saltan si no están instalados (lo indican en la salida).
Con DIAGRAM_TESTS_STRICT=1 fallan en lugar de saltarse. Variables reconocidas: MMDC, MMDC_PUPPETEER_CONFIG,
PLANTUML_JAR (las mismas que usa render-diagrams.sh).

Solo usa la biblioteca estándar.
"""

import os
import re
import shutil
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / ".apm" / "skills"
DOCS = ROOT / "docs" / "architecture"
SCRIPT = SKILLS / "architecture-documentation" / "scripts" / "render-diagrams.sh"
WRAPPER = ROOT / "scripts" / "render-diagrams.sh"

NEW_SKILLS = ["c4-architecture", "mermaid-diagrams", "plantuml-diagrams", "architecture-documentation"]
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
ADR_SECTIONS = ["Contexto", "Problema", "Decisión", "Alternativas consideradas", "Consecuencias"]
STRICT = os.environ.get("DIAGRAM_TESTS_STRICT") == "1"

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
FENCE_RE = re.compile(r"^```(\w*)\n(.*?)^```", re.S | re.M)
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")


# --- Utilidades -------------------------------------------------------------------------------------

def parse_frontmatter(text):
    """Frontmatter de una línea por clave. Devuelve (dict, errores).

    Marca como error los valores sin comillas que YAML no leería como texto plano (p. ej. con ": ").
    """
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None, ["falta el bloque de frontmatter (--- ... ---) al inicio"]
    data, errors = {}, []
    for n, line in enumerate(m.group(1).splitlines(), start=2):
        if not line.strip() or line.startswith((" ", "\t", "#")):
            continue
        key, sep, value = line.partition(":")
        if not sep:
            errors.append(f"línea {n}: no es 'clave: valor'")
            continue
        key, value = key.strip(), value.strip()
        if value[:1] in ('"', "'"):
            if len(value) < 2 or value[-1] != value[0]:
                errors.append(f"línea {n}: comillas sin cerrar en '{key}'")
            value = value[1:-1]
        elif value:
            if ": " in value or " #" in value or value[0] in "[]{}&*!|>%@`,":
                errors.append(f"línea {n}: el valor de '{key}' debe ir entre comillas (YAML inválido)")
        data[key] = value
    return data, errors


def markdown_files():
    files = list(SKILLS.rglob("*.md")) + list(DOCS.rglob("*.md"))
    files += [ROOT / "README.md", ROOT / "AGENTS.md"]
    return sorted(f for f in files if f.exists())


def strip_fences(text):
    return FENCE_RE.sub("", text)


def fenced_blocks(lang):
    """(archivo, índice, código) de cada bloque ```lang de las skills."""
    out = []
    for f in sorted(SKILLS.rglob("*.md")):
        for i, m in enumerate(b for b in FENCE_RE.finditer(f.read_text(encoding="utf-8")) if b.group(1) == lang):
            out.append((f, i, m.group(2)))
    return out


def find_mmdc():
    candidate = os.environ.get("MMDC") or shutil.which("mmdc")
    return candidate if candidate and shutil.which(candidate) else None


def plantuml_cmd():
    jar = os.environ.get("PLANTUML_JAR")
    if jar and Path(jar).is_file() and shutil.which("java"):
        return ["java", "-Djava.awt.headless=true", "-jar", jar]
    if shutil.which("plantuml"):
        return ["plantuml"]
    return None


def run_script(*args, env=None):
    return subprocess.run(["bash", str(SCRIPT), *args], cwd=ROOT, capture_output=True, text=True,
                          env=env or os.environ.copy(), timeout=600)


class ToolsMixin:
    def require(self, ok, what):
        if ok:
            return
        msg = f"{what} no está instalado"
        if STRICT:
            self.fail(msg + " (DIAGRAM_TESTS_STRICT=1)")
        self.skipTest(msg)

    def require_mmdc(self):
        self.require(find_mmdc(), "Mermaid CLI (mmdc)")

    def require_plantuml(self):
        self.require(plantuml_cmd(), "PlantUML (plantuml o PLANTUML_JAR)")


# --- Frontmatter y estándar Agent Skills ------------------------------------------------------------

class TestFrontmatter(unittest.TestCase):
    def test_skills_siguen_el_estandar(self):
        skills = sorted(p for p in SKILLS.iterdir() if p.is_dir())
        self.assertTrue(skills, "no hay skills en .apm/skills/")
        for d in skills:
            with self.subTest(skill=d.name):
                skill_md = d / "SKILL.md"
                self.assertTrue(skill_md.is_file(), "falta SKILL.md")
                text = skill_md.read_text(encoding="utf-8")
                data, errors = parse_frontmatter(text)
                self.assertEqual(errors, [])
                self.assertLessEqual(set(data) - ALLOWED_KEYS, set(), "claves no estándar")
                self.assertEqual(data.get("name"), d.name, "name debe coincidir con la carpeta")
                self.assertRegex(data["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
                self.assertLessEqual(len(data["name"]), 64)
                self.assertTrue(data.get("description"), "falta description")
                self.assertLessEqual(len(data["description"]), 1024)
                self.assertLessEqual(len(data.get("compatibility", "")), 500)
                body = FRONTMATTER_RE.sub("", text).strip()
                self.assertGreater(len(body.splitlines()), 10, "SKILL.md sin instrucciones")
                self.assertLess(len(body.splitlines()), 500, "SKILL.md demasiado largo: usa references/")

    def test_frontmatter_de_todas_las_primitivas_es_valido(self):
        for f in sorted((ROOT / ".apm").rglob("*.md")):
            text = f.read_text(encoding="utf-8")
            if not text.startswith("---\n"):
                continue
            with self.subTest(archivo=str(f.relative_to(ROOT))):
                data, errors = parse_frontmatter(text)
                self.assertEqual(errors, [])
                self.assertTrue(data.get("description"), "falta description")


# --- Estructura ---------------------------------------------------------------------------------------

class TestEstructura(unittest.TestCase):
    def test_skills_nuevas_completas(self):
        for name in NEW_SKILLS:
            with self.subTest(skill=name):
                d = SKILLS / name
                self.assertTrue((d / "SKILL.md").is_file())
                refs = list((d / "references").glob("*.md"))
                self.assertTrue(refs, "sin archivos en references/")

    def test_scripts_ejecutables(self):
        for f in (SCRIPT, WRAPPER):
            with self.subTest(script=str(f.relative_to(ROOT))):
                self.assertTrue(f.is_file())
                self.assertTrue(f.stat().st_mode & stat.S_IXUSR, "sin permiso de ejecución")

    def test_estructura_de_docs_architecture(self):
        self.assertTrue((DOCS / "README.md").is_file())
        for sub in ("mermaid", "plantuml", "decisions", "generated"):
            self.assertTrue((DOCS / sub).is_dir(), f"falta docs/architecture/{sub}/")
        for sub, ext in (("mermaid", ".mmd"), ("plantuml", ".puml")):
            for f in (DOCS / sub).rglob("*"):
                if f.is_file() and not f.name.startswith("."):
                    with self.subTest(archivo=str(f.relative_to(ROOT))):
                        self.assertEqual(f.suffix, ext, f"en {sub}/ solo van archivos {ext}")

    def test_plantuml_un_diagrama_por_archivo(self):
        for f in sorted((DOCS / "plantuml").rglob("*.puml")):
            with self.subTest(archivo=f.name):
                text = f.read_text(encoding="utf-8")
                self.assertEqual(len(re.findall(r"^@startuml\s*$", text, re.M)), 1,
                                 "un solo @startuml, sin nombre")


# --- Referencias ------------------------------------------------------------------------------------

class TestReferencias(unittest.TestCase):
    def test_enlaces_markdown_relativos_existen(self):
        for f in markdown_files():
            for target in LINK_RE.findall(strip_fences(f.read_text(encoding="utf-8"))):
                if re.match(r"^[a-z]+:", target) or target.startswith("#"):
                    continue
                with self.subTest(archivo=str(f.relative_to(ROOT)), enlace=target):
                    self.assertTrue((f.parent / target.split("#")[0]).exists(), "enlace roto")

    def test_rutas_de_las_skills_existen(self):
        pattern = re.compile(r"`((?:references|scripts|assets)/[\w./-]+)`")
        for d in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            for f in d.rglob("*.md"):
                for rel in pattern.findall(f.read_text(encoding="utf-8")):
                    with self.subTest(skill=d.name, ruta=rel):
                        self.assertTrue((d / rel).exists(), "ruta citada que no existe en la skill")

    def test_skills_citadas_existen(self):
        known = {p.name for p in SKILLS.iterdir() if p.is_dir()}
        pattern = re.compile(r"skills?\s+`([a-z0-9-]+)`")
        for f in [*SKILLS.rglob("*.md"), *(ROOT / ".apm" / "agents").glob("*.md"),
                  *(ROOT / ".apm" / "instructions").glob("*.md")]:
            for name in pattern.findall(f.read_text(encoding="utf-8")):
                with self.subTest(archivo=str(f.relative_to(ROOT)), skill=name):
                    self.assertIn(name, known)

    def test_svg_generados_enlazados_desde_el_readme(self):
        readme = (DOCS / "README.md").read_text(encoding="utf-8")
        for svg in sorted((DOCS / "generated").rglob("*.svg")):
            rel = svg.relative_to(DOCS).as_posix()
            with self.subTest(svg=rel):
                self.assertIn(rel, readme, "SVG no enlazado desde docs/architecture/README.md")


# --- ADR ----------------------------------------------------------------------------------------------

class TestADR(unittest.TestCase):
    def test_adr_tienen_la_estructura(self):
        adrs = sorted((DOCS / "decisions").glob("*.md"))
        self.assertTrue(adrs, "no hay ADR")
        numbers = []
        for f in adrs:
            with self.subTest(adr=f.name):
                self.assertRegex(f.name, r"^\d{4}-[a-z0-9-]+\.md$")
                numbers.append(int(f.name[:4]))
                text = f.read_text(encoding="utf-8")
                self.assertRegex(text, r"(?m)^- Estado: \S")
                self.assertRegex(text, r"(?m)^- Fecha: \d{4}-\d{2}-\d{2}$")
                headings = re.findall(r"(?m)^## (.+)$", text)
                for section in ADR_SECTIONS:
                    self.assertIn(section, headings)
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)), "numeración con huecos o repetida")


# --- Sintaxis de los ejemplos de las skills ------------------------------------------------------------

class TestEjemplosDeLasSkills(ToolsMixin, unittest.TestCase):
    def test_hay_ejemplos_de_cada_tipo(self):
        mermaid = "\n".join(code for _, _, code in fenced_blocks("mermaid"))
        for kw in ("flowchart", "sequenceDiagram", "classDiagram", "stateDiagram-v2", "erDiagram",
                   "architecture-beta", "gitGraph"):
            with self.subTest(mermaid=kw):
                self.assertIn(kw, mermaid)
        plantuml = "\n".join(code for _, _, code in fenced_blocks("plantuml"))
        for kw in ("participant", "class ", "[Controlador", "node ", "start", "[*] -->", "usecase",
                   "C4_Context", "C4_Container", "C4_Component", "C4_Dynamic", "C4_Deployment"):
            with self.subTest(plantuml=kw):
                self.assertIn(kw, plantuml)

    def test_ejemplos_mermaid_validos(self):
        self.require_mmdc()
        mmdc = find_mmdc()
        with tempfile.TemporaryDirectory() as tmp:
            for f, i, code in fenced_blocks("mermaid"):
                with self.subTest(archivo=str(f.relative_to(ROOT)), bloque=i):
                    src, out = Path(tmp, "e.mmd"), Path(tmp, "e.svg")
                    src.write_text(code, encoding="utf-8")
                    cmd = [mmdc, "-q", "-t", "neutral", "-i", str(src), "-o", str(out)]
                    if os.environ.get("MMDC_PUPPETEER_CONFIG"):
                        cmd += ["-p", os.environ["MMDC_PUPPETEER_CONFIG"]]
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
                    self.assertEqual(r.returncode, 0, r.stderr[-800:])

    def test_ejemplos_plantuml_validos(self):
        self.require_plantuml()
        layout = [] if shutil.which("dot") else ["-Playout=smetana"]
        with tempfile.TemporaryDirectory() as tmp:
            for f, i, code in fenced_blocks("plantuml"):
                with self.subTest(archivo=str(f.relative_to(ROOT)), bloque=i):
                    src = Path(tmp, f"e{i}.puml")
                    src.write_text(code, encoding="utf-8")
                    r = subprocess.run([*plantuml_cmd(), "-tsvg", "-failfast2", *layout, "-o", tmp, str(src)],
                                       capture_output=True, text=True, timeout=180)
                    self.assertEqual(r.returncode, 0, (r.stdout + r.stderr)[-800:])


# --- Script de renderizado --------------------------------------------------------------------------

MERMAID_OK = "flowchart LR\n  a[Origen] --> b[Destino]\n"
PLANTUML_OK = "@startuml\nA -> B : hola\n@enduml\n"


class TestScriptDeRenderizado(ToolsMixin, unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        for sub in ("mermaid", "plantuml", "generated"):
            (self.root / sub).mkdir()

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def test_documentacion_del_repo_al_dia(self):
        """Sintaxis, SVG presentes, sin editar a mano, al día y sin huérfanos en docs/architecture/."""
        self.require_mmdc()
        self.require_plantuml()
        r = run_script("--check")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_renderiza_svg_con_huella_y_check_pasa(self):
        self.require_mmdc()
        self.require_plantuml()
        self.write("mermaid/sub/flujo.mmd", MERMAID_OK)
        self.write("plantuml/secuencia.puml", PLANTUML_OK)
        r = run_script("--root", str(self.root))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for rel in ("generated/mermaid/sub/flujo.svg", "generated/plantuml/secuencia.svg"):
            with self.subTest(svg=rel):
                text = (self.root / rel).read_text(encoding="utf-8")
                self.assertIn("<svg", text)
                self.assertRegex(text.splitlines()[-1], r"render-diagrams: .*source-sha256=[0-9a-f]{64} svg-sha256=[0-9a-f]{64}")
        self.assertEqual(run_script("--check", "--root", str(self.root)).returncode, 0)

    def test_detecta_sintaxis_invalida(self):
        self.require_plantuml()
        self.write("plantuml/rota.puml", "@startuml\nclass A {\n  +x : int\n@enduml\n")
        r = run_script("--check", "--root", str(self.root))
        self.assertEqual(r.returncode, 1)
        self.assertIn("sintaxis inválida", r.stderr)

    def test_detecta_svg_desactualizado_y_editado_a_mano(self):
        self.require_plantuml()
        src = self.write("plantuml/secuencia.puml", PLANTUML_OK)
        self.assertEqual(run_script("--root", str(self.root)).returncode, 0)
        svg = self.root / "generated/plantuml/secuencia.svg"

        svg.write_text(svg.read_text(encoding="utf-8").replace("<svg", '<svg data-x="1"', 1), encoding="utf-8")
        r = run_script("--check", "--root", str(self.root))
        self.assertEqual(r.returncode, 1)
        self.assertIn("editado a mano", r.stderr)

        self.assertEqual(run_script("--root", str(self.root)).returncode, 0)
        src.write_text(PLANTUML_OK.replace("hola", "adiós"), encoding="utf-8")
        r = run_script("--check", "--root", str(self.root))
        self.assertEqual(r.returncode, 1)
        self.assertIn("desactualizado", r.stderr)

    def test_detecta_huerfanos_y_archivos_inesperados(self):
        self.write("generated/mermaid/viejo.svg", "<svg/>\n")
        self.write("generated/notas.txt", "x\n")
        r = run_script("--check", "--root", str(self.root))
        self.assertEqual(r.returncode, 1)
        self.assertIn("SVG huérfano", r.stderr)
        self.assertIn("archivo inesperado", r.stderr)

    def test_prune_solo_borra_svg_generados_por_el_script(self):
        self.require_plantuml()
        self.write("plantuml/secuencia.puml", PLANTUML_OK)
        self.assertEqual(run_script("--root", str(self.root)).returncode, 0)
        (self.root / "plantuml/secuencia.puml").unlink()
        self.write("generated/plantuml/ajeno.svg", "<svg/>\n")
        r = run_script("--prune", "--root", str(self.root))
        self.assertFalse((self.root / "generated/plantuml/secuencia.svg").exists(), "no borró el huérfano propio")
        self.assertTrue((self.root / "generated/plantuml/ajeno.svg").exists(), "borró un SVG sin huella")
        self.assertEqual(r.returncode, 1, "el SVG sin huella debe seguir reportándose")

    def test_falta_herramienta_sale_con_2(self):
        self.write("mermaid/flujo.mmd", MERMAID_OK)
        env = {k: v for k, v in os.environ.items() if k not in ("MMDC", "PLANTUML_JAR")}
        env["PATH"] = "/usr/bin:/bin"
        r = run_script("--check", "--root", str(self.root), env=env)
        self.assertEqual(r.returncode, 2)
        self.assertIn("mmdc", r.stderr)

    def test_opciones_invalidas_salen_con_2(self):
        self.assertEqual(run_script("--check", "--prune", "--root", str(self.root)).returncode, 2)
        self.assertEqual(run_script("--root", str(self.root / "no-existe")).returncode, 2)
        self.assertEqual(run_script("--desconocida").returncode, 2)

    def test_envoltorio_de_la_raiz_delega_en_la_skill(self):
        r = subprocess.run(["bash", str(WRAPPER), "--help"], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0)
        self.assertIn("render-diagrams.sh", r.stdout)


if __name__ == "__main__":
    unittest.main()
