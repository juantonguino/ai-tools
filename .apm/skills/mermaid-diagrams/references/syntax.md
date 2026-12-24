# Sintaxis Mermaid por tipo

Cada bloque es un diagrama válido (las pruebas del paquete los validan con `mmdc`). Los nombres son
genéricos: usa los del inventario del proyecto.

## Flowchart

```mermaid
flowchart LR
  cliente((Cliente)) -->|Confirma carrito| validar[Validar pedido]
  validar --> stock{¿Hay stock?}
  stock -->|Sí| cobrar[Cobrar]
  stock -->|No| rechazar[Rechazar pedido]
  cobrar --> bd[(Base de datos)]
  subgraph api [API]
    validar
    stock
    cobrar
  end
```

- Dirección: `LR`, `RL`, `TD`, `BT`. Etiqueta en la flecha: `-->|texto|`. Línea discontinua: `-.->`.

## Secuencia

```mermaid
sequenceDiagram
  autonumber
  actor cliente as Cliente
  participant web as Aplicación web
  participant api as API
  participant bd as Base de datos
  cliente->>web: Confirma el carrito
  web->>api: POST /pedidos
  api->>bd: INSERT pedido
  bd-->>api: id del pedido
  alt Pago aceptado
    api-->>web: 201 Created
  else Pago rechazado
    api-->>web: 402 Payment Required
  end
  Note over api,bd: La transacción se confirma tras el cobro
```

- `->>` llamada síncrona, `-->>` respuesta, `-)` mensaje asíncrono. Bloques: `alt/else`, `opt`, `loop`, `par`.

## Clases

```mermaid
classDiagram
  class Pedido {
    +String id
    +Date fecha
    +total() Decimal
  }
  class LineaPedido {
    +int cantidad
  }
  class Repositorio {
    <<interface>>
    +guardar(Pedido pedido)
  }
  Cliente "1" --> "0..*" Pedido : realiza
  Pedido "1" *-- "1..*" LineaPedido : contiene
  RepositorioPedidos ..|> Repositorio
```

- `<|--` herencia, `*--` composición, `o--` agregación, `-->` asociación, `..>` dependencia,
  `..|>` realización. Multiplicidad entre comillas a cada lado.

## Estados

```mermaid
stateDiagram-v2
  [*] --> Borrador
  Borrador --> Enviado : enviar
  Enviado --> Pagado : pago aceptado
  Enviado --> Cancelado : pago rechazado
  Pagado --> [*]
  Cancelado --> [*]
  note right of Enviado : Espera respuesta de la pasarela
```

## Entidad-relación

```mermaid
erDiagram
  CLIENTE ||--o{ PEDIDO : realiza
  PEDIDO ||--|{ LINEA_PEDIDO : contiene
  PRODUCTO ||--o{ LINEA_PEDIDO : aparece_en
  PEDIDO {
    string id PK
    string cliente_id FK
    date fecha
  }
  LINEA_PEDIDO {
    string pedido_id FK
    string producto_id FK
    int cantidad
  }
```

- Cardinalidad: `||` uno, `o|` cero o uno, `}|` uno o más, `}o` cero o más.

## Arquitectura

```mermaid
architecture-beta
  group nube(cloud)[Nube]
  service web(internet)[Aplicación web] in nube
  service api(server)[API] in nube
  service bd(database)[Base de datos] in nube
  web:R --> L:api
  api:R --> L:bd
```

- Iconos incluidos: `cloud`, `database`, `disk`, `internet`, `server`. Los lados (`L`, `R`, `T`, `B`)
  indican desde dónde sale y llega cada flecha. Es una vista de infraestructura, no sustituye a C4.

## Git graph

```mermaid
gitGraph
  commit id: "chore: initial commit"
  branch 001-pedidos
  checkout 001-pedidos
  commit id: "docs(spec): pedidos"
  commit id: "feat(api): crear pedido"
  checkout main
  merge 001-pedidos id: "feat(api): pedidos (squash)"
  commit id: "chore: v0.1.0" tag: "v0.1.0"
```

## Errores frecuentes

- Palabras reservadas como id (`end`, `graph`): usa otro id (`fin((Fin))`).
- Paréntesis o corchetes dentro de una etiqueta sin comillas: `nodo["Etiqueta (con paréntesis)"]`.
- En `erDiagram`, los nombres de relación no admiten espacios: `aparece_en` o `"aparece en"`.
- `architecture-beta` y la sintaxis C4 de Mermaid pueden cambiar entre versiones de Mermaid: valida
  siempre con el `mmdc` del proyecto.
