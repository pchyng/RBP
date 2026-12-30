"""Página de radio del panel móvil: favoritas, volumen y explorador (Radio Browser)."""
import html
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path

from comun.idiomas import t
from programas.radio import lista

ESTADO = Path("/dev/shm/rbp-radio")  # aviso actual de la radio
SERVIDORES = ("de1", "de2", "fi1")
MEMORIA = {}  # búsquedas recientes, para no repetirlas en cada pulsación

_SVG = ('<svg viewBox="0 0 24 24" width="22" height="22" fill="{}" stroke="currentColor" '
        'stroke-width="2" stroke-linejoin="round">{}</svg>')
_ESTRELLA = '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/>'
ICONOS = {
    "play": _SVG.format("currentColor", '<path d="M7 4l13 8-13 8z"/>'),
    "parar": _SVG.format("currentColor", '<rect x="6" y="6" width="12" height="12"/>'),
    "estrella": _SVG.format("none", _ESTRELLA),
    "favorita": _SVG.format("currentColor", _ESTRELLA),
    "papelera": _SVG.format("none", '<path d="M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v6M14 11v6"/>'),
}

ESTILO = """
a{color:#8ab4ff;text-decoration:none}svg{display:block;margin:auto}
.sonando{background:linear-gradient(160deg,#14532d,#1a2132);border-radius:20px;padding:20px;
text-align:center;margin:14px 0}.sonando h2{margin:6px 0 14px;font-size:24px}
.sonando button{width:68px;height:68px;border-radius:50%;background:#1db954;color:#06210f}
input[type=range]{display:block;accent-color:#1db954;background:none;padding:0;margin:4px 0 0}.vol{margin-top:14px}
h3{margin:26px 0 6px}
.pista{display:flex;align-items:center;gap:6px;background:#1a2132;border-radius:14px;padding:8px 8px 8px 14px;margin:8px 0}
.pista.activa{border-left:4px solid #1db954;color:#1db954}.pista div{flex:1;min-width:0;overflow-wrap:anywhere}
.pista small{display:block;font-size:12px}.pista form{margin:0}
.pista img{width:40px;height:40px;object-fit:contain;background:#fff;border-radius:8px}
.pista button{width:46px;min-height:46px;padding:0;background:none}
.pista .play{background:#2a3450;border-radius:50%}.estrella{color:#facc15}.borrar{color:#ffb4b4}
select{width:100%;min-height:52px;border:0;border-radius:12px;font:inherit;color:inherit;background:#2a3450;padding:0 10px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.chips a{background:#2a3450;color:inherit;border-radius:20px;padding:8px 14px;font-size:15px}
.chips a.activo{background:#1db954;color:#06210f}
"""


def _pares(clave):
    """"ES:España,FR:Francia" de idiomas.ini -> [(valor, etiqueta)]."""
    return [tuple(par.split(":", 1)) for par in t(clave).split(",")]


def buscar(nombre, pais, idioma, genero):
    """Las emisoras más escuchadas que cumplen los filtros. None si no hay respuesta."""
    filtros = {"name": nombre, "countrycode": pais, "language": idioma, "tag": genero,
               "hidebroken": "true", "limit": 20, "order": "clickcount", "reverse": "true"}
    consulta = urllib.parse.urlencode({c: v for c, v in filtros.items() if v})
    if consulta in MEMORIA and time.monotonic() - MEMORIA[consulta][0] < 600:
        return MEMORIA[consulta][1]
    for servidor in SERVIDORES:
        url = f"https://{servidor}.api.radio-browser.info/json/stations/search?{consulta}"
        try:
            peticion = urllib.request.Request(url, headers={"User-Agent": "rbp-base/1.0"})
            with urllib.request.urlopen(peticion, timeout=8) as respuesta:
                datos = json.load(respuesta)
            if len(MEMORIA) > 30:
                MEMORIA.clear()
            MEMORIA[consulta] = (time.monotonic(), datos)
            return datos
        except (OSError, ValueError):
            continue
    return None


def _boton(icono, titulo, clase="", confirmar="", **campos):
    ocultos = "".join(f'<input type="hidden" name="{c}" value="{html.escape(str(v))}">'
                      for c, v in campos.items())
    aviso = f' onsubmit="return confirm(\'{html.escape(confirmar)}\')"' if confirmar else ""
    return (f'<form method="post"{aviso}>{ocultos}<button class="{clase}" '
            f'title="{html.escape(titulo)}" aria-label="{html.escape(titulo)}">{ICONOS[icono]}</button></form>')


def _pista(nombre, detalle, botones, activa=False, logo=""):
    imagen = (f'<img src="{html.escape(logo)}" alt="" loading="lazy" referrerpolicy="no-referrer" '
              'onerror="this.remove()">' if logo.startswith(("http://", "https://")) else "")
    return (f'<div class="pista{" activa" if activa else ""}">{imagen}<div>{html.escape(nombre)}'
            f'<small>{html.escape(detalle)}</small></div>{botones}</div>')


