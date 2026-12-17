# Diagrama de clases

## Clases del dominio

El diagrama se deriva de los requerimientos funcionales, los casos de uso y el proceso BPMN de reserva. Presenta las seis clases indicadas para el dominio de la agencia.

```mermaid
classDiagram
    direction LR

    class Usuario {
        <<abstract>>
        +int id
        +str nombre
        +str email
        +str hash_clave
        +puede_gestionar_destinos() bool
        +puede_gestionar_paquetes() bool
    }

    class Cliente {
        +puede_gestionar_destinos() bool
        +puede_gestionar_paquetes() bool
        +reservar_paquete(paquete) Reserva
        +consultar_historial() list~Reserva~
    }

    class Administrador {
        +puede_gestionar_destinos() bool
        +puede_gestionar_paquetes() bool
        +registrar_destino(destino) void
        +modificar_destino(destino) void
        +eliminar_destino(id) void
        +crear_paquete(paquete) void
        +actualizar_destinos(paquete, destinos) void
    }

    class Destino {
        +int id
        +str nombre
        +str pais
        +str descripcion
        +Decimal precio
    }

    class Paquete {
        +int id
        +str nombre
        +date fecha_inicio
        +date fecha_termino
        +int cupos_totales
        +calcular_costo() Decimal
        +consultar_disponibilidad() int
    }

    class Reserva {
        +int id
        +datetime fecha
        +str estado
    }

    Usuario <|-- Cliente
    Usuario <|-- Administrador

    Paquete "0..*" o-- "1..*" Destino : agrupa
    Cliente "1" -- "0..*" Reserva : realiza
    Paquete "1" -- "0..*" Reserva : recibe
```

## Relaciones y reglas

- **Herencia y clase abstracta:** Usuario concentra los datos comunes y no se instancia directamente. Cliente y Administrador heredan de ella.
- **Polimorfismo:** ambos subtipos implementan puede_gestionar_destinos() y puede_gestionar_paquetes() con resultados distintos. El cliente no tiene permisos de gestión; el administrador sí. El registro público crea usuarios con rol Cliente.
- **Agregación:** un Paquete agrupa uno o más Destino. Un destino puede estar asociado a ningún paquete o a varios. El destino conserva su identidad si se elimina un paquete, por eso la relación usa rombo vacío.
- **Reservas:** cada Reserva corresponde a exactamente un Cliente y un Paquete. Un cliente o paquete puede tener cero o muchas reservas. El historial se consulta para el cliente autenticado.
- **Costo y disponibilidad:** Paquete.calcular_costo() suma los precios de sus destinos asociados (RF-09). consultar_disponibilidad() refleja los cupos totales menos las reservas que ocupan cupo (RF-08 y RF-13).
- **Composición:** no se usa rombo lleno. Ni Destino ni Reserva dependen del ciclo de vida de Paquete: los destinos existen por sí mismos y las reservas deben conservarse como registros (RF-14). La relación paquete-destino es, por tanto, agregación.
- **Visitante:** aparece como actor en los casos de uso, no como entidad persistente, así que no se modela como clase.

## Trazabilidad

| Clases o relación | Requerimientos y casos de uso |
|---|---|
| Destino | RF-01 a RF-04; CU-03 a CU-06 |
| Paquete y su agregación con Destino | RF-05 a RF-09; CU-07, CU-08 y CU-11 |
| Usuario, Cliente y Administrador | RF-10, RF-11 y RF-17; CU-01 y CU-02 |
| Reserva y sus asociaciones | RF-12 a RF-15; CU-09 y CU-10 |
| Validación transversal | RF-16 |
