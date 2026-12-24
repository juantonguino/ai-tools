# 0004. Escribir los diagramas C4 con C4-PlantUML

- Estado: Aceptado
- Fecha: 2026-11-09

## Contexto

La skill `c4-architecture` debe producir diagramas de contexto, contenedores, componentes, dinámicos y de
despliegue. Mermaid tiene una sintaxis C4 que su propia documentación marca como experimental. PlantUML
1.2026.9 incluye la biblioteca C4-PlantUML en su biblioteca estándar (`!include <C4/C4_Context>`), que
funciona sin red, y renderiza los cinco tipos también sin Graphviz (motor `smetana`).

## Problema

¿Qué notación usan por defecto los diagramas C4 del paquete?

## Decisión

Los diagramas C4 se escriben con C4-PlantUML en `docs/architecture/plantuml/`, con el prefijo `c4-`.
Mermaid C4 queda como alternativa solo si un proyecto ya lo usa.

## Alternativas consideradas

- **Mermaid C4**: un solo renderizador para todo, pero experimental y con menos control de la disposición.
- **Structurizr DSL**: modelo único del que salen todas las vistas, pero añade otra herramienta y otro
  formato fuera de Mermaid y PlantUML.

## Consecuencias

- Positivas: notación estable y completa para los cinco tipos; sin dependencias de red.
- Negativas: los proyectos que solo quieran Mermaid necesitan Java para C4.
- Seguimiento: revisar el estado de Mermaid C4 al actualizar Mermaid CLI.
