"""Punto de entrada de Viajes Aventura."""

import os
from pathlib import Path

from src.conexion import conectar, crear_tablas
from src.dominio.destino import Destino
from src.dominio.paquete import validar_paquete
from src.dominio.reserva import Reserva
from src.repositorios import destino_repo, paquete_repo, reserva_repo, usuario_repo
from src.seguridad.autenticacion import iniciar_sesion, registrar
from src.seguridad.claves import crear_hash


def cargar_env(ruta: Path) -> None:
    """Carga pares KEY=VALUE desde .env sin reemplazar variables existentes."""
    if not ruta.exists():
        return
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        linea = linea.strip()
        if linea and not linea.startswith("#") and "=" in linea:
            clave, valor = linea.split("=", 1)
            os.environ.setdefault(clave.strip(), valor.strip().strip("\"'"))


def asegurar_administrador() -> bool:
    """Crea la cuenta administrativa inicial y señala si existe una configurada."""
    conexion = conectar()
    try:
        if usuario_repo.existe_con_rol(conexion, "administrador"):
            return True
        email = os.getenv("ADMIN_EMAIL", "").strip()
        clave = os.getenv("ADMIN_PASSWORD", "")
        if not email or not clave or clave == "CAMBIAR_ANTES_DE_USAR":
            return False
        usuario_repo.crear(conexion, "Administrador", email, crear_hash(clave), "administrador")
        conexion.commit()
        return True
    finally:
        conexion.close()


def formatear_precio(precio: float) -> str:
    """Formatea montos con punto como separador de miles."""
    return f"{precio:,.0f}".replace(",", ".")


def mostrar_destinos() -> None:
    """Lista destinos que pueden asociarse a paquetes."""
    conexion = conectar()
    try:
        destinos = destino_repo.listar(conexion)
        if not destinos:
            print("No hay destinos registrados.")
            return
        for destino in destinos:
            print(f"{destino['id']}. {destino['nombre']} ({destino['pais']}) | ${formatear_precio(destino['precio'])}")
    finally:
        conexion.close()


def _leer_datos_destino(id_destino: int | None = None) -> Destino:
    """Solicita los datos y los valida al construir un Destino.

    Args:
        id_destino: identificador del destino que se edita, si corresponde.

    Returns:
        Destino: objeto con los datos validados.
    """
    return Destino(
        nombre=input("Nombre: "),
        pais=input("País: "),
        descripcion=input("Descripción: "),
        precio=input("Precio: "),
        id=id_destino,
    )


def crear_destino() -> None:
    """Solicita y guarda un destino validado para usarlo en paquetes."""
    try:
        destino = _leer_datos_destino()
        conexion = conectar()
        try:
            id_destino = destino_repo.crear(
                conexion,
                destino.nombre,
                destino.pais,
                destino.descripcion,
                destino.precio,
            )
        finally:
            conexion.close()
        print(f"Destino creado con ID {id_destino}.")
    except ValueError as error:
        print(f"No se pudo crear el destino: {error}")


def editar_destino() -> None:
    """Solicita un ID y actualiza un destino existente."""
    try:
        id_destino = int(input("ID del destino: ").strip())
        if id_destino <= 0:
            raise ValueError("El ID debe ser mayor que cero.")
        destino = _leer_datos_destino(id_destino)
        conexion = conectar()
        try:
            destino_repo.actualizar(
                conexion,
                id_destino,
                destino.nombre,
                destino.pais,
                destino.descripcion,
                destino.precio,
            )
        finally:
            conexion.close()
        print("Destino actualizado correctamente.")
    except ValueError as error:
        print(f"No se pudo actualizar el destino: {error}")


def eliminar_destino() -> None:
    """Solicita un ID y elimina el destino si no está asociado a paquetes."""
    try:
        id_destino = int(input("ID del destino: ").strip())
        if id_destino <= 0:
            raise ValueError("El ID debe ser mayor que cero.")
        conexion = conectar()
        try:
            destino_repo.eliminar(conexion, id_destino)
        finally:
            conexion.close()
        print("Destino eliminado correctamente.")
    except ValueError as error:
        print(f"No se pudo eliminar el destino: {error}")


