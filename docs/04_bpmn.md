# BPMN: reserva de un paquete

## Proceso de reserva

![Diagrama BPMN del proceso de reserva de un paquete](img/reserva-paquete-bpmn.svg)

El Cliente inicia sesión, elige un paquete y solicita reservarlo. El sistema comprueba la sesión y los cupos; si alguna verificación falla, informa el motivo y termina sin crear la reserva. Si ambas se cumplen, calcula el costo, descuenta un cupo y guarda la reserva con fecha y estado en una transacción antes de informar el resultado. El programa no solicita una confirmación adicional.

El proceso no incorpora pago: los requerimientos del proyecto no definen una actividad de cobro.