def pagina(estilo, sonando, consulta):
    x = {c: t(f"panel_{c}") for c in
         ("radio", "volver", "parar", "reproducir", "sonando", "parada", "favoritas", "borrar",
          "seguro", "explorar", "volumen", "buscar", "anadir", "sin_resultados", "sin_respuesta",
          "todos_paises", "todos_idiomas")}
    valor = lambda c, d="": consulta.get(c, [d])[0].strip()
    filtros = {"q": valor("q"), "pais": valor("pais", "ES"), "idioma": valor("idioma"),
               "genero": valor("genero")}

    emisoras, (_, volumen) = lista.cargar(), lista.seleccion()
    actual = lista.actual() or ("-", "", volumen)
    aviso = ESTADO.read_text() if sonando and ESTADO.is_file() else ""
    principal = (_boton("parar", x["parar"], accion="radio_parar") if sonando else
                 _boton("play", x["reproducir"], accion="radio_probar", nombre=actual[0], url=actual[1], logo=lista.logos().get(actual[1], "")))

    logos = lista.logos()
    favoritas = "".join(
        _pista(n, "", _boton("play", x["reproducir"], "play", accion="radio_play", emisora=i) +
               _boton("papelera", x["borrar"], "borrar", f'{x["borrar"]}: {x["seguro"]}',
                      accion="radio_quitar", emisora=i), sonando and u == actual[1], logos.get(u, ""))
        for i, (n, u) in emisoras.items())

    guardadas = {u: i for i, (_, u) in emisoras.items()}
    encontradas = buscar(filtros["q"], filtros["pais"], filtros["idioma"], filtros["genero"])
    resultados = ""
    for e in encontradas or []:
        nombre, url = e["name"].strip(), e.get("url_resolved") or e["url"]
        detalle = " · ".join(str(d) for d in (e.get("countrycode"), e.get("codec"), e.get("bitrate")) if d)
        logo = e.get("favicon") or ""
        estrella = (_boton("favorita", x["borrar"], "estrella", accion="radio_quitar", emisora=guardadas[url])
                    if url in guardadas else
                    _boton("estrella", x["anadir"], "estrella", accion="radio_anadir", nombre=nombre, url=url, logo=logo))
        resultados += _pista(nombre, detalle,
                             _boton("play", x["reproducir"], "play", accion="radio_probar",
                                    nombre=nombre, url=url, logo=logo) + estrella, sonando and url == actual[1], logo)
    if not resultados:
        resultados = f"<p>{html.escape(x['sin_resultados' if encontradas == [] else 'sin_respuesta'])}</p>"

    def selector(campo, clave, todos):
        opciones = "".join(
            f'<option value="{v}"{" selected" if v == filtros[campo] else ""}>{html.escape(n)}</option>'
            for v, n in [("", todos)] + _pares(clave))
        return f'<select name="{campo}" onchange="this.form.submit()">{opciones}</select>'

    generos = ""
    for v, n in _pares("panel_generos"):
        elegido = filtros["genero"] == v
        destino = urllib.parse.urlencode(dict(filtros, genero="" if elegido else v))
        generos += f'<a class="{"activo" if elegido else ""}" href="/radio?{html.escape(destino)}">{html.escape(n)}</a>'

    e = {c: html.escape(v) for c, v in x.items()}
    return f"""<!DOCTYPE html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RBP Radio</title>
<style>{estilo}{ESTILO}</style><a href="/">← {e['volver']}</a>
<div class="sonando"><small>{e['sonando' if sonando else 'parada']}</small><h2>{html.escape(actual[0])}</h2>
<p>{html.escape(aviso)}</p>{principal}
<form method="post" class="vol"><input type="hidden" name="accion" value="radio_volumen">
<label>{e['volumen']}: <b id="v">{volumen}%</b><input type="range" name="volumen" min="0" max="100" step="5" value="{volumen}"
oninput="v.textContent=this.value+'%'" onchange="this.form.submit()"></label></form></div>
<h3>{e['favoritas']}</h3>{favoritas}
<h3>{e['explorar']}</h3><form action="/radio">
<input name="q" placeholder="{e['radio']}" value="{html.escape(filtros['q'])}">
<input type="hidden" name="genero" value="{html.escape(filtros['genero'])}">
<div class="fila">{selector('pais', 'panel_paises', x['todos_paises'])}{selector('idioma', 'panel_idiomas', x['todos_idiomas'])}</div>
<div class="chips">{generos}</div><button>{e['buscar']}</button></form>{resultados}
<script>
// Tras pulsar un botón se vuelve al mismo punto de la página
addEventListener("submit",()=>sessionStorage.y=scrollY);
if(sessionStorage.y){{scrollTo(0,+sessionStorage.y);delete sessionStorage.y}}
</script>"""


def accion(nombre, datos):
    """Cambios de la lista; reproducir y parar los hace panel.py."""
    campo = lambda c: datos.get(c, [""])[0].strip()
    if nombre == "radio_volumen":
        lista.elegir(volumen=int(campo("volumen") or 70))
    elif nombre == "radio_anadir":
        lista.anadir(campo("nombre"), campo("url"), campo("logo"))
    elif nombre == "radio_quitar":
        lista.quitar(campo("emisora"))
    elif nombre == "radio_play" and campo("emisora") in lista.cargar():
        lista.elegir(emisora=campo("emisora"))
    elif nombre == "radio_probar":
        lista.probar(campo("nombre"), campo("url"), campo("logo"))
