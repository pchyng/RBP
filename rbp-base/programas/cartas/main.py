#!/usr/bin/env python3
"""Cartas de Magic (Scryfall) en la LCD."""
import argparse
import configparser
import signal
import sys
import time
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))

from comun.idiomas import t
from programas.cartas.buscar import COLORES, aleatoria, buscar
from programas.cartas.importar import actualizar


def abrir_pantalla():
    from comun.pantalla import Pantalla

    cfg = configparser.ConfigParser()
    cfg.read(BASE / "config.ini", encoding="utf-8")
    try:
        return Pantalla(ranura=cfg.get("pantalla", "ranura", fallback="delante"),
                        rotacion=cfg.getint("pantalla", "rotacion", fallback=90),
                        brillo=cfg.getfloat("pantalla", "brillo", fallback=0.6))
    except OSError as error:
        sys.exit(t("pantalla_no_disponible", error=error))


def mostrar(carta, segundos, repetir):
    """carta None = una al azar cada vez."""
    from programas.cartas.mostrar import mostrar_carta

    pantalla = abrir_pantalla()
    try:
        while True:
            elegida = carta or aleatoria()
            if not elegida:
                sys.exit(t("sin_cartas"))
            try:
                print(f"{elegida['nombre']} ({elegida['coleccion']} {elegida['numero']})",
                      flush=True)
                mostrar_carta(elegida, pantalla, segundos)
            except OSError as error:  # sin red: se reintenta con otra
                if not repetir:
                    sys.exit(t("fallo_imagen", error=error))
                print(t("fallo_imagen", error=error), file=sys.stderr)
                time.sleep(segundos)
            except ValueError as error:
                sys.exit(str(error))
            if not repetir:
                return
    finally:
        pantalla.apagar()


def main():
    args = argparse.ArgumentParser(
        description=t("ayuda_cartas"), formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("accion", nargs="?", default="aleatoria",
                      choices=["aleatoria", "mostrar", "buscar", "importar"])
    args.add_argument("--nombre")
    args.add_argument("--coleccion")
    args.add_argument("--numero")
    args.add_argument("--color", type=str.upper, choices=list(COLORES))
    args.add_argument("--segundos", type=float, default=15)
    opciones = args.parse_args()
    filtros = {"nombre": opciones.nombre, "coleccion": opciones.coleccion,
               "numero": opciones.numero, "color": opciones.color}

    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    try:
        if opciones.accion == "importar":
            total = actualizar()
            print(t("cartas_importadas", total=total) if total else t("cartas_al_dia"))
        elif opciones.accion == "buscar":
            cartas = buscar(**filtros)
            for carta in cartas:
                print(f"{carta['coleccion']:6} {carta['numero']:6} {carta['nombre']}")
            if not cartas:
                print(t("sin_resultados"))
        elif opciones.accion == "mostrar":
            if not any(filtros.values()):
                args.error(t("falta_filtro"))
            cartas = buscar(**filtros, limite=1)
            if not cartas:
                sys.exit(t("sin_resultados"))
            mostrar(cartas[0], opciones.segundos, repetir=False)
        else:
            mostrar(None, opciones.segundos, repetir=True)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
