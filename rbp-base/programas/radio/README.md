# radio

Radio Marca Barcelona en el altavoz Bluetooth, con la hora en pantalla y semaforo en la matriz.
Las emisoras guardadas estan en emisoras.ini; la activa, el altavoz y el volumen, en config.ini (despues: sudo systemctl restart rbp-base).

URL tomada del directorio publico Radio Browser.

La matriz muestra el reloj binario (explicado en el README del programa reloj).

La dirección Bluetooth del altavoz va en config.local.ini, con la sección [radio]
y la clave altavoz. Ese fichero no se sube a git.

Amarillo: sin altavoz o reconectando. Rojo: la emisora falla varias veces seguidas.

## Emisoras desde el móvil
En el panel (`/radio`) se reproducen, añaden (buscador de Radio Browser) y quitan emisoras, y se ajusta
el volumen. Los cambios quedan en la Pi (`emisoras.local.ini`, `seleccion.local.ini`), no en git.
