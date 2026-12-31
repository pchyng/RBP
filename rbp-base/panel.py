#!/usr/bin/env python3
"""Panel web básico para manejar la Pi desde el móvil (puerto 8080)."""
import base64
import configparser
import html
import os
import re
import secrets
import shutil
import signal
import subprocess
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from comun import media, salud
from comun.idiomas import t
from comun.pantalla import COPIA
import panel_docs
import panel_radio
import panel_recetas
from panel_radio import ICONOS

BASE = Path(__file__).resolve().parent
CLAVE = BASE / "panel.local.ini"  # no se sube a git
PYTHON = str(BASE / ".venv" / "bin" / "python")
RADIO = ["sudo", "systemd-run", "--collect", "--unit=rbp-radio", "--uid=eva01",
         "-p", "Conflicts=rbp-base.service", PYTHON, "-u", str(BASE / "arranque.py"), "radio"]


def leer_pin():
    """El PIN se genera la primera vez."""
    cfg = configparser.ConfigParser()
    cfg.read(CLAVE, encoding="utf-8")
    if not cfg.has_option("panel", "pin"):
        cfg["panel"] = {"pin": f"{secrets.randbelow(10**6):06}"}
        with CLAVE.open("w", encoding="utf-8") as fichero:
            cfg.write(fichero)
        CLAVE.chmod(0o600)
    return cfg["panel"]["pin"]


RELOJ = BASE / "programas" / "reloj"


def modo_reloj():
    cfg = configparser.ConfigParser()
    cfg.read([RELOJ / "config.ini", RELOJ / "config.local.ini"], encoding="utf-8")
    return cfg.getint("pantalla", "modo", fallback=1)


def poner_modo(modo):
    """Se guarda en config.local.ini para que copiar el código no lo pise."""
    cfg = configparser.ConfigParser()
    cfg.read(RELOJ / "config.local.ini", encoding="utf-8")
    if not cfg.has_section("pantalla"):
        cfg.add_section("pantalla")
    cfg["pantalla"]["modo"] = str(modo)
    with (RELOJ / "config.local.ini").open("w", encoding="utf-8") as fichero:
        cfg.write(fichero)


def ejecutar(accion, carta):
    if accion in ("modo1", "modo2"):
        cancelar()
        poner_modo(int(accion[-1]))
        subprocess.run("sudo systemctl stop rbp-radio; sudo systemctl restart rbp-base", shell=True)
    elif accion == "radio":
        cancelar()
        subprocess.run(RADIO)
    elif accion == "azar" or (accion == "carta" and carta):
        # El nombre viaja como argumento, nunca dentro del texto de la orden
        pedido = (["mostrar", f"--nombre={carta}", "--segundos", "30"] if accion == "carta"
                  else ["aleatoria", "--segundos", "30"])
        en_pantalla("cartas", *pedido, limite=33)
    elif accion == "repetir":
        reproducir(carta)
    elif accion == "borrar":
        borrar(carta)
    elif accion == "reiniciar":
        subprocess.Popen("sleep 2; sudo systemctl reboot", shell=True)
    elif accion == "apagar":
        subprocess.Popen("sleep 2; sudo shutdown -h now", shell=True)


MAXIMO = 50 * 2**20  # bytes por archivo
ENTORNO = dict(os.environ, XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}")  # para el audio


actual = None  # lo que ocupa ahora la pantalla en lugar del reloj


def cancelar():
    """Corta lo que se esté mostrando y espera a que suelte la pantalla."""
    global actual
    if actual and actual.poll() is None:
        try:
            os.killpg(actual.pid, signal.SIGTERM)
            actual.wait(timeout=10)
            for _ in range(50):  # el programa tarda un poco en apagar la pantalla
                os.killpg(actual.pid, 0)
                time.sleep(0.1)
        except (ProcessLookupError, PermissionError, subprocess.TimeoutExpired):
            pass
    actual = None


def en_pantalla(*args, limite):
    """Para el reloj, ejecuta un programa y después recupera el reloj."""
    global actual
    cancelar()
    orden = ('sudo systemctl stop rbp-radio rbp-base; timeout --foreground "$0" "$@"; '
             'sudo systemctl restart rbp-base')
    actual = subprocess.Popen(["sh", "-c", orden, str(limite), PYTHON, str(BASE / "arranque.py"),
                               *args], env=ENTORNO, start_new_session=True)


