---
name: architecture-documentation
description: "Úsala para crear o mantener la documentación de arquitectura de un repositorio en docs/architecture/: descripción general, contexto, componentes, flujos de información, integraciones, dependencias, diagramas Mermaid y PlantUML y Architecture Decision Records (ADR). Coordina las skills c4-architecture, mermaid-diagrams y plantuml-diagrams e incluye un script que valida y renderiza todos los diagramas a SVG y detecta SVG desactualizados, editados a mano o huérfanos."
license: MIT
compatibility: "El script necesita bash, mmdc (si hay .mmd) y Java con PlantUML (si hay .puml). Ver references/tooling.md."
---

# Documentación de arquitectura

## Estructura

```
docs/architecture/
├── README.md        Documento principal (plantilla: references/readme-template.md)
├── mermaid/         Fuentes .mmd (skill mermaid-diagrams)
├── plantuml/        Fuentes .puml, incluidos los C4 (skills plantuml-diagrams y c4-architecture)
├── decisions/       ADR: NNNN-titulo-en-kebab-case.md (plantilla: references/adr-template.md)
└── generated/       SVG generados por el script. No se editan a mano.
    ├── mermaid/
    └── plantuml/
```

Los `.mmd` y `.puml` son la **fuente de verdad**. Los SVG de `generated/` se versionan en Git para que el
README se vea sin herramientas, pero solo los escribe el script.

## Proceso

Sigue estos pasos en orden. No des la documentación por terminada hasta completar el 9.

1. **Inspecciona el repositorio**: estructura, manifiestos de dependencias, puntos de entrada,
   infraestructura, documentación y `docs/architecture/` si ya existe (actualiza, no reescribas).
2. **Identifica los componentes existentes** con la guía de inventario de la skill `c4-architecture`
   (su archivo `inventory.md`).
3. **Construye el inventario arquitectónico** en el README: cada elemento con su evidencia. Lo que no puedas
   confirmar va a "Incertidumbres".
4. **Decide qué diagramas hacen falta** según las preguntas que deben responder (tabla de `c4-architecture`).
   Contexto y contenedores casi siempre; el resto solo si aporta.
5. **Crea o actualiza las fuentes** en `mermaid/` o `plantuml/` con la skill de notación correspondiente.
   Para C4, C4-PlantUML. Mantén los ids del inventario.
6. **Valida la sintaxis** y 7. **renderiza a SVG** con el script (desde la raíz del proyecto):

   ```bash
   bash <directorio-de-esta-skill>/scripts/render-diagrams.sh          # valida y renderiza
   bash <directorio-de-esta-skill>/scripts/render-diagrams.sh --check  # solo comprueba, no escribe
   ```

   `<directorio-de-esta-skill>` es la carpeta que contiene este `SKILL.md` (por ejemplo
   `.claude/skills/architecture-documentation`, `.agents/skills/architecture-documentation` o
   `.kiro/skills/architecture-documentation`). Opciones: `--root DIR` (otro directorio), `--prune` (borra
   SVG huérfanos generados por el script), `--help`. Requisitos e instalación: `references/tooling.md`.
8. **Actualiza la documentación**: README (secciones de la plantilla, enlaces a cada SVG) y un ADR por cada
   decisión de arquitectura nueva o cambiada.
9. **Revisa los cambios antes de terminar**:
   - `render-diagrams.sh --check` termina con código 0.
   - `git status` y `git diff`: solo cambian fuentes, SVG regenerados, README y ADR esperados.
   - Cada SVG de `generated/` tiene su fuente y está enlazado desde el README.
   - Ningún elemento de los diagramas falta en el inventario.

## Qué dice el script

| Mensaje | Causa | Qué hacer |
|---|---|---|
| `sintaxis inválida en …` | La fuente no compila | Corrige la línea indicada |
| `falta …svg` | Fuente sin renderizar | Ejecuta el script sin `--check` |
| `está desactualizado` | La fuente cambió después de renderizar | Vuelve a renderizar |
| `fue editado a mano` / `no tiene huella` | Alguien tocó el SVG | Edita la fuente y vuelve a renderizar |
| `SVG huérfano` | El SVG ya no tiene fuente | Bórralo o ejecuta con `--prune` |
| Código de salida 2 | Falta una herramienta u opción inválida | Instala lo que indica (`references/tooling.md`) |

## ADR

- Uno por decisión, numerado y sin reutilizar números: `decisions/0001-…md`, `0002-…`.
- Estructura obligatoria (plantilla en `references/adr-template.md`): **Contexto, Problema, Decisión,
  Alternativas consideradas, Consecuencias**, más estado y fecha.
- Un ADR aceptado no se reescribe: si la decisión cambia, crea uno nuevo que lo sustituya y marca el anterior
  como `Sustituido por NNNN`.
- Las arquitecturas propuestas se dibujan en diagramas con sufijo `-propuesta` y se enlazan desde su ADR.

## Reglas

- No inventes componentes ni integraciones: todo sale del inventario con evidencia.
- No mezcles en un mismo diagrama lo existente y lo propuesto.
- No edites SVG a mano ni los generes con otra herramienta que no sea el script.
- Si el proyecto usa Git con una política propia (por ejemplo la skill `git-speckit`), haz los commits de
  documentación con el tipo `docs(architecture)`.
