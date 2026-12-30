"""Descarga "Default Cards" de Scryfall y la importa a SQLite."""
import gzip
import json
import shutil
import urllib.request

from programas.cartas.base import RUTA, conectar

API = "https://api.scryfall.com/bulk-data/default-cards"
CABECERAS = {"User-Agent": "rbp-base/1.0", "Accept": "application/json;q=0.9,*/*;q=0.8"}
DATOS = RUTA.parent
LOTE = 1000

ALTA = """
INSERT INTO cartas (id, nombre, coleccion, numero, url_frontal, url_trasera)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT(id) DO UPDATE SET
    nombre = excluded.nombre, coleccion = excluded.coleccion, numero = excluded.numero,
    url_frontal = excluded.url_frontal, url_trasera = excluded.url_trasera
"""


def _abrir(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=CABECERAS), timeout=60)


def descargar(version_actual=None):
    """Descarga el .jsonl.gz si hay una versión nueva. Devuelve (versión, ruta) o None."""
    with _abrir(API) as respuesta:
        info = json.load(respuesta)
    if info["updated_at"] == version_actual:
        return None
    DATOS.mkdir(parents=True, exist_ok=True)
    destino = DATOS / "default-cards.jsonl.gz"
    parcial = destino.with_suffix(".part")
    with _abrir(info["jsonl_download_uri"]) as respuesta, parcial.open("wb") as salida:
        shutil.copyfileobj(respuesta, salida)
    if parcial.stat().st_size != info["compressed_size"]:
        raise OSError(f"{parcial.name}: {parcial.stat().st_size} != {info['compressed_size']}")
    parcial.replace(destino)
    return info["updated_at"], destino


def _filas(carta):
    """Devuelve la fila de cartas y las de colores de una carta de Scryfall."""
    caras = carta.get("card_faces", [])
    imagenes = carta.get("image_uris")
    trasera = None
    if not imagenes and caras:  # dos caras: cada una trae su imagen
        imagenes = caras[0].get("image_uris")
        if len(caras) > 1:
            trasera = caras[1].get("image_uris", {}).get("normal")
    colores = set(carta.get("colors", []))
    for cara in caras:
        colores.update(cara.get("colors", []))
    fila = (carta["id"], carta["name"], carta["set"], carta["collector_number"],
            (imagenes or {}).get("normal"), trasera)
    return fila, [(carta["id"], color) for color in colores]


def _guardar(conexion, cartas, colores):
    ids = [(fila[0],) for fila in cartas]
    conexion.executemany(ALTA, cartas)
    conexion.executemany("DELETE FROM colores WHERE carta_id = ?", ids)
    conexion.executemany("INSERT INTO colores VALUES (?, ?)", colores)
    conexion.executemany("INSERT OR IGNORE INTO vistas VALUES (?)", ids)


def importar(fichero, conexion, version=None):
    """Importa línea a línea sin duplicar y devuelve el número de cartas.

    Todo va en una transacción: si falla, la base queda como estaba y no se borra nada.
    """
    total = 0
    cartas, colores = [], []
    conexion.execute("CREATE TEMP TABLE IF NOT EXISTS vistas (id TEXT PRIMARY KEY)")
    with conexion, gzip.open(fichero, "rt", encoding="utf-8") as lineas:
        conexion.execute("DELETE FROM vistas")
        for linea in lineas:
            if not linea.strip():
                continue
            fila, filas_color = _filas(json.loads(linea))
            cartas.append(fila)
            colores.extend(filas_color)
            if len(cartas) == LOTE:
                _guardar(conexion, cartas, colores)
                total += len(cartas)
                cartas, colores = [], []
        _guardar(conexion, cartas, colores)
        total += len(cartas)
        if not total:
            raise ValueError(str(fichero))  # fichero vacío: no vaciar la base
        conexion.execute("DELETE FROM cartas WHERE id NOT IN (SELECT id FROM vistas)")
        if version:
            conexion.execute("INSERT OR REPLACE INTO meta VALUES ('version', ?)", (version,))
    return total


def actualizar(ruta=RUTA):
    """Descarga e importa si hay versión nueva. Devuelve las cartas importadas (0 si no la hay)."""
    conexion = conectar(ruta)
    try:
        fila = conexion.execute("SELECT valor FROM meta WHERE clave = 'version'").fetchone()
        nueva = descargar(fila["valor"] if fila else None)
        if not nueva:
            return 0
        version, fichero = nueva
        total = importar(fichero, conexion, version)
        fichero.unlink()
        return total
    finally:
        conexion.close()
