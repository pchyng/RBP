"""Reloj digital en la pantalla LCD 1.3" (ST7789, 240x240)."""
import st7789
from PIL import Image, ImageDraw, ImageFont

from .salud import AVISO, ERROR, OK

FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["ene", "feb", "mar", "abr", "may", "jun",
         "jul", "ago", "sep", "oct", "nov", "dic"]
ESTADOS = {OK: ("TODO OK", (0, 200, 80)),
           AVISO: ("AVISO", (255, 170, 0)),
           ERROR: ("ERROR", (255, 50, 50))}
# Ranuras SPI del Breakout Garden: (chip select, GPIO de la retroiluminación)
RANURAS = {"delante": (1, 19), "detras": (0, 18)}


class Pantalla:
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

    def mostrar(self, ahora, nivel, motivos, titulo=None):
        """titulo sustituye al "TODO OK" de abajo (p. ej. la emisora)."""
        img = Image.new("RGB", (240, 240))
        d = ImageDraw.Draw(img)

        def centrado(y, texto, fuente, color):
            d.text((120, y), texto, font=fuente, fill=color, anchor="mm")

        centrado(34, DIAS[ahora.weekday()], self.media, (255, 255, 255))
        centrado(98, ahora.strftime("%H:%M"), self.grande, (255, 255, 255))
        centrado(148, ahora.strftime("%S"), self.media, (0, 180, 255))
        fecha = f"{ahora.day} {MESES[ahora.month - 1]} {ahora.year}"
        centrado(184, fecha, self.chica, (200, 200, 200))
        estado, color = ESTADOS[nivel]
        if nivel == OK and titulo:
            estado = titulo
        centrado(218, motivos[0] if motivos else estado, self.chica, color)
        self.imagen(img)

    def imagen(self, img):
        """Dibuja una imagen RGB de 240x240, atenuada según el brillo."""
        self.lcd.display(img.point(lambda v: int(v * self.brillo)))

    def apagar(self):
        self.lcd.display(Image.new("RGB", (240, 240)))
        self.lcd.set_backlight(0)
