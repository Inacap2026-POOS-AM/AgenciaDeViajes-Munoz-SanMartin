"""Creación de conexiones SQLite e inicialización del esquema."""

import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def conectar() -> sqlite3.Connection:
    """Abre la base SQLite con filas por nombre y claves foráneas activadas.

    Returns:
        sqlite3.Connection: conexión configurada para el proyecto.
    """
    conexion = sqlite3.connect(RAIZ / "agencia.db")
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas() -> None:
    """Ejecuta el esquema SQL dentro de una transacción y cierra la conexión.

    Returns:
        None: no devuelve un valor.
    """
    ruta_esquema = RAIZ / "db" / "01_esquema.sql"
    sql = ruta_esquema.read_text(encoding="utf-8")
    conexion = conectar()
    try:
        conexion.executescript("BEGIN;\n" + sql + "\nCOMMIT;")
    except sqlite3.Error:
        conexion.rollback()
        raise
    finally:
        conexion.close()
