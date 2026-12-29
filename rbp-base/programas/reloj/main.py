#!/usr/bin/env python3
"""Reloj digital con semáforo de estado. Parar con Ctrl+C."""
import argparse
import configparser
import logging
import signal
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from comun import salud
from comun.matriz import Semaforo
from comun.pantalla import Pantalla

BASE = Path(__file__).resolve().parent


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--demo", action="store_true",
                      help="recorre verde, amarillo y rojo cada 8 segundos")
    demo = args.parse_args().demo

    cfg = configparser.ConfigParser()
    if not cfg.read(BASE / "config.ini", encoding="utf-8"):
        sys.exit("No se encuentra config.ini")

    (BASE / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(BASE / "logs" / "reloj.log"),
                  logging.StreamHandler()])

    # SIGTERM (kill) apaga los LEDs igual que Ctrl+C
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

    matriz = Semaforo(brillo=cfg.getfloat("matriz", "brillo"),
                      periodo=cfg.getfloat("matriz", "periodo"),
                      brillo_reloj=cfg.getfloat("matriz", "brillo_reloj"),
                      giro=cfg.getint("matriz", "giro"),
                      modo=cfg.get("matriz", "modo"),
                      activa=cfg.getboolean("matriz", "activa", fallback=True),
                      apagar_ok_tras=0 if demo else cfg.getfloat("matriz", "apagar_ok_tras"))
    matriz.start()
    pantalla = None
    anterior = None
    try:
        pantalla = Pantalla(ranura=cfg.get("pantalla", "ranura"),
                            rotacion=cfg.getint("pantalla", "rotacion"),
                            brillo=cfg.getfloat("pantalla", "brillo", fallback=1.0))
        logging.info("Reloj en marcha")
        nivel, motivos, proxima = salud.OK, [], 0
        while True:
            try:
                if demo:
                    nivel = int(time.monotonic() / 8) % 3
                    motivos = [["Demo: OK", "Demo: aviso", "Demo: error"][nivel]]
                elif time.monotonic() >= proxima:
                    nivel, motivos = salud.revisar(cfg["limites"])
                    proxima = time.monotonic() + 5
                pantalla.mostrar(datetime.now(), nivel, motivos)
            except Exception:
                logging.exception("Fallo en el ciclo principal")
                nivel, motivos = salud.ERROR, ["Ver logs"]
                proxima = time.monotonic() + 5
            matriz.latir(nivel)
            if (nivel, motivos[:1]) != anterior:
                logging.info("Estado %s %s", nivel, motivos)
                anterior = (nivel, motivos[:1])
            time.sleep(1 - time.time() % 1)
    except KeyboardInterrupt:
        pass
    except Exception:
        # Sin pantalla: la matriz queda en rojo hasta que se pare el programa
        logging.exception("No se pudo iniciar la pantalla")
        matriz.latir(salud.ERROR)
        try:
            while True:
                matriz.latir(salud.ERROR)
                time.sleep(1)
        except KeyboardInterrupt:
            pass
    finally:
        matriz.apagar()
        if pantalla:
            pantalla.apagar()
        logging.info("Reloj detenido")


if __name__ == "__main__":
    main()
