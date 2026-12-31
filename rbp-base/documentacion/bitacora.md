# Bitácora del proyecto rbp-base

Historial de desarrollos y cambios, por fecha. La descripción del proyecto está en `documentacion.md`. Cada bloque indica su versión (`v-a.b.c`); hasta la v-0.5.0 se asignó a posteriori.

## 2026-12-28
### v-0.1.0 · Reloj base
- Acceso SSH con clave desde el PC; SPI e I2C activados en la Pi.
- Primera versión del reloj con semáforo y comprobaciones de salud.
- Demo de pantalla y matriz validada visualmente por el usuario.
- Brillo máximo de la matriz reducido de 0.6 a 0.4.
- Matriz apagada tras 30 s en verde (`apagar_ok_tras`).
- Reorganizado de `reloj-rbp` a `rbp-base`, con `arranque.py` y servicio systemd.

### v-0.2.0 · Radio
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

### v-0.3.0 · Media
- Módulo `media`: funciones `mostrar` y `reproducir` (`comun/media.py`), programa
  `programas/media` y carpetas `media/`. El vídeo va sin sonido.

- Media probado en la Pi con ficheros temporales: imagen, GIF, audio, uso desde otro programa y errores;
  vídeo de prueba de 8 s con 157 de 160 cuadros dibujados (20 fps).

## 2026-12-29
### v-0.3.0 · Media (continuación)
- Sistema actualizado con `apt full-upgrade`: Debian 12.15, kernel 6.12.119, 0 paquetes pendientes.
- Desactivados por no usarse: Raspberry Pi Connect (enmascarado), VNC, CUPS (impresión), ModemManager y
  NetworkManager-wait-online. No se desinstalan: se recuperan con `systemctl enable --now <servicio>`
  (Connect, con `systemctl --user unmask`).
- Antes y después: arranque 35 s → 16 s; RAM disponible 563 → 545 MiB; disco usado 6,6 → 7,0 GB.
- Comprobado: `rbp-base` activo y sin reinicios, SPI, I2C y audio en marcha, sin servicios fallidos.

## 2026-12-30
### v-0.4.0 · Idiomas
- Idiomas: textos de arranque, reloj, radio y media movidos a `idiomas.ini` (español e inglés).
- Idioma activo: inglés (`idioma = en`), a petición del usuario, para probarlo.
- Idiomas validado por el usuario.
- Historial separado de `documentacion.md` en `bitacora.md`.
### v-0.5.0 · Cartas de Magic
- Cartas: revisada la documentación de Scryfall y creada la estructura de `programas/cartas` (sin implementar).
- Cartas: `base.py` implementado (tablas `cartas` y `colores`, índices por nombre, colección y color; base en `datos/cartas.db`).
- Cartas: `importar.py` implementado y probado en la Pi: 120.323 cartas en 309 s, RAM máx. 27 MB, base de 41 MB; si la versión no cambia, no descarga (1 s). 162 cartas sin URL de imagen.
- Cartas: implementados `buscar.py`, `mostrar.py`, `main.py`, textos y README; sin probar.
- Cartas: `buscar` y `mostrar` probados en la Pi (`fin 405` en pantalla), validado por el usuario.
- Reloj: modo 2 con carta al azar (`modo`, `refresco_carta`), por defecto a petición del usuario; `aleatoria` acelerada.
- Reloj modo 2 validado por el usuario; carta cada 15 s.
- Reloj en modo 2 queda como arranque por defecto; documentado y subido a GitHub.
- Reloj modo 2: el cambio de carta se sincroniza con el reloj (00, 15, 30 y 45).
- Media probado con un fichero de cada tipo (muestras de samplelib.com en `media/` de la Pi) y carta de dos caras
  (`fin 115`), validados por el usuario. El MP4 de muestra solo dibujó 19 de 114 cuadros.
- 0.5.0: se crea el control de versión (`rbp-base/VERSION`); parches: reloj base, radio, media, idiomas y cartas.

