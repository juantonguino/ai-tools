---
name: c4-architecture
description: "Úsala para analizar, modelar o documentar la arquitectura de un sistema con el modelo C4: diagramas de contexto, contenedores, componentes, dinámicos y de despliegue. Enseña a construir primero un inventario arquitectónico desde el código (actores, sistemas externos, contenedores, componentes, relaciones, protocolos y límites de confianza), a no inventar elementos, a separar lo existente de lo propuesto y a mantener la consistencia entre niveles."
license: MIT
compatibility: "Sin requisitos propios. Los diagramas se escriben con la skill plantuml-diagrams (C4-PlantUML, recomendado) o mermaid-diagrams."
---

# Arquitectura con el modelo C4

C4 describe un sistema en niveles de zoom. Esta skill define **qué** modelar en cada nivel y de dónde sale
cada elemento. La notación concreta la aplican otras skills:

- **C4-PlantUML** (recomendado, estable): skill `plantuml-diagrams`, archivos en `docs/architecture/plantuml/`.
- **Mermaid C4** (experimental en Mermaid): skill `mermaid-diagrams`, solo si el proyecto ya usa Mermaid para C4.

Para el flujo completo de documentación (README, ADR, renderizado) usa la skill `architecture-documentation`.

## Reglas

1. **Analiza el código antes de dibujar.** Cada elemento del diagrama debe poder señalarse en el repositorio
   (archivo, configuración, manifiesto, infraestructura como código) o en documentación del proyecto.
2. **No inventes componentes.** Si algo no aparece en el código ni en la documentación, no va en el diagrama.
   Si lo necesitas para que el diagrama tenga sentido, márcalo como incertidumbre.
3. **Separa existente de propuesto.** Un diagrama describe una sola cosa: la arquitectura actual o una
   propuesta. Las propuestas van en archivos con sufijo `-propuesta` y se enlazan desde un ADR.
4. **Documenta las incertidumbres** en la sección "Incertidumbres" del README de arquitectura, con la
   evidencia que falta (p. ej. "no se encontró dónde se despliega el worker").
5. **Mantén la consistencia entre niveles**: mismos nombres e identificadores en todos los diagramas; cada
   contenedor del nivel 2 pertenece a un sistema del nivel 1; cada componente del nivel 3 vive en un
   contenedor del nivel 2; toda relación de un nivel inferior se refleja en el superior.

## Proceso

1. **Inventario.** Recorre el repositorio con la guía de `references/inventory.md` y llena su tabla:
   actores, sistemas externos, contenedores, componentes, relaciones (con protocolo) y límites de confianza.
   Cada fila lleva su **evidencia** (ruta del archivo).
2. **Elige los diagramas** según la pregunta que respondan (tabla de abajo). No hagas todos por defecto.
3. **Modela cada nivel** con `references/levels.md`: qué incluir, qué excluir y un ejemplo válido.
4. **Revisa la consistencia** con la lista de comprobación de `references/levels.md`.
5. **Escribe los diagramas** con la skill de notación y **valídalos y renderízalos** con el script de la
   skill `architecture-documentation`.

| Diagrama | Responde a | Cuándo hacerlo |
|---|---|---|
| Contexto (nivel 1) | ¿Quién usa el sistema y con qué otros sistemas habla? | Siempre |
| Contenedores (nivel 2) | ¿Qué unidades se despliegan o ejecutan y cómo se comunican? | Siempre que haya más de un contenedor |
| Componentes (nivel 3) | ¿Cómo está organizado por dentro un contenedor? | Solo para contenedores complejos o en cambio |
| Dinámico | ¿Qué pasa, paso a paso, en un flujo concreto? | Para flujos críticos (login, pago, instalación) |
| Despliegue | ¿Dónde corre cada contenedor (nodos, entornos)? | Cuando hay infraestructura que documentar |

El nivel 4 (código) no se dibuja: lo cubre el propio código o un diagrama de clases de `plantuml-diagrams`.

## Convenciones

- Archivos: `c4-contexto.puml`, `c4-contenedores.puml`, `c4-componentes-<contenedor>.puml`,
  `c4-dinamico-<flujo>.puml`, `c4-despliegue[-<entorno>].puml`; sufijo `-propuesta` para propuestas.
- Identificadores en `snake_case`, estables entre niveles (el contenedor `api` es `api` en todos los diagramas).
- Cada elemento: nombre, tecnología (si aplica) y una responsabilidad en una frase.
- Cada relación: verbo en presente + protocolo o tecnología (`"Lee y escribe", "SQL/TCP"`).
- Los límites de confianza se dibujan con fronteras (`System_Boundary`, `Enterprise_Boundary`, nodos de
  despliegue) y se nombran por quién los controla.
- Incluye `SHOW_LEGEND()` en contexto y contenedores.