def reproducir(nombre):
    """Abre con el programa media un archivo ya subido."""
    for tipo, ficheros in media.listar().items():
        if nombre in ficheros:
            ruta = str(media.MEDIA / tipo / nombre)
            if tipo == "audio":
                subprocess.Popen([PYTHON, str(BASE / "arranque.py"), "media", "reproducir", ruta],
                                 env=ENTORNO)
            else:
                en_pantalla("media", "mostrar", ruta, "--segundos", "30", limite=180)


def guardar(nombre, origen, largo):
    """Guarda lo subido en media/<tipo> según la extensión. Devuelve el nombre o None."""
    nombre = re.sub(r"[^\w.\- ]", "_", Path(nombre).name).lstrip("-. ")[-100:]
    try:
        tipo = media.tipo_de(nombre)
    except ValueError:
        return None
    if not 0 < largo <= MAXIMO or shutil.disk_usage(BASE).free < largo + 500 * 2**20:
        return None
    destino = media.MEDIA / tipo / nombre
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(nombre + ".part")
    try:
        with parcial.open("wb") as salida:
            while largo:
                trozo = origen.read(min(largo, 65536))
                if not trozo:
                    return None
                salida.write(trozo)
                largo -= len(trozo)
        parcial.replace(destino)
    finally:
        parcial.unlink(missing_ok=True)
    return nombre


def borrar(nombre):
    """Borra un archivo subido; solo los que salen en la lista."""
    for tipo, ficheros in media.listar().items():
        if nombre in ficheros and not nombre.startswith("sample-"):
            (media.MEDIA / tipo / nombre).unlink(missing_ok=True)


def fila(nombre):
    """Botones de reproducir y papelera de un archivo."""
    f = html.escape(nombre)
    return (f'<div class="fila" style="margin-top:8px"><form method="post" style="flex:1;min-width:0">'
            f'<input type="hidden" name="accion" value="repetir">'
            f'<button name="fichero" value="{f}" style="overflow:hidden">{f}</button></form>'
            f'<form method="post" onsubmit="return confirm(\'{html.escape(t("panel_seguro"))}\')">'
            f'<input type="hidden" name="accion" value="borrar">'
            f'<button class="peligro" name="fichero" value="{f}" style="width:56px;color:#ffb4b4" aria-label="{html.escape(t("panel_borrar"))}">{ICONOS["papelera"]}</button></form></div>')


def seccion_media():
    x = {c: html.escape(t(f"panel_{c}")) for c in ("subir", "subiendo", "fallo")}
    botones = "".join(
        fila(f) for ficheros in media.listar().values() for f in ficheros
        if not f.startswith("sample-"))  # las muestras de prueba no se listan
    admitidos = ",".join(sorted(e for grupo in media.TIPOS.values() for e in grupo))
    return f"""<input type="file" id="f" accept="{admitidos}">
<button id="s" type="button">{x['subir']}</button>
{botones}
<script>s.onclick=async()=>{{const a=f.files[0];if(!a)return;s.disabled=true;s.textContent="{x['subiendo']}";
const r=await fetch("/subir?nombre="+encodeURIComponent(a.name),{{method:"POST",body:a}}).catch(()=>0);
if(!r||!r.ok)alert("{x['fallo']}");location.reload()}}</script>"""


ESTILO = """
*{box-sizing:border-box}
body{margin:0 auto;max-width:420px;padding:16px;font:17px system-ui,sans-serif;
background:#0f1420;color:#e8ecf4}
header{display:flex;justify-content:space-between;align-items:baseline}
h1{margin:4px 0;font-size:26px}small{color:#8a94a8}
img{display:block;margin:auto;width:240px;height:240px;background:#000;border-radius:8px}
.item{display:block;text-align:center;background:#2a3450;color:inherit;text-decoration:none;border-radius:12px;padding:14px;margin:6px 0}
.fila{display:flex;gap:10px}
button,input{width:100%;min-height:52px;border:0;border-radius:12px;font:inherit;
color:inherit;background:#2a3450;padding:10px}
input{background:#0f1420;margin-bottom:10px}input[type=file]{font-size:14px}
button:active{opacity:.6}.activo{background:#2563eb;font-weight:600}
.peligro{background:#4a2230;color:#ffb4b4}
"""


