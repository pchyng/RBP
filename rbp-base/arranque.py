#!/usr/bin/env python3
"""Lanza el programa elegido en config.ini (programas/<nombre>/main.py)."""
import configparser
import os
import sys
from pathlib import Path

from comun.idiomas import t

BASE = Path(__file__).resolve().parent


def main():
    cfg = configparser.ConfigParser()
    cfg.read(BASE / "config.ini", encoding="utf-8")
    # Un nombre en la línea de comandos tiene prioridad sobre config.ini
    nombre = sys.argv[1] if len(sys.argv) > 1 else cfg.get("arranque", "programa", fallback="")
    if not nombre:
        print(t("sin_programa"))
        return
    programa = BASE / "programas" / nombre / "main.py"
    if not programa.is_file():
        print(t("programa_no_disponible", ruta=programa))
        return
    print(t("lanzando", nombre=nombre), flush=True)
    # Sustituye este proceso: las señales de parada llegan directas al programa
    os.execv(sys.executable, [sys.executable, str(programa), *sys.argv[2:]])


if __name__ == "__main__":
    main()
