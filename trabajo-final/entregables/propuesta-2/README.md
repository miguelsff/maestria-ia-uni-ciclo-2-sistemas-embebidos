# Cuándo cerrar una ventana para conservar el calor de un cultivo en Imata

En Imata, Arequipa, una familia deja que entre aire por la ventana de la cubierta de plástico donde cultiva hortalizas. Esa estructura se llama **fitotoldo**. Si la ventana sigue abierta al llegar el frío, se pierde parte del calor acumulado durante el día.

La propuesta usa tres instrumentos exteriores para medir temperatura del aire, humedad del aire y precipitación. Un Arduino Uno calcula si en alguno de los dos próximos registros horarios la temperatura podría llegar a 0 °C o menos. Si el riesgo alcanza el umbral, ordena el cierre y emite un tono. Si ya mide 0 °C o menos, actúa en esa lectura. El modelo se entrenó en Python y sus coeficientes están dentro del Arduino. La demostración funciona sin servidor.

| Para… | Abre… |
|---|---|
| Leer el trabajo en formato IEEE | [Informe técnico](informe/informe.docx) |
| Exponer la problemática, la solución y los resultados | [Presentación](ppt/presentacion.pptx) |
| Preparar el circuito y observar el cierre | [Guía de Wokwi](wokwi/README.md) |
| Consultar las lecturas para los cuatro casos | [Secuencias horarias](modelo-predictivo/casos.csv) |
| Reproducir la evaluación meteorológica | [Instrucciones, versiones y datos de Imata](modelo-predictivo/README.md) |

## Qué se comprobó

- **Pronóstico.** De 8581 horas evaluables en el periodo de prueba, hubo 710 en las que al menos una de las dos lecturas siguientes alcanzó 0 °C o menos. El modelo acertó en 570 de ellas, omitió 140 y emitió 302 falsas alertas.
- **Anticipación.** Al contar una sola vez cada descenso de temperatura positiva a 0 °C o menos, se anticiparon 344 de 367 descensos evaluables. En 231 hubo aviso dos horas antes y en 113, una hora antes. Son [resultados del histórico exterior de Imata](modelo-predictivo/resultados-historicos.txt).
- **Programa del Arduino.** El [banco de pruebas en PC](wokwi/pruebas/probar_sketch.py) ejecutó el mismo `sketch.ino` con entradas controladas. Pasaron los nueve ensayos funcionales y [cuatro comprobaciones adicionales del contacto de lluvia](wokwi/evidencias/banco-pc/contacto-D2.txt). En A y C ordenó cerrar y emitir un tono. En B y D mantuvo la ventana abierta. El [registro del caso A](wokwi/evidencias/banco-pc/A.txt) muestra que un segundo aviso de riesgo no repite el tono. En el [contraste con Python](modelo-predictivo/contraste-banco-pc.txt) el error máximo de riesgo fue de 0,00000049.
- **Circuito en Wokwi.** En los [cuatro episodios históricos](plan.md#resultados-de-las-pruebas-ejecutadas), el Arduino ordenó cerrar en A y C y mantuvo la ventana abierta en B y D. Las cuatro decisiones coincidieron con [Python](modelo-predictivo/contraste-wokwi.txt). La diferencia máxima de riesgo fue de 0,00000043. Desde que estuvieron listas las entradas hasta la orden de cierre transcurrieron 0,260 ms en A y 0,256 ms en C. Las capturas muestran las posiciones [abierta](wokwi/evidencias/wokwi/ventana-abierta.jpg) y [cerrada](wokwi/evidencias/wokwi/ventana-cerrada.jpg).
- **Lluvia y fallas de lectura.** Con el [pulsador original](wokwi/evidencias/wokwi/pulsador-D2.txt), diez pulsos sumaron 1,0 mm. En el [ensayo de acumulación](wokwi/evidencias/wokwi/lluvia-acumulada.txt), esa lluvia dejó de contarse al séptimo intervalo. Al [desconectar la humedad a 10 °C](wokwi/evidencias/wokwi/humedad-desconectada.txt), la ventana siguió abierta. A [0 °C con la humedad desconectada](wokwi/evidencias/wokwi/frio-sin-humedad.txt), el programa ordenó cerrar por frío presente.
- **Anexo del curso.** Se incluyeron evidencias de desarrollo y los registros de las pruebas. No se aportaron fotografías de reuniones. Esa parte del literal 4.o queda pendiente.

La [guía de pruebas](wokwi/README.md) permite repetir los ensayos con el mismo firmware. El [plan](plan.md) reúne los resultados medidos, los criterios de aceptación y su relación con el [enunciado](../../enunciado/tf.md).
