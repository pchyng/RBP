"""Comprobaciones de salud de la Raspberry. Devuelve un nivel y sus motivos."""
import shutil
import socket
import subprocess

OK, AVISO, ERROR = 0, 1, 2


def _salida(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=3).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def temperatura():
    with open("/sys/class/thermal/thermal_zone0/temp") as f:
        return int(f.read()) / 1000


def memoria_libre_mb():
    with open("/proc/meminfo") as f:
        for linea in f:
            if linea.startswith("MemAvailable"):
                return int(linea.split()[1]) / 1024
    raise OSError("MemAvailable no encontrado")


def hay_red():
    # No envía datos: solo pregunta al sistema si existe una ruta de salida.
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 80))
        return True
    except OSError:
        return False


def revisar(cfg):
    """cfg: sección [limites] de config.ini."""
    problemas = []

    t = temperatura()
    if t >= cfg.getfloat("temp_error"):
        problemas.append((ERROR, f"Temp {t:.0f}C"))
    elif t >= cfg.getfloat("temp_aviso"):
        problemas.append((AVISO, f"Temp {t:.0f}C"))

    disco = shutil.disk_usage("/")
    uso = 100 * disco.used / disco.total
    if uso >= cfg.getfloat("disco_error"):
        problemas.append((ERROR, f"Disco {uso:.0f}%"))
    elif uso >= cfg.getfloat("disco_aviso"):
        problemas.append((AVISO, f"Disco {uso:.0f}%"))

    libre = memoria_libre_mb()
    if libre <= cfg.getfloat("memoria_error_mb"):
        problemas.append((ERROR, "Sin memoria"))
    elif libre <= cfg.getfloat("memoria_aviso_mb"):
        problemas.append((AVISO, "Poca memoria"))

    throttled = _salida("vcgencmd", "get_throttled")
    if "=" in throttled:
        bits = int(throttled.split("=")[1], 16)
        if bits & 0x1:
            problemas.append((ERROR, "Voltaje bajo"))
        elif bits & 0x6:
            problemas.append((AVISO, "CPU limitada"))

    if not hay_red():
        problemas.append((AVISO, "Sin red"))
    if _salida("timedatectl", "show", "-p", "NTPSynchronized", "--value") == "no":
        problemas.append((AVISO, "Hora sin sync"))

    nivel = max((n for n, _ in problemas), default=OK)
    problemas.sort(reverse=True)
    return nivel, [texto for _, texto in problemas]
