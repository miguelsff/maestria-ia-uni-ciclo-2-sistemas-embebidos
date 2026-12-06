# Cómo comprobar el aviso de frío con los datos de Imata

En Imata, una familia que cultiva bajo una cubierta de plástico debe decidir cuándo cerrar la ventana para conservar el calor. El programa aprende de los registros horarios exteriores de la estación local. Cuando la temperatura todavía es positiva, calcula el riesgo de que al menos una de las dos próximas observaciones sea de 0 °C o menos.

## Datos y evaluación

[imata.csv.gz](imata.csv.gz) es el extracto de Imata del conjunto de [variables meteorológicas de las estaciones automáticas de intercambio internacional](https://www.datosabiertos.gob.pe/dataset/variables-meteorologicas-de-las-estaciones-autom%C3%A1ticas-de-intercambio-internacional-servicio), publicado por el Servicio Nacional de Meteorología e Hidrología del Perú (SENAMHI). Incluye fecha, hora, temperatura exterior (`TEMP`, °C), humedad relativa del aire (`HR`, %) y precipitación horaria (`PP`, mm). Los huecos se conservan y no se sustituyen por ceros.

Para reproducir la evaluación, ejecuta estos dos comandos desde esta carpeta con Python 3.13.

```sh
python -m pip install numpy==2.4.2 pandas==2.3.3 scikit-learn==1.7.1
python evaluar.py
```

El programa ajusta una regresión logística con datos de 2015–2021 y elige el umbral por F1 en 2022. La prueba usa enero de 2023 a junio de 2024. Se excluyen las etiquetas que atravesarían un límite temporal entre conjuntos. Se necesitan cuatro entradas conocidas en la hora evaluada y dos observaciones futuras para calificar el pronóstico. El firmware también exige seis intervalos consecutivos válidos antes de usar el modelo.

[resultados-historicos.txt](resultados-historicos.txt) contiene la salida de una ejecución. Los 570 avisos acertados, 302 falsas alertas y 140 omisiones se cuentan **por hora evaluada**. En la cuenta independiente por episodios, 344 de los 367 cruces evaluables desde temperatura positiva a 0 °C o menos tuvieron un aviso una o dos horas antes.

## Contraste del programa del Arduino

[casos.csv](casos.csv) lista los ajustes que se introducen en los controles del circuito durante cuatro demostraciones. Al ejecutar `evaluar.py` se cotejan las 25 filas con el archivo de la estación y se calculan los riesgos históricos de referencia. A tiene un séptimo intervalo para verificar que la alarma no se repite. Estos cuatro episodios ilustran un acierto con aviso, un acierto sin aviso, una falsa alerta y una omisión. La calidad predictiva se estima con las 8581 horas de prueba.

1. Guardar el monitor serial de cada demostración en una carpeta, en archivos de texto UTF-8 llamados `A.txt`, `B.txt`, `C.txt` y `D.txt`. Incluir las cinco muestras y el resumen de cada intervalo.
2. Ejecutar `python evaluar.py --serial ../wokwi/evidencias/wokwi` para usar el monitor de Wokwi. Para usar los archivos de otra ejecución, sustituir la ruta. Para el banco de escritorio, ejecutar `python evaluar.py --serial ../wokwi/evidencias/banco-pc`.
3. Revisar que coincidan las cuatro decisiones y que la diferencia absoluta de riesgo no supere 0,001. El programa calcula las medias desde las cinco muestras, reconstruye el cambio de temperatura en dos horas y la lluvia en seis, y usa `predict_proba` del modelo ajustado con esas entradas. También compara pulsos, órdenes de cierre y total de tonos informados. Si hay una discrepancia, identifica el caso y el intervalo y termina con error.

El [contraste del banco de escritorio](contraste-banco-pc.txt) recoge las cuatro decisiones y el resultado adicional de A7. Las diferencias entre las lecturas y las consignas históricas se informan aparte. El monitor registra el ángulo ordenado al servo y el número de tonos solicitados al zumbador. El reloj artificial de la prueba en PC no mide la latencia del Uno.

El [contraste del Uno en Wokwi](contraste-wokwi.txt) registra 4/4 decisiones coincidentes. La mayor diferencia de riesgo frente a Python fue 0,00000043, inferior a la tolerancia de 0,001. El redondeo del termómetro produjo diferencias de hasta 0,025 °C frente a los datos de la estación. En las cinco decisiones calculadas (A6, A7, B6, C6 y D6), ambos modelos usaron las lecturas efectivas del circuito. C y D conservan su clasificación histórica de falsa alerta y omisión, respectivamente.

El [primer intervalo de A](../wokwi/evidencias/wokwi/A.txt) muestra cinco pares de lecturas con temperatura positiva y la ventana abierta. En un [arranque independiente a 0 °C](../wokwi/evidencias/wokwi/frio-presente.txt), la primera lectura válida de temperatura produjo una orden de cierre por frío presente. El pronóstico necesita seis intervalos consecutivos.
