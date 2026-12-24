---
name: plantuml-diagrams
description: "Úsala para crear, editar o validar diagramas UML con PlantUML como código: secuencia, clases, componentes, despliegue, actividad, estados y casos de uso, además de C4 con C4-PlantUML. Define dónde guardar las fuentes (docs/architecture/plantuml/*.puml), las convenciones UML (participantes, interfaces, relaciones, multiplicidad, dependencias, paquetes y notas) y cómo validar y renderizar a SVG con PlantUML."
license: MIT
compatibility: "Requiere Java y PlantUML (plantuml o PLANTUML_JAR). Graphviz es opcional: sin él se usa el motor smetana incluido en PlantUML."
---

# Diagramas PlantUML

## Dónde va cada cosa

- Fuente (la única que se edita): `docs/architecture/plantuml/<nombre>.puml`, **un** bloque
  `@startuml … @enduml` por archivo.
- SVG generado: `docs/architecture/generated/plantuml/<nombre>.svg`. **Nunca se edita a mano**.
- Nombres de archivo en `kebab-case`: `clases-dominio.puml`, `despliegue-produccion.puml`; C4 con prefijo
  `c4-` (ver la skill `c4-architecture`).
- No pongas un nombre tras `@startuml` (`@startuml foo`): cambia el nombre del SVG generado.

## Elige el tipo

| Tipo | Se reconoce por | Úsalo para |
|---|---|---|
| Secuencia | `participant`, `->` | Interacciones en el tiempo |
| Clases | `class`, `interface`, `package` | Modelo de dominio y dependencias entre tipos |
| Componentes | `component`, `interface` | Piezas de software y sus interfaces |
| Despliegue | `node`, `artifact`, `database` | Dónde se ejecuta cada artefacto |
| Actividad | `start`, `:acción;`, `if` | Procesos y algoritmos con decisiones |
| Estados | `[*] -->`, `state` | Ciclo de vida de una entidad |
| Casos de uso | `actor`, `usecase` | Qué puede hacer cada actor con el sistema |
| C4 | `!include <C4/C4_Context>` | Contexto, contenedores, componentes, dinámico, despliegue |

La sintaxis y un ejemplo válido de cada tipo están en `references/syntax.md`.

## Convenciones UML

- **Participantes**: declara todos al inicio con alias (`participant "API de pedidos" as api`); `actor`
  para personas, `database` para almacenes, `queue` para colas.
- **Interfaces**: `interface` con nombre en sustantivo (`Repositorio`); se realizan con `..|>`, se exponen
  en componentes con `()`.
- **Relaciones**: `<|--` herencia, `..|>` realización, `*--` composición, `o--` agregación, `-->`
  asociación, `..>` dependencia. La flecha apunta a quien es usado o heredado.
- **Multiplicidad** entre comillas en ambos extremos: `Cliente "1" --> "0..*" Pedido : realiza`.
- **Paquetes** (`package`) para agrupar por módulo o capa, con los nombres de módulos del código.
- **Notas** (`note right of X : …`) para reglas de negocio, supuestos e incertidumbres; no para repetir
  lo que ya dice el diagrama.
- **Estilo**: sin colores ad hoc. Para marcar algo propuesto usa el estereotipo `<<propuesto>>`.
- **Identificadores** iguales a los del inventario de arquitectura y a los de los diagramas C4.

## Validar y renderizar

Con todo el directorio (recomendado), usa el script `render-diagrams.sh` de la skill
`architecture-documentation` (está en la carpeta `scripts` de esa skill): sin opciones renderiza y con
`--check` solo comprueba. Cómo localizarlo y ejecutarlo: `SKILL.md` de esa skill.

Para un solo archivo:

```bash
plantuml -checkonly docs/architecture/plantuml/clases-dominio.puml
plantuml -tsvg -nometadata -o /tmp docs/architecture/plantuml/clases-dominio.puml
```

- Con el jar en lugar del comando: `java -jar plantuml.jar …` (el script usa `PLANTUML_JAR`).
- PlantUML termina con código `200` si hay errores y muestra la línea. Es permisivo: valida también que el
  SVG muestre lo que esperas.
- Sin Graphviz (`dot`), añade `-Playout=smetana` (el script lo hace solo).
- `-nometadata` evita incrustar la fuente en el SVG y deja diffs limpios.

## Antes de terminar

1. El archivo `.puml` valida sin errores y tiene un solo `@startuml`.
2. El SVG se regeneró con el script, no a mano.
3. Ids, nombres y multiplicidades coinciden con el código y con los demás diagramas.
4. El diagrama está enlazado desde `docs/architecture/README.md`.
