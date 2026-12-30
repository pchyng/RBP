# Tareas de VS Code

Manejan la Raspberry Pi desde VS Code. Están en `.vscode/tasks.json`.

## Cómo usarlas
1. Abrir en VS Code la carpeta del proyecto (la que contiene `.vscode`).
2. `Ctrl+Shift+P` → **Tasks: Run Task** (en español, "Tareas: Ejecutar tarea").
3. Elegir una tarea `RBP: ...`. La salida aparece en el terminal.

Requisitos: la Pi encendida y en la misma red, y la clave `~/.ssh/rpi_key` en el PC.

## Tareas
| Tarea | Qué hace |
|---|---|
| RBP: copiar código | Copia `rbp-base` del PC a la Pi (sin `media/`). Después, reiniciar el reloj |
| RBP: estado del reloj | Estado del servicio y versión instalada (salir no afecta a la Pi) |
| RBP: ver registro | Últimos 30 mensajes del reloj |
| RBP: reiniciar reloj | Aplica los cambios copiados |
| RBP: poner radio | Para el reloj y arranca la radio (altavoz encendido) |
| RBP: quitar radio y volver al reloj | Para la radio y arranca el reloj |
| RBP: mostrar carta (30 s) | Pide el nombre, muestra la primera coincidencia y vuelve al reloj |
| RBP: actualizar cartas (Scryfall) | Importa la versión nueva, si la hay (unos 5 min) |
| RBP: simular barra de actualización | Recorre la barra en el reloj sin tocar el sistema |
| RBP: actualizar sistema | Actualización real con barra. Pide confirmación |
| RBP: reiniciar la Pi | Pide confirmación |
| RBP: apagar la Pi | Pide confirmación. Para encenderla, desconectar y conectar la alimentación |

Anotar en `bitacora.md` las actualizaciones del sistema hechas desde aquí.

## Añadir una tarea
Copiar un bloque de `tasks.json`, cambiar `label` y el comando, y añadirla a la tabla.
