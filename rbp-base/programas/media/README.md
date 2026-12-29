# media

Muestra imágenes, GIF y vídeos en la LCD y reproduce audio.

## Ficheros
Copiar en `rbp-base/media/` de la Pi. No se suben a git (solo las carpetas).

| Carpeta | Formatos |
|---|---|
| `media/imagenes` | jpg, jpeg, png, bmp, webp |
| `media/gifs` | gif |
| `media/videos` | mp4, mkv, avi, mov, webm (sin sonido por ahora) |
| `media/audio` | mp3, wav, ogg, flac, m4a |

## Desde la terminal (en `rbp-base`)
    sudo systemctl stop rbp-base        # libera la pantalla (no hace falta para audio)
    .venv/bin/python arranque.py media listar
    .venv/bin/python arranque.py media mostrar foto.jpg --segundos 5
    .venv/bin/python arranque.py media mostrar video.mp4
    .venv/bin/python arranque.py media reproducir cancion.mp3 --volumen 60
    sudo systemctl start rbp-base       # vuelve el reloj

## Desde otro programa
```python
from comun.media import mostrar, reproducir

mostrar("gato.gif", pantalla=pantalla, segundos=5)
sonido = reproducir("aviso.mp3", esperar=False)
```
Un programa que ya usa la pantalla debe pasar su objeto `pantalla`: dos
procesos no pueden abrirla a la vez. `mostrar` no vuelve hasta terminar.
