"""Recetario del panel móvil: recetas en SQLite (datos/recetas.db, solo en la Pi)."""
import contextlib
import html
import re
import sqlite3
import unicodedata
from pathlib import Path
from urllib.parse import urlencode

from comun.idiomas import t

BD = Path(__file__).resolve().parent / "datos" / "recetas.db"
CAMPOS = ("nombre", "categoria", "raciones", "ingredientes", "pasos", "notas")
FACTORES = ("0.5", "1", "2", "3")
# Cantidad al principio de un ingrediente: "1 1/2", "1/2", "400" o "1,5"
CANTIDAD = re.compile(r"^(\d+ \d+/[1-9]\d*|\d+/[1-9]\d*|\d+(?:[.,]\d+)?)")

ESTILO = """
a{color:#8ab4ff;text-decoration:none}h3{margin:22px 0 8px;color:#8ab4ff}
.receta{display:block;background:#1a2132;color:inherit;border-radius:14px;padding:14px;margin:10px 0}
.receta small{display:block;font-size:13px}
.boton{display:block;text-align:center;background:#2563eb;color:#fff;border-radius:12px;padding:14px;margin:12px 0}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.chips a{background:#2a3450;color:inherit;border-radius:20px;padding:8px 14px;font-size:15px}
.chips a.activo{background:#2563eb}
.marca{display:flex;gap:12px;align-items:center;background:#1a2132;border-radius:12px;padding:12px;margin:6px 0}
.marca input{width:22px;min-height:22px;margin:0;flex:none}
.marca input:checked+span{text-decoration:line-through;color:#8a94a8}
li{margin:10px 0;line-height:1.5}.notas{white-space:pre-wrap}
label{display:block;margin:12px 0 4px;color:#8a94a8;font-size:14px}
textarea,select{width:100%;border:0;border-radius:12px;font:inherit;color:inherit;background:#1a2132;padding:10px}
select{min-height:52px}input{background:#1a2132}
"""


@contextlib.contextmanager
def _bd():
    BD.parent.mkdir(exist_ok=True)
    with contextlib.closing(sqlite3.connect(BD, timeout=10)) as conexion:
        conexion.row_factory = sqlite3.Row
        with conexion:  # confirma o deshace los cambios
            conexion.execute(
                "CREATE TABLE IF NOT EXISTS recetas (id INTEGER PRIMARY KEY, "
                + ", ".join(f"{c} TEXT NOT NULL DEFAULT ''" for c in CAMPOS) + ")")
            yield conexion


def _normal(texto):
    """Sin mayúsculas ni tildes, para que 'curcuma' encuentre 'cúrcuma'."""
    return "".join(c for c in unicodedata.normalize("NFKD", texto.casefold())
                   if not unicodedata.combining(c))


def buscar(texto="", categoria=""):
    """Recetas que tienen todas las palabras en el nombre, los ingredientes o las notas."""
    with _bd() as bd:
        recetas = bd.execute("SELECT * FROM recetas").fetchall()
    palabras = _normal(texto).split()
    halladas = [r for r in recetas
                if (not categoria or r["categoria"] == categoria)
                and all(p in _normal(f"{r['nombre']} {r['ingredientes']} {r['notas']}") for p in palabras)]
    return sorted(halladas, key=lambda r: _normal(r["nombre"]))


def leer(numero):
    if not numero.isdecimal() or len(numero) > 12:
        return None
    with _bd() as bd:
        return bd.execute("SELECT * FROM recetas WHERE id=?", (int(numero),)).fetchone()


def guardar(datos, numero=""):
    """Crea la receta o cambia la que tenga ese número. Devuelve su número."""
    valores = [datos.get(c, "").replace("\r\n", "\n").strip() for c in CAMPOS]
    anterior = leer(numero)
    with _bd() as bd:
        if anterior:
            bd.execute(f"UPDATE recetas SET {', '.join(c + '=?' for c in CAMPOS)} WHERE id=?",
                       valores + [anterior["id"]])
            return anterior["id"]
        return bd.execute(f"INSERT INTO recetas ({', '.join(CAMPOS)}) "
                          f"VALUES ({', '.join('?' * len(CAMPOS))})", valores).lastrowid


def escalar(linea, factor):
    """Multiplica la cantidad del principio de la línea, si la hay."""
    hallada = CANTIDAD.match(linea)
    if factor == 1 or not hallada:
        return linea
    total = 0.0
    for parte in hallada[1].split():
        arriba, _, abajo = parte.replace(",", ".").partition("/")
        total += float(arriba) / float(abajo or 1)
    return f"{round(total * factor, 2):g}{linea[hallada.end():]}"


def accion(nombre, datos):
    """Guarda o borra. Devuelve la página a la que volver."""
    campo = lambda c: datos.get(c, [""])[0].strip()
    numero = campo("id")
    if nombre == "receta_borrar" and leer(numero):
        with _bd() as bd:
            bd.execute("DELETE FROM recetas WHERE id=?", (int(numero),))
    elif nombre == "receta_guardar" and campo("nombre"):
        return f"/recetas?id={guardar({c: campo(c) for c in CAMPOS}, numero)}"
    return "/recetas"


def _categorias():
    """"salsas:Salsas,..." de idiomas.ini -> {clave: etiqueta}."""
    return dict(par.split(":", 1) for par in t("panel_categorias").split(","))


