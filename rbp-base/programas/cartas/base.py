"""Base de datos SQLite de las cartas: esquema y conexión."""
import sqlite3
from pathlib import Path

RUTA = Path(__file__).resolve().parent / "datos" / "cartas.db"

# coleccion es el código de Scryfall (p. ej. "lea") y numero el de coleccionista,
# que puede llevar letras. url_trasera solo existe en las cartas de dos caras.
# Los colores son W, U, B, R y G; una carta incolora no tiene filas en colores.
ESQUEMA = """
CREATE TABLE IF NOT EXISTS cartas (
    id          TEXT PRIMARY KEY,
    nombre      TEXT NOT NULL COLLATE NOCASE,
    coleccion   TEXT NOT NULL COLLATE NOCASE,
    numero      TEXT NOT NULL,
    url_frontal TEXT,
    url_trasera TEXT
);
CREATE TABLE IF NOT EXISTS colores (
    carta_id TEXT NOT NULL REFERENCES cartas(id) ON DELETE CASCADE,
    color    TEXT NOT NULL,
    PRIMARY KEY (carta_id, color)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS meta (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_cartas_nombre ON cartas(nombre);
CREATE INDEX IF NOT EXISTS idx_cartas_coleccion ON cartas(coleccion, numero);
CREATE INDEX IF NOT EXISTS idx_colores_color ON colores(color, carta_id);
"""


def conectar(ruta=RUTA):
    """Abre la base de datos y crea tablas e índices si no existen."""
    if str(ruta) != ":memory:":
        Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(ruta)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    conexion.executescript(ESQUEMA)
    return conexion
