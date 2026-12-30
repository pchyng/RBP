#!/usr/bin/env python3
"""Radio por internet en un altavoz Bluetooth, con reloj y semáforo."""
import configparser
import logging
import os
import signal
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE.parents[1]))

from comun import salud
from comun.idiomas import t
from comun.matriz import Semaforo
from comun.pantalla import Pantalla
from programas.radio import lista
from programas.radio.logo import Logo


class Radio:
    """Mantiene el altavoz conectado y ffplay reproduciendo la emisora."""

    def __init__(self, url, mac, volumen):
        self.url, self.mac, self.volumen = url, mac, volumen
        # Sesión de audio del usuario (el servicio de arranque no la hereda)
        self.entorno = dict(os.environ, SDL_AUDIODRIVER="pulse",
                            XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}",
                            PULSE_SINK="bluez_output." + mac.replace(":", "_") + ".1")
        self.reproductor = self.conexion = None
        self.arrancado = self.ultimo_intento = 0
        self.fallos = 0

    def _altavoz_conectado(self):
        info = subprocess.run(["bluetoothctl", "info", self.mac],
                              capture_output=True, text=True, timeout=5).stdout
        return "Connected: yes" in info

    def revisar(self):
        """Devuelve (nivel, motivo) y arranca o reconecta lo que haga falta."""
        ahora = time.monotonic()
        if not self._altavoz_conectado():
            self.parar()
            if ahora - self.ultimo_intento > 30 and (
                    self.conexion is None or self.conexion.poll() is not None):
                logging.info(t("conectando_altavoz"))
                self.conexion = subprocess.Popen(
                    ["bluetoothctl", "--timeout", "15", "connect", self.mac],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                self.ultimo_intento = ahora
            return salud.AVISO, t("sin_altavoz")

        if self.reproductor and self.reproductor.poll() is None:
            if ahora - self.arrancado > 30:
                self.fallos = 0
            return salud.OK, None

        if self.reproductor:
            logging.warning(t("reproductor_terminado", codigo=self.reproductor.returncode))
            self.fallos += 1
        self.reproductor = subprocess.Popen(
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "error",
             "-volume", str(self.volumen), "-rw_timeout", "15000000",
             "-reconnect", "1", "-reconnect_streamed", "1",
             "-reconnect_delay_max", "5", self.url],
            env=self.entorno, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        self.arrancado = ahora
        if self.fallos >= 3:
            return salud.ERROR, t("radio_sin_senal")
        return (salud.AVISO, t("reconectando")) if self.fallos else (salud.OK, None)

    def parar(self):
        if self.reproductor:
            self.reproductor.terminate()
            try:
                self.reproductor.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.reproductor.kill()
            self.reproductor = None


def main():
    cfg = configparser.ConfigParser()
    if not cfg.read(BASE / "config.ini", encoding="utf-8"):
        sys.exit(t("sin_config"))
    cfg.read(BASE / "config.local.ini", encoding="utf-8")

    (BASE / "logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
        handlers=[logging.FileHandler(BASE / "logs" / "radio.log"),
                  logging.StreamHandler()])
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

    sonando = lista.actual()
    if not sonando:
        sys.exit(t("emisora_desconocida", emisora=cfg.get("radio", "emisora")))
    emisora = sonando[0]
    logo = Logo(sonando[1], lista.logos().get(sonando[1], ""))
    radio = Radio(sonando[1], cfg.get("radio", "altavoz"), sonando[2])
    matriz = Semaforo(brillo=cfg.getfloat("matriz", "brillo"),
                      periodo=cfg.getfloat("matriz", "periodo"),
                      brillo_reloj=cfg.getfloat("matriz", "brillo_reloj"),
                      giro=cfg.getint("matriz", "giro"),
                      modo=cfg.get("matriz", "modo"),
                      activa=cfg.getboolean("matriz", "activa", fallback=True),
                      apagar_ok_tras=cfg.getfloat("matriz", "apagar_ok_tras"))
    matriz.start()
    pantalla = None
    anterior = None
    try:
        pantalla = Pantalla(ranura=cfg.get("pantalla", "ranura"),
                            rotacion=cfg.getint("pantalla", "rotacion"),
                            brillo=cfg.getfloat("pantalla", "brillo", fallback=1.0))
        logging.info(t("radio_en_marcha", emisora=emisora))
        nivel, motivos, proxima = salud.OK, [], 0
        while True:
            try:
                nueva = lista.actual()
                if nueva and nueva != sonando:  # cambiada desde el panel
                    sonando, emisora = nueva, nueva[0]
                    radio.parar()
                    radio.url, radio.volumen, radio.fallos = nueva[1], nueva[2], 0
                    proxima = 0
                    logo = Logo(nueva[1], lista.logos().get(nueva[1], ""))
                if time.monotonic() >= proxima:
                    proxima = time.monotonic() + 5
                    nivel, motivos = salud.revisar(cfg["limites"])
                    nivel_radio, motivo = radio.revisar()
                    if motivo and nivel_radio >= nivel:
                        motivos.insert(0, motivo)
                    elif motivo:
                        motivos.append(motivo)
                    nivel = max(nivel, nivel_radio)
                if logo.imagen:
                    pantalla.mostrar_con_carta(datetime.now(), nivel, motivos, logo.imagen,
                                               titulo=emisora)
                else:
                    pantalla.mostrar(datetime.now(), nivel, motivos, titulo=emisora)
                Path("/dev/shm/rbp-radio").write_text(motivos[0] if motivos else "")
            except Exception:
                logging.exception(t("fallo_ciclo"))
                nivel, motivos = salud.ERROR, [t("ver_logs")]
            matriz.latir(nivel)
            if (nivel, motivos[:1]) != anterior:
                logging.info(t("estado", nivel=nivel, motivos=motivos))
                anterior = (nivel, motivos[:1])
            time.sleep(1 - time.time() % 1)
    except KeyboardInterrupt:
        pass
    finally:
        radio.parar()
        matriz.apagar()
        if pantalla:
            pantalla.apagar()
        logging.info(t("radio_detenida"))


if __name__ == "__main__":
    main()
