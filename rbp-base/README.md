# rbp-base

Base de los programas de la Raspberry Pi (Pimoroni Breakout Garden SPI).

## Versión
En [`VERSION`](VERSION), formato `a.b.c` (versión.parche.sub-parche). Los cambios, en `documentacion/bitacora.md`.

## Estructura
    arranque.py        lanza el programa configurado
    panel.py           panel web para el móvil (panel_radio.py, panel_docs.py)
    actualizar.py      actualiza el sistema y avisa al reloj
    config.ini         qué programa arranca al encender y en qué idioma
    idiomas.ini        todos los textos (es, en)
    rbp-base.service   servicio systemd
    requirements.txt   librerías (entorno común .venv)
    documentacion/
    comun/             pantalla, matriz, salud, media e idiomas, compartidos
    programas/         cada programa en su carpeta, con main.py y README.md
        reloj/
        radio/
        media/
        cartas/        cartas de Magic (Scryfall); tambien en el reloj (modo 2)
    media/             audio, imagenes, videos y gifs (no se suben a git)

## Panel web
`http://raspberrypi.local:8080` desde la misma red (usuario: cualquiera; PIN en `panel.local.ini` de la Pi).
Instalar: `sudo cp rbp-panel.service /etc/systemd/system/ && sudo systemctl enable --now rbp-panel`.
La portada muestra el estado de la Pi, la radio y un acceso a cada sección, con recetario (`datos/recetas.db`).
Desde el móvil se ve la pantalla, se cambia entre reloj y radio, se gestionan emisoras y volumen, se
muestran cartas, se suben archivos de media y se leen estos documentos.
Los archivos subidos quedan solo en la Pi. También se puede reiniciar o apagar.

## Operación
    sudo python3 actualizar.py          # actualizar el sistema, con barra en el reloj
    python3 actualizar.py --simular     # probar la barra sin tocar el sistema
    sudo systemctl status rbp-base     # estado
    sudo systemctl restart rbp-base    # reiniciar (tras cambiar algo)
    sudo systemctl stop rbp-base       # parar (libera pantalla y matriz)
    sudo systemctl disable rbp-base    # quitar el autoarranque
    journalctl -u rbp-base -n 30       # mensajes

Ejecutar a mano (con el servicio parado):

    .venv/bin/python arranque.py reloj --demo

Ejecutar otro programa solo hasta el próximo reinicio (ejemplo: radio):

    sudo systemd-run --collect --unit=rbp-radio --uid=eva01 -p Conflicts=rbp-base.service \
        "$PWD/.venv/bin/python" -u "$PWD/arranque.py" radio

Volver al de arranque: `sudo systemctl start rbp-base`.

## Idioma
`idioma = es` o `en` en `config.ini`; después, `sudo systemctl restart rbp-base`.
Los textos nuevos van en `idiomas.ini`, nunca en el código.

## Añadir un programa
Crear `programas/<nombre>/main.py` y poner `programa = <nombre>` en `config.ini`.
Solo corre uno a la vez, porque comparten pantalla y matriz.

## Instalación desde cero
    python3 -m venv --system-site-packages .venv
    .venv/bin/pip install -r requirements.txt
    sudo cp rbp-base.service /etc/systemd/system/
    sudo systemctl daemon-reload
    sudo systemctl enable --now rbp-base
Requiere SPI e I2C activados.
