# Pendientes e ideas

Quitar cada punto cuando se complete y anotarlo en `bitacora.md`.

## Desarrollos pendientes
- [ ] Media: vídeo con sonido sincronizado (aplazado; el Bluetooth añade retraso).
- [ ] Añadir emisoras a `programas/radio/emisoras.ini` según se pidan.
- [ ] Cartas de Magic (Scryfall): `programas/cartas` (implementado; quedan pruebas).
  - [ ] Probar en la Pi: reimportar cuando Scryfall publique una versión nueva.

## Pruebas pendientes
- [ ] Recetario: probarlo desde el móvil.
- [ ] Panel móvil: probar la subida de vídeo y audio desde el móvil.
- [ ] Modo demo (`--demo`) con el segundero: verde, amarillo y rojo en la fila de abajo.
- [ ] Radio: apagar y encender el altavoz, y comprobar que reconecta sola.
- [ ] Radio: cortar la red y comprobar el aviso y la recuperación.
- [ ] Vigilar el error I2C de la matriz (visto una vez, 2026-12-28 10:25).

## Ideas (propuestas, sin decidir)
- Recetario: copia de seguridad de `datos/recetas.db` (recomendada: hoy solo existe en la tarjeta SD).
- Recetario: lista de la compra a partir de los ingredientes, temporizador por paso y foto de la receta.
- Control con el K380 (recomendada para empezar): cambiar entre reloj y radio y de emisora, volumen y
  "otra carta". Antes, comprobar que el servicio puede leer las teclas sin `sudo`. Esfuerzo medio.
- Radio despertador: a una hora fijada suena la radio o un audio (`media`). Esfuerzo bajo.
- Tiempo en el reloj: temperatura y previsión (p. ej. API gratuita de Open-Meteo). Esfuerzo bajo.
- Ficha de la carta al pulsar una tecla: nombre, colección y precio. Esfuerzo medio.
- Copia de seguridad de la tarjeta SD (el sistema y su configuración no están en GitHub).
- Usar la matriz 5x5 solo para avisos (alarma, fallo de red).
- Reservar la IP de la Pi en el router.
