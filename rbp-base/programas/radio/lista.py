"""Emisoras guardadas y cuál suena.

emisoras.ini (en git) más emisoras.local.ini (lo añadido o quitado desde el móvil).
"""
import configparser
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
LOCAL = BASE / "emisoras.local.ini"
SELECCION = BASE / "seleccion.local.ini"


def _leer(*ficheros):
    cfg = configparser.ConfigParser(interpolation=None)
    cfg.read(ficheros, encoding="utf-8")
    return cfg


def _guardar(cfg, fichero):
    with fichero.open("w", encoding="utf-8") as salida:
        cfg.write(salida)


def cargar():
    """{id: (nombre, url)} de las emisoras guardadas."""
    cfg = _leer(BASE / "emisoras.ini", LOCAL)
    return {s: (cfg[s]["nombre"], cfg[s]["url"]) for s in cfg.sections()
            if not cfg.getboolean(s, "oculta", fallback=False)}


def seleccion():
    """(id, volumen) elegidos."""
    cfg = _leer(BASE / "config.ini", BASE / "config.local.ini", SELECCION)
    return cfg.get("radio", "emisora"), cfg.getint("radio", "volumen")


def _valida(url):
    """Solo direcciones http(s): ffplay abriría también ficheros."""
    return re.fullmatch(r"https?://\S{4,2000}", url) is not None


def logos():
    """{url de la emisora: url de su logo} de las guardadas y de la que se prueba."""
    cfg = _leer(BASE / "emisoras.ini", LOCAL, SELECCION)
    return {cfg[s]["url"]: cfg[s]["logo"] for s in cfg.sections()
            if cfg.has_option(s, "url") and cfg.has_option(s, "logo")}


def probar(nombre, url, logo=""):
    """Suena una emisora sin guardarla."""
    if not _valida(url):
        return
    cfg = _leer(SELECCION)
    if not cfg.has_section("radio"):
        cfg.add_section("radio")
    cfg["radio"].update(emisora="_prueba", nombre=" ".join(nombre.split())[:60], url=url,
                        logo=logo if _valida(logo) else "")
    _guardar(cfg, SELECCION)


def actual():
    """(nombre, url, volumen) de lo que debe sonar; None si no hay emisoras."""
    emisoras = cargar()
    if not emisoras:
        return None
    elegida, volumen = seleccion()
    if elegida == "_prueba":
        cfg = _leer(SELECCION)
        return cfg.get("radio", "nombre"), cfg.get("radio", "url"), volumen
    return (*emisoras.get(elegida, next(iter(emisoras.values()))), volumen)


def elegir(emisora=None, volumen=None):
    cfg = _leer(SELECCION)
    if not cfg.has_section("radio"):
        cfg.add_section("radio")
    if emisora:
        cfg["radio"]["emisora"] = emisora
    if volumen is not None:
        cfg["radio"]["volumen"] = str(max(0, min(100, volumen)))
    _guardar(cfg, SELECCION)


def anadir(nombre, url, logo=""):
    """Guarda una emisora en favoritas."""
    nombre = " ".join(nombre.split())[:60]
    if not nombre or not _valida(url):
        return
    ident = re.sub(r"[^a-z0-9]+", "-", nombre.lower()).strip("-") or "emisora"
    cfg = _leer(LOCAL)
    cfg[ident] = {"nombre": nombre, "url": url, "logo": logo if _valida(logo) else ""}
    _guardar(cfg, LOCAL)


def quitar(ident):
    if ident not in cargar():
        return
    cfg = _leer(LOCAL)
    cfg.remove_section(ident)
    if ident in _leer(BASE / "emisoras.ini"):  # las del repositorio solo se ocultan
        cfg[ident] = {"oculta": "si"}
    _guardar(cfg, LOCAL)
