# Viajes Aventura

Aplicación de consola para administrar destinos y paquetes turísticos y registrar reservas. Usa Python y SQLite.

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

En .env configura ADMIN_EMAIL y cambia ADMIN_PASSWORD por una clave propia. No compartas ni subas ese archivo. La base agencia.db se crea automáticamente al iniciar.

El registro crea cuentas de cliente. El administrador gestiona destinos y paquetes; los clientes reservan y revisan su historial.
