# rbp-base

Base de los programas de la Raspberry Pi (Pimoroni Breakout Garden SPI).

## Estructura
    arranque.py        lanza el programa configurado
    config.ini         qué programa arranca al encender
    rbp-base.service   servicio systemd
    requirements.txt   librerías (entorno común .venv)
    documentacion/
    comun/             pantalla, matriz y salud, compartidos
    programas/         cada programa en su carpeta, con main.py y README.md
        reloj/
        radio/
        media/
    media/             audio, imagenes, videos y gifs (no se suben a git)

## Operación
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
