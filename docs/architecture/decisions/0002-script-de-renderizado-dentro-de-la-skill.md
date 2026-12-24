# 0002. El script de renderizado vive dentro de la skill `architecture-documentation`

- Estado: Aceptado
- Fecha: 2026-11-09

## Contexto

Las skills de diagramas necesitan validar y renderizar `.mmd` y `.puml` a SVG en el proyecto donde se
instalan. APM despliega cada skill como carpeta completa (`SKILL.md`, `references/`, `scripts/`) en
`.claude/skills/`, `.agents/skills/` y `.kiro/skills/`, pero no copia nada de la raíz de este repositorio.
Este repositorio también necesita el script para sus propios diagramas y pruebas.

## Problema

¿Dónde debe estar el script para que llegue a quien instala el paquete sin duplicar su lógica?

## Decisión

La lógica está en `.apm/skills/architecture-documentation/scripts/render-diagrams.sh`, que se distribuye con
la skill. `scripts/render-diagrams.sh` en la raíz es un envoltorio de una línea que la ejecuta. Las skills
`mermaid-diagrams` y `plantuml-diagrams` remiten al script en lugar de copiarlo.

## Alternativas consideradas

- **Script solo en `scripts/` de la raíz**: no se distribuye con APM; las skills instaladas no podrían
  renderizar.
- **Una copia del script en cada skill de diagramas**: tres copias que mantener sincronizadas.
- **Un servidor MCP que renderice**: dependencia y proceso adicionales; fuera del alcance.

## Consecuencias

- Positivas: una sola implementación; cualquier proyecto con la skill instalada puede renderizar.
- Negativas: la ruta del script depende del target (`.claude/skills/…`, `.agents/skills/…`); la skill
  indica cómo localizarla.
- Verificado con APM 0.35.0: copia `scripts/` en los tres destinos y conserva el permiso de ejecución. Aun
  así, las instrucciones usan `bash <ruta>` para no depender de él.
