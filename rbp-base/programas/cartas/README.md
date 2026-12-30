# cartas

Cartas de Magic (Scryfall) en la LCD, con nombres en inglés.

## Desde la terminal (en `rbp-base`)
    .venv/bin/python arranque.py cartas importar       # descarga o actualiza (unos 5 min)
    .venv/bin/python arranque.py cartas buscar --nombre bolt --color R
    sudo systemctl stop rbp-base                       # libera la pantalla
    .venv/bin/python arranque.py cartas                # carta al azar cada 15 s (--segundos N)
    .venv/bin/python arranque.py cartas mostrar --coleccion lea --numero 161
    sudo systemctl start rbp-base                      # vuelve el reloj

Filtros: `--nombre` (parte del nombre), `--coleccion` (código), `--numero` y `--color`
(W, U, B, R, G o C para incoloras). `mostrar` enseña el primer resultado.

## Desde otro programa
```python
from programas.cartas.mostrar import mostrar_aleatoria

mostrar_aleatoria(pantalla, segundos=10)
```
No vuelve hasta que pasa el tiempo.

Los datos descargados y la base van en `datos/` (no se sube a git).
