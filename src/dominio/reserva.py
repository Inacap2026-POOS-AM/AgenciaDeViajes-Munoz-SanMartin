"""Modelo de dominio para las reservas de paquetes turísticos."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Reserva:
    """Representa la reserva de un paquete por parte de un cliente."""

    id_cliente: int
    id_paquete: int
    fecha: str | None = None
    estado: str = "vigente"
    id: int | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.id_cliente, int) or self.id_cliente <= 0:
            raise ValueError("El cliente de la reserva no es válido.")
        if not isinstance(self.id_paquete, int) or self.id_paquete <= 0:
            raise ValueError("El paquete seleccionado no es válido.")
