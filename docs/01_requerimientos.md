# Requerimientos — Agencia de viajes

Proyecto: Viajes Aventura (TI3021, Unidad 4).

## Requerimientos funcionales

| ID | Módulo | Descripción | Prioridad | Criterio de aceptación |
|---|---|---|---|---|
| RF-01 | Destinos | El sistema debe permitir registrar un destino turístico con nombre, país, descripción y precio. | Alta | Al registrar un destino con datos válidos, queda guardado con un ID único y aparece en el listado. Con algún campo vacío o precio ≤ 0, no se guarda y se muestra un mensaje de error. |
| RF-02 | Destinos | El sistema debe permitir modificar la información de un destino existente. | Alta | Tras modificar un campo, el listado y la base de datos muestran el nuevo valor. Si el ID no existe, se informa el error sin alterar datos. |
| RF-03 | Destinos | El sistema debe permitir eliminar un destino existente. | Media | Tras eliminarlo, el destino no aparece en el listado. Si el destino pertenece a un paquete, la eliminación se rechaza con un mensaje. |
| RF-04 | Destinos | El sistema debe permitir listar los destinos disponibles. | Alta | El listado muestra todos los destinos guardados con ID, nombre, país y precio. Con la base vacía, muestra el mensaje «No hay destinos registrados». |
| RF-05 | Paquetes | El sistema debe permitir crear un paquete turístico asociando uno o más destinos. | Alta | Un paquete creado con 2 destinos queda guardado con ambas asociaciones. Un paquete sin destinos se rechaza. |
| RF-06 | Paquetes | El sistema debe permitir definir las fechas de inicio y término de un paquete. | Alta | Si la fecha de término es anterior a la de inicio, o la de inicio es pasada, se rechaza con mensaje. Con fechas válidas, se guardan y se muestran en la consulta. |
| RF-07 | Paquetes | El sistema debe permitir definir la cantidad de cupos de un paquete. | Alta | Solo se aceptan enteros ≥ 1. El valor guardado se muestra al consultar el paquete. |
| RF-08 | Paquetes | El sistema debe permitir consultar la disponibilidad de los paquetes. | Alta | Cada paquete muestra sus cupos restantes (cupos totales − reservas vigentes). Las reservas anuladas no consumen cupo. Un paquete sin cupos se muestra como «Agotado». |
| RF-09 | Paquetes | El sistema debe calcular el costo de un paquete a partir de los destinos seleccionados. | Alta | Un paquete con destinos de $100.000 y $150.000 muestra un costo de $250.000. Al agregar o quitar un destino, el costo se recalcula. |
| RF-10 | Usuarios | El sistema debe permitir registrar un usuario nuevo. | Alta | Con nombre, email válido y contraseña de al menos 8 caracteres, se crea la cuenta. Una contraseña que no cumple el mínimo o un email ya registrado se rechaza con mensaje. |
| RF-11 | Usuarios | El sistema debe permitir autenticar a un usuario registrado. | Alta | Con credenciales correctas se inicia sesión. Con credenciales incorrectas se niega el acceso y no se ejecuta ninguna función protegida. |
| RF-12 | Reservas | El sistema debe permitir a un Cliente autenticado reservar un paquete. | Alta | Al reservar un paquete con cupos, se crea una reserva vigente asociada al Cliente y al paquete, con fecha y estado. Sin sesión iniciada, la opción no está disponible. |
| RF-13 | Reservas | El sistema debe impedir reservar un paquete sin cupos disponibles. | Alta | Si los cupos restantes son 0, el intento de reserva se rechaza con mensaje y no se crea ningún registro. |
| RF-14 | Reservas | El sistema debe almacenar cada reserva en la base de datos. | Alta | Tras cerrar y volver a abrir la aplicación, las reservas creadas siguen existiendo. |
| RF-15 | Reservas | El sistema debe permitir a un usuario consultar su historial de reservas. | Media | El historial muestra solo las reservas del Cliente autenticado, ordenadas de más reciente a más antigua. Un Cliente sin reservas ve el mensaje «Sin reservas». |
| RF-16 | Sistema | El sistema debe validar los datos ingresados por el usuario antes de procesarlos. | Alta | Con campos vacíos, tipos incorrectos o fuera de rango, la operación se rechaza e indica qué campo es inválido. Ningún dato inválido llega a la base de datos. |
| RF-17 | Sistema | El sistema debe restringir la gestión de destinos y paquetes al rol administrador. | Alta | Un usuario con rol cliente no puede ejecutar RF-01 a RF-03 ni RF-05 a RF-07; el intento se rechaza con mensaje. |

## Requerimientos no funcionales

| ID | Atributo | Especificación | Prioridad | Cómo se verifica |
|---|---|---|---|---|
| RNF-01 | Seguridad | Las contraseñas deben almacenarse como hash con una librería de repositorio oficial (p. ej. bcrypt de PyPI); nunca en texto plano. | Alta | Al abrir la base de datos, ninguna contraseña es legible. Una prueba confirma que el hash difiere de la contraseña original. |
| RNF-02 | Seguridad | Todas las consultas SQL deben ser parametrizadas. | Alta | Revisión de código: no hay SQL construido por concatenación. Prueba con `' OR '1'='1` en el login: el acceso es rechazado. |
| RNF-03 | Seguridad | Las credenciales de conexión y claves no deben estar en el código fuente. | Alta | Búsqueda en el repositorio sin credenciales; el archivo de configuración está en `.gitignore`. |
| RNF-04 | Seguridad | Los mensajes de error del inicio de sesión no deben revelar si el usuario existe. | Media | Con email inexistente y con contraseña incorrecta se muestra el mismo mensaje. |
| RNF-05 | Seguridad | Las librerías externas deben provenir de repositorios oficiales, con versiones fijadas en `requirements.txt`. | Media | `requirements.txt` existe, lista versiones exactas y todas las librerías se instalan desde PyPI. |
| RNF-06 | Persistencia | Los datos de usuarios, destinos, paquetes y reservas deben conservarse entre ejecuciones. | Alta | Se crean datos, se cierra la aplicación, se vuelve a abrir y los datos siguen disponibles. |
| RNF-07 | Persistencia | La base de datos debe mantener integridad referencial mediante claves foráneas. | Alta | Insertar una reserva con un `id_paquete` inexistente falla con error de la base de datos. |
| RNF-08 | Arquitectura | La solución debe implementarse con programación orientada a objetos: Usuario es abstracta; Cliente y Administrador son sus subclases; Destino, Paquete y Reserva son las otras clases del dominio. | Alta | Cada clase del diagrama UML existe en el código con sus atributos y métodos principales. |
| RNF-09 | Arquitectura | El código debe separarse en capas: modelos, acceso a datos, seguridad e interfaz de usuario. | Alta | Existen carpetas o módulos separados; no hay sentencias SQL fuera de la capa de acceso a datos. |
| RNF-10 | Calidad | Las clases y funciones públicas deben tener docstring que indique su propósito, parámetros y retorno. | Media | Revisión de código: 100 % de las clases y funciones públicas con docstring. |
