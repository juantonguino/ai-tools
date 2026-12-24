# Herramientas de renderizado

El script `scripts/render-diagrams.sh` solo exige la herramienta de un tipo si hay fuentes de ese tipo.

## Mermaid CLI (`mmdc`)

macOS y Linux (Node.js 22.13 o superior):

```bash
npm install -g @mermaid-js/mermaid-cli
mmdc --version
```

- `mmdc` usa un navegador Chromium mediante Puppeteer, que descarga uno al instalarse.
- Si prefieres usar un Chrome ya instalado (o la descarga está bloqueada), instala con
  `PUPPETEER_SKIP_DOWNLOAD=1` y crea un JSON de Puppeteer:

  ```json
  { "executablePath": "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" }
  ```

  Pásalo con `MMDC_PUPPETEER_CONFIG=/ruta/puppeteer.json`. En Linux sin entorno gráfico o en contenedores
  suele hacer falta además `"args": ["--no-sandbox"]`.
- Linux: si Chromium no arranca por librerías del sistema, instala las dependencias de Chrome de tu
  distribución (en Debian/Ubuntu: `sudo apt-get install -y chromium` y usa su ruta en `executablePath`).

## PlantUML

macOS (Homebrew instala también Java y Graphviz como dependencias):

```bash
brew install plantuml
plantuml -version
```

Si ya tienes Java y prefieres el jar: `brew install openjdk graphviz` y descarga `plantuml.jar` (abajo).

Linux (Debian/Ubuntu):

```bash
sudo apt-get install -y default-jre-headless graphviz
curl -fsSL -o ~/.local/share/plantuml.jar \
  https://repo1.maven.org/maven2/net/sourceforge/plantuml/plantuml/1.2026.9/plantuml-1.2026.9.jar
export PLANTUML_JAR=~/.local/share/plantuml.jar
java -jar "$PLANTUML_JAR" -version
```

- El paquete `plantuml` de algunas distribuciones es antiguo y puede no traer la biblioteca C4; prefiere el jar.
- **Graphviz es opcional.** Sin `dot`, el script usa el motor `smetana` incluido en PlantUML y avisa. El
  resultado es válido, pero la disposición puede diferir de la de Graphviz.
- La biblioteca C4-PlantUML viene incluida (`!include <C4/C4_Context>`): no necesita red.

## Variables de entorno del script

| Variable | Para qué |
|---|---|
| `MMDC` | Ruta a `mmdc` si no está en el `PATH` |
| `MMDC_PUPPETEER_CONFIG` | JSON de Puppeteer para `mmdc` |
| `PLANTUML_JAR` | Ruta a `plantuml.jar`; si no se define, se usa `plantuml` del `PATH` |

Configuración opcional del proyecto: `docs/architecture/mermaid.config.json` (debe definir `"theme"`; sin
tema, Mermaid incrusta una fuente de ~170 KB en cada SVG).
