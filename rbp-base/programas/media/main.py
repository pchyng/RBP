#!/usr/bin/env python3
"""Muestra o reproduce ficheros de media/.

    listar
    mostrar <fichero> [--segundos N]
    reproducir <fichero> [--volumen 0-100]
"""
import argparse
import configparser
import signal
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))

from comun import media


def abrir_pantalla():
    from comun.pantalla import Pantalla

    cfg = configparser.ConfigParser()
    cfg.read(BASE / "config.ini", encoding="utf-8")
    try:
        return Pantalla(ranura=cfg.get("pantalla", "ranura", fallback="delante"),
                        rotacion=cfg.getint("pantalla", "rotacion", fallback=90),
                        brillo=cfg.getfloat("pantalla", "brillo", fallback=0.6))
    except OSError as error:
        sys.exit(f"No se puede usar la pantalla ({error}).\n"
                 "Si está el reloj en marcha: sudo systemctl stop rbp-base")


def main():
    args = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("accion", choices=["listar", "mostrar", "reproducir"])
    args.add_argument("fichero", nargs="?")
    args.add_argument("--segundos", type=float, default=10)
    args.add_argument("--volumen", type=int, default=70)
    opciones = args.parse_args()

    if opciones.accion == "listar":
        for tipo, ficheros in media.listar().items():
            print(f"{tipo}: {', '.join(ficheros) or '(vacía)'}")
        return
    if not opciones.fichero:
        args.error("falta el nombre del fichero")

    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    pantalla = None
    try:
        media.buscar(opciones.fichero)  # falla antes de tocar la pantalla
        if opciones.accion == "reproducir":
            media.reproducir(opciones.fichero, volumen=opciones.volumen)
            return
        pantalla = abrir_pantalla()
        resultado = media.mostrar(opciones.fichero, pantalla=pantalla,
                                  segundos=opciones.segundos)
        if resultado:
            print(f"Cuadros dibujados: {resultado[1]} de {resultado[0]}")
    except (FileNotFoundError, ValueError, RuntimeError) as error:
        sys.exit(str(error))
    except KeyboardInterrupt:
        pass
    finally:
        if pantalla:
            pantalla.apagar()


if __name__ == "__main__":
    main()
