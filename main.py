"""Punto de entrada de Viajes Aventura."""

from src.conexion import crear_tablas


def main() -> None:
    """Crea el esquema y muestra un menú mínimo para iniciar la aplicación."""
    crear_tablas()

    while True:
        print("\n=== Viajes Aventura ===")
        print("0. Salir")
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "0":
            print("Hasta luego.")
            return

        print("Opción no válida. Seleccione 0 para salir.")


if __name__ == "__main__":
    main()
