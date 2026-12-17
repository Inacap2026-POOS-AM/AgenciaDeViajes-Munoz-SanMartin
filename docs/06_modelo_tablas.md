# Modelo de tablas

## Diagrama

El modelo relacional se deriva del diagrama de clases de la [tarea 5](05_clases.md). Los roles Cliente y Administrador se almacenan en la columna rol de usuario; no requieren tablas adicionales.

```mermaid
erDiagram
    USUARIO {
        INTEGER id PK
        TEXT nombre
        TEXT email UK
        TEXT password_hash
        TEXT rol
    }

    DESTINO {
        INTEGER id PK
        TEXT nombre
        TEXT pais
        TEXT descripcion
        NUMERIC precio
    }

    PAQUETE {
        INTEGER id PK
        TEXT nombre
        DATE fecha_inicio
        DATE fecha_termino
        INTEGER cupos_totales
        INTEGER cupos
    }

    PAQUETE_DESTINO {
        INTEGER id_paquete PK
        INTEGER id_destino PK
    }

    RESERVA {
        INTEGER id PK
        INTEGER id_cliente FK
        INTEGER id_paquete FK
        DATETIME fecha
        TEXT estado
    }

    USUARIO ||--o{ RESERVA : realiza
    PAQUETE ||--o{ RESERVA : recibe
    PAQUETE ||--|{ PAQUETE_DESTINO : contiene
    DESTINO ||--o{ PAQUETE_DESTINO : incluye
```

## Llaves y restricciones

| Tabla | Llave primaria | Llaves foráneas y restricciones |
|---|---|---|
| usuario | id | nombre, email, password_hash y rol son obligatorios; email es único; rol acepta cliente o administrador. La contraseña se almacena como hash. |
| destino | id | nombre, pais, descripcion y precio son obligatorios; precio debe ser mayor que cero. |
| paquete | id | nombre, fechas y cupos son obligatorios; fecha_termino debe ser igual o posterior a fecha_inicio; fecha_inicio no puede ser pasada; cupos_totales debe ser al menos 1; cupos debe estar entre 0 y cupos_totales. |
| paquete_destino | (id_paquete, id_destino) | Ambas columnas son obligatorias y foráneas: id_paquete referencia paquete(id); id_destino referencia destino(id). La llave compuesta evita asociar dos veces el mismo destino a un paquete. |
| reserva | id | id_cliente, id_paquete, fecha y estado son obligatorios; id_cliente referencia usuario(id) y debe corresponder a un usuario con rol cliente; id_paquete referencia paquete(id); estado acepta vigente o anulada y comienza como vigente. |

## Reglas de integridad

- Cada reserva pertenece a exactamente un cliente y un paquete. Un cliente o paquete puede tener cero o muchas reservas.
- Cada paquete tiene uno o más destinos. Un destino puede no estar asociado a paquetes o pertenecer a varios; por eso se usa la tabla intermedia paquete_destino.
- Al eliminar un paquete, se pueden borrar sus filas de paquete_destino sin borrar los destinos. No se elimina un destino que todavía está asociado a un paquete (RF-03).
- cupos representa los cupos disponibles y parte con el mismo valor que cupos_totales. Al reservar, se descuenta un cupo en la misma transacción que crea la reserva vigente. Este valor corresponde a cupos_totales menos las reservas vigentes (RF-08, RF-12 y RF-13).
- El costo del paquete se calcula sumando los precios de sus destinos; no se duplica como una columna almacenada (RF-09).
- Las restricciones que dependen de otras tablas, como comprobar que id_cliente tenga rol cliente y mantener cupos sincronizados con las reservas, se validan en la lógica transaccional de la aplicación.
