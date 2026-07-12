# Macro Auto

Aplicación de escritorio en Python para grabar acciones de ratón y teclado y repetirlas en bucle con una pausa configurable entre ejecuciones.

> [!WARNING]
> Una macro puede hacer clic, escribir o activar acciones en cualquier aplicación abierta. Graba secuencias cortas, comprueba el entorno antes de reproducirlas y utiliza Esc para detener la ejecución.

## Funcionalidades

- Grabación global de movimiento, clics y rueda del ratón.
- Captura de pulsaciones de teclado.
- Reproducción respetando los tiempos de la grabación.
- Repetición continua de la secuencia.
- Intervalo aleatorio configurable entre ciclos.
- Minimización automática al comenzar.
- Parada global mediante la tecla Esc.

## Requisitos

- Python 3.
- Tkinter.
- La biblioteca <code>pynput</code>.

~~~powershell
python -m pip install pynput
~~~

Según el sistema operativo, puede ser necesario conceder permisos para capturar y controlar teclado y ratón.

## Ejecución

~~~powershell
python mejorScript.py
~~~

## Uso

1. Pulsa **Empezar a Grabar**.
2. Realiza la secuencia.
3. Vuelve a la aplicación y pulsa **Parar Grabación**.
4. Define el intervalo mínimo y máximo.
5. Pulsa **Reproducir**.

La macro se repetirá hasta que pulses Esc o utilices el botón de parada.

## Limitaciones

- La grabación se conserva únicamente en memoria.
- No existe guardado ni carga de macros.
- Las coordenadas son absolutas y dependen de la pantalla.
- No está pensado para atajos complejos o teclas mantenidas.
- El bucle continúa hasta detenerlo manualmente.
- No se incluyen tests automatizados.

## Licencia

Este repositorio no declara actualmente una licencia de uso.

## Autor

Desarrollado por [Chemi90](https://github.com/Chemi90).
