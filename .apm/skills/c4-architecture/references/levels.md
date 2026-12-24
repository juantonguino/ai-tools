# Niveles C4: qué incluir y ejemplos

Los ejemplos usan C4-PlantUML, que viene en la biblioteca estándar de PlantUML (`!include <C4/...>`) y no
necesita red. Todos son válidos y se renderizan con el script de la skill `architecture-documentation`.
Los nombres son genéricos: sustitúyelos por los del inventario, nunca los copies tal cual.

## Contexto (nivel 1)

Incluye: el sistema como una caja, los actores y los sistemas externos con los que habla.
Excluye: tecnologías internas, contenedores, bases de datos propias.

```plantuml
@startuml
!include <C4/C4_Context>
title Contexto: Tienda en línea

Person(cliente, "Cliente", "Compra productos")
System(tienda, "Tienda en línea", "Catálogo, carrito y pedidos")
System_Ext(pagos, "Pasarela de pagos", "Cobra con tarjeta")
System_Ext(correo, "Servicio de correo", "Envía confirmaciones")

Rel(cliente, tienda, "Compra", "HTTPS")
Rel(tienda, pagos, "Cobra el pedido", "HTTPS/JSON")
Rel(tienda, correo, "Envía la confirmación", "SMTP")
SHOW_LEGEND()
@enduml
```

## Contenedores (nivel 2)

Incluye: las unidades ejecutables y de datos del sistema dentro de un `System_Boundary`, con tecnología.
Excluye: módulos internos, detalles de infraestructura (eso es despliegue).

```plantuml
@startuml
!include <C4/C4_Container>
title Contenedores: Tienda en línea

Person(cliente, "Cliente")
System_Ext(pagos, "Pasarela de pagos")

System_Boundary(tienda, "Tienda en línea") {
  Container(web, "Aplicación web", "React", "Interfaz de compra")
  Container(api, "API", "Node.js", "Reglas de negocio y pedidos")
  ContainerDb(bd, "Base de datos", "PostgreSQL", "Productos y pedidos")
  ContainerQueue(cola, "Cola de eventos", "RabbitMQ", "Eventos de pedido")
}

Rel(cliente, web, "Usa", "HTTPS")
Rel(web, api, "Llama", "HTTPS/JSON")
Rel(api, bd, "Lee y escribe", "SQL/TCP")
Rel(api, cola, "Publica pedido creado", "AMQP")
Rel(api, pagos, "Cobra", "HTTPS/JSON")
SHOW_LEGEND()
@enduml
```

## Componentes (nivel 3)

Incluye: los componentes de **un** contenedor, dentro de un `Container_Boundary`, y lo que está fuera con lo
que se relacionan directamente. Excluye: clases sueltas, utilidades.

```plantuml
@startuml
!include <C4/C4_Component>
title Componentes: API

Container(web, "Aplicación web", "React")
ContainerDb(bd, "Base de datos", "PostgreSQL")

Container_Boundary(api, "API") {
  Component(pedidos_ctl, "Controlador de pedidos", "Express", "Expone /pedidos")
  Component(pedidos_svc, "Servicio de pedidos", "TypeScript", "Valida y crea pedidos")
  Component(pedidos_repo, "Repositorio de pedidos", "Prisma", "Persistencia de pedidos")
}

Rel(web, pedidos_ctl, "POST /pedidos", "HTTPS/JSON")
Rel(pedidos_ctl, pedidos_svc, "Delega")
Rel(pedidos_svc, pedidos_repo, "Guarda")
Rel(pedidos_repo, bd, "Inserta", "SQL")
@enduml
```

## Dinámico

Un flujo concreto, con las relaciones numeradas en orden. Usa los mismos ids que en contenedores o componentes.

```plantuml
@startuml
!include <C4/C4_Dynamic>
title Dinámico: crear un pedido

Person(cliente, "Cliente")
Container(web, "Aplicación web", "React")
Container(api, "API", "Node.js")
ContainerDb(bd, "Base de datos", "PostgreSQL")

Rel(cliente, web, "Confirma el carrito")
Rel(web, api, "POST /pedidos", "HTTPS/JSON")
Rel(api, bd, "Inserta el pedido", "SQL")
@enduml
```

## Despliegue

Nodos (entornos, máquinas, servicios gestionados) y qué contenedor corre en cada uno. Los nodos marcan
límites de confianza.

```plantuml
@startuml
!include <C4/C4_Deployment>
title Despliegue: producción

Deployment_Node(nube, "Nube", "AWS us-east-1") {
  Deployment_Node(ecs, "Clúster", "ECS Fargate") {
    Container(api, "API", "Node.js")
  }
  Deployment_Node(rds, "Base de datos gestionada", "RDS") {
    ContainerDb(bd, "Base de datos", "PostgreSQL")
  }
}

Rel(api, bd, "Lee y escribe", "SQL/TLS")
@enduml
```

## Lista de comprobación de consistencia

- [ ] Cada elemento de cada diagrama está en el inventario y tiene evidencia.
- [ ] Los ids y nombres coinciden en todos los niveles.
- [ ] Todo contenedor del nivel 2 está dentro del sistema del nivel 1 que lo contiene.
- [ ] Todo componente del nivel 3 está dentro de un contenedor del nivel 2.
- [ ] Las relaciones de niveles inferiores aparecen agregadas en los superiores (si `pedidos_repo` habla con
      `bd`, en contenedores `api` habla con `bd`).
- [ ] Cada relación tiene verbo y protocolo; las asíncronas lo dicen.
- [ ] Ningún diagrama mezcla lo existente con lo propuesto.
- [ ] Lo que no se pudo confirmar está en "Incertidumbres", no dibujado como hecho.