### v-0.5.1
- La bitácora indica la versión de cada bloque y los commits la llevan delante.

### v-0.5.2
- Formato de versión: `v-a.b.c`.

### v-0.5.3
- Añadidas ideas de continuación en `pendientes.md`.

### v-0.5.4
- Barra de progreso de las actualizaciones en el reloj (`actualizar.py`, con modo `--simular`).
- Barra validada en la pantalla por el usuario (simulada).

### v-0.6.0 · Barra de actualizaciones
- Parche: cierra el desarrollo subido como v-0.5.4.

### v-0.6.1
- Primera actualización real con `actualizar.py`: 4 paquetes (libwbclient0, libldb2, samba-libs, libsmbclient,
  4.17.12+dfsg-0+deb12u5), 0 eliminados; sin reinicio pendiente y `rbp-base` activo.

### v-0.6.2
- Tareas de VS Code (`.vscode/tasks.json`) para manejar la Pi, documentadas en `tareas.md`.
- Pendiente de copiar a la Pi (estaba apagada).

### v-0.6.3
- Panel web básico (`panel.py`, servicio `rbp-panel`) con PIN: reloj, radio, carta y apagar. Sin instalar ni probar.

### v-0.6.4
- Panel web: elegir entre los dos modos del reloj (se guarda en `programas/reloj/config.local.ini`), reiniciar la Pi y nuevo diseño.

### v-0.6.5
- Panel web: botón de carta al azar (30 s).

### v-0.6.6
- Panel web: subir archivos desde el móvil a `media/` según su tipo (máx. 50 MB) y reproducirlos. No van a git.

### v-0.6.7
- Panel móvil: corregida la pantalla en negro al elegir reloj o radio mientras se mostraba una foto o carta.

### v-0.6.8
- Panel móvil: papelera para borrar los archivos subidos, con confirmación.

### v-0.6.9
- Panel móvil: menú ☰ para reiniciar y apagar, secciones plegables y vista de la pantalla en directo.

### v-0.6.10
- Panel móvil: "Ver pantalla" empieza desplegado. Validado por el usuario.

### v-0.6.11
- Panel móvil: sin iconos en los botones y página de documentación (`/docs`, `panel_docs.py`) desde el menú.

### v-0.6.12
- Panel móvil: separación entre los botones de reiniciar y apagar del menú.

### v-0.6.13
- Panel móvil: página de radio (emisoras, volumen y buscador de Radio Browser); la radio cambia de emisora sin reiniciarse.

### v-0.6.14
- Nuevo altavoz IKEA GREJSIMOJS emparejado, como salida de audio y de la radio (hubo que reiniciar PipeWire
  para que apareciera). Volumen de la radio con barra deslizante.

### v-0.6.15
- Radio: matriz desactivada (`activa = no`), como en el reloj.

### v-0.6.16
- Radio del móvil: explorar las más escuchadas por país, idioma y género; reproducir sin guardar, estrella
  para favoritas y papelera (también en media).

### v-0.6.17
- Radio: logo de la emisora en la LCD (junto al reloj, nombre abajo) y en la web.

### v-0.6.18
- Marca Barcelona: se le asigna el logo de Radio Marca (el directorio no tiene uno para ella).
- Radio del móvil y altavoz nuevo validados por el usuario; documentación al día.

### v-0.6.19
- Radio del móvil: Corea del Sur y coreano en los selectores.

### v-0.6.20
- Radio: se admiten direcciones largas (KBS y otras se descartaban sin aviso). SBS responde 403 y no se puede oír.

### v-0.6.21
- Panel móvil: recetario (buscar, ver, añadir, editar y borrar recetas; SQLite en `datos/recetas.db`).
  Primera receta: hummus. Tarea de copiar código: incluye `panel_recetas.py`.
- Panel móvil rediseñado como portada de casa: saludo, semáforo de la Pi, radio y tarjetas por sección.
