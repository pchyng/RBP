"""Muestra la documentación (ficheros .md) como páginas del panel móvil."""
import html
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent


def documentos():
    """Nombre y ruta de lo que se puede leer; nada fuera de esta lista."""
    rutas = sorted((BASE / "documentacion").glob("*.md")) + [BASE / "README.md"]
    return {r.stem: r for r in rutas if r.is_file()}


def _linea(texto):
    texto = html.escape(texto)
    texto = re.sub(r"`([^`]+)`", r"<code>\1</code>", texto)
    texto = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", texto)
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", texto)


def a_html(markdown):
    """Lo justo para estos documentos: títulos, listas, tablas y código."""
    bloques, codigo = [], False  # bloques: [tipo, contenido]
    anterior = ""
    for linea in markdown.splitlines():
        limpia = linea.strip()
        tipo = bloques[-1][0] if bloques else ""
        if limpia.startswith("```"):
            codigo = not codigo
            if codigo:
                bloques.append(["pre", []])
        elif codigo or (linea.startswith("    ") and (not anterior or tipo == "pre")):
            if tipo != "pre":
                bloques.append(["pre", []])
            bloques[-1][1].append(html.escape(linea if codigo else linea[4:]))
        elif not limpia:
            bloques.append(["", []])
        elif limpia.startswith("#"):
            nivel = min(len(limpia) - len(limpia.lstrip("#")) + 1, 4)
            bloques.append([f"h{nivel}", [_linea(limpia.lstrip("# "))]])
        elif limpia.startswith("|"):
            if not re.fullmatch(r"[|\-: ]+", limpia):
                if tipo != "table":
                    bloques.append(["table", []])
                celdas = "".join(f"<td>{_linea(c.strip())}</td>" for c in limpia.strip("|").split("|"))
                bloques[-1][1].append(f"<tr>{celdas}</tr>")
        elif re.match(r"(- |\d+\. )", limpia):
            sangria = len(linea) - len(linea.lstrip())
            texto = re.sub(r"^(- |\d+\. )", "", limpia).replace("[ ] ", "☐ ").replace("[x] ", "☑ ")
            bloques.append([f"li{min(sangria // 2, 2)}", [_linea(texto)]])
        elif tipo == "p" or tipo.startswith("li"):
            bloques[-1][1].append(_linea(limpia))
        else:
            bloques.append(["p", [_linea(limpia)]])
        anterior = limpia
    salida = []
    for tipo, partes in bloques:
        if tipo == "pre":
            salida.append("<pre>" + "\n".join(partes) + "</pre>")
        elif tipo == "table":
            salida.append("<div class='tabla'><table>" + "".join(partes) + "</table></div>")
        elif tipo.startswith("li"):
            salida.append(f"<div class='li n{tipo[2]}'>{' '.join(partes)}</div>")
        elif tipo:
            salida.append(f"<{tipo}>{' '.join(partes)}</{tipo}>")
    return "".join(salida)
