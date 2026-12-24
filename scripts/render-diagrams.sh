#!/usr/bin/env bash
# Envoltorio: la lógica vive en la skill architecture-documentation, que es lo que se distribuye con APM.
# Uso y opciones: scripts/render-diagrams.sh --help
exec bash "$(cd "$(dirname "$0")/.." && pwd)/.apm/skills/architecture-documentation/scripts/render-diagrams.sh" "$@"