INICIO = """
.hola{margin:14px 0 4px;font-size:24px}
.estado{display:flex;gap:10px;align-items:center;margin:0 0 14px;font-size:14px;color:#8a94a8}
.punto{width:12px;height:12px;border-radius:50%;flex:none}
.rejilla{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.tarjeta{background:#1a2132;border-radius:18px;padding:18px 14px;color:inherit;text-decoration:none;min-height:112px}
.tarjeta svg{margin:0 0 10px;color:#8ab4ff}.tarjeta b{display:block}.tarjeta small{display:block;font-size:13px}
"""

_DIBUJOS = {
    "recetas": '<path d="M4 4h7a1 1 0 0 1 1 1v15a2 2 0 0 0-2-2H4zM20 4h-7a1 1 0 0 0-1 1v15a2 2 0 0 1 2-2h6z"/>',
    "radio": '<path d="M4 9h16v11H4zM6 9l11-5M8 13v3M14 14.5h3"/>',
    "pantalla": '<path d="M3 5h18v12H3zM8 21h8M12 17v4"/>',
    "media": '<path d="M9 18V5l11-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="17" cy="16" r="3"/>',
    "cartas": '<path d="M5 6h10v15H5zM9 6V3h10v15h-4"/>',
    "sistema": '<circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4M5 5l3 3M16 16l3 3M19 5l-3 3M8 16l-3 3"/>',
}
SECCIONES = ("pantalla", "media", "cartas", "sistema")


def radio_activa():
    return subprocess.run(["systemctl", "is-active", "-q", "rbp-radio"]).returncode == 0


def estado():
    """Semáforo de la Pi, con los mismos límites que el reloj."""
    cfg = configparser.ConfigParser()
    cfg.read([RELOJ / "config.ini", RELOJ / "config.local.ini"], encoding="utf-8")
    nivel, motivos = salud.revisar(cfg["limites"])
    color = ("#22c55e", "#facc15", "#ef4444")[nivel]
    texto = " · ".join(motivos) or t("estado_ok")
    return (f'<p class="estado"><span class="punto" style="background:{color}"></span>'
            f'{html.escape(texto)} · {salud.temperatura():.0f} °C</p>')


def tarjeta(clave, detalle=""):
    dibujo = ('<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" '
              f'stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round">{_DIBUJOS[clave]}</svg>')
    return (f'<a class="tarjeta" href="/{clave}">{dibujo}<b>{html.escape(t("panel_" + clave))}</b>'
            f'<small>{html.escape(detalle)}</small></a>')


def inicio():
    """Portada de la casa: estado, lo que suena y un acceso a cada sección."""
    radio = radio_activa()
    actual = panel_radio.lista.actual()
    hora = time.localtime().tm_hour
    saludo = t("panel_dias" if 6 <= hora < 13 else "panel_tardes" if 13 <= hora < 21 else "panel_noches")
    sonando = ""
    if actual:
        nombre, url = actual[0], actual[1]
        boton = (panel_radio._boton("parar", t("panel_parar"), accion="radio_parar") if radio else
                 panel_radio._boton("play", t("panel_reproducir"), accion="radio_probar", nombre=nombre,
                                    url=url, logo=panel_radio.lista.logos().get(url, "")))
        sonando = (f'<div class="sonando"><small>{html.escape(t("panel_sonando" if radio else "panel_parada"))}'
                   f'</small><h2>{html.escape(nombre)}</h2>{boton}</div>')
    ficheros = sum(1 for lista in media.listar().values() for f in lista if not f.startswith("sample-"))
    tarjetas = (tarjeta("recetas", t("panel_total_recetas", n=len(panel_recetas.buscar())))
                + tarjeta("radio", t("panel_total_emisoras", n=len(panel_radio.lista.cargar())))
                + tarjeta("pantalla", t(f"panel_modo{modo_reloj()}") if not radio else t("panel_radio"))
                + tarjeta("media", t("panel_total_ficheros", n=ficheros))
                + tarjeta("cartas") + tarjeta("sistema"))
    return (f'<h2 class="hola">{html.escape(saludo)}</h2>{estado()}{sonando}'
            f'<div class="rejilla">{tarjetas}</div>')


