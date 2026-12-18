"""Consultas parametrizadas para destinos turísticos."""

import sqlite3
from decimal import Decimal


def listar(conexion: sqlite3.Connection) -> list[sqlite3.Row]:
    """Lista destinos ordenados por identificador.

    Args:
        conexion: conexión SQLite abierta por quien llama.

    Returns:
        list[sqlite3.Row]: filas de destinos guardados.
    """
    return conexion.execute(
        """
        SELECT id, nombre, pais, descripcion, precio
        FROM destino
        ORDER BY id
        """
    ).fetchall()


def buscar_por_id(conexion: sqlite3.Connection, id_destino: int) -> sqlite3.Row | None:
    """Busca un destino por su identificador."""
    return conexion.execute(
        "SELECT id, nombre, pais, descripcion, precio FROM destino WHERE id = ?",
        (id_destino,),
    ).fetchone()


def crear(
    conexion: sqlite3.Connection,
    nombre: str,
    pais: str,
    descripcion: str,
    precio: Decimal | str,
) -> int:
    """Guarda un destino y devuelve su identificador.

    Args:
        conexion: conexión SQLite abierta por quien llama.
        nombre: nombre validado del destino.
        pais: país validado.
        descripcion: descripción validada.
        precio: precio positivo validado.

    Returns:
        int: identificador asignado por SQLite.
    """
    cursor = conexion.execute(
        """
        INSERT INTO destino (nombre, pais, descripcion, precio)
        VALUES (?, ?, ?, ?)
        """,
        (nombre.strip(), pais.strip(), descripcion.strip(), str(precio)),
    )
    conexion.commit()
    return int(cursor.lastrowid)


def actualizar(
    conexion: sqlite3.Connection,
    id_destino: int,
    nombre: str,
    pais: str,
    descripcion: str,
    precio: Decimal | str,
) -> None:
    """Actualiza los datos de un destino mediante su ID.

    Args:
        conexion: conexión SQLite abierta por quien llama.
        id_destino: identificador del destino a modificar.
        nombre: nombre validado del destino.
        pais: país validado.
        descripcion: descripción validada.
        precio: precio positivo validado.

    Returns:
        None: no devuelve un valor.

    Raises:
        ValueError: si el destino no existe.
    """
    cursor = conexion.execute(
        """
        UPDATE destino
        SET nombre = ?, pais = ?, descripcion = ?, precio = ?
        WHERE id = ?
        """,
        (nombre.strip(), pais.strip(), descripcion.strip(), str(precio), id_destino),
    )
    if cursor.rowcount == 0:
        raise ValueError(f"No existe un destino con ID {id_destino}.")
    conexion.commit()


def eliminar(conexion: sqlite3.Connection, id_destino: int) -> None:
    """Elimina un destino si no está asociado a un paquete.

    Args:
        conexion: conexión SQLite abierta por quien llama.
        id_destino: identificador del destino a eliminar.

    Returns:
        None: no devuelve un valor.

    Raises:
        ValueError: si el destino no existe o está asociado a un paquete.
    """
    try:
        cursor = conexion.execute(
            "DELETE FROM destino WHERE id = ?",
            (id_destino,),
        )
    except sqlite3.IntegrityError:
        raise ValueError(
            "No se puede eliminar el destino porque pertenece a un paquete."
        ) from None

    if cursor.rowcount == 0:
        raise ValueError(f"No existe un destino con ID {id_destino}.")
    conexion.commit()
