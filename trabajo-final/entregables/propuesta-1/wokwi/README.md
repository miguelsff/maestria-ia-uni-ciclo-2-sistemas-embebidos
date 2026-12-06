# Alerta de lluvia para secado de café

Prototipo del Grupo 3, sección C. El aviso indica al encargado del patio que debe cubrir o recoger el café pergamino. El DHT22 mide temperatura y humedad relativa del aire. Cada cierre del pulsador representa un vuelco de un Davis 6465M, equivalente a **0,2 mm**. El primer cierre válido enciende el LED y el buzzer. Al enviar `R`, el operador apaga ambas salidas y conserva el acumulado.

## Ejecutar en Wokwi

1. Abre un [proyecto Arduino Uno](https://wokwi.com/projects/new/arduino-uno). Copia `sketch.ino` y `diagram.json` en sus pestañas.
2. En **Library Manager**, agrega **DHT sensor library**. Abre la pestaña `libraries.txt` que se crea y reemplaza su contenido por el de esta carpeta.
3. En el menú de simulación selecciona **Fit** si alguna pieza queda fuera de la vista. Inicia la simulación. El monitor serial usa **115200 baudios** y presenta las tres variables cada 2,5 s.
4. Para aplicar una fila de [`escenarios.csv`](escenarios.csv), reinicia el circuito, haz clic en el DHT22 y ajusta temperatura y humedad. Espera a que aparezcan esos valores en el monitor.
5. Para aplicar los pulsos a mano, mantén presionado el pulsador azul unos 0,2 s por cierre y déjalo suelto al menos 0,1 s entre cierres. Esta pausa es una recomendación para repetir la prueba. El firmware aplica un umbral nominal de 25 ms desde el último cambio de nivel detectado por sondeo. Con el diagrama activo también puedes usar la tecla `P`.
6. Escribe `R` y presiona Enter en el monitor serial para apagar el LED y el buzzer. Comprueba que el acumulado se conserva y que el siguiente cierre vuelve a encender la alarma.

El diagrama inicia con H1. Para H2 aplica seis cierres y para H3 aplica cinco. Durante cada uno de esos dos ensayos, deja la alarma activa hasta registrar el total. Para H1 y T1 observa al menos 5 s simulados con los valores de la fila y el pulsador suelto.

En el primer intento H2, la [traza original](evidencias/h2-inicial.vcd) muestra seis cierres y el [registro serial](evidencias/serial.txt) confirma cinco conteos. Entre dos de los cierres, el contacto permaneció abierto **14,55 ms** (desde 34 346 879 226 hasta 34 361 426 904 ns en D2). Esa apertura quedó por debajo del umbral nominal de 25 ms y explica que los dos cierres se contaran como uno. La repetición con pausas de al menos 0,1 s registró los seis pulsos.

En T2, mantén el pulsador cerca de un segundo y comprueba que el circuito cuenta una sola vez. Tras soltarlo, envía `R` y comprueba que se apaga la alarma y se conservan 0,20 mm. Con el siguiente cierre válido, la alarma vuelve a activarse y el total sube a 0,40 mm.

## Datos de los escenarios

La [estación automática Satipo de SENAMHI](https://www.senamhi.gob.pe/mapas/mapa-estaciones-2/map_red_graf.php?cod=4725C4EA&estado=AUTOMATICA&tipo_esta=M&cate=EMA&cod_old=) se ubica en Satipo, Junín, a 577 m s. n. m. En la pestaña **Tabla** del periodo **2026-12** se consultaron las tres filas del 2 de diciembre de 2026. La temperatura y la humedad provienen de sus columnas horarias y la precipitación corresponde al total del intervalo de una hora. Se preservó la etiqueta horaria del portal y se descartaron celdas vacías, símbolos y valores fuera de rango. El [archivo nacional GBON/RBON inicialmente previsto](https://www.datosabiertos.gob.pe/dataset/variables-meteorologicas-de-las-estaciones-autom%C3%A1ticas-de-intercambio-internacional-servicio) contenía cinco estaciones fuera de la zona cafetalera elegida.

Los casos H1, H2 y H3 conservan los valores observados en Satipo. El número de cierres equivale a la precipitación dividida entre 0,2 mm, redondeada al entero más próximo, con los empates hacia arriba. En H3, 0,9 mm se representan con cinco cierres y 1,00 mm. La separación temporal entre cierres se fija en la prueba. T1, T2 y T3 son ensayos controlados y sus campos de estación, fecha y lluvia de origen quedan vacíos.

## Repetir la medición de latencia

Tras el ensayo T2, reinicia para comenzar T3. Aplica diez cierres separados y envía `R` después de cada uno. Al detener Wokwi se descarga `lluvia-logica.vcd`. En GTKWave o PulseView mide desde el primer flanco descendente de **Contacto** (D2 de Arduino) hasta el flanco ascendente de **LED** (D8) para cada cierre. Usa las marcas de tiempo simuladas del VCD. El canal **Buzzer** observa D9.

En los diez ensayos registrados, la latencia mínima fue 25,52 ms, la mediana 26,08 ms y la máxima 26,58 ms. Los diez cumplieron la meta electrónica de 100 ms que fijó el grupo. La traza incluye aperturas estables de unos 64,5 ms, así que la pausa recomendada para repetir la prueba y las pausas observadas pueden diferir. El tiempo desde las primeras gotas hasta el primer vuelco y el tiempo que tarda la persona en cubrir el café quedan pendientes de medición en campo.

Los [registros seriales](evidencias/serial.txt), las [diez mediciones](evidencias/latencias.csv) y las [trazas de latencia](evidencias/latencia.vcd) y [rearme](evidencias/rebote-rearme.vcd) corresponden a la ejecución del 5 de diciembre de 2026 en Wokwi. Las capturas de [reposo](evidencias/reposo.jpg) y [alarma](evidencias/alarma.jpg) muestran H1 y H2.
