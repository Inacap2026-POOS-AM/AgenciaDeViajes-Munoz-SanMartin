"""Persistencia transaccional de reservas y consulta del historial."""

import sqlite3

from src.dominio.reserva import Reserva


def crear(conexion: sqlite3.Connection, reserva: Reserva) -> int:
    """Descuenta un cupo y registra la reserva en una sola transacción."""
    try:
        conexion.execute("BEGIN IMMEDIATE")
        cursor = conexion.execute(
            "UPDATE paquete SET cupos = cupos - 1 WHERE id = ? AND cupos > 0",
            (reserva.id_paquete,),
        )
        if cursor.rowcount == 0:
            existe = conexion.execute(
                "SELECT 1 FROM paquete WHERE id = ?",
                (reserva.id_paquete,),
            ).fetchone()
            if existe is None:
                raise ValueError("No existe el paquete seleccionado.")
            raise ValueError("No quedan cupos para este paquete.")

        cursor = conexion.execute(
            "INSERT INTO reserva (id_cliente, id_paquete, estado) VALUES (?, ?, ?)",
            (reserva.id_cliente, reserva.id_paquete, reserva.estado),
        )
        id_reserva = int(cursor.lastrowid)
        conexion.commit()
        return id_reserva
    except ValueError:
        conexion.rollback()
        raise
    except sqlite3.IntegrityError as error:
        conexion.rollback()
        raise ValueError("No se pudo registrar la reserva: verifique el cliente y el paquete.") from error
    except sqlite3.Error:
        conexion.rollback()
        raise


def listar_por_cliente(conexion: sqlite3.Connection, id_cliente: int) -> list[sqlite3.Row]:
    """Devuelve únicamente las reservas del cliente indicado."""
    return conexion.execute(
        """
        SELECT r.id, r.id_cliente, r.id_paquete, r.fecha, r.estado,
               p.nombre AS paquete, p.fecha_inicio, p.fecha_termino
          FROM reserva r
          JOIN paquete p ON p.id = r.id_paquete
         WHERE r.id_cliente = ?
         ORDER BY r.fecha DESC, r.id DESC
        """,
        (id_cliente,),
    ).fetchall()
