"""Modelo de dominio para un destino turístico."""

from decimal import Decimal, InvalidOperation


class Destino:
    """Representa un destino turístico ofrecido por la agencia."""

    def __init__(
        self,
        nombre: str,
        pais: str,
        descripcion: str,
        precio: Decimal | str,
        id: int | None = None,
    ) -> None:
        """Crea un destino y valida sus datos principales.

        Args:
            nombre: nombre visible del destino.
            pais: país donde se encuentra el destino.
            descripcion: descripción del lugar.
            precio: precio positivo, recibido como texto o Decimal.
            id: identificador asignado por la base de datos; puede omitirse.

        Raises:
            ValueError: si un texto está vacío o el precio no es válido.
        """
        textos = (
            ("nombre", nombre),
            ("país", pais),
            ("descripción", descripcion),
        )
        for campo, valor in textos:
            if not isinstance(valor, str) or not valor.strip():
                raise ValueError(f"El campo {campo} es obligatorio.")

        try:
            precio_validado = Decimal(str(precio))
        except (InvalidOperation, ValueError):
            raise ValueError("El precio debe ser un número válido.") from None

        if not precio_validado.is_finite():
            raise ValueError("El precio debe ser un número válido.")
        if precio_validado <= 0:
            raise ValueError("El precio debe ser mayor que cero.")

        self.id = id
        self.nombre = nombre.strip()
        self.pais = pais.strip()
        self.descripcion = descripcion.strip()
        self.precio = precio_validado
