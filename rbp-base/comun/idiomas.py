"""Textos de los programas: salen de idiomas.ini en el idioma de config.ini.

    from comun.idiomas import t

    t("sin_red")
    t("lanzando", nombre="reloj")
"""
import configparser
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DEFECTO = "es"


def _leer(nombre):
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(BASE / nombre, encoding="utf-8")
    return cfg


def _cargar():
    idioma = _leer("config.ini").get("arranque", "idioma", fallback=DEFECTO)
    idiomas = _leer("idiomas.ini")
    # Si a un idioma le falta un texto, se usa el del idioma por defecto
    textos = dict(idiomas[DEFECTO])
    if idioma in idiomas:
        textos.update(idiomas[idioma])
    else:
        print(textos["idioma_desconocido"].format(idioma=idioma, defecto=DEFECTO),
              file=sys.stderr)
    return textos


TEXTOS = _cargar()


def t(clave, **datos):
    return TEXTOS[clave].format(**datos) if datos else TEXTOS[clave]
