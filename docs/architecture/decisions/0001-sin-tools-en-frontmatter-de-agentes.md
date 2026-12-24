# 0001. No declarar `tools:` en el frontmatter de los agentes

- Estado: Aceptado
- Fecha: 2026-11-08

## Contexto

Los agentes de `.apm/agents/` se despliegan con APM 0.35.0 en cuatro targets: Claude Code, GitHub Copilot,
OpenCode y Kiro. APM copia el frontmatter tal cual (salvo en Kiro, donde quita `name` y `mode`). Cada target
exige un formato distinto para `tools`: lista en Claude y Copilot, mapa (`{read: true}`) en OpenCode y
etiquetas propias (`read, write, shell, web…`) en Kiro. Con la lista de Claude, Kiro rechaza los agentes y
`apm install` falla; OpenCode avisa de que no los cargará. El código de APM
(`apm_cli/integration/agent_integrator.py`) anuncia una "Phase 2 (per-target frontmatter transformer)".

## Problema

¿Cómo limitar las herramientas de cada agente sin romper la instalación en alguno de los cuatro targets?

## Decisión

Los agentes no declaran `tools:`. Las restricciones se escriben en la sección "Restricciones de herramientas"
de cada agente. Cuando APM adapte el frontmatter por target, se añadirá `tools:` según esa sección.
`scripts/check-agents.py` falla si un agente declara `tools:`.

## Alternativas consideradas

- **Script `lifecycle: post-install` que reescriba `tools:` por target**: APM no ejecuta los scripts de las
  dependencias, solo los del proyecto que instala; no llegaría a quien instala el paquete.
- **Un paquete generado por herramienta** (`packages/claude/`, `packages/opencode/`): funciona hoy, pero
  obliga a cada usuario a elegir la variante correcta y a mantener un generador, a cambio de bloquear solo
  la web y los servidores MCP.
- **Mantener `tools:` con nombres de Claude**: rompe Kiro y OpenCode.

## Consecuencias

- Positivas: el paquete se instala sin avisos en los cuatro targets.
- Negativas: las restricciones dependen de que el modelo respete el texto; ningún agente tiene un límite de
  herramientas aplicado por el cliente.
- Seguimiento: al actualizar APM, comprobar si `tools:` ya se adapta por target.
