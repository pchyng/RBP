# Documentación del proyecto rbp-base

Actualizar este archivo con cada desarrollo o cambio de configuración.

## Objetivo
Base común para los programas de la Raspberry Pi, con un arranque genérico.
Primer programa: reloj digital con semáforo de estado.

## Equipo
- Raspberry Pi 3 Model B Rev 1.2, Debian 12.15 (bookworm) 64 bits, kernel 6.12.119, Python 3.11.2 (a 2026-12-29)

## Módulos conectados actualmente
| Módulo | Conexión | Detalle | Usado por |
|---|---|---|---|
| Pimoroni Breakout Garden SPI | HAT (GPIO) | Base de los módulos, con EEPROM | todos |
| LCD 1.3" 240x240 (ST7789) | SPI, ranura `delante` | rotación 90 | reloj |
| Matriz 5x5 RGB | I2C 0x74 | librería `rgbmatrix5x5` | reloj |
| Monitor | HDMI | | escritorio |
| Bluetooth 4.1/BLE | Integrado en la Pi 3 | activo; emparejado: Keyboard K380 | |
| Altavoz IKEA "VAPPEBY Peanut" | Bluetooth (dirección en `config.local.ini`) | emparejado y de confianza; audio por PipeWire (usuario `eva01`) | |
| Teclado y ratón inalámbricos | USB | MosArt y Trust | escritorio |

## Módulos conectados antes (no disponibles ahora)
| Módulo | Conexión | Detalle | Retirado el |
|---|---|---|---|
| (ninguno) | | | |

## Ubicación
- En la Pi: `/home/eva01/Desktop/rbp-base`
- En el PC: carpeta `rbp-base` del proyecto (se edita aquí y se copia a la Pi)

## Decisiones
- `arranque.py` lanza un solo programa (comparten pantalla y matriz).
- Cada programa vive en `programas/<nombre>/` con `main.py` y `README.md`.
- Autoarranque con systemd (`rbp-base.service`): no depende del escritorio y
  reinicia el programa si falla.
- Un entorno virtual común (`.venv`): ahorra disco; si dos programas necesitan
  versiones distintas de una librería, habrá que separarlos.
- El latido va en un hilo aparte; si el reloj se bloquea más de 10 s, pasa a rojo.
- La matriz se apaga 30 s después de arrancar si el estado es verde.

- Todos los textos están en `idiomas.ini` (una sección por idioma: `es`, `en`) y se usan con
  `t("clave")` (`comun/idiomas.py`). El idioma es `idioma` en el `config.ini` central. Ningún
  texto va escrito en el código. Los nombres de órdenes, opciones, carpetas y emisoras no se traducen,
  ni la descripción de `rbp-base.service` (systemd no puede leer el fichero).

Operación e instalación: ver `../README.md`.

## Historial
### 2026-12-28
- Acceso SSH con clave desde el PC; SPI e I2C activados en la Pi.
- Primera versión del reloj con semáforo y comprobaciones de salud.
- Demo de pantalla y matriz validada visualmente por el usuario.
- Brillo máximo de la matriz reducido de 0.6 a 0.4.
- Matriz apagada tras 30 s en verde (`apagar_ok_tras`).
- Reorganizado de `reloj-rbp` a `rbp-base`, con `arranque.py` y servicio systemd.

- Nuevo programa `radio`: Radio Marca Barcelona
  (`http://radioweb.radiomarcabarcelona.com:9000/stream`, según el directorio
  Radio Browser) por el altavoz VAPPEBY, con `ffplay`. Reloj en pantalla y la
  emisora abajo, en lugar de "TODO OK". Pasa a ser el programa de arranque.
- Código compartido movido a `comun/` (pantalla, matriz, salud).
- Para volver al reloj: `programa = reloj` en `config.ini` y
  `sudo systemctl restart rbp-base`.

- Arranque devuelto a `reloj`; la radio queda disponible a demanda (`programa = radio`).

- Emisoras guardadas en `programas/radio/emisoras.ini`; la activa se elige en `config.ini`.
- La radio se lanza a demanda con `systemd-run` (ver README); no cambia el arranque.

- Autoarranque del reloj verificado con un reinicio (amarillo "Hora sin sync" durante un minuto).

- Radio probada a demanda: el altavoz seguía conectado tras reiniciar y el listado de emisoras funciona.

- Reloj binario en la matriz (reloj y radio): 4 columnas H H M M en BCD,
  punto de segundos y 5.ª columna como semáforo, que se apaga a los 30 s en verde.

- Brillo de la matriz reducido: reloj y semáforo a 0.3.

- Prueba de tres esquinas: la matriz intercambia filas y columnas; corregido en `comun/matriz.py`.

- Reloj binario y brillo validados visualmente por el usuario.

- Matriz en modo `segundero` (columnas 1-4, 1 LED por segundo, sincronizado con los segundos de la pantalla);
  el reloj binario queda desactivado (`modo = binario` para recuperarlo).

- Segundero: se llena de izquierda a derecha y de arriba abajo; se vacía en el mismo orden.

- Segundero reducido a 15 LEDs (columnas 1-3) para que el ciclo de 30 s encaje en el minuto sin saltos.

- Segundero en horizontal (filas 1-3) y semáforo en la fila de abajo. El modo binario conserva el semáforo a la derecha.

- Proyecto versionado en GitHub (`pchyng/RBP`, público). Quedan fuera `CLAUDE.md` y los `*.local.ini`.

- Añadido el README principal del repositorio.

- Licencia PolyForm Noncommercial 1.0.0 (`LICENSE.md`) en el repositorio.

- Matriz desactivada en el reloj (`activa = no`), a petición del usuario.

- Brillo de la pantalla reducido a 0.6 (`[pantalla] brillo`).

- Módulo `media`: funciones `mostrar` y `reproducir` (`comun/media.py`), programa
  `programas/media` y carpetas `media/`. El vídeo va sin sonido.

- Media probado en la Pi con ficheros temporales: imagen, GIF, audio, uso desde otro programa y errores;
  vídeo de prueba de 8 s con 157 de 160 cuadros dibujados (20 fps).

### 2026-12-29
- Sistema actualizado con `apt full-upgrade`: Debian 12.15, kernel 6.12.119, 0 paquetes pendientes.
- Desactivados por no usarse: Raspberry Pi Connect (enmascarado), VNC, CUPS (impresión), ModemManager y
  NetworkManager-wait-online. No se desinstalan: se recuperan con `systemctl enable --now <servicio>`
  (Connect, con `systemctl --user unmask`).
- Antes y después: arranque 35 s → 16 s; RAM disponible 563 → 545 MiB; disco usado 6,6 → 7,0 GB.
- Comprobado: `rbp-base` activo y sin reinicios, SPI, I2C y audio en marcha, sin servicios fallidos.

### 2026-12-30
- Idiomas: textos de arranque, reloj, radio y media movidos a `idiomas.ini` (español e inglés).
- Idioma activo: inglés (`idioma = en`), a petición del usuario, para probarlo.
- Idiomas validado por el usuario.

## Pendiente
Ver `pendientes.md` (desarrollos, pruebas e ideas).
