# Bitácora del proyecto rbp-base

Historial de desarrollos y cambios, por fecha. La descripción del proyecto está en `documentacion.md`.

## 2026-12-28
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

## 2026-12-29
- Sistema actualizado con `apt full-upgrade`: Debian 12.15, kernel 6.12.119, 0 paquetes pendientes.
- Desactivados por no usarse: Raspberry Pi Connect (enmascarado), VNC, CUPS (impresión), ModemManager y
  NetworkManager-wait-online. No se desinstalan: se recuperan con `systemctl enable --now <servicio>`
  (Connect, con `systemctl --user unmask`).
- Antes y después: arranque 35 s → 16 s; RAM disponible 563 → 545 MiB; disco usado 6,6 → 7,0 GB.
- Comprobado: `rbp-base` activo y sin reinicios, SPI, I2C y audio en marcha, sin servicios fallidos.

## 2026-12-30
- Idiomas: textos de arranque, reloj, radio y media movidos a `idiomas.ini` (español e inglés).
- Idioma activo: inglés (`idioma = en`), a petición del usuario, para probarlo.
- Idiomas validado por el usuario.
- Historial separado de `documentacion.md` en `bitacora.md`.
- Cartas: revisada la documentación de Scryfall y creada la estructura de `programas/cartas` (sin implementar).
- Cartas: `base.py` implementado (tablas `cartas` y `colores`, índices por nombre, colección y color; base en `datos/cartas.db`).
- Cartas: `importar.py` implementado y probado en la Pi: 120.323 cartas en 309 s, RAM máx. 27 MB, base de 41 MB; si la versión no cambia, no descarga (1 s). 162 cartas sin URL de imagen.
- Cartas: implementados `buscar.py`, `mostrar.py`, `main.py`, textos y README; sin probar.
- Cartas: `buscar` y `mostrar` probados en la Pi (`fin 405` en pantalla), validado por el usuario.
- Reloj: modo 2 con carta al azar (`modo`, `refresco_carta`), por defecto a petición del usuario; `aleatoria` acelerada.
- Reloj modo 2 validado por el usuario; carta cada 15 s.
- Reloj en modo 2 queda como arranque por defecto; documentado y subido a GitHub.
- Reloj modo 2: el cambio de carta se sincroniza con el reloj (00, 15, 30 y 45).
