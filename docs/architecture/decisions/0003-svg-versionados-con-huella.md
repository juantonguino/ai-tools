# 0003. Versionar los SVG generados con una huella de su fuente

- Estado: Aceptado
- Fecha: 2026-11-09

## Contexto

Los `.mmd` y `.puml` son la fuente de verdad, pero el README de arquitectura debe verse en GitHub sin
herramientas, así que los SVG se versionan en `docs/architecture/generated/`. Hay que poder detectar SVG
desactualizados, editados a mano o huérfanos. Al probar Mermaid CLI 12.0.0, el SVG de los diagramas de
clases, ER y arquitectura cambia en cada renderizado (identificadores aleatorios); el de PlantUML 1.2026.9
con `-nometadata` es estable.

## Problema

¿Cómo comprobar que cada SVG corresponde a su fuente actual si volver a renderizar no da el mismo archivo?

## Decisión

El script añade al final de cada SVG un comentario XML con la ruta de la fuente, el SHA-256 de la fuente y
el SHA-256 del SVG sin el comentario. `render-diagrams.sh --check` recalcula ambos: si cambia el de la
fuente, el SVG está desactualizado; si cambia el del SVG, se editó a mano; si falta la fuente, es huérfano.

## Alternativas consideradas

- **Re-renderizar y comparar byte a byte**: falla con Mermaid por los identificadores aleatorios.
- **No versionar los SVG y generarlos en CI**: el repositorio no tiene CI (GitHub Actions está desactivado)
  y el README no se vería en GitHub.
- **Comparar fechas de modificación**: Git no conserva las fechas al clonar.

## Consecuencias

- Positivas: `--check` es determinista y no necesita escribir nada; detecta los tres problemas.
- Negativas: los SVG llevan un comentario extra al final; cualquier cambio de la fuente exige volver a
  renderizar, aunque no cambie el dibujo.
- Seguimiento: si Mermaid llega a generar SVG estables, se puede añadir una comparación directa.
