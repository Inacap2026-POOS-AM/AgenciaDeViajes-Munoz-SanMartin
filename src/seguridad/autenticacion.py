"""Registro e inicio de sesión de usuarios."""

import re
import sqlite3

from src.dominio.usuario import Administrador, Cliente, Usuario
from src.repositorios import usuario_repo
from src.seguridad.claves import clave_correcta, crear_hash

MENSAJE_LOGIN = "Email o contraseña incorrectos."


def registrar(conexion: sqlite3.Connection, nombre: str, email: str, clave: str) -> int:
    """Registra un cliente con nombre, correo válido y clave segura."""
    if not nombre.strip():
        raise ValueError("El nombre es obligatorio.")
    email = email.strip()
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
        raise ValueError("Ingrese un email válido.")
    if len(clave) < 8:
        raise ValueError("La contraseña debe tener al menos 8 caracteres.")
    if usuario_repo.buscar_por_email(conexion, email):
        raise ValueError("Ya existe una cuenta con ese email.")
    return usuario_repo.crear(conexion, nombre, email, crear_hash(clave))


def iniciar_sesion(conexion: sqlite3.Connection, email: str, clave: str) -> Usuario:
    """Autentica y devuelve el perfil de dominio correspondiente al rol."""
    usuario = usuario_repo.buscar_por_email(conexion, email)
    if usuario is None or not clave_correcta(clave, usuario["password_hash"]):
        raise ValueError(MENSAJE_LOGIN)
    clase = Administrador if usuario["rol"] == "administrador" else Cliente
    return clase(usuario["id"], usuario["nombre"], usuario["email"], usuario["password_hash"])
