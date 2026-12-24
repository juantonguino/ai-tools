# Sintaxis PlantUML por tipo

Cada bloque es un diagrama válido (las pruebas del paquete los validan con PlantUML). Los nombres son
genéricos: usa los del inventario del proyecto. Para C4 consulta los ejemplos de la skill `c4-architecture`.

## Secuencia

```plantuml
@startuml
title Crear un pedido
actor "Cliente" as cliente
participant "Aplicación web" as web
participant "API" as api
database "Base de datos" as bd

cliente -> web : Confirma el carrito
web -> api : POST /pedidos
activate api
api -> bd : INSERT pedido
bd --> api : id
alt pago aceptado
  api --> web : 201 Created
else pago rechazado
  api --> web : 402 Payment Required
end
deactivate api
note over api, bd : La transacción se confirma tras el cobro
@enduml
```

## Clases

```plantuml
@startuml
title Dominio de pedidos
package pedidos {
  class Pedido {
    -id : String
    -fecha : Date
    +total() : Decimal
  }
  class LineaPedido {
    -cantidad : int
  }
  interface RepositorioPedidos {
    +guardar(pedido : Pedido)
  }
  class RepositorioPedidosSql
}
package clientes {
  class Cliente
}

Cliente "1" --> "0..*" Pedido : realiza
Pedido "1" *-- "1..*" LineaPedido : contiene
RepositorioPedidosSql ..|> RepositorioPedidos
RepositorioPedidos ..> Pedido
note right of Pedido : Agregado raíz: las líneas solo se modifican a través del pedido
@enduml
```

## Componentes

```plantuml
@startuml
title Componentes de la API
package "API" {
  [Controlador de pedidos] as ctl
  [Servicio de pedidos] as svc
  [Repositorio de pedidos] as repo
}
interface "REST /pedidos" as rest
database "Base de datos" as bd

rest - ctl
ctl --> svc : delega
svc --> repo : guarda
repo --> bd : SQL
@enduml
```

## Despliegue

```plantuml
@startuml
title Despliegue en producción
node "Clúster de contenedores" as cluster {
  artifact "api.jar" as api
}
node "Servidor de base de datos" as srvbd {
  database "PostgreSQL" as bd
}
cloud "Pasarela de pagos" as pagos

api --> bd : JDBC/TLS
api --> pagos : HTTPS
@enduml
```

## Actividad

```plantuml
@startuml
title Procesar un pedido
start
:Recibir pedido;
if (¿Hay stock?) then (sí)
  :Reservar stock;
  fork
    :Cobrar;
  fork again
    :Preparar envío;
  end fork
  :Confirmar pedido;
else (no)
  :Rechazar pedido;
endif
stop
@enduml
```

## Estados

```plantuml
@startuml
title Ciclo de vida del pedido
[*] --> Borrador
Borrador --> Enviado : enviar
Enviado --> Pagado : pago aceptado
Enviado --> Cancelado : pago rechazado
Pagado --> [*]
Cancelado --> [*]
state Enviado : esperando respuesta de la pasarela
@enduml
```

## Casos de uso

```plantuml
@startuml
title Casos de uso de la tienda
left to right direction
actor "Cliente" as cliente
actor "Administrador" as admin
rectangle "Tienda en línea" {
  usecase "Comprar productos" as uc_comprar
  usecase "Pagar" as uc_pagar
  usecase "Gestionar catálogo" as uc_catalogo
}
cliente --> uc_comprar
uc_comprar ..> uc_pagar : <<include>>
admin --> uc_catalogo
@enduml
```

## Errores frecuentes

- Más de un `@startuml` en un archivo: genera varios SVG; el script lo rechaza.
- Acentos o espacios en ids sin comillas: usa alias (`"Aplicación web" as web`).
- `!include` de una URL: necesita red y no es reproducible. Usa la biblioteca estándar (`<C4/...>`) o
  archivos locales.
- PlantUML dibuja una imagen de error en vez de fallar en algunos casos: revisa el código de salida
  (`200` = error) y el SVG.
