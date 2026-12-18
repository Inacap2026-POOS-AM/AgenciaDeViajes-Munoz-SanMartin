# Viajes Aventura

Aplicación de escritorio para administrar destinos y paquetes turísticos y registrar reservas. Está desarrollada en Python con Tkinter y SQLite.

## Requisitos

Python 3.13 o superior.

## Ejecutar en Windows

En PowerShell, desde la carpeta del proyecto:

```powershell
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
python main.py
```

En `.env` configura `ADMIN_EMAIL` y cambia `ADMIN_PASSWORD` por una clave propia. No compartas ni subas ese archivo. La base `agencia.db` se crea automáticamente al iniciar.

El administrador puede gestionar destinos y paquetes. Los clientes pueden registrarse desde la ventana, reservar paquetes y revisar su historial. Si necesitas abrir la versión de consola, ejecuta `python main.py --consola`.
