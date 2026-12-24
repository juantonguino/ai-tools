# Arquitectura de ai-tools

> Estado: existente. Última revisión: 2026-11-09.

## Descripción general

`ai-tools` es un paquete de [Microsoft APM](https://github.com/microsoft/apm) que distribuye primitivas de IA
para cuatro herramientas de agentes (Claude Code, GitHub Copilot, OpenCode y Kiro): cuatro agentes para el
flujo de Spec-Driven Development con GitHub Spec Kit, una instrucción que coordina ese flujo y cinco skills
(git y arquitectura). No tiene procesos en ejecución: el "código" son archivos Markdown con frontmatter YAML
que APM copia a cada herramienta. Las decisiones principales están en los [ADR](#decisiones-adr).

## Contexto del sistema

Lo mantiene un autor y lo instala un desarrollador con APM CLI desde GitHub. Una vez instalado, las
herramientas de agentes lo usan junto con Spec Kit y los renderizadores de diagramas del proyecto.

![Contexto](generated/plantuml/c4-contexto.svg)

## Componentes principales

En un paquete sin procesos, los "contenedores" son las unidades que se distribuyen o ejecutan por separado:
manifiesto, primitivas, scripts y pruebas, y documentación.

![Contenedores](generated/plantuml/c4-contenedores.svg)

Las primitivas (`.apm/`) y cómo se usan entre sí:

![Componentes de las primitivas](generated/plantuml/c4-componentes-primitivas.svg)

## Flujos de información

**Instalación.** El desarrollador ejecuta `apm install juantonguino/ai-tools#<versión>`; APM descarga esa
etiqueta de GitHub y copia agentes, skills e instrucción a las carpetas de cada herramienta. OpenCode no
recibe la instrucción con `install`: la lee del `AGENTS.md` que genera `apm compile`.

![Instalación](generated/plantuml/c4-dinamico-instalacion.svg)

**Desarrollo de una feature con Spec Kit.** Lo coordina la instrucción `speckit-flujo`, con aprobación del
usuario tras la spec y tras el plan y un máximo de tres ciclos developer ↔ tester.

![Flujo Spec Kit](generated/mermaid/flujo-speckit.svg)

**Ramas y commits** según la skill `git-speckit`: una rama por feature desde `main` y squash merge.

![Flujo git de una feature](generated/mermaid/git-flujo-feature.svg)

**Renderizado de diagramas.** `render-diagrams.sh` valida cada fuente, escribe el SVG con una huella y
detecta SVG desactualizados, editados a mano o huérfanos.

![Actividad del script](generated/plantuml/actividad-render-diagrams.svg)

![Estados de un SVG generado](generated/mermaid/estados-svg-generado.svg)

## Integraciones externas

| Sistema | Para qué | Protocolo | Autenticación | Evidencia |
|---|---|---|---|---|
| GitHub | Alojar el repositorio y las etiquetas de versión | git/SSH, HTTPS | Clave SSH del autor; lectura pública | `git remote -v`, `README.md` |
| APM CLI | Validar, instalar y compilar las primitivas | CLI, archivos | — | `apm.yml`, `AGENTS.md` |
| GitHub Spec Kit | Comandos `speckit-*` que ejecutan los agentes | archivos | — | `.apm/agents/*.agent.md` |
| Mermaid CLI | Validar y renderizar `.mmd` | CLI | — | `.apm/skills/architecture-documentation/scripts/render-diagrams.sh` |
| PlantUML | Validar y renderizar `.puml` (incluido C4) | CLI (Java) | — | ídem |

## Dependencias

- APM CLI 0.35.0 para validar e instalar (`apm compile --validate`, `apm install`).
- Spec Kit 1.0.6 en el proyecto donde se usan los agentes (rutas y comandos verificados con esa versión).
- Para los diagramas: Mermaid CLI 12 (Node.js ≥ 22.13 y Chromium) y PlantUML 1.2026.9 (Java). Graphviz es
  opcional. Instalación: `.apm/skills/architecture-documentation/references/tooling.md`.
- Pruebas: Python 3 (solo biblioteca estándar).

## Despliegue

![Despliegue](generated/plantuml/c4-despliegue.svg)

## Inventario

### Actores

| Id | Actor | Descripción | Evidencia |
|---|---|---|---|
| `autor` | Autor del paquete | Mantiene `.apm/` y publica versiones | `apm.yml` (`author`), historial de git |
| `desarrollador` | Desarrollador | Instala el paquete en su proyecto | `README.md` (sección Instalar en otro proyecto) |

### Sistemas externos

| Id | Sistema | Para qué se usa | Protocolo | Evidencia |
|---|---|---|---|---|
| `github` | GitHub | Repositorio y etiquetas | git/SSH, HTTPS | `git remote -v` |
| `apm_cli` | APM CLI | Instalar y compilar | CLI | `apm.yml` |
| `clientes_ia` | Herramientas de agentes | Ejecutar agentes y skills | archivos | `apm.yml` (`targets`) |
| `spec_kit` | GitHub Spec Kit | Comandos de SDD | archivos | `.apm/agents/` |
| `renderizadores` | Mermaid CLI y PlantUML | Diagramas | CLI | `render-diagrams.sh` |

### Contenedores

| Id | Contenedor | Tecnología | Responsabilidad | Estado | Evidencia |
|---|---|---|---|---|---|
| `manifiesto` | Manifiesto | YAML | Metadatos y targets | existente | `apm.yml` |
| `primitivas` | Primitivas APM | Markdown + YAML | Agentes, skills e instrucción | existente | `.apm/` |
| `validacion` | Scripts y pruebas | Bash, Python | Convenciones, renderizado, pruebas | existente | `scripts/`, `tests/` |
| `documentacion` | Documentación | Markdown, SVG | Uso, contexto y arquitectura | existente | `README.md`, `AGENTS.md`, `docs/architecture/` |

### Componentes de `primitivas`

| Id | Componente | Responsabilidad | Evidencia |
|---|---|---|---|
| `flujo` | speckit-flujo | Coordinar el flujo de los agentes | `.apm/instructions/speckit-flujo.instructions.md` |
| `product`, `architect`, `developer`, `tester` | Agentes speckit-* | Roles del flujo Spec Kit | `.apm/agents/` |
| `git_speckit` | git-speckit | Política git | `.apm/skills/git-speckit/` |
| `arch_doc` | architecture-documentation | Coordinar documentación y renderizar | `.apm/skills/architecture-documentation/` |
| `c4` | c4-architecture | Inventario y niveles C4 | `.apm/skills/c4-architecture/` |
| `mermaid` | mermaid-diagrams | Diagramas Mermaid | `.apm/skills/mermaid-diagrams/` |
| `plantuml` | plantuml-diagrams | Diagramas PlantUML | `.apm/skills/plantuml-diagrams/` |

### Límites de confianza

| Límite | Quién lo controla | Elementos dentro | Evidencia |
|---|---|---|---|
| Repositorio en GitHub | Autor | Fuente y etiquetas | `git remote -v` |
| Equipo del desarrollador | Desarrollador | Proyecto, primitivas instaladas, APM CLI | `README.md` |

## Diagramas

| Diagrama | Fuente | SVG |
|---|---|---|
| Contexto | [plantuml/c4-contexto.puml](plantuml/c4-contexto.puml) | [SVG](generated/plantuml/c4-contexto.svg) |
| Contenedores | [plantuml/c4-contenedores.puml](plantuml/c4-contenedores.puml) | [SVG](generated/plantuml/c4-contenedores.svg) |
| Componentes de las primitivas | [plantuml/c4-componentes-primitivas.puml](plantuml/c4-componentes-primitivas.puml) | [SVG](generated/plantuml/c4-componentes-primitivas.svg) |
| Dinámico: instalación | [plantuml/c4-dinamico-instalacion.puml](plantuml/c4-dinamico-instalacion.puml) | [SVG](generated/plantuml/c4-dinamico-instalacion.svg) |
| Despliegue | [plantuml/c4-despliegue.puml](plantuml/c4-despliegue.puml) | [SVG](generated/plantuml/c4-despliegue.svg) |
| Actividad del script | [plantuml/actividad-render-diagrams.puml](plantuml/actividad-render-diagrams.puml) | [SVG](generated/plantuml/actividad-render-diagrams.svg) |
| Flujo Spec Kit | [mermaid/flujo-speckit.mmd](mermaid/flujo-speckit.mmd) | [SVG](generated/mermaid/flujo-speckit.svg) |
| Flujo git de una feature | [mermaid/git-flujo-feature.mmd](mermaid/git-flujo-feature.mmd) | [SVG](generated/mermaid/git-flujo-feature.svg) |
| Estados de un SVG generado | [mermaid/estados-svg-generado.mmd](mermaid/estados-svg-generado.mmd) | [SVG](generated/mermaid/estados-svg-generado.svg) |

## Decisiones (ADR)

| Nº | Decisión | Estado |
|---|---|---|
| [0001](decisions/0001-sin-tools-en-frontmatter-de-agentes.md) | No declarar `tools:` en el frontmatter de los agentes | Aceptado |
| [0002](decisions/0002-script-de-renderizado-dentro-de-la-skill.md) | El script de renderizado vive dentro de la skill | Aceptado |
| [0003](decisions/0003-svg-versionados-con-huella.md) | Versionar los SVG generados con una huella | Aceptado |
| [0004](decisions/0004-c4-con-c4-plantuml.md) | Escribir los diagramas C4 con C4-PlantUML | Aceptado |

## Incertidumbres

- Se verificó que APM **despliega** las skills en los cuatro targets; no se verificó que Kiro, OpenCode y
  Copilot las **carguen** en tiempo de ejecución (solo Claude Code, en la sesión de desarrollo).
- En OpenCode y Copilot las skills se despliegan en `.agents/skills/`; que lean esa ruta lo decide APM, no
  se comprobó en la documentación de cada herramienta.
- Los agentes no se han probado de punta a punta en una feature real.

## Mantenimiento

Las fuentes están en `mermaid/` y `plantuml/`. Tras editarlas, ejecuta `scripts/render-diagrams.sh` desde la
raíz del repositorio y comprueba con `scripts/render-diagrams.sh --check`. No edites los SVG de `generated/`.
