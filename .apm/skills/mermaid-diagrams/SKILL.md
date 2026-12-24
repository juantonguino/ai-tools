---
name: mermaid-diagrams
description: "Úsala para crear, editar o validar diagramas Mermaid como código: flowchart, secuencia, clases, estados, entidad-relación, arquitectura (architecture-beta) y git graph. Define dónde guardar las fuentes (docs/architecture/mermaid/*.mmd), las convenciones de identificadores, etiquetas y orientación, y cómo validar y renderizar a SVG con Mermaid CLI (mmdc)."
license: MIT
compatibility: "Requiere Mermaid CLI (mmdc, npm install -g @mermaid-js/mermaid-cli) y un navegador Chromium para validar y renderizar."
---

# Diagramas Mermaid

## Dónde va cada cosa

- Fuente (la única que se edita): `docs/architecture/mermaid/<nombre>.mmd`, un diagrama por archivo.
- SVG generado: `docs/architecture/generated/mermaid/<nombre>.svg`. **Nunca se edita a mano**: se regenera.
- Nombres de archivo en `kebab-case` que digan qué muestran: `secuencia-login.mmd`, `estados-pedido.mmd`.

## Elige el tipo

| Tipo | Palabra clave | Úsalo para |
|---|---|---|
| Flowchart | `flowchart LR` / `flowchart TD` | Procesos, flujos de decisión, pipelines |
| Secuencia | `sequenceDiagram` | Interacción entre participantes en el tiempo (APIs, protocolos) |
| Clases | `classDiagram` | Modelo de dominio, tipos y sus relaciones |
| Estados | `stateDiagram-v2` | Ciclo de vida de una entidad |
| Entidad-relación | `erDiagram` | Modelo de datos y cardinalidades |
| Arquitectura | `architecture-beta` | Vista de servicios e infraestructura con iconos (sin semántica C4) |
| Git graph | `gitGraph` | Estrategia de ramas y versiones |

Para diagramas C4 usa la skill `c4-architecture` (con C4-PlantUML). Para UML detallado (componentes,
despliegue, casos de uso, actividad) usa `plantuml-diagrams`.

La sintaxis y un ejemplo válido de cada tipo están en `references/syntax.md`.

## Convenciones

- **Identificadores** en `snake_case`, estables y sin espacios (`api_pedidos`); el texto visible va en la
  etiqueta: `api_pedidos[API de pedidos]`. Reutiliza los ids del inventario de arquitectura.
- **Etiquetas** descriptivas y cortas; en relaciones, verbo en presente (`-->|Publica evento|`).
- **Orientación**: las flechas van de quien inicia a quien recibe. `LR` para flujos y pipelines, `TD` para
  jerarquías. En secuencia, `->>` es llamada y `-->>` es respuesta.
- **Formas con significado** en flowchart: `((...))` actor o inicio/fin, `[...]` proceso, `{...}` decisión,
  `[(...)]` base de datos. No mezcles significados. Evita la forma estadio `([...])`: en Mermaid 12 añade
  ~40 KB al SVG por cada nodo.
- **Legibilidad**: máximo ~15 nodos por diagrama; agrupa con `subgraph`; divide si crece.
- **Sin estilos ad hoc**: no uses `style`/`classDef` de colores salvo para marcar algo `propuesto`
  (`classDef propuesto stroke-dasharray: 5 5`). El tema lo fija el script de renderizado (`neutral`) o
  `docs/architecture/mermaid.config.json` si el proyecto lo define (debe incluir `"theme"`).
- **Comentarios** con `%%` para explicar decisiones no obvias o marcar incertidumbres.

## Validar y renderizar

Con todo el directorio (recomendado), usa el script `render-diagrams.sh` de la skill
`architecture-documentation` (está en la carpeta `scripts` de esa skill): sin opciones renderiza y con
`--check` solo comprueba. Cómo localizarlo y ejecutarlo: `SKILL.md` de esa skill.

Para un solo archivo:

```bash
mmdc -q -t neutral -i docs/architecture/mermaid/secuencia-login.mmd -o /tmp/secuencia-login.svg
```

- `mmdc` termina con código distinto de cero si la sintaxis es inválida y muestra la línea del error.
- Pasa siempre un tema (`-t neutral` o `-c config.json`): sin él, Mermaid incrusta una fuente de ~170 KB
  en cada SVG.
- Si `mmdc` no encuentra navegador, crea un JSON de Puppeteer con `executablePath` y pásalo con `-p`
  (o en `MMDC_PUPPETEER_CONFIG` para el script).

## Antes de terminar

1. El archivo `.mmd` valida sin errores.
2. El SVG se regeneró con el script, no a mano.
3. Los ids y nombres coinciden con el inventario y con los demás diagramas.
4. El diagrama está enlazado desde `docs/architecture/README.md`.
