# ai-tools

Paquete [APM](https://github.com/microsoft/apm) con agentes de IA para trabajar con
[GitHub Spec Kit](https://github.com/github/spec-kit) (Spec-Driven Development) y skills de git y de
documentación de arquitectura (C4, Mermaid, PlantUML, ADR) para Claude Code, GitHub Copilot, OpenCode y Kiro.

La arquitectura del propio paquete está documentada con estas skills en [docs/architecture/](docs/architecture/README.md).

## Agentes

| Agente | Rol | Comandos de Spec Kit |
|---|---|---|
| `speckit-product` | Product Owner: qué y por qué | `specify`, `clarify`, `checklist` |
| `speckit-architect` | Arquitecto: cómo técnico | `constitution`, `plan`, `tasks`, `analyze` |
| `speckit-developer` | Desarrollador | `implement` |
| `speckit-tester` | QA | `converge` |

Flujo: product → architect → developer → tester. Si `converge` encuentra brechas, vuelve a developer.

## Skills

| Skill | Para qué |
|---|---|
| `git-speckit` | Política git del flujo: rama por feature desde `main`, Conventional Commits, PR con squash merge. Push, PR, merge y tags requieren confirmación. Incluye configuración para la extensión git de Spec Kit. |
| `architecture-documentation` | Coordina `docs/architecture/` (README, diagramas, ADR) y trae el script que valida y renderiza los diagramas a SVG. |
| `c4-architecture` | Inventario arquitectónico desde el código y diagramas C4: contexto, contenedores, componentes, dinámico y despliegue. |
| `mermaid-diagrams` | Diagramas `.mmd`: flowchart, secuencia, clases, estados, ER, arquitectura y git graph. |
| `plantuml-diagrams` | Diagramas `.puml`: secuencia, clases, componentes, despliegue, actividad, estados, casos de uso y C4-PlantUML. |

Las skills siguen el estándar Agent Skills (`SKILL.md` breve y detalles en `references/`) y no dependen de ninguna
herramienta concreta. `speckit-architect` usa `architecture-documentation` para documentar la arquitectura.

## Uso

Requisitos: [APM CLI](https://github.com/microsoft/apm) y, en el proyecto donde se usen los agentes,
Spec Kit inicializado (`specify init . --integration <claude|opencode|kiro-cli>`).

```bash
apm compile --validate                     # valida las primitivas
python3 scripts/check-agents.py            # comprueba las convenciones de los agentes
python3 -m unittest discover -s tests -v   # pruebas de skills, diagramas y script de renderizado
apm install                                # despliega agentes, skills e instrucción en .claude/, .github/, .agents/, .opencode/ y .kiro/
```

Los agentes se editan en `.apm/agents/`. Las carpetas desplegadas son generadas y están en `.gitignore`.

### Instalar en otro proyecto

```bash
apm install juantonguino/ai-tools#v0.2.0                                         # paquete completo
apm install juantonguino/ai-tools/.apm/skills/git-speckit#v0.2.0                 # solo una skill
apm install juantonguino/ai-tools/.apm/skills/architecture-documentation#v0.2.0
apm install -g juantonguino/ai-tools#v0.2.0                                      # global, para todos tus proyectos
```

Fija la versión con `#vX.Y.Z`; sin ella se instala lo último de `main`. Las skills de arquitectura están desde
`v0.2.0`; `v0.1.0` solo trae los agentes y `git-speckit`.

Para la documentación de arquitectura instala las cuatro skills (`architecture-documentation` coordina a las otras
tres) o el paquete completo.

Si el proyecto tiene carpetas de varias herramientas (`.claude/`, `.opencode/`, `.kiro/`…) y su `apm.yml` no define
`targets`, APM se detiene con `Multiple harnesses detected`. Indica cuáles usar:

```bash
apm install juantonguino/ai-tools#v0.1.0 --target claude,opencode
```

### OpenCode

`apm install` despliega los agentes en `.opencode/agents/`, pero no la instrucción que coordina el flujo
(`speckit-flujo`): OpenCode lee sus instrucciones desde `AGENTS.md`, y ese archivo lo genera `apm compile`.
En el proyecto donde uses los agentes, ejecuta después de instalar:

```bash
apm compile
```

Si el proyecto ya tiene un `AGENTS.md` escrito a mano, APM no lo sobrescribe (avisa con `Protected AGENTS.md`).
En ese caso, copia en tu `AGENTS.md` el contenido de `.apm/instructions/speckit-flujo.instructions.md`.

Sin esa instrucción los agentes funcionan igual, pero el agente principal no sabrá que debe pedir aprobación
tras la spec y tras el plan, ni cortar tras 3 ciclos developer ↔ tester.

## Documentación de arquitectura y diagramas

Estructura que crean las skills en el proyecto:

```
docs/architecture/
├── README.md     Descripción, contexto, componentes, flujos, integraciones, dependencias, inventario
├── mermaid/      Fuentes .mmd
├── plantuml/     Fuentes .puml (incluido C4)
├── decisions/    ADR
└── generated/    SVG generados por el script (no se editan a mano)
```

Los `.mmd` y `.puml` son la fuente de verdad. El script valida y renderiza todos los diagramas a SVG, y con
`--check` detecta SVG desactualizados, editados a mano o huérfanos sin escribir nada:

```bash
scripts/render-diagrams.sh            # en este repositorio
scripts/render-diagrams.sh --check
bash .claude/skills/architecture-documentation/scripts/render-diagrams.sh --check   # en un proyecto que instaló la skill
```

Códigos de salida: `0` correcto, `1` errores en los diagramas, `2` falta una herramienta u opción inválida.

### Herramientas de renderizado

Solo se exige la herramienta de un tipo si hay diagramas de ese tipo.

| | macOS | Linux (Debian/Ubuntu) |
|---|---|---|
| Mermaid CLI (`mmdc`) | `npm install -g @mermaid-js/mermaid-cli` | igual (Node.js ≥ 22.13); usa Chromium vía Puppeteer |
| PlantUML | `brew install plantuml` (trae Java y Graphviz) | `sudo apt-get install -y default-jre-headless graphviz` y `plantuml.jar` en `PLANTUML_JAR` |

Graphviz es opcional: sin él, PlantUML usa su motor `smetana`. Detalles, versiones probadas y variables
(`MMDC`, `MMDC_PUPPETEER_CONFIG`, `PLANTUML_JAR`):
[tooling.md](.apm/skills/architecture-documentation/references/tooling.md).

## Compatibilidad

Despliegue verificado con APM 0.35.0 (`apm install` en un proyecto de prueba). La carga en tiempo de ejecución
solo se comprobó en Claude Code.

| | Claude Code | OpenCode | Kiro | GitHub Copilot |
|---|---|---|---|---|
| Agentes | `.claude/agents/` | `.opencode/agents/` | `.kiro/agents/` (APM quita `name` y `mode`) | `.github/agents/` |
| Skills (`SKILL.md`, `references/`, `scripts/`) | `.claude/skills/` | `.agents/skills/` | `.kiro/skills/` | `.agents/skills/` |
| Instrucción del flujo | `.claude/rules/` | Solo vía `apm compile` → `AGENTS.md` | `.kiro/steering/` | `.github/instructions/` |
| Permiso de ejecución del script | Se conserva | Se conserva | Se conserva | Se conserva |
| Restricción de herramientas de los agentes | Solo en el texto (ADR 0001) | Solo en el texto | Solo en el texto | Solo en el texto |
| Carga en tiempo de ejecución | Comprobada | Sin comprobar | Sin comprobar | Sin comprobar |

Las skills no usan funciones exclusivas de ninguna herramienta: el script es bash y las instrucciones indican cómo
localizar la carpeta de la skill en cada target.

## Licencia

[MIT](LICENSE)
