# Casos de uso

## Actores

| Actor | Qué viene a hacer |
|---|---|
| Visitante | Registrarse, iniciar sesión y explorar la oferta de destinos y paquetes. |
| Cliente | Iniciar sesión, consultar paquetes, reservar y revisar sus reservas. |
| Administrador | Iniciar sesión y mantener destinos y paquetes turísticos. |

## Diagrama

```mermaid
%%{init: {"themeVariables": {"fontSize": "16px"}, "flowchart": {"curve": "stepAfter", "nodeSpacing": 18, "rankSpacing": 35, "padding": 8}}}%%
flowchart LR
  subgraph Usuarios["Actores"]
    direction TB
    V["Visitante"]
    C["Cliente"]
  end

  subgraph Sistema["Sistema Agencia de Viajes"]
    direction TB
    CU01(["CU-01 Registrar usuario"])
    CU02(["CU-02 Autenticar usuario"])
    CU03(["CU-03 Listar destinos"])
    CU04(["CU-04 Registrar destino"])
    CU05(["CU-05 Modificar destino"])
    CU06(["CU-06 Eliminar destino"])
    CU07(["CU-07 Crear paquete turístico"])
    CU08(["CU-08 Consultar disponibilidad<br/>de paquetes"])
    CU09(["CU-09 Reservar paquete turístico"])
    CU10(["CU-10 Consultar historial<br/>de reservas"])
    CU11(["CU-11 Actualizar destinos<br/>del paquete"])
  end

  A["Administrador"]

  V --- CU01
  V --- CU02
  V --- CU03
  V --- CU08
  C --- CU02
  C --- CU03
  C --- CU08
  C --- CU09
  C --- CU10
  CU02 --- A
  CU03 --- A
  CU04 --- A
  CU05 --- A
  CU06 --- A
  CU07 --- A
  CU08 --- A
  CU11 --- A
```

## Trazabilidad

| Caso de uso | Actor | RF que cubre |
|---|---|---|
| CU-01 Registrar usuario | Visitante | RF-10, RF-16 |
| CU-02 Autenticar usuario | Visitante, Cliente, Administrador | RF-11, RF-16 |
| CU-03 Listar destinos | Visitante, Cliente, Administrador | RF-04 |
| CU-04 Registrar destino | Administrador | RF-01, RF-16, RF-17 |
| CU-05 Modificar destino | Administrador | RF-02, RF-16, RF-17 |
| CU-06 Eliminar destino | Administrador | RF-03, RF-16, RF-17 |
| CU-07 Crear paquete turístico | Administrador | RF-05, RF-06, RF-07, RF-09, RF-16, RF-17 |
| CU-08 Consultar disponibilidad de paquetes | Visitante, Cliente, Administrador | RF-08 |
| CU-09 Reservar paquete turístico | Cliente | RF-12, RF-13, RF-14, RF-16 |
| CU-10 Consultar historial de reservas | Cliente | RF-15 |
| CU-11 Actualizar destinos del paquete | Administrador | RF-09, RF-16, RF-17 |

RF-16 se aplica como validación transversal en las operaciones que reciben datos. RF-17 se satisface restringiendo las operaciones de gestión de destinos y paquetes a Administrador. CU-11 representa el cambio de destinos de un paquete y el recálculo del costo exigido por RF-09. No se usa include porque estas relaciones no agregan un comportamiento obligatorio independiente al objetivo principal.