def mostrar_paquetes() -> None:
    """Imprime paquetes, destinos, costo calculado y cupos disponibles."""
    conexion = conectar()
    try:
        paquetes = paquete_repo.listar(conexion)
        if not paquetes:
            print("No hay paquetes registrados.")
            return
        for paquete in paquetes:
            estado = f"{paquete['cupos']} cupos" if paquete["cupos"] > 0 else "Agotado (no disponible para venta)"
            print(
                f"{paquete['id']}. {paquete['nombre']} | {paquete['fecha_inicio']} a {paquete['fecha_termino']} | "
                f"Destinos: {paquete['destinos'] or 'Sin destinos'} | Costo: ${formatear_precio(paquete['costo'])} | {estado}"
            )
    finally:
        conexion.close()


def reservar_paquete(usuario) -> None:
    """Registra una reserva del cliente autenticado y descuenta un cupo."""
    mostrar_paquetes()
    try:
        id_paquete = int(input("ID del paquete que desea reservar: ").strip())
        reserva = Reserva(id_cliente=int(usuario.id), id_paquete=id_paquete)
        conexion = conectar()
        try:
            id_reserva = reserva_repo.crear(conexion, reserva)
        finally:
            conexion.close()
        print(f"Reserva creada correctamente con ID {id_reserva}.")
    except ValueError as error:
        print(f"No se pudo crear la reserva: {error}")


def mostrar_historial_reservas(usuario) -> None:
    """Muestra solamente las reservas del cliente autenticado."""
    conexion = conectar()
    try:
        reservas = reserva_repo.listar_por_cliente(conexion, int(usuario.id))
        if not reservas:
            print("No tiene reservas registradas.")
            return
        for reserva in reservas:
            print(
                f"{reserva['id']}. {reserva['paquete']} | "
                f"{reserva['fecha_inicio']} a {reserva['fecha_termino']} | "
                f"Fecha de reserva: {reserva['fecha']} | Estado: {reserva['estado']}"
            )
    finally:
        conexion.close()


def crear_paquete() -> None:
    """Solicita los datos, valida y guarda paquete y destinos."""
    nombre = input("Nombre: ").strip()
    inicio = input("Fecha de inicio (AAAA-MM-DD): ").strip()
    termino = input("Fecha de termino (AAAA-MM-DD): ").strip()
    try:
        cupos_txt = input("Cupos: ").strip()
        if not cupos_txt.isdecimal():
            raise ValueError("Los cupos deben ser un numero entero mayor que cero.")
        cupos = int(cupos_txt)
        ids_txt = input("IDs de destinos separados por coma: ").strip()
        ids = [int(item.strip()) for item in ids_txt.split(",") if item.strip()]
        validar_paquete(nombre, inicio, termino, cupos, ids)
        conexion = conectar()
        try:
            id_paquete = paquete_repo.crear(conexion, nombre, inicio, termino, cupos, ids)
        finally:
            conexion.close()
        print(f"Paquete creado con ID {id_paquete}.")
    except ValueError as error:
        print(f"No se pudo crear el paquete: {error}")


def actualizar_destinos_paquete() -> None:
    """Reemplaza la lista de destinos de un paquete existente."""
    mostrar_paquetes()
    try:
        id_paquete_txt = input("ID del paquete que desea actualizar: ").strip()
        if not id_paquete_txt.isdecimal():
            raise ValueError("El ID del paquete debe ser un número entero.")
        ids_txt = input("Nuevos IDs de destinos separados por coma: ").strip()
        partes = [parte.strip() for parte in ids_txt.split(",")]
        if not partes or any(not parte.isdecimal() for parte in partes):
            raise ValueError("Ingrese IDs de destinos válidos, separados por coma.")
        conexion = conectar()
        try:
            paquete_repo.actualizar_destinos(
                conexion, int(id_paquete_txt), [int(parte) for parte in partes]
            )
        finally:
            conexion.close()
        print("Destinos del paquete actualizados. El costo se recalcula al consultar.")
    except ValueError as error:
        print(f"No se pudo actualizar el paquete: {error}")


