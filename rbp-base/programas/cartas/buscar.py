"""Búsqueda de cartas en la base de datos."""
from programas.cartas.base import conectar

COLORES = "WUBRGC"  # C = incolora


def _consultar(sql, datos=()):
    conexion = conectar()
    try:
        return conexion.execute(sql, datos).fetchall()
    finally:
        conexion.close()


def buscar(nombre=None, coleccion=None, color=None, numero=None, limite=20):
    """Devuelve las cartas que cumplen los filtros; el nombre exacto va primero."""
    filtros, datos = [], []
    if nombre:
        filtros.append("nombre LIKE ?")
        datos.append(f"%{nombre}%")
    if coleccion:
        filtros.append("coleccion = ?")
        datos.append(coleccion)
    if numero:
        filtros.append("numero = ?")
        datos.append(numero)
    if color == "C":
        filtros.append("id NOT IN (SELECT carta_id FROM colores)")
    elif color:
        filtros.append("id IN (SELECT carta_id FROM colores WHERE color = ?)")
        datos.append(color)
    donde = "WHERE " + " AND ".join(filtros) if filtros else ""
    return _consultar(f"SELECT * FROM cartas {donde} "
                      "ORDER BY nombre = ? DESC, nombre, coleccion, numero LIMIT ?",
                      (*datos, nombre or "", limite))


def aleatoria():
    """Devuelve una carta con imagen al azar, o None si la base está vacía."""
    # Salta a una fila al azar: ordenar las 120.000 es lento para la Pi
    desde = "rowid >= (SELECT abs(random()) % (max(rowid) + 1) FROM cartas) AND "
    for salto in (desde, ""):
        filas = _consultar(f"SELECT * FROM cartas WHERE {salto}url_frontal IS NOT NULL LIMIT 1")
        if filas:
            return filas[0]
    return None
