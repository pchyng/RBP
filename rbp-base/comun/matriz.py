"""Matriz 5x5 RGB: reloj binario y semáforo.

Modo "segundero": las filas 1-3 (15 LEDs) se llenan y vacían, 1 por segundo,
y el semáforo pasa a la fila de abajo.
Modo "binario": columnas 1-4: H H M M en binario (BCD), una columna por dígito; de abajo
arriba valen 1, 2, 4 y 8. Fila superior: un punto marca los segundos.
Columna 5: semáforo con latido suave.
"""
import logging
import math
import threading
import time
from datetime import datetime

from rgbmatrix5x5 import RGBMatrix5x5

from .idiomas import t
from .salud import AVISO, ERROR, OK

COLORES = {OK: (0, 255, 0), AVISO: (255, 160, 0), ERROR: (255, 0, 0)}
HORAS = (0, 0, 255)
MINUTOS = (255, 255, 255)
SEGUNDOS = (160, 160, 160)
SEGUNDERO = (0, 180, 255)
# Orden de llenado: fila a fila, de izquierda a derecha y de arriba abajo
# 15 LEDs (3 filas de 5): llenar y vaciar dura 30 s, así el ciclo encaja en el minuto
ORDEN = [(x, y) for y in range(3) for x in range(5)]
NEGRO = (0, 0, 0)


def _escalar(color, fuerza):
    return tuple(int(c * fuerza) for c in color)


def cuadro(ahora, color_estado, brillo_reloj):
    """Devuelve {(x, y): color} para los 25 LEDs; (0, 0) es arriba izquierda."""
    leds = {(x, y): NEGRO for x in range(5) for y in range(5)}
    for x, digito in enumerate(ahora.strftime("%H%M")):
        color = HORAS if x < 2 else MINUTOS
        for bit in range(4):
            if int(digito) >> bit & 1:
                leds[x, 4 - bit] = _escalar(color, brillo_reloj)
    if ahora.second % 2 == 0:
        leds[0, 0] = _escalar(SEGUNDOS, brillo_reloj)
    for y in range(5):
        leds[4, y] = color_estado
    return leds


def cuadro_segundero(segundo, color_estado, brillo_reloj):
    """Sincronizado con el segundo de la pantalla: se llena en los segundos 1-15
    y 31-45, y se vacía en 16-30 y 46-60."""
    leds = {(x, y): NEGRO for x in range(5) for y in range(5)}
    fase = segundo % (2 * len(ORDEN))
    # Se encienden y se apagan siguiendo el mismo recorrido
    if fase <= len(ORDEN):
        visibles = ORDEN[:fase]
    else:
        visibles = ORDEN[fase - len(ORDEN):]
    for posicion in visibles:
        leds[posicion] = _escalar(SEGUNDERO, brillo_reloj)
    for x in range(5):
        leds[x, 4] = color_estado  # semáforo: fila de abajo
    return leds


def orientar(x, y, giro):
    """Gira la imagen en el sentido de las agujas del reloj."""
    for _ in range(giro // 90 % 4):
        x, y = 4 - y, x
    return x, y


class Semaforo(threading.Thread):
    """Pinta la matriz en un hilo aparte. Si el programa principal deja de
    llamar a latir() durante `margen` segundos, el semáforo se pone en rojo."""

    def __init__(self, brillo=0.4, periodo=2.5, margen=10, apagar_ok_tras=0,
                 brillo_reloj=0.5, giro=0, modo="segundero", activa=True):
        super().__init__(daemon=True)
        self.matriz = RGBMatrix5x5()
        self.matriz.set_clear_on_exit(False)
        self.brillo = brillo
        self.brillo_reloj = brillo_reloj
        self.giro = giro
        # "segundero" o "binario" (reloj H H M M)
        self.modo = modo
        self.activa = activa
        self.periodo = periodo
        self.margen = margen
        self.nivel = OK
        # Segundos tras los que se apaga el semáforo en verde (0 = nunca)
        self.apagar_ok_tras = apagar_ok_tras
        self._inicio = self._ultimo = time.monotonic()
        self._pintado = None
        self._parar = threading.Event()

    def latir(self, nivel):
        self.nivel = nivel
        self._ultimo = time.monotonic()

    def _pintar(self, leds):
        for (x, y), color in leds.items():
            # En este montaje la matriz tiene filas y columnas intercambiadas
            columna, fila = orientar(x, y, self.giro)
            self.matriz.set_pixel(fila, columna, *color)
        self.matriz.show()

    def run(self):
        if not self.activa:
            # Deja los LEDs apagados y no vuelve a escribir
            try:
                self._pintar({(x, y): NEGRO for x in range(5) for y in range(5)})
            except OSError:
                logging.exception(t("fallo_apagar_matriz"))
            return
        while not self._parar.is_set():
            ahora = time.monotonic()
            nivel = ERROR if ahora - self._ultimo > self.margen else self.nivel
            fase = (1 - math.cos(2 * math.pi * ahora / self.periodo)) / 2
            fuerza = self.brillo * (0.4 + 0.6 * fase)
            if (nivel == OK and self.apagar_ok_tras
                    and ahora - self._inicio >= self.apagar_ok_tras):
                fuerza = 0
            estado = _escalar(COLORES[nivel], fuerza)
            if self.modo == "binario":
                leds = cuadro(datetime.now(), estado, self.brillo_reloj)
            else:
                leds = cuadro_segundero(datetime.now().second, estado, self.brillo_reloj)
            try:
                if leds != self._pintado:
                    self._pintar(leds)
                    self._pintado = leds
            except OSError:
                logging.exception(t("fallo_escribir_matriz"))
                self._pintado = None
                self._parar.wait(5)
            self._parar.wait(0.05)

    def apagar(self):
        self._parar.set()
        self.join(timeout=2)
        self._pintar({(x, y): NEGRO for x in range(5) for y in range(5)})
