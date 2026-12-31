# Documentación del proyecto rbp-base

Actualizar este archivo con cada desarrollo o cambio de configuración.
El historial va en `bitacora.md`.

## Objetivo
Base común para los programas de la Raspberry Pi, con un arranque genérico.
Primer programa: reloj digital con semáforo de estado.

## Equipo
- Raspberry Pi 3 Model B Rev 1.2, Debian 12.15 (bookworm) 64 bits, kernel 6.12.119, Python 3.11.2 (a 2026-12-29)

## Módulos conectados actualmente
| Módulo | Conexión | Detalle | Usado por |
|---|---|---|---|
| Pimoroni Breakout Garden SPI | HAT (GPIO) | Base de los módulos, con EEPROM | todos |
| LCD 1.3" 240x240 (ST7789) | SPI, ranura `delante` | rotación 90 | reloj, radio, media, cartas |
| Matriz 5x5 RGB | I2C 0x74 | librería `rgbmatrix5x5` | reloj |
| Monitor | HDMI | | escritorio |
| Bluetooth 4.1/BLE | Integrado en la Pi 3 | activo; emparejado: Keyboard K380 | |
| Altavoz IKEA "GREJSIMOJS" | Bluetooth (dirección en `config.local.ini`) | salida de audio y de la radio; audio por PipeWire (usuario `eva01`) | radio, media |
| Altavoz IKEA "VAPPEBY Peanut" | Bluetooth | emparejado y de confianza; ya no es la salida | |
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
- `cartas`: solo nombres en inglés ("Default Cards"); las cartas de dos caras
  alternan las caras; programa independiente. Datos en SQLite (`datos/`, solo URL de imágenes).
- Actualizaciones: `actualizar.py` publica el avance de `apt` en `/tmp/rbp-actualizacion` y el reloj
  dibuja una barra. Usa `upgrade --with-new-pkgs`, que no elimina paquetes.
- Arranque: `reloj` en modo 2 (hora, fecha y una carta al azar que cambia en los segundos 00, 15, 30 y 45, descargada en segundo
  plano; el estado solo se escribe si hay aviso o error). `modo = 1` recupera el reloj grande.

- Panel de control móvil (`panel.py`, servicio `rbp-panel`, puerto 8080, con PIN en `panel.local.ini`):
  vista de la pantalla, cambio de pantalla (reloj, reloj con carta, radio), cartas (por nombre o al azar), subir y reproducir media
  (según la extensión, máx. 50 MB, con borrado), y menú con la documentación, reiniciar y apagar. Solo librería estándar y solo red local.

- Radio desde el móvil (`/radio`, `panel_radio.py`): favoritas, volumen y explorador de Radio Browser
  por nombre, país, idioma y género. `programas/radio/lista.py` une `emisoras.ini` (git) con
  `emisoras.local.ini` y `seleccion.local.ini` (solo en la Pi); la radio cambia de emisora sin
  reiniciarse. Solo se admiten direcciones http(s).
- Logo de la emisora (`programas/radio/logo.py`): junto al reloj en la LCD; sin logo, pantalla normal.
- Altavoz GREJSIMOJS: su dirección va en `programas/radio/config.local.ini`. Tras emparejarlo hubo que
  reiniciar PipeWire (`systemctl --user restart wireplumber pipewire pipewire-pulse`).

- Portada de casa (`/`): saludo, semáforo y temperatura (mismos límites que el reloj), radio con reproducir
  o parar y una tarjeta por sección; cada sección tiene su página (`/pantalla`, `/media`, `/cartas`,
  `/sistema` con documentación, reiniciar y apagar).
- Recetario (`/recetas`, `panel_recetas.py`): parte del panel como asistente del hogar. SQLite (librería
  estándar) en `datos/recetas.db`, fuera de git y solo en la Pi, para que copiar el código no pise las
  recetas. Un ingrediente y un paso por línea; la búsqueda ignora tildes y mira nombre, ingredientes y
  notas; `×0.5`, `×2` y `×3` escalan las cantidades que van al principio de la línea. Sin copia de seguridad.

Operación e instalación: ver `../README.md`. Tareas de VS Code: ver `tareas.md`.

## Pendiente
Ver `pendientes.md` (desarrollos, pruebas e ideas).
