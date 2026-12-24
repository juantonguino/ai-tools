#!/usr/bin/env bash
# render-diagrams.sh — valida y renderiza a SVG los diagramas Mermaid (.mmd) y PlantUML (.puml).
#
# Las fuentes son la única fuente de verdad:
#   <root>/mermaid/**/*.mmd   -> <root>/generated/mermaid/**/*.svg
#   <root>/plantuml/**/*.puml -> <root>/generated/plantuml/**/*.svg
#
# Cada SVG termina con una huella (comentario XML) con el SHA-256 de su fuente y del propio SVG.
# Con ella `--check` detecta SVG desactualizados, editados a mano o huérfanos sin volver a escribir nada
# (el SVG de Mermaid no es determinista, así que no basta con re-renderizar y comparar).
#
# Códigos de salida: 0 = todo correcto; 1 = errores de sintaxis, SVG faltantes, desactualizados,
# editados a mano o huérfanos; 2 = uso incorrecto o falta una herramienta necesaria.
#
# Compatible con bash 3.2 (macOS) y Linux.

set -u -o pipefail

usage() {
  cat <<'EOF'
Uso: render-diagrams.sh [--check] [--prune] [--root DIR]

  (sin opciones)  Valida y renderiza todas las fuentes a SVG en <root>/generated/.
  --check         Solo comprueba: sintaxis, SVG presentes, al día, sin editar a mano y sin huérfanos.
                  No escribe nada.
  --prune         Al renderizar, borra los SVG huérfanos que generó este script (con huella).
  --root DIR      Directorio de documentación (por defecto: docs/architecture).

Variables de entorno opcionales:
  MMDC                    Ruta a mmdc (por defecto: mmdc del PATH).
  MMDC_PUPPETEER_CONFIG   JSON de Puppeteer para mmdc (p. ej. executablePath de Chrome).
  PLANTUML_JAR            Ruta a plantuml.jar (se ejecuta con java). Si no, se usa plantuml del PATH.
EOF
}

ROOT="docs/architecture"
MODE="render"
PRUNE=0
while [ $# -gt 0 ]; do
  case "$1" in
    --check) MODE="check" ;;
    --prune) PRUNE=1 ;;
    --root) shift; ROOT="${1:-}" ;;
    --root=*) ROOT="${1#--root=}" ;;
    -h|--help) usage; exit 0 ;;
    *) echo "ERROR: opción desconocida: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

if [ "$MODE" = "check" ] && [ "$PRUNE" = "1" ]; then
  echo "ERROR: --prune no se puede usar con --check (--check no escribe nada)." >&2
  exit 2
fi
if [ -z "$ROOT" ] || [ ! -d "$ROOT" ]; then
  echo "ERROR: no existe el directorio de documentación: '${ROOT}'" >&2
  exit 2
fi

MARK="render-diagrams:"
ERRORS=0
RENDERED=0
CHECKED=0

err() { echo "ERROR: $*" >&2; ERRORS=$((ERRORS + 1)); }

sha256() {
  if command -v sha256sum >/dev/null 2>&1; then sha256sum | cut -d' ' -f1
  else shasum -a 256 | cut -d' ' -f1; fi
}

TMP="$(mktemp -d "${TMPDIR:-/tmp}/render-diagrams.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

# Lista las fuentes de un tipo, relativas a <root>/<kind>/, ordenadas.
list_sources() { # kind ext
  [ -d "$ROOT/$1" ] || return 0
  (cd "$ROOT/$1" && find . -type f -name "*.$2" ! -name '.*' | sed 's|^\./||' | LC_ALL=C sort)
}

MMD_LIST="$(list_sources mermaid mmd)"
PUML_LIST="$(list_sources plantuml puml)"

# --- Herramientas: solo se exigen si hay fuentes de ese tipo ---------------------------------------
MMDC_BIN=""
if [ -n "$MMD_LIST" ]; then
  MMDC_BIN="${MMDC:-$(command -v mmdc 2>/dev/null || true)}"
  if [ -z "$MMDC_BIN" ] || ! command -v "$MMDC_BIN" >/dev/null 2>&1; then
    echo "ERROR: hay diagramas Mermaid pero no se encontró mmdc." >&2
    echo "       Instala Mermaid CLI: npm install -g @mermaid-js/mermaid-cli  (o define MMDC)." >&2
    exit 2
  fi
fi

PUML_MODE=""
if [ -n "$PUML_LIST" ]; then
  if [ -n "${PLANTUML_JAR:-}" ]; then
    if [ ! -f "$PLANTUML_JAR" ] || ! command -v java >/dev/null 2>&1; then
      echo "ERROR: PLANTUML_JAR='$PLANTUML_JAR' no existe o falta java." >&2
      exit 2
    fi
    PUML_MODE="jar"
  elif command -v plantuml >/dev/null 2>&1; then
    PUML_MODE="cmd"
  else
    echo "ERROR: hay diagramas PlantUML pero no se encontró plantuml ni PLANTUML_JAR." >&2
    echo "       macOS: brew install plantuml   ·   Linux: Java + plantuml.jar (ver la skill plantuml-diagrams)." >&2
    exit 2
  fi
  PUML_LAYOUT=""
  if ! command -v dot >/dev/null 2>&1; then
    PUML_LAYOUT="-Playout=smetana"
    echo "AVISO: Graphviz (dot) no está instalado; PlantUML usará el motor smetana incluido." >&2
  fi
fi

plantuml_run() {
  if [ "$PUML_MODE" = "jar" ]; then java -Djava.awt.headless=true -jar "$PLANTUML_JAR" "$@"
  else plantuml "$@"; fi
}