def menu_usuario(usuario) -> None:
    """Muestra las opciones permitidas al usuario autenticado."""
    while True:
        print(f"\nSesion: {usuario.nombre} ({usuario.rol})")
        print("1. Listar paquetes\n3. Listar destinos")
        if usuario.puede_gestionar_destinos() and usuario.puede_gestionar_paquetes():
            print("2. Crear paquete\n4. Crear destino\n5. Editar destino\n6. Eliminar destino\n9. Actualizar destinos de paquete")
        elif usuario.rol == "cliente":
            print("7. Reservar paquete\n8. Ver historial de reservas")
        print("0. Cerrar sesion")
        opcion = input("Seleccione una opcion: ").strip()
        if opcion == "0":
            return
        if opcion == "1":
            mostrar_paquetes()
        elif opcion == "2" and usuario.puede_gestionar_paquetes():
            crear_paquete()
        elif opcion == "3":
            mostrar_destinos()
        elif opcion == "4" and usuario.puede_gestionar_destinos():
            crear_destino()
        elif opcion == "5" and usuario.puede_gestionar_destinos():
            editar_destino()
        elif opcion == "6" and usuario.puede_gestionar_destinos():
            eliminar_destino()
        elif opcion == "7" and usuario.rol == "cliente":
            reservar_paquete(usuario)
        elif opcion == "8" and usuario.rol == "cliente":
            mostrar_historial_reservas(usuario)
        elif opcion == "9" and usuario.puede_gestionar_paquetes():
            actualizar_destinos_paquete()
        else:
            print("Opcion no valida o no tiene permisos.")


def main_consola() -> None:
    """Ejecuta la versión de consola, disponible como alternativa."""
    cargar_env(Path(__file__).resolve().parent / ".env")
    crear_tablas()
    asegurar_administrador()
    while True:
        print("\n=== Viajes Aventura ===")
        print("1. Registrarse\n2. Iniciar sesion\n3. Listar paquetes\n4. Listar destinos\n0. Salir")
        opcion = input("Seleccione una opcion: ").strip()
        if opcion == "0":
            print("Hasta luego.")
            return
        if opcion == "3":
            mostrar_paquetes()
        elif opcion == "4":
            mostrar_destinos()
        elif opcion == "1":
            conexion = conectar()
            try:
                registrar(conexion, input("Nombre: "), input("Email: "), input("Contrasena: "))
                conexion.commit()
                print("Cuenta creada. Ya puede iniciar sesion.")
            except ValueError as error:
                print(f"No se pudo registrar: {error}")
            finally:
                conexion.close()
        elif opcion == "2":
            conexion = conectar()
            try:
                usuario = iniciar_sesion(conexion, input("Email: "), input("Contrasena: "))
            except ValueError as error:
                print(error)
                conexion.close()
                continue
            conexion.close()
            menu_usuario(usuario)
        else:
            print("Opcion no valida.")


def main() -> None:
    """Inicializa la base de datos y abre la interfaz gráfica."""
    import sys

    if "--consola" in sys.argv:
        main_consola()
        return

    cargar_env(Path(__file__).resolve().parent / ".env")
    crear_tablas()
    if not asegurar_administrador():
        import tkinter as tk
        from tkinter import messagebox

        raiz = tk.Tk()
        raiz.withdraw()
        messagebox.showerror(
            "Administrador sin configurar",
            "Configura ADMIN_EMAIL y ADMIN_PASSWORD en el archivo .env "
            "(puedes partir desde .env.example) y vuelve a iniciar.",
            parent=raiz,
        )
        raiz.destroy()
        return

    from src.interfaz.ventana import iniciar_ventana

    iniciar_ventana()


if __name__ == "__main__":
    main()