def pagina(seccion=""):
    """Portada o, con nombre, una de las secciones."""
    x = {c: html.escape(t(f"panel_{c}")) for c in
         ("casa", "volver", "modo1", "modo2", "radio", "carta", "mostrar", "azar", "gestionar",
          "docs", "reiniciar", "apagar", "seguro")}
    version = (BASE / "VERSION").read_text().strip()

    def boton(accion, activo):
        return f'<button class="{"activo" if accion == activo else ""}" name="accion" value="{accion}">{x[accion]}</button>'

    def peligro(accion):
        return (f"""<form method="post" onsubmit="return confirm('{x[accion]}: {x['seguro']}')">"""
                f'<input type="hidden" name="accion" value="{accion}">'
                f'<button class="peligro">{x[accion]}</button></form>')

    estilo = ESTILO + panel_radio.ESTILO + INICIO
    if not seccion:
        cuerpo = f'<header><h1>{x["casa"]}</h1><small>v-{version}</small></header>{inicio()}'
    else:
        if seccion == "pantalla":
            activo = "radio" if radio_activa() else f"modo{modo_reloj()}"
            contenido = (f'<img id="copia" alt=""><form method="post" style="margin-top:14px">'
                         f'<div class="fila">{boton("modo1", activo)}{boton("modo2", activo)}</div>'
                         f'<p style="margin:10px 0 0">{boton("radio", activo)}</p></form>'
                         f'<a class="item" href="/radio">{x["gestionar"]}</a>'
                         '<script>function refrescar(){if(!document.hidden)copia.src="/pantalla.jpg?"+Date.now()}'
                         'setInterval(refrescar,1000);refrescar()</script>')
        elif seccion == "cartas":
            contenido = (f'<form method="post"><input name="carta" placeholder="{x["carta"]}" required>'
                         f'<div class="fila"><button name="accion" value="carta">{x["mostrar"]}</button>'
                         f'<button name="accion" value="azar" formnovalidate>{x["azar"]}</button></div></form>')
        elif seccion == "media":
            contenido = seccion_media()
        else:
            contenido = f'<a class="item" href="/docs">{x["docs"]}</a>{peligro("reiniciar")}{peligro("apagar")}'
        titulo = html.escape(t(f"panel_{seccion}"))
        cuerpo = f'<a href="/">← {x["volver"]}</a><h1>{titulo}</h1>{contenido}'
    return (f'<!DOCTYPE html><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{x["casa"]}</title>'
            f'<style>{estilo}</style>{cuerpo}')


ESTILO_DOCS = """
main{background:#1a2132;border-radius:16px;padding:4px 16px;line-height:1.55;overflow-wrap:anywhere}
a{color:inherit;text-decoration:none}.enlace{display:block;background:#1a2132;border-radius:14px;
padding:18px;margin:12px 0;text-transform:capitalize}.volver{color:#8ab4ff}
h2,h3,h4{line-height:1.3;margin:20px 0 8px}h3{color:#8ab4ff}
code,pre{background:#0f1420;border-radius:6px;font-size:14px}code{padding:1px 5px}
pre{padding:10px;overflow-x:auto;overflow-wrap:normal}
.tabla{overflow-x:auto;overflow-wrap:normal}table{border-collapse:collapse;font-size:14px}
td{border:1px solid #2a3450;padding:6px 8px;vertical-align:top}
.li{position:relative;padding-left:16px;margin:6px 0}.li::before{content:"•";position:absolute;left:2px}
.n1{margin-left:18px}.n2{margin-left:36px}
"""