# --- Renderizado a un archivo temporal -------------------------------------------------------------
# Deja el SVG en "$OUT_TMP". Devuelve != 0 y deja el log en "$LOG" si falla.
LOG="$TMP/log.txt"
render_mermaid() { # src
  OUT_TMP="$TMP/out.svg"; rm -f "$OUT_TMP"
  set -- -q -i "$1" -o "$OUT_TMP"
  if [ -n "${MMDC_PUPPETEER_CONFIG:-}" ]; then set -- "$@" -p "$MMDC_PUPPETEER_CONFIG"; fi
  # Sin tema explícito, Mermaid incrusta una fuente de ~170 KB en cada SVG.
  if [ -f "$ROOT/mermaid.config.json" ]; then set -- "$@" -c "$ROOT/mermaid.config.json"
  else set -- "$@" -t neutral; fi
  "$MMDC_BIN" "$@" >"$LOG" 2>&1 && [ -s "$OUT_TMP" ]
}

render_plantuml() { # src
  local outdir="$TMP/puml" n
  rm -rf "$outdir"; mkdir -p "$outdir"
  # shellcheck disable=SC2086
  plantuml_run -tsvg -nometadata -failfast2 $PUML_LAYOUT -o "$outdir" "$1" >"$LOG" 2>&1 || return 1
  n="$(find "$outdir" -type f -name '*.svg' | wc -l | tr -d ' ')"
  if [ "$n" != "1" ]; then
    echo "Se esperaba 1 diagrama por archivo y se generaron $n (usa un solo bloque @startuml/@enduml)." >"$LOG"
    return 1
  fi
  OUT_TMP="$(find "$outdir" -type f -name '*.svg')"
}

# Escribe en $2 el SVG $1 con la huella al final.
stamp() { # svg_tmp dest src_path src_rel
  local body="$TMP/body.svg"
  printf '%s\n' "$(cat "$1")" >"$body"
  local svg_sha src_sha
  svg_sha="$(sha256 <"$body")"
  src_sha="$(sha256 <"$3")"
  mkdir -p "$(dirname "$2")"
  { cat "$body"; printf '<!-- %s source=%s source-sha256=%s svg-sha256=%s -->\n' "$MARK" "$4" "$src_sha" "$svg_sha"; } >"$2"
}

# Comprueba la huella de un SVG ya generado.
verify() { # dest src_path src_rel
  local last src_sha svg_sha
  last="$(tail -n 1 "$1")"
  case "$last" in
    *"$MARK"*) ;;
    *) err "$1 no tiene huella: se editó a mano o no lo generó este script. Vuelve a renderizar."; return ;;
  esac
  src_sha="$(printf '%s' "$last" | sed -n 's/.*source-sha256=\([0-9a-f]*\).*/\1/p')"
  svg_sha="$(printf '%s' "$last" | sed -n 's/.*svg-sha256=\([0-9a-f]*\).*/\1/p')"
  if [ "$src_sha" != "$(sha256 <"$2")" ]; then
    err "$1 está desactualizado respecto a $3. Vuelve a renderizar."
  fi
  if [ "$svg_sha" != "$(sed '$d' "$1" | sha256)" ]; then
    err "$1 fue editado a mano. Edita $3 y vuelve a renderizar."
  fi
}

process() { # kind ext list
  local kind="$1" ext="$2" rel src dest
  [ -n "$3" ] || return 0
  while IFS= read -r rel; do
    src="$ROOT/$kind/$rel"
    dest="$ROOT/generated/$kind/${rel%.$ext}.svg"
    if ! "render_$kind" "$src"; then
      err "sintaxis inválida en $src:"
      sed 's/^/    /' "$LOG" | tail -n 15 >&2
      continue
    fi
    if [ "$MODE" = "render" ]; then
      stamp "$OUT_TMP" "$dest" "$src" "$kind/$rel"
      echo "OK   $kind/$rel -> generated/$kind/${rel%.$ext}.svg"
      RENDERED=$((RENDERED + 1))
    else
      if [ ! -f "$dest" ]; then
        err "falta $dest (fuente: $src). Ejecuta el script sin --check."
      else
        verify "$dest" "$src" "$kind/$rel"
      fi
      CHECKED=$((CHECKED + 1))
    fi
  done <<EOF
$3
EOF
}

process mermaid mmd "$MMD_LIST"
process plantuml puml "$PUML_LIST"

# --- Huérfanos: SVG sin fuente y archivos inesperados en generated/ ---------------------------------
if [ -d "$ROOT/generated" ]; then
  while IFS= read -r f; do
    [ -n "$f" ] || continue
    case "$f" in
      mermaid/*.svg)  src="$ROOT/mermaid/${f#mermaid/}";  src="${src%.svg}.mmd" ;;
      plantuml/*.svg) src="$ROOT/plantuml/${f#plantuml/}"; src="${src%.svg}.puml" ;;
      *) err "archivo inesperado en generated/: $f (ahí solo van SVG generados por este script)."; continue ;;
    esac
    [ -f "$src" ] && continue
    if [ "$PRUNE" = "1" ] && tail -n 1 "$ROOT/generated/$f" | grep -q "$MARK"; then
      rm -f "$ROOT/generated/$f"
      echo "BORRADO huérfano: generated/$f"
    else
      err "SVG huérfano: generated/$f no tiene fuente ($src). Bórralo o ejecuta con --prune."
    fi
  done <<EOF
$(cd "$ROOT/generated" && find . -type f ! -name '.*' | sed 's|^\./||' | LC_ALL=C sort)
EOF
fi

if [ "$MODE" = "render" ]; then
  echo "Renderizados: $RENDERED · errores: $ERRORS"
else
  echo "Comprobados: $CHECKED · errores: $ERRORS"
fi
[ "$ERRORS" -eq 0 ]
