# Cerrar una ventana antes de que el aire exterior llegue a 0 °C en Imata

En San Antonio de Chuca, Arequipa, algunas familias cultivan hortalizas bajo una cubierta de plástico que deja pasar la luz y ayuda a conservar el calor. Esa estructura se llama **fitotoldo**. La familia abre una ventana para ventilar durante el día. Si sigue abierta cuando llega el frío, escapa parte del calor que se busca conservar. [Agro Rural documenta estas estructuras en el distrito](https://www.gob.pe/institucion/agrorural/noticias/884515-finalizan-implementacion-de-150-fitotoldos-en-arequipa) y [CEDEPAS describe cómo se manejan sus ventanas](https://energiayambienteandina.net/pdf/CEDEPAS%20-%20COMO%20CONSTRUIR%20UN%20FITOTOLDO%20FAMILIAR.pdf).

**Propuesta.** Mientras la ventana esté abierta y afuera aún haya más de 0 °C, el Arduino estimará si alguno de los **dos próximos registros horarios de temperatura exterior** llegará a 0 °C o menos. Si el riesgo supera o iguala el umbral de aviso, ordenará cerrar y hará sonar una alarma. La familia podrá ver las lecturas y el motivo del cierre. El sistema complementa el cierre habitual al anochecer.

## 1. Cómo llega el modelo al Arduino de Wokwi

**La predicción se ejecutará en el Arduino Uno simulado.** El modelo elegido es una regresión logística. Una vez entrenada, solo necesita cuatro pesos, una constante y un umbral para tomar cada decisión. Estos números se incluyen en el mismo programa que lee los sensores y mueve el motor. **No se necesita FastAPI, una red wifi ni otro simulador** para demostrar el funcionamiento.

| Momento | Dónde ocurre | Qué entra y qué sale |
|---|---|---|
| Preparación, ya realizada | Python en la PC | [evaluar.py](modelo-predictivo/evaluar.py) aprende de las [mediciones históricas de Imata](modelo-predictivo/imata.csv.gz). Calcula los pesos y elige el umbral con datos de validación. |
| Preparación del programa | Editor Arduino IDE | Escribir la función de cálculo en `sketch.ino` con los números indicados abajo. Llevar ese mismo archivo al [proyecto Arduino Uno de Wokwi](https://wokwi.com/projects/new/arduino-uno). Se puede compilar y probar desde el navegador. |
| Cada decisión | Uno dentro de Wokwi | El programa lee los tres instrumentos virtuales, construye las cuatro entradas, calcula el riesgo y decide. El [monitor serial](https://docs.wokwi.com/guides/serial-monitor) muestra qué leyó y qué ordenó. El usuario observa el motor y oye la alarma. Python puede estar cerrado. |

En `evaluar.py` se deben tomar los números de la rama **«Tres sensores»**. El código ya convirtió los pesos a °C, % y mm. Aplicarles otra normalización cambiaría el resultado. Esta es la función prevista para el programa.

```cpp
#include <math.h>

// T = temperatura media del intervalo; cambio2h = T actual menos T de hace dos intervalos.
// HR = humedad relativa media (%); lluvia6h = suma de precipitación de seis intervalos (mm).
float riesgoHelada(float T, float cambio2h, float HR, float lluvia6h) {
  float z = 3.91332925f - 1.19910573f * T - 0.31348697f * cambio2h
            - 0.04315348f * HR - 0.26539006f * lluvia6h;
  return 1.0f / (1.0f + expf(-z));
}
const float UMBRAL = 0.30282955f;
```

**Ejemplo para la exposición.** El 9 de enero de 2023 a las 20:00, el aire estaba a 1,7 °C. Dos horas antes estaba a 6,8 °C, así que el cambio era −5,1 °C. Con 84 % de humedad y 0 mm de lluvia en seis horas, la fórmula da **0,4623**. Como `0,4623 ≥ 0,30283`, la orden prevista es cerrar **cuando todavía hay 1,7 °C afuera**. Los dos valores posteriores fueron 0,5 y −0,1 °C. Solo sirven para comprobar después si la predicción acertó.

**¿Cuándo tendría sentido FastAPI?** Si se exigiera que la predicción la hiciera un servidor. Para esa variante, un ESP32 simulado podría conectarse a `Wokwi-GUEST`, enviar las cuatro entradas a `POST /predecir` y recibir el riesgo. El servicio Python estaría fuera de Wokwi. La [pasarela pública](https://docs.wokwi.com/guides/esp32-wifi#internet-access) alcanza un servidor accesible por internet. Para un servicio en la propia PC, Wokwi documenta una pasarela privada de pago y `host.wokwi.internal`. El [enunciado](../../enunciado/tf.md) no exige un servidor. Se descarta esta dependencia en la propuesta.

**¿Hace falta instalar un simulador en Windows?** Para la ruta principal basta Wokwi web. Si se necesita trabajar desde el escritorio, la [extensión de Wokwi para VS Code](https://docs.wokwi.com/vscode/getting-started) usa el mismo `diagram.json` y un [`wokwi.toml` que apunta al programa compilado `.hex` del Uno](https://docs.wokwi.com/vscode/project-config). Requiere activar la licencia de la extensión. El [uso completamente sin internet](https://docs.wokwi.com/vscode/offline-mode) requiere el plan Pro. Ninguna de estas opciones es requisito para la demo web.

## 2. Qué construir y cómo operarlo

Los tres instrumentos representarían equipos instalados **fuera** del fitotoldo. En Wokwi se simulan sus señales y la respuesta del [Uno a 16 MHz](https://docs.wokwi.com/parts/wokwi-arduino-uno). Los pines y los ángulos de esta tabla son decisiones de diseño para la maqueta.

| Dispositivo real y función | Representación y conexión propuesta | Acción observable |
|---|---|---|
| Termómetro DS18B20. Mide temperatura del aire en °C. | [DS18B20](https://docs.wokwi.com/parts/wokwi-ds18b20), DQ a D4, resistencia de 4,7 kΩ entre DQ y 5 V. Comunicación de datos por un solo hilo. | Al hacer clic se ajusta la temperatura. El Uno muestra el valor leído. |
| Sensor DHT22. Mide humedad relativa del aire, el porcentaje de saturación de vapor a la temperatura actual. | [DHT22](https://docs.wokwi.com/parts/wokwi-dht22), señal digital a D5 y resistencia de 10 kΩ a 5 V. | Ajustar solo el control de humedad. El canal de temperatura de este sensor queda sin usar. |
| Medidor de lluvia. Una pequeña cubeta se inclina al llenarse y cierra un contacto. Ese instrumento se llama **pluviómetro de balancín**. | Un [pulsador](https://docs.wokwi.com/parts/wokwi-pushbutton) entre D2 y tierra reproduce el contacto. Activar la resistencia interna con `INPUT_PULLUP`. [La resolución elegida](https://www.pulsonic.com/documents/2023/06/DC0061-1-EN_rain_gauge_3029.pdf) es 0,1 mm por vuelco. | Una pulsación y su liberación deben sumar 0,1 mm. El monitor muestra los milímetros del intervalo y los acumulados en seis. |
| Motor para mover la ventana y zumbador para avisar. | [Servomotor](https://docs.wokwi.com/parts/wokwi-servo) con señal en D9 y [zumbador](https://docs.wokwi.com/parts/wokwi-buzzer) en D8. El servo gira hasta el ángulo que indica el Uno. | 0° representa abierta y 90° cerrada. Al cerrar, un tono de 0,5 s avisa a la familia. |
| Interfaz para ver las mediciones. | Monitor serial del Uno, 115200 baudios. Dejar D0 y D1 libres. | Muestra temperatura, humedad, lluvia, riesgo cuando exista, motivo y estado de la ventana. |

En `diagram.json` indicar alimentación a 5 V de los sensores y del servo virtual y tierra común. En el [gestor de bibliotecas de Wokwi](https://docs.wokwi.com/guides/libraries) agregar `OneWire`, `DallasTemperature`, `DHT sensor library` con su dependencia `Adafruit Unified Sensor` y `Servo`. Guardar la lista en `libraries.txt`. El giro del servo es una representación de la orden de cierre. Elegir un motor capaz de mover una ventana real exigiría conocer su carga y alimentación.

**Ciclo de demostración.**

1. Iniciar con la ventana abierta. Cada **30 segundos de tiempo simulado representan una hora del archivo**. El monitor anuncia cada intervalo. En sus primeros 15 segundos, ajustar temperatura y humedad de la fila correspondiente. Mantenerlas fijas hasta el siguiente aviso. Así, las cinco lecturas de la maqueta representan el valor horario del archivo.
2. Leer ambos sensores a los segundos 15, 18, 21, 24 y 27. Al terminar el intervalo, promediar las cinco lecturas de cada variable. La apertura del contacto del medidor de lluvia durante al menos 50 ms habilita un nuevo vuelco. El cierre durante al menos 10 ms lo confirma una sola vez. La interrupción `CHANGE` de D2 examina ambos cambios del contacto. Cuando el ciclo principal está disponible, también consulta D2 cada milisegundo. Al cambiar de intervalo, toma y reinicia el contador en una sola operación protegida.
3. Conservar los seis intervalos más recientes. Para la hora `t` usar temperatura y humedad medias actuales, `T[t] − T[t−2]` y la suma de lluvia desde `t−5` hasta `t`, inclusive. Antes de reunir seis intervalos válidos consecutivos, mostrar **historial incompleto**. Si falta una lectura requerida, marcar el intervalo como inválido y omitir el pronóstico hasta recuperar el historial. Una temperatura de desconexión o una humedad ausente no equivalen a frío ni a cero.
4. Si una **lectura válida** de temperatura ya es ≤ 0 °C, cerrar y avisar en esa lectura, incluso al arrancar o si falla la humedad. Identificar **frío presente**. En los demás casos, con historial completo, si `riesgo >= UMBRAL`, cerrar y avisar por **riesgo previsto**. Si el riesgo es menor, mantener el estado. Una ventana cerrada permanece cerrada y no repite ni el movimiento ni el tono. Para probar otra secuencia, reiniciar la simulación. El reinicio representa la preparación manual de una maqueta abierta.

## 3. Cómo demostrarlo íntegramente en Wokwi

Abrir el proyecto Uno en el navegador con `sketch.ino`, `diagram.json` y las bibliotecas. Pulsar **Iniciar simulación**. Los datos para las pruebas entran por los controles de los instrumentos. Conservar las líneas del monitor y una captura antes y después de la orden. Las tablas de los cuatro casos describen los ajustes y las respuestas previstas. Las pruebas ejecutadas se documentan por separado.

### Cuatro casos históricos que se pueden reproducir a mano

Reiniciar para cada columna. Introducir una fila por intervalo, de arriba abajo. Cada celda indica **temperatura en °C / humedad del aire en % / número de pulsaciones**. Los horarios corresponden al archivo de Imata. En el caso B, por ejemplo, los 14 pulsos representan 1,4 mm acumulados.

| Intervalo | A · 09/01/2023, 15–20 h | B · 01/01/2023, 01–06 h | C · 05/01/2023, 14–19 h | D · 11/01/2023, 18–23 h |
|---|---|---|---|---|
| 1 | 13,5 / 38 / 0 | 0,7 / 100 / 2 | 12,9 / 47 / 0 | 7,5 / 58 / 0 |
| 2 | 12,2 / 43 / 0 | 0,8 / 100 / 3 | 11,3 / 51 / 0 | 6,1 / 64 / 0 |
| 3 | 9,6 / 48 / 0 | 0,8 / 100 / 3 | 9,7 / 57 / 0 | 3,8 / 74 / 0 |
| 4 | 6,8 / 56 / 0 | 1,0 / 100 / 2 | 7,2 / 67 / 0 | 2,8 / 79 / 0 |
| 5 | 3,7 / 68 / 0 | 1,3 / 100 / 2 | 4,3 / 75 / 0 | 2,3 / 85 / 0 |
| 6 · decisión | 1,7 / 84 / 0 | 1,6 / 100 / 2 | 1,9 / 87 / 0 | 2,1 / 84 / 0 |

| Caso | Riesgo en Python con los datos históricos | Respuesta esperada en Wokwi al sexto intervalo | Temperatura histórica a +1 h y +2 h |
|---|---:|---|---|
| A · Aviso acertado | 0,462257 | Cerrar a 90° y emitir un tono. | 0,5 y −0,1 °C. |
| B · Sin aviso acertado | 0,053140 | Mantener 0°, sin tono. | 2,4 y 4,0 °C. |
| C · Falsa alerta a dos horas | 0,387498 | Cerrar y emitir un tono. | 1,4 y 0,4 °C. |
| D · Omisión en la hora evaluada | 0,118132 | Mantener abierta y sin tono a las 23:00. | 0,4 y −1,4 °C. |

**Criterio de comparación.** Guardar en el monitor los promedios de temperatura y humedad de cada intervalo, sus pulsos, las cuatro entradas calculadas (al menos cuatro decimales) y el riesgo (seis decimales). Si el control solo permite una temperatura próxima, anotar la lectura real del Uno. Después de la demo, reconstruir las cuatro entradas a partir de los seis intervalos registrados y compararlas con las que imprimió el Uno. En el bloque «Tres sensores» de `evaluar.py`, evaluar `modelo.predict_proba` con una fila en el orden `TEMP, cambio_2h, HR, lluvia_6h` y tomar la probabilidad de la clase 1. Las metas de diseño son **4/4 decisiones coincidentes** y **diferencia absoluta de riesgo ≤ 0,001** respecto de Python *con las mismas entradas*. Comparar también las cuatro salidas visibles con la tabla. Si difieren, registrar por separado la diferencia de lectura, el cálculo y la actuación. La falsa alerta y la omisión cuentan como errores de pronóstico incluso si el circuito ejecuta perfectamente la decisión.

### Comprobaciones del sistema embebido

| Ensayo en Wokwi | Qué se debe observar y guardar |
|---|---|
| Variar los instrumentos uno por uno | Al cambiar el termómetro o la humedad, cambia la medición correspondiente con su unidad. Con el rebote por defecto, mantener cada pulsación al menos 0,1 s y separar las pulsaciones por al menos 0,2 s. Diez pulsaciones deben sumar exactamente 1,0 mm. |
| Comprobar el historial de lluvia | Colocar los diez pulsos en el primer intervalo y ninguno más. Con temperatura positiva, no debe haber pronóstico en los cinco primeros. En el sexto la lluvia acumulada será 1,0 mm y en el séptimo, 0,0 mm. |
| Probar el límite y una falla | Con la ventana abierta, fijar exactamente 0 °C al arrancar. Debe cerrar y sonar una vez por **frío presente**. En una ejecución aparte con temperatura positiva, retirar del diagrama la línea de datos del DHT22 antes de iniciar. Debe señalar la lectura inválida sin emitir riesgo. Restaurar la conexión para las demás pruebas. |
| Comprobar cierre único y latencia | Después del caso A, introducir su séptima hora (0,5 °C, 87 %, cero pulsos). El riesgo histórico vuelve a superar el umbral (0,6370). Comprobar que el servo sigue a 90° y que el número total de tonos sigue siendo uno. Medir, en A y C, desde que las cuatro entradas quedan listas al fin del intervalo hasta la primera orden `servo.write`. Tomar ambas marcas con el reloj simulado `micros()` antes de imprimir por serial y expresar su diferencia en ms. Esta medida excluye el tiempo de reunir el historial y el recorrido mecánico. |

Preparar una tabla de resultados con caso, valores leídos, riesgo de referencia y observado, orden esperada y observada, estado del servo, número de tonos y latencia cuando haya cierre. Adjuntar registro serial y capturas del circuito en reposo y tras el cierre. El giro y el tono prueban la actuación virtual. El simulador no reproduce el aire del fitotoldo, la fuerza de una ventana real ni los daños en las hortalizas.

### Resultados de las pruebas ejecutadas

En el [primer intervalo del caso A](wokwi/evidencias/wokwi/A.txt), a 13,5 °C y 38 % de humedad del aire, se registraron cinco muestras, un intervalo válido, la ventana a 0° y cero tonos. En un [arranque independiente a 0 °C y 38 %](wokwi/evidencias/wokwi/frio-presente.txt), el Arduino ordenó cerrar en la primera lectura válida y terminó el intervalo a 90° con un tono. La orden ocurrió a los 15,889 s del arranque. El cálculo predictivo todavía no intervenía en ninguno de estos dos ensayos.

Para reproducir los episodios en el navegador se ajustaron los controles gráficos de los instrumentos entre intervalos. En B se accionó el pulsador azul original, con rebote. Un [analizador lógico conectado a D2](wokwi/evidencias/wokwi/diagrama-analizador-B.json) registró la señal eléctrica mientras el programa la leía. La [traza independiente](wokwi/evidencias/wokwi/B-D2.vcd) confirma 2, 3, 3, 2, 2 y 2 cierres válidos, para un total de 1,4 mm. El mismo programa leyó los sensores virtuales y emitió las órdenes en los cuatro casos. Python reconstruyó las entradas a partir de las 125 muestras de temperatura y humedad y los conteos de lluvia. La última columna cuenta desde la disponibilidad de las cuatro entradas hasta la orden al servo.

| Caso e intervalo | T (°C) | Cambio en 2 h (°C) | Humedad (%) | Lluvia en 6 h (mm) | Riesgo Python | Riesgo Uno | Ángulo / tonos acumulados | Latencia (ms) |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| [A6](wokwi/evidencias/wokwi/A.txt) | 1,6875 | −5,1250 | 84 | 0,0 | 0,467936 | 0,467936 | 90° / 1 | 0,260 |
| [A7](wokwi/evidencias/wokwi/A.txt) | 0,5000 | −3,1875 | 87 | 0,0 | 0,636143 | 0,636143 | 90° / 1 | Sin nueva orden |
| [B6](wokwi/evidencias/wokwi/B.txt) | 1,6250 | +0,6250 | 100 | 1,4 | 0,051269 | 0,051269 | 0° / 0 | Sin cierre |
| [C6](wokwi/evidencias/wokwi/C.txt) | 1,8750 | −5,3125 | 87 | 0,0 | 0,395573 | 0,395573 | 90° / 1 | 0,256 |
| [D6](wokwi/evidencias/wokwi/D.txt) | 2,1250 | −0,6875 | 84 | 0,0 | 0,114646 | 0,114646 | 0° / 0 | Sin cierre |

En el [contraste con Python](modelo-predictivo/contraste-wokwi.txt) coincidieron las cuatro decisiones. La diferencia máxima de riesgo fue de 0,00000043 en cinco evaluaciones, incluido A7. La temperatura leída se apartó a lo sumo 0,025 °C de la consigna y la humedad coincidió en los 25 intervalos. En A y C, el Arduino ordenó el cierre con temperatura positiva. En A7, el contador permaneció en un tono pese al segundo riesgo alto. Las capturas muestran el motor [antes](wokwi/evidencias/wokwi/ventana-abierta.jpg) y [después del cierre](wokwi/evidencias/wokwi/ventana-cerrada.jpg). C fue una falsa alerta y D una omisión frente a las temperaturas que se observaron después en Imata.

| Prueba adicional ejecutada en Wokwi | Resultado del monitor |
|---|---|
| [Variación independiente de temperatura y humedad](wokwi/evidencias/wokwi/sensores-individuales.txt) | Al pasar de 10 a 11 °C, la humedad se mantuvo en 60 %. Al subir la humedad al 70 %, la temperatura se mantuvo en 11 °C. Se registraron cinco pares de lecturas por intervalo y cero pulsos de lluvia. |
| Pulsador original de lluvia con rebote | Pese a los rebotes, la [traza de la entrada D2](wokwi/evidencias/wokwi/pulsador-D2.vcd) contiene diez pulsaciones válidas al aplicar los tiempos mínimos de apertura y cierre. El [primer intervalo del monitor](wokwi/evidencias/wokwi/pulsador-D2.txt) registra diez pulsos, equivalentes a 1,0 mm. |
| [Lluvia de los seis últimos intervalos](wokwi/evidencias/wokwi/lluvia-acumulada.txt) | En la continuación del ensayo del pulsador original, con diez pulsos en el primer intervalo y ninguno en los seis siguientes, el acumulado fue 1,0 mm en el sexto y 0,0 mm en el séptimo. |
| [Humedad desconectada a 10 °C](wokwi/evidencias/wokwi/humedad-desconectada.txt) | Faltó la humedad en cinco lecturas. El Arduino marcó el intervalo como inválido, dejó el riesgo sin calcular y mantuvo la ventana abierta y sin alarma. |
| [Humedad desconectada a 0 °C](wokwi/evidencias/wokwi/frio-sin-humedad.txt) | La primera lectura válida de temperatura bastó para ordenar el cierre por frío presente. El monitor indicó 90°, un tono y riesgo sin calcular. |

El [banco de pruebas en PC](wokwi/pruebas/README.md) ejecutó nueve ensayos funcionales y una serie adicional de [cuatro comprobaciones del contacto D2](wokwi/evidencias/banco-pc/contacto-D2.txt). En las tres reproducciones de una traza de Wokwi se contaron 2, 3, 3 y 2 pulsos por intervalo. En la cuarta prueba se registraron dos cierres válidos pese a una señal espuria y una reapertura corta. En el [contraste con Python](modelo-predictivo/contraste-banco-pc.txt) coincidieron las cuatro decisiones de los casos históricos. La diferencia máxima de riesgo fue de 0,00000049, incluido el séptimo intervalo de A. El reloj de ese banco no permite medir la latencia del Arduino.

## 4. Qué demuestra ya el histórico de Imata

El [Servicio Nacional de Meteorología e Hidrología del Perú (SENAMHI)](https://www.datosabiertos.gob.pe/dataset/variables-meteorologicas-de-las-estaciones-autom%C3%A1ticas-de-intercambio-internacional-servicio) publica las mediciones horarias. El extracto de Imata contiene **83 253 registros** entre enero de 2015 y junio de 2024, con licencia *Open Data Commons Attribution*. Se puede reproducir la evaluación con `python modelo-predictivo/evaluar.py` desde esta carpeta usando pandas, NumPy y scikit-learn.

Se entrenó con 37 904 horas de 2015–2021. Se usaron 5458 horas de 2022 para elegir el umbral que equilibraba precisión y sensibilidad según la métrica F1. Las 8581 horas de 2023 a junio de 2024 quedaron para la prueba final. Solo se evalúan decisiones con temperatura positiva, entradas disponibles y las dos horas siguientes observadas. Ninguna entrada utiliza temperaturas futuras.

| Método | Aciertos entre 710 horas positivas | Horas con falsa alerta |
|---|---:|---:|
| Avisar si la temperatura llega a 1,6 °C o menos | 519 | 645 |
| Modelo con temperatura, su cambio y humedad | 590 | 369 |
| Modelo elegido con los tres sensores | 570 | 302 |

Con los tres sensores, el modelo anticipó **570 de 710 horas positivas (80,3 %)**. De 872 avisos, **570 acertaron (65,4 %)**. Omitió 140 horas positivas. Frente al modelo sin lluvia, registró 67 falsas alertas menos y omitió 20 horas positivas más. Al contar una sola vez cada paso de temperatura positiva a 0 °C o menos, anticipó **344 de 367 cruces evaluables**. Hubo otros 34 sin datos suficientes para evaluarlos. Son resultados de una estación exterior. No indican el minuto de una helada ni demuestran protección térmica dentro de un fitotoldo.

## 5. Entregables y cumplimiento del enunciado

| Orden | Entregable previsto | Cuándo estará listo |
|---|---|---|
| 1 | `wokwi/` con `diagram.json`, `sketch.ino`, `libraries.txt`, guía y evidencias | Otra persona puede iniciar el proyecto web, reproducir los casos de la sección 3 y verificar los registros, el servo y la alarma. |
| 2 | `informe/informe.docx` | Seguir la [portada y el artículo a dos columnas del ejemplo](<../../ejemplo/FIIS UNI SEMB Ejemplo de TF 001.pdf>). Usar Times New Roman de 10 puntos en el cuerpo, 9,5 en las celdas y 9 en las leyendas en cursiva debajo de las tablas. Relacionar cada antecedente con su referencia. |
| 3 | `ppt/presentacion.pptx` | Mostrar primero dónde se cultivan las hortalizas, cómo es la cubierta de plástico y para qué se abre su ventana. Nombrar el fitotoldo en esa explicación. Explicar la anticipación observada en Imata y las órdenes registradas en el Arduino simulado y en el banco de PC. |

| Requisito de [tf.md](../../enunciado/tf.md) | Cómo se acreditará |
|---|---|
| 1–3 · Equipo, problema real y sistema embebido | Identificar a los cinco integrantes del grupo 3, sección C. Sustentar el uso de la ventana y demostrar tres magnitudes físicas distintas, visualización serial con unidades, decisión en el Uno y alarma audible. |
| 4.a–c · Carátula, resumen y abstract | Incluir universidad, curso, proyecto, integrantes y docente. Resumir en español e inglés el problema, el método y los resultados obtenidos. |
| 4.d–e · Problema, justificación, viabilidad y estado del arte | Sustentar el caso local y los recursos técnicos, logísticos, económicos y operativos. Comparar al menos cinco referencias pertinentes con imágenes citadas. Partir de Agro Rural, CEDEPAS, SENAMHI, el [estudio de heladas en los Andes peruanos](https://doi.org/10.1016/j.agrformet.2017.02.019) y la ficha del pluviómetro. |
| 4.f–g · Aportes y objetivos | Los tres aportes propuestos para Imata son el modelo local, la decisión autónoma y la demostración con episodios históricos. El objetivo general es evaluar el cierre preventivo. Los objetivos específicos son integrar tres entradas y dos salidas (hardware), reproducir el riesgo calculado en Python (software) y medir coincidencias, errores y latencia (validación). |
| 4.h–j · Materiales, alcance y limitaciones | Elaborar la lista de materiales siguiendo el ejemplo del curso y tablas comparativas de sensores y actuadores. Explicar la sustitución del contacto por el pulsador, los límites del pluviómetro con nieve o granizo y la ausencia de datos interiores o pruebas en campo. |
| 4.k–l · Desarrollo y pruebas | Incluir esquema con pines, valores, señales, alimentación, buses y frecuencia. Explicar configuraciones y bibliotecas, presentar el diagrama de flujo y el código desarrollado en Arduino IDE. Documentar procedimiento y resultados cuantitativos. Separar la prueba histórica de la prueba en Wokwi. |
| 4.m–n · Conclusiones, recomendaciones y referencias | Escribir un párrafo cuantificado por objetivo. Derivar recomendaciones de los errores observados. Usar referencias en español con formato IEEE. Numerar figuras y tablas, incluir leyenda y autoría, y citarlas en los párrafos. |
| 4.o · Anexos | Incluir el extracto del programa, los registros de ejecución y las consignas que permiten reproducir los casos. Las fotografías de reuniones quedan fuera del alcance acordado. |

**Seguimiento.** El circuito, el informe y la presentación se encuentran en las rutas de la sección 5. La [guía de la demostración](wokwi/README.md) explica cómo probar el cierre. El [resumen de entrega](README.md) reúne los resultados y sus registros.
