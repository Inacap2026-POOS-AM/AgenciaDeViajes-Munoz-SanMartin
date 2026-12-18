"""Consultas parametrizadas para destinos turísticos."""

import sqlite3


def listar(conexion: sqlite3.Connection) -> list[sqlite3.Row]:
    """Lista destinos ordenados por identificador."""
    return conexion.execute("SELECT id, nombre, pais, descripcion, precio FROM destino ORDER BY id").fetchall()


def crear(conexion: sqlite3.Connection, nombre: str, pais: str, descripcion: str, precio: float) -> int:
    """Guarda un destino y devuelve su identificador."""
    cursor = conexion.execute(
        "INSERT INTO destino (nombre, pais, descripcion, precio) VALUES (?, ?, ?, ?)",
        (nombre.strip(), pais.strip(), descripcion.strip(), precio),
    )
    conexion.commit()
    return int(cursor.lastrowid)
