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

        self._id = id
        self._nombre = nombre.strip()
        self._pais = pais.strip()
        self._descripcion = descripcion.strip()
        self._precio = precio_validado

    @property
    def id(self) -> int | None:
        """Identificador asignado por la base de datos."""
        return self._id

    @property
    def nombre(self) -> str:
        """Nombre del destino."""
        return self._nombre

    @property
    def pais(self) -> str:
        """País del destino."""
        return self._pais

    @property
    def descripcion(self) -> str:
        """Descripción del destino."""
        return self._descripcion

    @property
    def precio(self) -> Decimal:
        """Precio validado del destino."""
        return self._precio
