"""Logo de la emisora que suena, descargado en segundo plano para la LCD."""
import io
import json
import threading
import urllib.parse
import urllib.request

from PIL import Image

CABECERAS = {"User-Agent": "rbp-base/1.0"}


def _bajar(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=CABECERAS), timeout=10) as r:
        return r.read(2 * 2**20)


class Logo(threading.Thread):
    """Deja en `imagen` el logo; sigue en None si la emisora no tiene o no se puede leer."""

    def __init__(self, url_emisora, url_logo):
        super().__init__(daemon=True)
        self.url_emisora, self.url_logo, self.imagen = url_emisora, url_logo, None
        self.start()

    def run(self):
        try:
            if not self.url_logo:  # guardadas sin logo: se busca en el directorio
                consulta = urllib.parse.urlencode({"url": self.url_emisora})
                datos = json.loads(_bajar(
                    f"https://de1.api.radio-browser.info/json/stations/byurl?{consulta}"))
                self.url_logo = next((e["favicon"] for e in datos if e.get("favicon")), "")
            if not self.url_logo.startswith(("http://", "https://")):
                return
            logo = Image.open(io.BytesIO(_bajar(self.url_logo))).convert("RGBA")
            fondo = Image.new("RGBA", logo.size, "white")  # muchos son transparentes
            fondo.alpha_composite(logo)
            self.imagen = fondo.convert("RGB")
        except Exception:  # sin logo se ve la pantalla normal
            pass
