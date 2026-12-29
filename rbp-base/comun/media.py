"""Mostrar imágenes, GIF y vídeos en la LCD y reproducir audio.

Uso desde otro programa:

    from comun.media import mostrar, reproducir

    mostrar("gato.gif", pantalla=mi_pantalla)   # reutiliza la pantalla abierta
    reproducir("aviso.mp3")

Se puede pasar un nombre de fichero de media/<tipo>/ o una ruta completa.
"""
import os
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageOps, ImageSequence

MEDIA = Path(__file__).resolve().parents[1] / "media"
LADO = 240
FPS_VIDEO = 20
TIPOS = {
    "imagenes": {".jpg", ".jpeg", ".png", ".bmp", ".webp"},
    "gifs": {".gif"},
    "videos": {".mp4", ".mkv", ".avi", ".mov", ".webm"},
    "audio": {".mp3", ".wav", ".ogg", ".flac", ".m4a"},
}


def tipo_de(nombre):
    extension = Path(nombre).suffix.lower()
    for tipo, extensiones in TIPOS.items():
        if extension in extensiones:
            return tipo
    raise ValueError(f"Formato no admitido: {nombre}")


def buscar(nombre):
    """Devuelve (ruta, tipo) de un fichero de media/ o de una ruta completa."""
    tipo = tipo_de(nombre)
    for ruta in (Path(nombre), MEDIA / tipo / nombre):
        if ruta.is_file():
            return ruta.resolve(), tipo
    raise FileNotFoundError(f"No existe {nombre} (buscado también en media/{tipo}/)")


def listar():
    return {tipo: sorted(f.name for f in (MEDIA / tipo).glob("*")
                         if f.suffix.lower() in extensiones)
            for tipo, extensiones in TIPOS.items()}


def encajar(imagen):
    """Ajusta la imagen a 240x240 sin deformarla, con bordes negros."""
    imagen = ImageOps.contain(imagen.convert("RGBA"), (LADO, LADO))
    lienzo = Image.new("RGB", (LADO, LADO))
    posicion = ((LADO - imagen.width) // 2, (LADO - imagen.height) // 2)
    lienzo.paste(imagen, posicion, imagen)
    return lienzo


def mostrar(nombre, pantalla=None, segundos=10):
    """Muestra una imagen, GIF o vídeo (sin sonido).

    segundos: tiempo en pantalla de imágenes y GIF (el GIF completa al menos
    una vuelta). Los vídeos se reproducen enteros. Si no se pasa `pantalla`,
    se abre una y se apaga al terminar.
    """
    ruta, tipo = buscar(nombre)
    if tipo == "audio":
        raise ValueError("Para audio usa reproducir()")
    propia = pantalla is None
    if propia:
        from .pantalla import Pantalla
        pantalla = Pantalla()
    try:
        if tipo == "videos":
            return _video(ruta, pantalla)
        with Image.open(ruta) as imagen:
            if tipo == "imagenes":
                pantalla.imagen(encajar(ImageOps.exif_transpose(imagen)))
                time.sleep(segundos)
            else:
                _gif(imagen, pantalla, segundos)
    finally:
        if propia:
            pantalla.apagar()


def _gif(imagen, pantalla, segundos):
    fin = time.monotonic() + segundos
    while True:
        for cuadro in ImageSequence.Iterator(imagen):
            inicio = time.monotonic()
            duracion = (cuadro.info.get("duration") or 100) / 1000
            pantalla.imagen(encajar(cuadro))
            time.sleep(max(0, duracion - (time.monotonic() - inicio)))
        if time.monotonic() >= fin:
            return


def _video(ruta, pantalla):
    """Devuelve (cuadros del vídeo, cuadros dibujados). Si la pantalla no da
    abasto se saltan cuadros para mantener la velocidad real."""
    filtro = (f"fps={FPS_VIDEO},"
              f"scale={LADO}:{LADO}:force_original_aspect_ratio=decrease,"
              f"pad={LADO}:{LADO}:(ow-iw)/2:(oh-ih)/2")
    proceso = subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-nostdin", "-i", str(ruta), "-an",
         "-vf", filtro, "-pix_fmt", "rgb24", "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE)
    total = dibujados = 0
    inicio = None
    try:
        while True:
            datos = proceso.stdout.read(LADO * LADO * 3)
            if len(datos) < LADO * LADO * 3:
                break
            inicio = inicio or time.monotonic()
            espera = inicio + total / FPS_VIDEO - time.monotonic()
            total += 1
            if espera < -1 / FPS_VIDEO:
                continue
            time.sleep(max(0, espera))
            pantalla.imagen(Image.frombytes("RGB", (LADO, LADO), datos))
            dibujados += 1
    finally:
        proceso.kill()
        proceso.wait()
    if not total:
        raise RuntimeError(f"No se pudo leer el vídeo {ruta.name}")
    return total, dibujados


def reproducir(nombre, volumen=70, esperar=True):
    """Reproduce audio por la salida por defecto. Con esperar=False devuelve
    el proceso para poder seguir y pararlo con .terminate()."""
    ruta, tipo = buscar(nombre)
    if tipo != "audio":
        raise ValueError("reproducir() solo admite audio")
    # Sesión de audio del usuario (un servicio de arranque no la hereda)
    entorno = dict(os.environ, SDL_AUDIODRIVER="pulse",
                   XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}")
    proceso = subprocess.Popen(
        ["ffplay", "-nodisp", "-autoexit", "-loglevel", "error",
         "-volume", str(volumen), str(ruta)],
        env=entorno, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    if not esperar:
        return proceso
    if proceso.wait():
        raise RuntimeError(f"No se pudo reproducir {ruta.name}")
