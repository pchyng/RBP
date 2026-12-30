"""Muestra cartas en la LCD. Pensado para llamarse también desde el reloj.

Quien llama pasa su objeto pantalla: dos procesos no pueden abrirla a la vez.
Las cartas de dos caras alternan frontal y trasera.
"""
import io
import logging
import threading
import time
import urllib.request

from PIL import Image

from comun.idiomas import t
from comun.media import encajar
from programas.cartas.buscar import aleatoria
from programas.cartas.importar import CABECERAS

CADA_CARA = 4  # segundos de cada cara en las cartas de dos caras


def _descargar(url):
    peticion = urllib.request.Request(url, headers=CABECERAS)
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return Image.open(io.BytesIO(respuesta.read())).convert("RGB")


def _urls(carta):
    return [url for url in (carta["url_frontal"], carta["url_trasera"]) if url]


def mostrar_carta(carta, pantalla, segundos=10):
    """Muestra una carta concreta. No vuelve hasta que pasa el tiempo."""
    if not _urls(carta):
        raise ValueError(t("carta_sin_imagen", nombre=carta["nombre"]))
    imagenes = [encajar(_descargar(url)) for url in _urls(carta)]
    if len(imagenes) == 1:
        pantalla.imagen(imagenes[0])
        time.sleep(segundos)
        return
    # Al menos se ven las dos caras una vez
    for turno in range(max(2, round(segundos / CADA_CARA))):
        pantalla.imagen(imagenes[turno % 2])
        time.sleep(CADA_CARA)


def mostrar_aleatoria(pantalla, segundos=10):
    """Muestra una carta al azar y la devuelve."""
    carta = aleatoria()
    if not carta:
        raise ValueError(t("sin_cartas"))
    mostrar_carta(carta, pantalla, segundos)
    return carta


class Carrusel(threading.Thread):
    """Deja en `imagen` una carta al azar nueva cada `refresco` segundos.

    Descarga en segundo plano para no frenar a quien dibuja (el reloj). Las cartas
    de dos caras muestran cada cara la mitad del tiempo.
    """

    def __init__(self, refresco):
        super().__init__(daemon=True)
        self.refresco = refresco
        self.imagen = None

    def run(self):
        while True:
            inicio = time.monotonic()
            try:
                carta = aleatoria()
                if carta:
                    # "small" (146x204) basta para la miniatura y gasta mucha menos red
                    caras = [_descargar(url.replace("/normal/", "/small/"))
                             for url in _urls(carta)]
                    for numero, cara in enumerate(caras):
                        time.sleep(max(0, inicio + numero * self.refresco / len(caras)
                                       - time.monotonic()))
                        self.imagen = cara
            except Exception as error:  # sin red o sin base: se queda la anterior
                logging.warning(t("fallo_imagen", error=error))
            time.sleep(max(1, inicio + self.refresco - time.monotonic()))
