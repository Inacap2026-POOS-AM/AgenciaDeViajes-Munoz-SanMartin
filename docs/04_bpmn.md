# BPMN: reserva de un paquete

## Proceso de reserva

![Diagrama BPMN del proceso de reserva de un paquete](img/reserva-paquete-bpmn.svg)

El flujo comienza cuando el Cliente elige un paquete y solicita reservarlo. El sistema verifica que haya una sesión iniciada y cupos disponibles. Si falla alguna verificación, informa el motivo y el proceso termina sin crear la reserva. Si ambas se cumplen, calcula el costo del paquete, solicita la confirmación del Cliente y almacena la reserva con fecha y estado antes de informar el resultado.

El proceso no incorpora pago: los requerimientos del proyecto no definen una actividad de cobro.
