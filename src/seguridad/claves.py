"""Hash y verificación de contraseñas con bcrypt."""

import bcrypt


def crear_hash(clave: str) -> str:
    """Genera un hash bcrypt para la clave indicada."""
    return bcrypt.hashpw(clave.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def clave_correcta(clave: str, hash_guardado: str) -> bool:
    """Comprueba una clave y un hash; devuelve False ante hashes inválidos."""
    try:
        return bcrypt.checkpw(clave.encode("utf-8"), hash_guardado.encode("utf-8"))
    except (ValueError, TypeError):
        return False
