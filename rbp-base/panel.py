#!/usr/bin/env python3
"""Panel web básico para manejar la Pi desde el móvil (puerto 8080)."""
import base64
import configparser
import html
import os
import re
import secrets
import shutil
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from comun import media
from comun.idiomas import t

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
        poner_modo(int(accion[-1]))
        subprocess.run("sudo systemctl stop rbp-radio; sudo systemctl restart rbp-base", shell=True)
    elif accion == "radio":
        subprocess.run(RADIO)
    elif accion == "azar" or (accion == "carta" and carta):
        # El nombre viaja como argumento, nunca dentro del texto de la orden
        pedido = (["mostrar", f"--nombre={carta}", "--segundos", "30"] if accion == "carta"
                  else ["aleatoria", "--segundos", "30"])
        en_pantalla("cartas", *pedido, limite=33)
    elif accion == "repetir":
        reproducir(carta)
    elif accion == "reiniciar":
        subprocess.Popen("sleep 2; sudo systemctl reboot", shell=True)
    elif accion == "apagar":
        subprocess.Popen("sleep 2; sudo shutdown -h now", shell=True)


MAXIMO = 50 * 2**20  # bytes por archivo
ENTORNO = dict(os.environ, XDG_RUNTIME_DIR=f"/run/user/{os.getuid()}")  # para el audio


def en_pantalla(*args, limite):
    """Para el reloj, ejecuta un programa y lo recupera. Si la pantalla está ocupada, no hace nada."""
    orden = ('sudo systemctl stop rbp-radio rbp-base; timeout "$0" "$@"; '
             'sudo systemctl start rbp-base')
    subprocess.Popen(["flock", "-n", "/tmp/rbp-pantalla.lock", "sh", "-c", orden, str(limite),
                      PYTHON, str(BASE / "arranque.py"), *args], env=ENTORNO)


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


def seccion_media():
    x = {c: html.escape(t(f"panel_{c}")) for c in ("media", "subir", "subiendo", "fallo")}
    botones = "".join(
        f'<p style="margin:8px 0 0"><button name="fichero" value="{html.escape(f)}">▶ {html.escape(f)}</button></p>'
        for ficheros in media.listar().values() for f in ficheros
        if not f.startswith("sample-"))  # las muestras de prueba no se listan
    admitidos = ",".join(sorted(e for grupo in media.TIPOS.values() for e in grupo))
    return f"""<section><h2>{x['media']}</h2>
<input type="file" id="f" accept="{admitidos}">
<button id="s" type="button">⬆ {x['subir']}</button>
<form method="post"><input type="hidden" name="accion" value="repetir">{botones}</form></section>
<script>s.onclick=async()=>{{const a=f.files[0];if(!a)return;s.disabled=true;s.textContent="{x['subiendo']}";
const r=await fetch("/subir?nombre="+encodeURIComponent(a.name),{{method:"POST",body:a}}).catch(()=>0);
if(!r||!r.ok)alert("{x['fallo']}");location.reload()}}</script>"""


ESTILO = """
*{box-sizing:border-box}
body{margin:0 auto;max-width:420px;padding:16px;font:17px system-ui,sans-serif;
background:#0f1420;color:#e8ecf4}
header{display:flex;justify-content:space-between;align-items:baseline}
h1{margin:4px 0;font-size:26px}small{color:#8a94a8}
section{background:#1a2132;border-radius:16px;padding:14px;margin:14px 0}
h2{margin:0 0 10px;font-size:13px;text-transform:uppercase;letter-spacing:1px;color:#8a94a8}
.fila{display:flex;gap:10px}
button,input{width:100%;min-height:52px;border:0;border-radius:12px;font:inherit;
color:inherit;background:#2a3450;padding:10px}
input{background:#0f1420;margin-bottom:10px}input[type=file]{font-size:14px}
button:active{opacity:.6}.activo{background:#2563eb;font-weight:600}
.peligro{background:#4a2230;color:#ffb4b4}
"""


def pagina():
    radio = subprocess.run(["systemctl", "is-active", "-q", "rbp-radio"]).returncode == 0
    activo = "radio" if radio else f"modo{modo_reloj()}"
    version = (BASE / "VERSION").read_text().strip()
    x = {c: html.escape(t(f"panel_{c}")) for c in
         ("pantalla", "modo1", "modo2", "radio", "cartas", "carta", "mostrar", "azar",
          "sistema", "reiniciar", "apagar", "seguro")}

    def boton(accion, icono, clase=""):
        clase = "activo" if accion == activo else clase
        return f'<button class="{clase}" name="accion" value="{accion}">{icono} {x[accion]}</button>'

    def peligro(accion, icono):
        return (f"""<form method="post" style="flex:1" onsubmit="return confirm('{x[accion]}: """
                f"""{x['seguro']}')">{boton(accion, icono, 'peligro')}"""
                f'<input type="hidden" name="accion" value="{accion}"></form>')

    return f"""<!DOCTYPE html><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>RBP</title>
<style>{ESTILO}</style><header><h1>RBP</h1><small>v-{version}</small></header>
<section><h2>{x['pantalla']}</h2><form method="post">
<div class="fila">{boton('modo1', '🕒')}{boton('modo2', '🃏')}</div>
<p style="margin:10px 0 0">{boton('radio', '📻')}</p></form></section>
<section><h2>{x['cartas']}</h2><form method="post">
<input name="carta" placeholder="{x['carta']}" required>
<div class="fila"><button name="accion" value="carta">🔍 {x['mostrar']}</button>
<button name="accion" value="azar" formnovalidate>🎲 {x['azar']}</button></div></form></section>
{seccion_media()}
<section><h2>{x['sistema']}</h2><div class="fila">{peligro('reiniciar', '🔄')}{peligro('apagar', '⏻')}</div></section>"""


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
        cuerpo = pagina().encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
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
        largo = min(int(self.headers.get("Content-Length", 0)), 1000)
        datos = parse_qs(self.rfile.read(largo).decode())
        accion = datos.get("accion", [""])[0]
        campo = "fichero" if accion == "repetir" else "carta"
        ejecutar(accion, datos.get(campo, [""])[0].strip())
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()


if __name__ == "__main__":
    Panel.pin = leer_pin()
    ThreadingHTTPServer(("", int(sys.argv[1]) if len(sys.argv) > 1 else 8080), Panel).serve_forever()
