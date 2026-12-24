# Plantilla de `docs/architecture/README.md`

Copia la plantilla, rellena cada sección con datos del repositorio y borra los comentarios. Si una sección no
aplica, déjala con una línea que diga por qué (no la borres: así se ve que se revisó).

```markdown
# Arquitectura de <sistema>

> Estado: <existente | propuesta>. Última revisión: <AAAA-MM-DD>.

## Descripción general
<3–6 líneas: qué hace el sistema, para quién y sus decisiones de arquitectura más importantes (enlaza ADR).>

## Contexto del sistema
<Actores y sistemas externos. Enlaza el diagrama de contexto.>

![Contexto](generated/plantuml/c4-contexto.svg)

## Componentes principales
<Contenedores y, si aplica, componentes de los contenedores complejos.>

![Contenedores](generated/plantuml/c4-contenedores.svg)

## Flujos de información
<Uno por flujo crítico: qué lo inicia, qué recorre y qué produce. Enlaza los diagramas dinámicos o de secuencia.>

## Integraciones externas
| Sistema | Para qué | Protocolo | Autenticación | Evidencia |
|---|---|---|---|---|

## Dependencias
<Dependencias de plataforma y librerías que condicionan la arquitectura (no todas las del manifiesto).>

## Despliegue
<Entornos y dónde corre cada contenedor. Enlaza el diagrama de despliegue si existe.>

## Inventario
<Tablas de la skill c4-architecture (references/inventory.md), con evidencia por fila.>

## Diagramas
| Diagrama | Fuente | SVG |
|---|---|---|
| Contexto | [plantuml/c4-contexto.puml](plantuml/c4-contexto.puml) | [SVG](generated/plantuml/c4-contexto.svg) |

## Decisiones (ADR)
| Nº | Decisión | Estado |
|---|---|---|
| [0001](decisions/0001-ejemplo.md) | <título> | Aceptado |

## Incertidumbres
<Lo que no se pudo confirmar en el código, con la evidencia que falta.>

## Mantenimiento
Las fuentes están en `mermaid/` y `plantuml/`. Tras editarlas, regenera los SVG con el script de la skill
architecture-documentation y comprueba con `--check`. No edites los SVG de `generated/`.
```
