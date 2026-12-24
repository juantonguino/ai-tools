# Inventario arquitectónico

El inventario es la fuente de los diagramas C4. Constrúyelo **antes** de dibujar y guárdalo en la sección
"Inventario" de `docs/architecture/README.md`. Cada fila necesita evidencia: si no puedes señalar un archivo,
la fila va a "Incertidumbres".

## Dónde buscar

| Elemento | Evidencia típica en el repositorio |
|---|---|
| Actores (personas, roles) | Roles y permisos en el código, rutas de autenticación, README, historias de usuario o specs |
| Sistemas externos | SDK y clientes HTTP en las dependencias (`package.json`, `pom.xml`, `requirements.txt`, `go.mod`), URLs y claves en la configuración (`.env.example`, `application.yml`), webhooks |
| Contenedores | Puntos de entrada (`main`, `Dockerfile`, `Procfile`), servicios en `docker-compose.yml`, apps de un monorepo, bases de datos y colas en la configuración, funciones serverless |
| Componentes | Módulos o paquetes de primer nivel dentro de un contenedor, controladores, servicios, repositorios, workers |
| Relaciones | Llamadas entre módulos, clientes HTTP/gRPC, productores y consumidores de colas, consultas a BD |
| Protocolos | Esquema de las URLs, librerías usadas (gRPC, AMQP, JDBC), configuración de puertos |
| Límites de confianza | Redes y VPC en la infraestructura como código, autenticación entre servicios, terceros, el navegador del usuario |
| Despliegue | `Dockerfile`, Kubernetes/Helm, Terraform, pipelines de CI/CD, configuración de la nube |

Comandos útiles para un primer barrido (adáptalos al proyecto):

```bash
git ls-files | head -200
git ls-files | grep -iE 'dockerfile|compose|helm|terraform|\.tf$|k8s|serverless|procfile'
git ls-files | grep -iE 'package\.json|pom\.xml|build\.gradle|requirements|pyproject|go\.mod|cargo\.toml'
```

## Plantilla

Copia estas tablas al README de arquitectura y llénalas. La columna **Estado** es `existente` o `propuesto`.

### Actores

| Id | Actor | Descripción | Evidencia |
|---|---|---|---|

### Sistemas externos

| Id | Sistema | Para qué se usa | Protocolo | Evidencia |
|---|---|---|---|---|

### Contenedores

| Id | Contenedor | Tecnología | Responsabilidad | Estado | Evidencia |
|---|---|---|---|---|---|

### Componentes (solo de los contenedores que se detallan)

| Id | Contenedor | Componente | Responsabilidad | Evidencia |
|---|---|---|---|---|

### Relaciones

| Origen | Destino | Qué hace | Protocolo | Síncrona/asíncrona | Evidencia |
|---|---|---|---|---|---|

### Límites de confianza

| Límite | Quién lo controla | Elementos dentro | Evidencia |
|---|---|---|---|

## Criterios

- Un contenedor es algo que se **ejecuta o almacena datos por separado** (app, servicio, BD, cola, bucket).
  Una librería o un módulo no es un contenedor.
- Un sistema externo es algo que el equipo **no controla**. Si el equipo lo despliega, es un contenedor.
- Si dos fuentes se contradicen (README dice una cosa, el código otra), manda el código y la discrepancia
  va a "Incertidumbres".
