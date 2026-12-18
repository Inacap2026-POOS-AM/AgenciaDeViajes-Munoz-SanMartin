# Diagrama de clases

El modelo muestra las clases implementadas en src/dominio. Los perfiles se cargan al iniciar sesión según el rol guardado en la tabla usuario.

```mermaid
classDiagram
    direction LR
    class Usuario {
        <<abstract>>
        +int id
        +str nombre
        +str email
        +str password_hash
        +rol str
        +puede_gestionar_destinos() bool
        +puede_gestionar_paquetes() bool
    }
    class Cliente {
        +puede_gestionar_destinos() bool
        +puede_gestionar_paquetes() bool
    }
    class Administrador {
        +puede_gestionar_destinos() bool
        +puede_gestionar_paquetes() bool
    }
    class Destino {
        +int id
        +str nombre
        +str pais
        +str descripcion
        +Decimal precio
    }
    class Paquete {
        +str nombre
        +str fecha_inicio
        +str fecha_termino
        +int cupos
        +tuple destinos
        +calcular_costo() Decimal
    }
    class Reserva {
        +int id_cliente
        +int id_paquete
        +str fecha
        +str estado
        +int id
    }
    Usuario <|-- Cliente
    Usuario <|-- Administrador
    Paquete "0..*" o-- "1..*" Destino : agrupa
    Cliente "1" -- "0..*" Reserva : realiza
    Paquete "1" -- "0..*" Reserva : recibe
```

## Relaciones y reglas

- **Encapsulamiento:** Usuario y Destino exponen propiedades de lectura; Paquete y Reserva no permiten reasignar sus campos tras construirse.
- **Herencia y permisos:** Usuario es abstracta. Cliente y Administrador implementan los métodos de permisos; el menú usa esas respuestas para restringir la gestión.
- **Persistencia:** la base guarda el rol como texto. La autenticación crea una instancia de Cliente o Administrador; no existen tablas separadas por rol.
- **Agregación:** un paquete incluye uno o más destinos y un destino puede pertenecer a varios paquetes. La asociación se guarda en paquete_destino.
- **Reservas:** cada reserva almacena los identificadores del cliente y paquete. El historial se filtra por el cliente autenticado.
- **Costo y cupos:** Paquete.calcular_costo() suma los precios de sus destinos. cupos conserva los cupos disponibles; al reservar se descuenta uno junto con la creación del registro.
- **Visitante:** es un actor, no una clase del dominio.

## Trazabilidad

| Clases o relación | Requerimientos y casos de uso |
|---|---|
| Usuario, Cliente y Administrador | RNF-08; RF-10, RF-11 y RF-17; CU-01 y CU-02 |
| Destino | RF-01 a RF-04; CU-03 a CU-06 |
| Paquete y destinos asociados | RF-05 a RF-09; CU-07, CU-08 y CU-11 |
| Reserva y asociaciones | RF-12 a RF-15; CU-09 y CU-10 |
| Validación transversal | RF-16 |
