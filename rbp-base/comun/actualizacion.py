"""Avance de la actualización del sistema, compartido entre actualizar.py y el reloj.

El fichero contiene "fase porcentaje". Quien actualiza lo toca cada segundo: si
deja de hacerlo, se considera abandonado.
"""
import os
import time
from pathlib import Path

RUTA = Path("/tmp/rbp-actualizacion")
CADUCA = 20  # segundos sin tocar el fichero


def escribir(fase, porcentaje):
    """fase: descarga o instalacion."""
    temporal = RUTA.with_name(f"{RUTA.name}.{os.getpid()}")
    temporal.write_text(f"{fase} {porcentaje}")
    temporal.chmod(0o644)
    temporal.replace(RUTA)


def leer():
    """Devuelve (fase, porcentaje) o None si no hay actualización en marcha."""
    try:
        if time.time() - RUTA.stat().st_mtime > CADUCA:
            return None
        fase, porcentaje = RUTA.read_text().split()
        return fase, int(porcentaje)
    except (OSError, ValueError):
        return None