def pagina_docs(nombre):
    """Lista de documentos o, con nombre, su contenido. None si no existe."""
    docs = panel_docs.documentos()
    if nombre and nombre not in docs:
        return None
    if nombre:
        volver, titulo = "/docs", nombre
        cuerpo = f"<main>{panel_docs.a_html(docs[nombre].read_text(encoding='utf-8'))}</main>"
    else:
        volver, titulo = "/sistema", t("panel_docs")
        cuerpo = "".join(f'<a class="enlace" href="/docs/{html.escape(n)}">{html.escape(n)}</a>'
                         for n in docs)
    return f"""<!DOCTYPE html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RBP</title>
<style>{ESTILO}{ESTILO_DOCS}</style>
<a class="volver" href="{volver}">← {html.escape(t('panel_volver'))}</a>
<h1>{html.escape(titulo.capitalize())}</h1>{cuerpo}"""


class Panel(BaseHTTPRequestHandler):
    pin = ""
    timeout = 30

    def _permitido(self):
        try:
            usuario = base64.b64decode(self.headers.get("Authorization", "")[6:]).decode()
            if secrets.compare_digest(usuario.split(":", 1)[1].encode(), self.pin.encode()):
                return True
        except (ValueError, IndexError):
            pass
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="RBP"')
        self.end_headers()
        return False

    def do_GET(self):
        if not self._permitido():
            return
        if self.path.startswith("/pantalla.jpg"):
            if not COPIA.is_file():
                self.send_error(404)
                return
            cuerpo, tipo = COPIA.read_bytes(), "image/jpeg"
        elif urlparse(self.path).path == "/radio":
            activa = subprocess.run(["systemctl", "is-active", "-q", "rbp-radio"]).returncode == 0
            cuerpo = panel_radio.pagina(ESTILO, activa, parse_qs(urlparse(self.path).query)).encode()
            tipo = "text/html; charset=utf-8"
        elif urlparse(self.path).path == "/recetas":
            consulta = parse_qs(urlparse(self.path).query)
            cuerpo = panel_recetas.pagina(ESTILO, consulta).encode()
            tipo = "text/html; charset=utf-8"
        elif self.path == "/docs" or self.path.startswith("/docs/"):
            texto = pagina_docs(self.path[6:])
            if texto is None:
                self.send_error(404)
                return
            cuerpo, tipo = texto.encode(), "text/html; charset=utf-8"
        elif urlparse(self.path).path.strip("/") in SECCIONES:
            cuerpo = pagina(urlparse(self.path).path.strip("/")).encode()
            tipo = "text/html; charset=utf-8"
        else:
            cuerpo, tipo = pagina().encode(), "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_POST(self):
        if not self._permitido():
            return
        # Rechaza formularios enviados desde otra web
        origen = self.headers.get("Origin")
        if origen and urlparse(origen).netloc != self.headers.get("Host"):
            self.send_error(403)
            return
        url = urlparse(self.path)
        if url.path == "/subir":
            nombre = guardar(parse_qs(url.query).get("nombre", [""])[0], self.rfile,
                             int(self.headers.get("Content-Length", 0)))
            if not nombre:
                self.send_error(400)
                return
            reproducir(nombre)
            self.send_response(204)
            self.end_headers()
            return
        largo = int(self.headers.get("Content-Length", 0))
        if largo > 64000:  # mejor rechazar que guardar algo cortado
            self.send_error(413)
            return
        datos = parse_qs(self.rfile.read(largo).decode())
        accion = datos.get("accion", [""])[0]
        destino = self.path
        if accion.startswith("receta_"):
            destino = panel_recetas.accion(accion, datos)
        elif accion.startswith("radio_"):
            panel_radio.accion(accion, datos)
            if accion in ("radio_play", "radio_probar"):
                cancelar()
                if subprocess.run(["systemctl", "is-active", "-q", "rbp-radio"]).returncode:
                    subprocess.run(RADIO)
            elif accion == "radio_parar":
                subprocess.run("sudo systemctl stop rbp-radio; sudo systemctl restart rbp-base", shell=True)
            time.sleep(1)
        else:
            campo = "fichero" if accion in ("repetir", "borrar") else "carta"
            ejecutar(accion, datos.get(campo, [""])[0].strip())
        self.send_response(303)
        self.send_header("Location", destino)
        self.end_headers()


if __name__ == "__main__":
    Panel.pin = leer_pin()
    ThreadingHTTPServer(("", int(sys.argv[1]) if len(sys.argv) > 1 else 8080), Panel).serve_forever()
