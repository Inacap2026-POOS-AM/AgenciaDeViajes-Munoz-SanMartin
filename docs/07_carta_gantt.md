# Carta Gantt

La planificación refleja el avance real: los pasos 1 a 4 se completaron el 04/12 y los pasos 5 a 7 el 17/12. El paso 8 sigue pendiente de confirmación en otro computador; el paso 10 se completó el 17/12 y los pasos 9, 11, 12 y 13 quedan planificados para esa fecha; el 18/12 se reserva para la entrega y las defensas. Las tareas sin `done` siguen pendientes.

```mermaid
gantt
    title Viajes Aventura
    dateFormat YYYY-MM-DD
    axisFormat %d/%m

    section Documentación inicial
    Paso 1 - Requerimientos (Benjamin Muñoz) :done, p1, 2026-12-04, 1d
    Paso 2 - Casos de uso (Benjamin Muñoz) :done, p2, 2026-12-04, 1d
    Paso 3 - Backlog (Benjamin Muñoz) :done, p3, 2026-12-04, 1d
    Paso 4 - BPMN (Benjamin Muñoz) :done, p4, 2026-12-04, 1d

    section Diseño
    Paso 5 - Diagrama de clases (Benjamin Muñoz) :done, p5, 2026-12-17, 1d
    Paso 6 - Modelo de tablas (Benjamin Muñoz) :done, p6, 2026-12-17, 1d
    Paso 7 - Carta Gantt (Benjamin Muñoz) :done, p7, 2026-12-17, 1d

    section Código planificado para el 17/12
    Paso 8 - Base del proyecto (Benjamin Muñoz) :active, p8, 2026-12-17, 1d
    Paso 9 - Registro e inicio de sesión (Maximiliano San Martín) :p9, 2026-12-17, 1d
    Paso 10 - Gestión de destinos (Benjamin Muñoz) :done, p10, 2026-12-17, 1d
    Paso 11 - Paquetes turísticos (Maximiliano San Martín) :p11, 2026-12-17, 1d
    Paso 12 - Reservas y control de cupos (Benjamin Muñoz) :p12, 2026-12-17, 1d

    section Preparación y entrega
    Paso 13 - Informe y ensayo de defensa (todo el equipo) :p13, 2026-12-17, 1d
    Entrega y defensas (Benjamin Muñoz y Maximiliano San Martín) :milestone, fin, 2026-12-18, 0d
```
