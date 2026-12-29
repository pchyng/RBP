# RBP: programas para Raspberry Pi 3

Base para ejecutar pequeños programas en Python en una Raspberry Pi 3 con una
placa Pimoroni Breakout Garden SPI, una pantalla LCD y una matriz de LEDs.
Un programa de arranque lanza el que esté configurado al encender la Pi.

## Programas

| Programa | Qué hace |
|---|---|
| `reloj` (arranque por defecto) | Reloj digital en la pantalla y segundero en la matriz |
| `radio` | Radio por internet en un altavoz Bluetooth, con reloj en pantalla |

Además, `media` muestra imágenes, GIF y vídeos (sin sonido) en la pantalla y
reproduce audio; ver [su README](rbp-base/programas/media/README.md).

## Matriz de LEDs

- **Segundero:** 3 filas de 5 LEDs que se llenan en 15 segundos y se vacían en
  otros 15. Como alternativa hay un reloj binario (`modo = binario`).
- **Semáforo:** verde si todo va bien, amarillo con avisos y rojo con errores.
  En verde se apaga a los 30 segundos.

## Hardware

- Raspberry Pi 3 Model B (Raspberry Pi OS / Debian 12.15, 64 bits; kernel 6.12, Python 3.11.2)
- Pimoroni Breakout Garden SPI
- LCD 1.3" 240x240 (ST7789)
- Matriz Pimoroni 5x5 RGB (I2C)
- Altavoz Bluetooth (solo para la radio)

## Instalación

Con SPI e I2C activados (`sudo raspi-config`):

```bash
git clone https://github.com/pchyng/RBP.git
cd RBP/rbp-base
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python arranque.py reloj
```

Para el autoarranque, ajusta el usuario y las rutas de
[`rbp-base.service`](rbp-base/rbp-base.service) a tu equipo y sigue las
instrucciones de [`rbp-base/README.md`](rbp-base/README.md).

La radio necesita `ffplay` y un altavoz ya emparejado, cuya dirección va en
`programas/radio/config.local.ini`:

```ini
[radio]
altavoz = AA:BB:CC:DD:EE:FF
```

## Documentación

- [Guía de uso y estructura](rbp-base/README.md)
- [Documentación del proyecto](rbp-base/documentacion/documentacion.md)
- [Pendientes e ideas](rbp-base/documentacion/pendientes.md)

## Licencia

[PolyForm Noncommercial 1.0.0](LICENSE.md). Puedes ver, usar, modificar y compartir el
código con fines **no comerciales**, citando la autoría: conserva el texto de la
licencia y su línea `Required Notice`. El uso comercial no está permitido.
