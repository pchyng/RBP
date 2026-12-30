# Pendientes e ideas

Quitar cada punto cuando se complete y anotarlo en el historial de `documentacion.md`.

## Desarrollos pendientes
- [ ] Media: vídeo con sonido sincronizado (aplazado; el Bluetooth añade retraso).
- [ ] Cambiar entre las emisoras guardadas (por decidir cómo).
- [ ] Añadir emisoras a `programas/radio/emisoras.ini` según se pidan.
- [ ] Cartas de Magic (Scryfall). Antes de programar: revisar la documentación actual de Scryfall y explicar el plan.
  - Proyecto en Python que descargue "Default Cards" de la API bulk-data y lo importe a SQLite con todas las cartas.
  - Leer el archivo en streaming, sin cargarlo entero en memoria.
  - Guardar solo las URL de las imágenes.
  - Índices por nombre, colección y color.
  - Actualizable sin duplicar cartas.
  - Script sencillo de búsqueda.
  - Función que muestre en la pantalla pequeña una carta aleatoria (imagen obtenida de la URL guardada).
  - Función que muestre una carta concreta.

## Pruebas pendientes
- [ ] Media: probar con ficheros propios (imagen, GIF, vídeo y audio).
- [ ] Probar la radio con la dirección del altavoz en `config.local.ini`.
- [ ] Radio con el segundero en la matriz.
- [ ] Modo demo (`--demo`) con el segundero: verde, amarillo y rojo en la fila de abajo.
- [ ] Radio: apagar y encender el altavoz, y comprobar que reconecta sola.
- [ ] Radio: cortar la red y comprobar el aviso y la recuperación.
- [ ] Vigilar el error I2C de la matriz (visto una vez, 2026-12-28 10:25).

## Ideas (propuestas, sin decidir)
- Cambiar de emisora y volumen con el teclado K380.
- Cambiar entre reloj y radio sin usar la terminal.
- Reservar la IP de la Pi en el router.
- Barra de progreso de las actualizaciones en el reloj, en el sitio de "TODO OK" (viable: `apt` informa del porcentaje con `APT::Status-Fd`; se lanzaría la actualización con un script que escriba el avance en un fichero y el reloj lo lea).
