"""Modelo y reglas de validación para paquetes turísticos."""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from src.dominio.destino import Destino


@dataclass(frozen=True)
class Paquete:
    """Representa un paquete con fechas, cupos y destinos asociados."""

    nombre: str
    fecha_inicio: str
    fecha_termino: str
    cupos: int
    destinos: tuple[Destino, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        """Guarda los destinos como una colección no modificable."""
        object.__setattr__(self, "destinos", tuple(self.destinos))

    def calcular_costo(self) -> Decimal:
        """Suma los precios de los destinos incluidos en el paquete."""
        return sum((destino.precio for destino in self.destinos), Decimal("0"))


def validar_paquete(nombre: str, inicio: str, termino: str, cupos: int, destinos: list[int]) -> None:
    """Valida los datos del paquete y lanza ValueError con una explicación."""
    if not nombre.strip():
        raise ValueError("El nombre del paquete es obligatorio.")
    try:
        fecha_inicio = date.fromisoformat(inicio)
        fecha_termino = date.fromisoformat(termino)
    except (TypeError, ValueError) as error:
        raise ValueError("Ingrese fechas válidas en formato AAAA-MM-DD.") from error
    if fecha_inicio < date.today():
        raise ValueError("La fecha de inicio no puede ser anterior a hoy.")
    if fecha_termino < fecha_inicio:
        raise ValueError("La fecha de término no puede ser anterior a la de inicio.")
    if not isinstance(cupos, int) or isinstance(cupos, bool) or cupos < 1:
        raise ValueError("Los cupos deben ser un número entero mayor que cero.")
    if not destinos or any(not isinstance(i, int) for i in destinos) or len(set(destinos)) != len(destinos):
        raise ValueError("Seleccione uno o más destinos válidos, sin repetir.")