def _x(clave):
    return html.escape(t(f"panel_{clave}"))


def _lineas(texto):
    return [linea.strip() for linea in texto.splitlines() if linea.strip()]


def _lista(consulta):
    texto, categoria = consulta.get("q", [""])[0], consulta.get("cat", [""])[0]
    nombres = _categorias()
    chips = "".join(
        f'<a class="{"activo" if c == categoria else ""}" href="/recetas?'
        f'{html.escape(urlencode({"q": texto, "cat": "" if c == categoria else c}))}">{html.escape(n)}</a>'
        for c, n in nombres.items())
    recetas = "".join(
        f'<a class="receta" href="/recetas?id={r["id"]}">{html.escape(r["nombre"])}'
        f'<small>{html.escape(nombres.get(r["categoria"], ""))}</small></a>'
        for r in buscar(texto, categoria)) or f"<p>{_x('sin_resultados')}</p>"
    return (f'<h1>{_x("recetas")}</h1><a class="boton" href="/recetas?nueva=1">+ {_x("receta_nueva")}</a>'
            f'<form action="/recetas"><input name="q" type="search" placeholder="{_x("receta_buscar")}" '
            f'value="{html.escape(texto)}"><input type="hidden" name="cat" value="{html.escape(categoria)}">'
            f'</form><div class="chips">{chips}</div>{recetas}')


def _ficha(receta, consulta):
    elegido = consulta.get("x", ["1"])[0]
    elegido = elegido if elegido in FACTORES else "1"
    detalle = [_categorias().get(receta["categoria"], "")]
    if receta["raciones"]:
        detalle.append(f"{t('panel_raciones')}: {receta['raciones']}")
    factores = "".join(
        f'<a class="{"activo" if f == elegido else ""}" href="/recetas?id={receta["id"]}&amp;x={f}">×{f}</a>'
        for f in FACTORES)
    ingredientes = "".join(
        f'<label class="marca"><input type="checkbox"><span>{html.escape(escalar(i, float(elegido)))}</span></label>'
        for i in _lineas(receta["ingredientes"]))
    pasos = "".join(f"<li>{html.escape(p)}</li>" for p in _lineas(receta["pasos"]))
    notas = (f'<h3>{_x("notas")}</h3><p class="notas">{html.escape(receta["notas"])}</p>'
             if receta["notas"] else "")
    return (f'<h1>{html.escape(receta["nombre"])}</h1>'
            f'<small>{html.escape(" · ".join(d for d in detalle if d))}</small>'
            f'<h3>{_x("ingredientes")}</h3><div class="chips">{factores}</div>{ingredientes}'
            f'<h3>{_x("pasos")}</h3><ol>{pasos}</ol>{notas}'
            f'<a class="boton" href="/recetas?editar={receta["id"]}">{_x("editar")}</a>'
            f'<form method="post" onsubmit="return confirm(\'{_x("borrar")}: {_x("seguro")}\')">'
            f'<input type="hidden" name="accion" value="receta_borrar">'
            f'<button class="peligro" name="id" value="{receta["id"]}">{_x("borrar")}</button></form>')


def _formulario(receta):
    valor = {c: html.escape(receta[c] if receta else "") for c in CAMPOS}
    opciones = "".join(
        f'<option value="{html.escape(c)}"{" selected" if receta and receta["categoria"] == c else ""}>'
        f'{html.escape(n)}</option>' for c, n in _categorias().items())

    def area(campo, filas, obligatorio=""):
        # El salto tras <textarea> evita que el navegador se coma la primera línea
        return (f'<label for="{campo}">{_x("receta_" + campo)}</label>'
                f'<textarea id="{campo}" name="{campo}" rows="{filas}" {obligatorio}>\n{valor[campo]}</textarea>')

    return (f'<h1>{_x("editar" if receta else "receta_nueva")}</h1><form method="post" action="/recetas">'
            f'<input type="hidden" name="accion" value="receta_guardar">'
            f'<input type="hidden" name="id" value="{receta["id"] if receta else ""}">'
            f'<label for="nombre">{_x("receta_nombre")}</label>'
            f'<input id="nombre" name="nombre" maxlength="100" value="{valor["nombre"]}" required>'
            f'<label for="categoria">{_x("receta_categoria")}</label>'
            f'<select id="categoria" name="categoria">{opciones}</select>'
            f'<label for="raciones">{_x("raciones")}</label>'
            f'<input id="raciones" name="raciones" maxlength="30" value="{valor["raciones"]}">'
            f'{area("ingredientes", 8, "required")}{area("pasos", 6)}{area("notas", 3)}'
            f'<button class="activo" style="margin-top:12px">{_x("guardar")}</button></form>')


def pagina(estilo, consulta):
    """Lista, ficha o formulario según la dirección."""
    receta = leer(consulta.get("id", consulta.get("editar", [""]))[0])
    volver = "/recetas"
    if "nueva" in consulta:
        cuerpo = _formulario(None)
    elif receta and "editar" in consulta:
        cuerpo, volver = _formulario(receta), f"/recetas?id={receta['id']}"
    elif receta:
        cuerpo = _ficha(receta, consulta)
    else:
        cuerpo, volver = _lista(consulta), "/"
    return (f'<!DOCTYPE html><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>RBP</title>'
            f'<style>{estilo}{ESTILO}</style><a href="{volver}">← {_x("volver")}</a>{cuerpo}')
