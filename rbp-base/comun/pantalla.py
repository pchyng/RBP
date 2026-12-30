"""Reloj digital en la pantalla LCD 1.3" (ST7789, 240x240)."""
import time
from pathlib import Path

import st7789
from PIL import Image, ImageDraw, ImageFont, ImageOps

from .idiomas import t
from .salud import AVISO, ERROR, OK

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DIAS = t("dias").split(",")
MESES = t("meses").split(",")
ESTADOS = {OK: (t("estado_ok"), (0, 200, 80)),
           AVISO: (t("estado_aviso"), (255, 170, 0)),
           ERROR: (t("estado_error"), (255, 50, 50))}
# Ranuras SPI del Breakout Garden: (chip select, GPIO de la retroiluminación)
RANURAS = {"delante": (1, 19), "detras": (0, 18)}
# Copia de lo dibujado, para verlo en el panel móvil. En memoria: no gasta la tarjeta SD
COPIA = Path("/dev/shm/rbp-pantalla.jpg")


class Pantalla:
    copiada = 0

    def __init__(self, ranura="delante", rotacion=90, brillo=1.0):
        self.brillo = brillo
        cs, luz = RANURAS[ranura]
        self.lcd = st7789.ST7789(port=0, cs=cs, dc=9, backlight=luz,
                                 width=240, height=240, rotation=rotacion,
                                 spi_speed_hz=60_000_000)
        self.lcd.begin()
        self.grande = ImageFont.truetype(FUENTE, 68)
        self.media = ImageFont.truetype(FUENTE, 30)
        self.chica = ImageFont.truetype(FUENTE, 22)
        self.hora = ImageFont.truetype(FUENTE, 44)

    def mostrar(self, ahora, nivel, motivos, titulo=None, progreso=None):
        """titulo sustituye al estado correcto de abajo (p. ej. la emisora)."""
        img = Image.new("RGB", (240, 240))
        d = ImageDraw.Draw(img)

        def centrado(y, texto, fuente, color):
            d.text((120, y), texto, font=fuente, fill=color, anchor="mm")

        centrado(34, DIAS[ahora.weekday()], self.media, (255, 255, 255))
        centrado(98, ahora.strftime("%H:%M"), self.grande, (255, 255, 255))
        centrado(148, ahora.strftime("%S"), self.media, (0, 180, 255))
        fecha = t("fecha", dia=ahora.day, mes=MESES[ahora.month - 1], anio=ahora.year)
        centrado(184, fecha, self.chica, (200, 200, 200))
        estado, color = ESTADOS[nivel]
        if nivel == OK and titulo:
            estado = titulo
        if progreso and nivel == OK:
            self._barra(d, progreso)
        else:
            centrado(218, motivos[0] if motivos else estado, self.chica, color)
        self.imagen(img)

    def mostrar_con_carta(self, ahora, nivel, motivos, carta=None, progreso=None, titulo=None):
        """Modo 2: hora arriba, fecha a la izquierda y una carta a la derecha."""
        img = Image.new("RGB", (240, 240))
        d = ImageDraw.Draw(img)

        def texto(x, y, valor, fuente, color=(255, 255, 255)):
            d.text((x, y), valor, font=fuente, fill=color, anchor="mm")

        texto(120, 20, DIAS[ahora.weekday()], self.media)
        # hh:mm en blanco y el segundero en azul, centrados como un solo texto
        hora, segundos = ahora.strftime("%H:%M:"), ahora.strftime("%S")
        x = 120 - d.textlength(hora + segundos, font=self.hora) / 2
        d.text((x, 62), hora, font=self.hora, fill=(255, 255, 255), anchor="lm")
        d.text((x + d.textlength(hora, font=self.hora), 62), segundos,
               font=self.hora, fill=(0, 180, 255), anchor="lm")
        texto(56, 118, str(ahora.day), self.hora)
        texto(56, 160, MESES[ahora.month - 1], self.media, (200, 200, 200))
        texto(56, 196, str(ahora.year), self.media, (200, 200, 200))
        alto = 150
        if nivel != OK:  # la carta se encoge para dejar sitio al aviso
            alto = 122
            estado, color = ESTADOS[nivel]
            texto(120, 227, motivos[0] if motivos else estado, self.chica, color)
        elif progreso:
            alto = 112
            self._barra(d, progreso)
        elif titulo:
            alto = 122
            texto(120, 227, titulo[:18], self.chica, (0, 200, 80))
        if carta:
            carta = ImageOps.contain(carta, (120, alto))
            img.paste(carta, (172 - carta.width // 2, 88))
        self.imagen(img)

    def _barra(self, d, progreso):
        """Barra de actualización en la parte inferior; progreso = (fase, porcentaje)."""
        fase, porcentaje = progreso
        porcentaje = max(0, min(100, porcentaje))
        d.rectangle((8, 204, 231, 237), outline=(90, 90, 90))
        if porcentaje:
            d.rectangle((10, 206, 10 + 219 * porcentaje // 100, 235), fill=(0, 120, 60))
        d.text((120, 220), t(f"actualizando_{fase}", porcentaje=porcentaje),
               font=self.chica, fill=(255, 255, 255), anchor="mm")

    def imagen(self, img):
        """Dibuja una imagen RGB de 240x240, atenuada según el brillo."""
        self.lcd.display(img.point(lambda v: int(v * self.brillo)))
        self._copiar(img)

    def _copiar(self, img):
        if time.monotonic() - self.copiada < 0.5:  # en vídeo, como mucho 2 por segundo
            return
        self.copiada = time.monotonic()
        try:
            parcial = COPIA.with_suffix(".part")
            img.save(parcial, "JPEG")
            parcial.replace(COPIA)
        except OSError:
            pass  # la copia es opcional: nunca debe parar el programa

    def apagar(self):
        self.lcd.display(Image.new("RGB", (240, 240)))
        self.lcd.set_backlight(0)
