"""Clases de dominio para usuarios autenticados y sus permisos."""
from abc import ABC, abstractmethod

class Usuario(ABC):
    """Usuario autenticado con datos comunes y permisos por rol."""
    def __init__(self, id: int, nombre: str, email: str, password_hash: str) -> None:
        """Crea el perfil con los datos persistidos del usuario."""
        self._id, self._nombre, self._email, self._password_hash = id, nombre, email, password_hash

    @property
    def id(self) -> int:
        """Identificador persistido del usuario."""
        return self._id

    @property
    def nombre(self) -> str:
        """Nombre del usuario."""
        return self._nombre

    @property
    def email(self) -> str:
        """Correo del usuario."""
        return self._email

    @property
    def password_hash(self) -> str:
        """Hash de contraseña persistido."""
        return self._password_hash
    @property
    @abstractmethod
    def rol(self) -> str:
        """Devuelve el nombre del rol."""
    @abstractmethod
    def puede_gestionar_destinos(self) -> bool:
        """Indica si puede gestionar destinos."""
    @abstractmethod
    def puede_gestionar_paquetes(self) -> bool:
        """Indica si puede gestionar paquetes."""

class Cliente(Usuario):
    """Perfil cliente con permisos de consulta y reserva."""
    @property
    def rol(self) -> str:
        """Devuelve el rol cliente."""
        return "cliente"
    def puede_gestionar_destinos(self) -> bool:
        """El cliente no puede gestionar destinos."""
        return False
    def puede_gestionar_paquetes(self) -> bool:
        """El cliente no puede gestionar paquetes."""
        return False

class Administrador(Usuario):
    """Perfil con permisos de gestión."""
    @property
    def rol(self) -> str:
        """Devuelve el rol administrador."""
        return "administrador"
    def puede_gestionar_destinos(self) -> bool:
        """El administrador puede gestionar destinos."""
        return True
    def puede_gestionar_paquetes(self) -> bool:
        """El administrador puede gestionar paquetes."""
        return True
