# reloj

Reloj digital en la pantalla LCD 1.3" y semáforo de estado en la matriz 5x5.

## Modos de pantalla
`[pantalla] modo` en config.ini: `1` reloj grande con estado; `2` (activo) día, hora, fecha a la
izquierda y una carta de Magic al azar que cambia cada `refresco_carta` segundos (15: en los segundos 00, 15, 30 y 45 del reloj). En el modo 2
el estado solo se escribe si hay aviso o error. Requiere `cartas importar` y red.

## Actualizaciones
Al lanzar `actualizar.py` (ver `../../README.md`), el reloj muestra abajo una barra con la fase y
el porcentaje. No detecta un `apt` lanzado a mano; los avisos y errores tienen prioridad.

## Matriz
Con `activa = no` en config.ini (estado actual) los LEDs quedan apagados,
también el semáforo; el estado se sigue viendo en la pantalla.

`modo` en config.ini elige qué muestran las columnas 1-4:
- `segundero` (activo): usa las 3 filas de arriba (15 LEDs), sincronizado con la
  pantalla; el semáforo es la fila de abajo. Se llena en 15 s y se vacía en otros 15 s: dos ciclos por minuto.
- `binario`: reloj binario, descrito a continuación.

### Reloj binario
Columnas 1-4: H H M M en binario (abajo 1, 2, 4, 8). Horas en azul, minutos
en blanco. Punto superior izquierdo: segundos. Columna 5: semáforo.

## Semáforo (latido suave)
| Color | Significado |
|---|---|
| Verde | Todo correcto |
| Amarillo | Aviso: temperatura, disco, memoria, red, hora sin sincronizar o CPU limitada |
| Rojo | Error: límites críticos, voltaje bajo, fallo del programa o reloj bloqueado |
| Apagado | Todo correcto pasados 30 s (`apagar_ok_tras`), o programa parado. La pantalla lo distingue |

El motivo aparece en la parte inferior de la pantalla. Ajustes en `config.ini`.

## Archivos
    main.py       programa principal (--demo recorre los tres colores)
    config.ini    ajustes
    ../../comun/  pantalla.py, matriz.py, salud.py
    logs/         reloj.log

Arranque y operación: ver `../../README.md`.
