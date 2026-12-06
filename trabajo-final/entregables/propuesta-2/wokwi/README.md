# Cómo probar el cierre de la ventana en Wokwi

En Imata, una familia ventila sus hortalizas abriendo una ventana de la cubierta de plástico donde crecen. Esa cubierta se llama **fitotoldo**. Cuando la temperatura exterior cae y la ventana sigue abierta, se pierde parte del calor interior. La maqueta permite observar cuándo el Arduino decide cerrarla y avisar a la familia.

En el [episodio A](evidencias/wokwi/A.txt), la ventana empezó abierta a 13,5 °C y se cerró por pronóstico cuando todavía había 1,6875 °C. En un [arranque independiente a 0 °C](evidencias/wokwi/frio-presente.txt), la primera lectura válida produjo la orden de cierre por frío presente. Se conservaron dos capturas del circuito, con la ventana [abierta](evidencias/wokwi/ventana-abierta.jpg) y [cerrada](evidencias/wokwi/ventana-cerrada.jpg). Los pasos siguientes permiten repetir el ensayo.

## Primera prueba en el navegador

1. Abre [un proyecto Arduino Uno en Wokwi](https://wokwi.com/projects/new/arduino-uno). Copia [sketch.ino](sketch.ino) y [diagram.json](diagram.json) en las pestañas del mismo nombre.
2. En **Library Manager**, pulsa **+** y agrega las cinco [bibliotecas de este proyecto](libraries.txt). También puedes agregar una y sustituir el contenido de la pestaña `libraries.txt` por el del archivo.
3. Pulsa **Iniciar simulación**. El brazo del motor representa la ventana y empieza en 0° (abierta). El monitor serial muestra las lecturas. El propio Arduino calcula el pronóstico. Para esta prueba basta el navegador.
4. Para ver actuar el sistema en menos de un intervalo, pulsa **el termómetro pequeño de tres patas, DS18B20**, y fija **0 °C** antes de los primeros 15 segundos simulados. Al recibir la primera lectura válida de frío, el brazo debe girar a 90° y el zumbador debe sonar una sola vez. Busca `CIERRE motivo=frio_presente` en el monitor. Esta prueba muestra la reacción al frío que ya llegó. Para probar la predicción, sigue el caso A.
5. Detén y reinicia para abrir la ventana. Antes de la primera lectura, comprueba que los controles tengan los valores del caso elegido.

## Demostrar una predicción con datos de Imata

El **caso A** comienza el 9 de enero de 2023 a las 15:00, según el archivo de la estación. Los controles del circuito arrancan con los valores de la primera fila. En cada mensaje `INICIO` dispones de 15 segundos simulados para ajustar el termómetro y la **humedad del aire** en el DHT22 blanco. La temperatura del DHT22 se deja como está. Mantén los valores hasta el siguiente `INICIO`.

| Intervalo de 30 s | Hora representada | Termómetro exterior (°C) | Humedad del aire (%) | Pulsos de lluvia |
|---:|---:|---:|---:|---:|
| 1 | 15:00 | 13,5 | 38 | 0 |
| 2 | 16:00 | 12,2 | 43 | 0 |
| 3 | 17:00 | 9,6 | 48 | 0 |
| 4 | 18:00 | 6,8 | 56 | 0 |
| 5 | 19:00 | 3,7 | 68 | 0 |
| 6 | 20:00 | 1,7 | 84 | 0 |
| 7 | 21:00 | 0,5 | 87 | 0 |

El monitor muestra cinco lecturas por intervalo. En los primeros cinco aparece `historial_incompleto`. En el sexto, el termómetro de Wokwi leyó **1,6875 °C** frente a la consigna histórica de 1,7 °C. Con las lecturas del circuito, el Arduino y Python estimaron un riesgo de **0,467936** de alcanzar 0 °C o menos en alguno de los dos registros siguientes. Superó el umbral de 0,302830. El Arduino ordenó girar a 90° y emitir un tono. La orden se produjo **0,260 ms** después de disponer de las cuatro entradas. En el séptimo intervalo el riesgo fue 0,636143 y el contador permaneció en un tono. Con los valores históricos exactos, el riesgo del sexto intervalo es 0,462257.

## Interpretar el registro

| Campo de `RESUMEN` | Qué representa |
|---|---|
| `T_C`, `HR_pct` | Promedios de cinco mediciones de temperatura exterior y humedad relativa del aire. Esta última indica qué tan cerca está el aire de saturarse de vapor de agua. |
| `pulsos`, `lluvia_mm` | En campo, una cubeta bascula al recoger agua y cierra un contacto. El botón azul reproduce ese contacto. Cada pulsación completa representa 0,1 mm de precipitación. |
| `validos`, `cambio2h_C`, `lluvia6h_mm` | Intervalos válidos consecutivos conservados (máximo seis), cambio de temperatura frente a dos intervalos atrás y suma de lluvia de los últimos seis, incluido el actual. |
| `riesgo`, `motivo` | Estimación de 0 a 1 y razón de la decisión. `NA` indica que ese valor no se calculó. |
| `servo_deg`, `tonos`, `latencia_ms` | Posición ordenada al motor, avisos emitidos desde el inicio y tiempo desde que las cuatro entradas están listas hasta la orden de cierre preventivo. No incluye el giro mecánico. |

En un contacto mecánico, una pulsación puede causar varios cambios eléctricos breves llamados **rebotes**. El programa habilita una nueva pulsación tras 50 ms continuos de contacto abierto y la cuenta tras al menos 10 ms de cierre. Comprueba la entrada D2 en cada cambio de nivel por interrupción y, cuando el ciclo principal está disponible, una vez por milisegundo. Una pulsación sostenida suma una sola vez.

## Repetir los demás ensayos

Para **B, C y D** usa las [cuatro secuencias completas](../plan.md#cuatro-casos-históricos-que-se-pueden-reproducir-a-mano). Reinicia entre casos. En B introduce 2, 3, 3, 2, 2 y 2 pulsos en los seis intervalos. En la [corrida B registrada](evidencias/wokwi/B.txt) se usó el pulsador azul original con rebote. El [diagrama del ensayo](evidencias/wokwi/diagrama-analizador-B.json) añade únicamente una sonda lógica a la entrada para observar los pulsos de D2. La [traza de señal](evidencias/wokwi/B-D2.vcd) confirma los seis conteos del monitor, para un total de 14 vuelcos y 1,4 mm. Las respuestas observadas al sexto intervalo fueron **A cierra, B sigue abierta, C cierra y D sigue abierta**. Frente a las temperaturas que se midieron después en la estación, C fue una falsa alerta y D una omisión.

Para practicar con el **pulsador azul original**, haz Ctrl+clic para dejarlo pulsado y un clic normal para soltarlo. Mantén cada pulsación al menos 0,1 s y deja 0,2 s entre pulsaciones. En un ensayo independiente con el pulsador original, el [monitor](evidencias/wokwi/pulsador-D2.txt) contó diez pulsos (1,0 mm) y la [traza de D2](evidencias/wokwi/pulsador-D2.vcd) confirmó los diez cierres válidos pese al rebote del contacto.

| Prueba adicional | Cómo ejecutarla | Qué comprobar |
|---|---|---|
| Lluvia y retiro del dato antiguo | Con temperatura y humedad constantes (p. ej., 10 °C y 60 %), da diez pulsaciones en el intervalo 1 y ninguna en los seis siguientes. | El primer resumen registra 10 pulsos y 1,0 mm. La suma de seis intervalos baja de 1,0 a 0,0 mm del sexto al séptimo. |
| Falla de humedad | Detén el circuito, retira temporalmente la conexión `dht:SDA` a `uno:5` del diagrama y reinicia con temperatura positiva. | Humedad y riesgo aparecen como `NA`. La ventana sigue abierta. Restablece el diagrama original al terminar. |
| Prioridad del frío | Repite la desconexión, fija 0 °C en el termómetro y observa la primera lectura. | Debe cerrar por `frio_presente`, aunque falte humedad y el modelo todavía no pueda calcular un riesgo. |

El [registro completo del ensayo de diez pulsaciones](evidencias/wokwi/lluvia-acumulada.txt) conserva seis intervalos adicionales sin lluvia. El total acumulado fue 1,0 mm en el sexto intervalo y 0,0 mm en el séptimo. La [prueba de desconexión a 10 °C](evidencias/wokwi/humedad-desconectada.txt) registró cinco lecturas sin humedad y cero intervalos válidos. La ventana se mantuvo abierta. En el [ensayo a 0 °C con la misma desconexión](evidencias/wokwi/frio-sin-humedad.txt), el Arduino ordenó cerrar a 90° y emitir un tono. Las medias y órdenes de los [episodios registrados](../plan.md#resultados-de-las-pruebas-ejecutadas) pueden consultarse junto a su cálculo independiente en Python.

Para documentar una corrida guarda las líneas del monitor desde el primer `INICIO` y conserva una vista del motor antes y después del cierre. Las [filas de los cuatro episodios](../modelo-predictivo/casos.csv) también están disponibles en CSV.

Si ya tienes acceso a **Wokwi CLI**, la [opción automática](pruebas/README.md) aplica los valores de A–D a los sensores y guarda los cuatro registros. La preparación de las 25 filas se comprobó en seco. La ejecución en Wokwi requiere el programa compilado del Uno y acceso al servicio. La prueba manual del navegador no requiere esta opción.

## Comparar los registros con el modelo de Python

Desde `propuesta-2` estos comandos reproducen el contraste con los cuatro archivos del monitor entregados. Para comprobar otra ejecución, guarda sus registros en una carpeta con los nombres `A.txt`, `B.txt`, `C.txt` y `D.txt` y sustituye la ruta del segundo comando.

```shell
python -m pip install numpy==2.4.2 pandas==2.3.3 scikit-learn==1.7.1
python modelo-predictivo/evaluar.py --serial wokwi/evidencias/wokwi
```

El programa reconstruye las entradas usando lo que leyó el circuito. El [contraste de Wokwi](../modelo-predictivo/contraste-wokwi.txt) dio cuatro decisiones coincidentes y una diferencia máxima de riesgo de 0,00000043 con Python. El termómetro virtual difirió hasta 0,025 °C de las consignas históricas. La humedad coincidió en los 25 intervalos. Para el banco de pruebas en PC, la carpeta es `wokwi/evidencias/banco-pc`. Su reloj de prueba no mide la latencia del Uno. El alcance de la maqueta termina en la orden al actuador y su representación en pantalla.
