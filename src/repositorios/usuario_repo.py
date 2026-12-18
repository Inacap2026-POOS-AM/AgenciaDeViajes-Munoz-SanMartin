"""Consultas parametrizadas para usuarios."""

import sqlite3
from typing import Any


def buscar_por_email(conexion: sqlite3.Connection, email: str) -> sqlite3.Row | None:
    """Busca un usuario por correo, sin distinguir mayúsculas."""
    return conexion.execute("SELECT * FROM usuario WHERE email = ?", (email.strip(),)).fetchone()


def contar(conexion: sqlite3.Connection) -> int:
    """Devuelve la cantidad de usuarios registrados."""
    return int(conexion.execute("SELECT COUNT(*) FROM usuario").fetchone()[0])


def crear(conexion: sqlite3.Connection, nombre: str, email: str, password_hash: str, rol: str = "cliente") -> int:
    """Guarda un usuario y devuelve su identificador."""
    cursor = conexion.execute(
        "INSERT INTO usuario (nombre, email, password_hash, rol) VALUES (?, ?, ?, ?)",
        (nombre.strip(), email.strip(), password_hash, rol),
    )
    return int(cursor.lastrowid)
