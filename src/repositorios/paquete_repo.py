"""Persistencia transaccional de paquetes y sus destinos."""

import sqlite3


def crear(conexion: sqlite3.Connection, nombre: str, inicio: str, termino: str, cupos: int, destinos: list[int]) -> int:
    """Guarda el paquete y sus destinos en una sola transacción."""
    try:
        conexion.execute("BEGIN")
        cursor = conexion.execute(
            "INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos_totales, cupos) VALUES (?, ?, ?, ?, ?)",
            (nombre.strip(), inicio, termino, cupos, cupos),
        )
        id_paquete = int(cursor.lastrowid)
        for id_destino in destinos:
            existe = conexion.execute("SELECT 1 FROM destino WHERE id = ?", (id_destino,)).fetchone()
            if existe is None:
                raise ValueError(f"No existe el destino con ID {id_destino}.")
            conexion.execute("INSERT INTO paquete_destino (id_paquete, id_destino) VALUES (?, ?)", (id_paquete, id_destino))
        conexion.commit()
        return id_paquete
    except sqlite3.IntegrityError as error:
        conexion.rollback()
        raise ValueError("No se pudo guardar el paquete: verifique las fechas, cupos y destinos.") from error
    except (sqlite3.Error, ValueError):
        conexion.rollback()
        raise


def listar(conexion: sqlite3.Connection) -> list[sqlite3.Row]:
    """Lista paquetes con costo calculado, destinos y cupos disponibles."""
    return conexion.execute("""
        SELECT p.id, p.nombre, p.fecha_inicio, p.fecha_termino, p.cupos_totales, p.cupos,
               COALESCE(SUM(d.precio), 0) AS costo,
               GROUP_CONCAT(d.nombre, ', ') AS destinos
          FROM paquete p
          LEFT JOIN paquete_destino pd ON pd.id_paquete = p.id
          LEFT JOIN destino d ON d.id = pd.id_destino
         GROUP BY p.id
         ORDER BY p.id
    """).fetchall()
