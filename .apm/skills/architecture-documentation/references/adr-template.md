# Plantilla de ADR

Archivo: `docs/architecture/decisions/NNNN-titulo-en-kebab-case.md` (número de 4 cifras, el siguiente libre).
Las cinco secciones con `##` son obligatorias y deben llamarse exactamente así.

```markdown
# NNNN. <Título de la decisión en forma de frase>

- Estado: <Propuesto | Aceptado | Rechazado | Sustituido por NNNN>
- Fecha: <AAAA-MM-DD>

## Contexto
<Situación actual y fuerzas en juego: requisitos, restricciones, hechos del código. Sin opinión todavía.>

## Problema
<La pregunta concreta que hay que decidir, en una o dos frases.>

## Decisión
<Qué se decide, en voz activa: "Usaremos…", "Los SVG se generan…". Incluye el alcance.>

## Alternativas consideradas
- **<Alternativa A>**: <cómo sería> — <por qué no>.
- **<Alternativa B>**: <cómo sería> — <por qué no>.

## Consecuencias
- Positivas: <qué mejora>.
- Negativas: <qué cuesta o qué riesgo se asume>.
- Seguimiento: <qué habrá que revisar y cuándo, si aplica>.
```

Reglas:

- Una decisión por ADR. Si tienes que escribir "y además", probablemente son dos.
- Basa el contexto en hechos verificables (archivos, versiones, mediciones), no en suposiciones.
- No reescribas un ADR aceptado: crea uno nuevo que lo sustituya.
