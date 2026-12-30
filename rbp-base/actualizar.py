#!/usr/bin/env python3
"""Actualiza el sistema y publica el avance para que el reloj lo muestre.

    sudo python3 actualizar.py       actualización real (no elimina paquetes)
    python3 actualizar.py --simular  recorre la barra sin tocar el sistema
"""
import argparse
import os
import select
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # con sudo dejaría cachés propiedad de root

from comun import actualizacion
from comun.idiomas import t

APT = ["apt-get", "-y", "-o", "Dpkg::Options::=--force-confold"]
FASES = {"dlstatus": "descarga", "pmstatus": "instalacion"}


def simular():
    for fase in FASES.values():
        for porcentaje in range(0, 101, 4):
            actualizacion.escribir(fase, porcentaje)
            time.sleep(1)


def actualizar():
    """Devuelve el código de salida de apt-get."""
    entorno = dict(os.environ, DEBIAN_FRONTEND="noninteractive")
    actualizacion.escribir("descarga", 0)
    codigo = subprocess.call(APT + ["update"], env=entorno)
    if codigo:
        return codigo
    lectura, escritura = os.pipe()
    proceso = subprocess.Popen(
        APT + ["-o", f"APT::Status-Fd={escritura}", "upgrade", "--with-new-pkgs"],
        env=entorno, pass_fds=[escritura])
    os.close(escritura)
    pendiente = b""
    while True:
        if select.select([lectura], [], [], 1)[0]:
            datos = os.read(lectura, 4096)
            if not datos:
                break
            *lineas, pendiente = (pendiente + datos).split(b"\n")
            for linea in lineas:  # p. ej. pmstatus:paquete:42.5:texto
                campos = linea.decode(errors="replace").split(":")
                if campos[0] in FASES:
                    try:
                        actualizacion.escribir(FASES[campos[0]], int(float(campos[2])))
                    except (IndexError, ValueError):
                        pass
        elif proceso.poll() is not None:
            break
        if actualizacion.RUTA.exists():
            os.utime(actualizacion.RUTA)  # sigue vivo aunque dpkg tarde
    os.close(lectura)
    return proceso.wait()


def main():
    args = argparse.ArgumentParser(description=t("ayuda_actualizar"))
    args.add_argument("--simular", action="store_true", help=t("ayuda_simular"))
    simulado = args.parse_args().simular
    if not simulado and os.geteuid() != 0:
        sys.exit(t("falta_root"))
    try:
        sys.exit(simular() if simulado else actualizar())
    finally:
        actualizacion.RUTA.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
