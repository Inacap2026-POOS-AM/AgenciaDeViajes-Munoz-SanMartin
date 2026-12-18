"""Persistencia transaccional de paquetes y sus destinos."""

import sqlite3
from typing import Any

from src.dominio.destino import Destino
from src.dominio.paquete import Paquete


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


def listar_ids_destinos(conexion: sqlite3.Connection, id_paquete: int) -> list[int]:
    """Devuelve los identificadores de destinos asociados a un paquete."""
    filas = conexion.execute(
        "SELECT id_destino FROM paquete_destino WHERE id_paquete = ?",
        (id_paquete,),
    ).fetchall()
    return [int(fila[0]) for fila in filas]


def actualizar_destinos(conexion: sqlite3.Connection, id_paquete: int, destinos: list[int]) -> None:
    """Reemplaza los destinos de un paquete dentro de una transacción."""
    if not destinos or any(not isinstance(i, int) or i <= 0 for i in destinos):
        raise ValueError("Seleccione uno o más destinos válidos.")
    if len(set(destinos)) != len(destinos):
        raise ValueError("No repita destinos en el paquete.")
    try:
        conexion.execute("BEGIN IMMEDIATE")
        existe_paquete = conexion.execute(
            "SELECT 1 FROM paquete WHERE id = ?", (id_paquete,)
        ).fetchone()
        if existe_paquete is None:
            raise ValueError("No existe el paquete seleccionado.")
        for id_destino in destinos:
            existe_destino = conexion.execute(
                "SELECT 1 FROM destino WHERE id = ?", (id_destino,)
            ).fetchone()
            if existe_destino is None:
                raise ValueError(f"No existe el destino con ID {id_destino}.")
        conexion.execute("DELETE FROM paquete_destino WHERE id_paquete = ?", (id_paquete,))
        conexion.executemany(
            "INSERT INTO paquete_destino (id_paquete, id_destino) VALUES (?, ?)",
            [(id_paquete, id_destino) for id_destino in destinos],
        )
        conexion.commit()
    except ValueError:
        conexion.rollback()
        raise
    except sqlite3.Error as error:
        conexion.rollback()
        raise ValueError("No se pudieron actualizar los destinos del paquete.") from error


def listar(conexion: sqlite3.Connection) -> list[dict[str, Any]]:
    """Lista paquetes, calcula sus costos con el modelo y muestra destinos y cupos."""
    filas = conexion.execute("""
        SELECT p.id, p.nombre, p.fecha_inicio, p.fecha_termino, p.cupos_totales, p.cupos,
               d.id AS destino_id, d.nombre AS destino_nombre, d.pais AS destino_pais,
               d.descripcion AS destino_descripcion, d.precio AS destino_precio
          FROM paquete p
          LEFT JOIN paquete_destino pd ON pd.id_paquete = p.id
          LEFT JOIN destino d ON d.id = pd.id_destino
         ORDER BY p.id, d.id
    """).fetchall()

    paquetes: dict[int, dict[str, Any]] = {}
    destinos_por_paquete: dict[int, list[Destino]] = {}
    for fila in filas:
        id_paquete = int(fila["id"])
        if id_paquete not in paquetes:
            paquetes[id_paquete] = {
                "id": id_paquete,
                "nombre": fila["nombre"],
                "fecha_inicio": fila["fecha_inicio"],
                "fecha_termino": fila["fecha_termino"],
                "cupos_totales": fila["cupos_totales"],
                "cupos": fila["cupos"],
            }
            destinos_por_paquete[id_paquete] = []
        if fila["destino_id"] is not None:
            destinos_por_paquete[id_paquete].append(
                Destino(
                    nombre=fila["destino_nombre"],
                    pais=fila["destino_pais"],
                    descripcion=fila["destino_descripcion"],
                    precio=str(fila["destino_precio"]),
                    id=int(fila["destino_id"]),
                )
            )

    resultado = []
    for id_paquete, datos in paquetes.items():
        destinos = destinos_por_paquete[id_paquete]
        paquete = Paquete(
            nombre=datos["nombre"],
            fecha_inicio=datos["fecha_inicio"],
            fecha_termino=datos["fecha_termino"],
            cupos=datos["cupos"],
            destinos=destinos,
        )
        datos["costo"] = paquete.calcular_costo()
        datos["destinos"] = ", ".join(destino.nombre for destino in destinos)
        resultado.append(datos)
    return resultado
