# Cómo repetir la prueba del programa en una PC

Desde esta carpeta, ejecutar `python probar_sketch.py`. Requiere Python 3 y un compilador de C++ (GCC, Clang o Visual C++ Build Tools). Para conservar los registros en otra carpeta, usar `python probar_sketch.py --guardar resultados`.

La prueba compila el mismo [programa del Arduino](../sketch.ino). Un programa de prueba proporciona la temperatura y la humedad de cada fila de [casos.csv](../../modelo-predictivo/casos.csv). Entrega las medidas tal como figuran en el archivo, sin redondearlas a la resolución del termómetro. Por cada pulsación cambia diez veces la señal de entrada para incluir el rebote al presionar y al soltar. Comprueba cuántas veces el programa solicita un tono de 500 ms y qué ángulo ordena.

| Ensayo | Resultado que comprueba |
|---|---|
| A, B, C y D | Cinco lecturas por intervalo. Sin pronóstico antes del sexto. Cierre y tono en A y C. En A, el séptimo intervalo no repite el aviso. |
| Lluvia | Diez pulsos con rebote suman 1,0 mm. Al pasar del sexto al séptimo intervalo la suma baja a 0,0 mm. |
| Recuperación | Después de una humedad ausente se requieren seis intervalos válidos consecutivos para emitir otro pronóstico. |
| Termómetro ausente | La indicación de desconexión del sensor (−127 °C) deja el intervalo inválido. |
| Cero con humedad y cero sin humedad | Una lectura de 0 °C ordena el cierre y un único tono en la primera muestra, incluso sin lectura de humedad. |

Además de los nueve ensayos funcionales, [probar_contacto.py](probar_contacto.py) realiza cuatro comprobaciones específicas de D2. Las tres primeras reproducen [una señal de Wokwi con rebote](contacto-b-original.vcd) bajo distintas condiciones de atención de las interrupciones. Las tres recuperaron los conteos 2, 3, 3 y 2. La cuarta introduce un cierre espurio de 2 ms y una reapertura insuficiente de 20 ms, además de dos cierres válidos. El [registro del banco](../evidencias/banco-pc/contacto-D2.txt) confirma que se contaron solo los dos válidos. El firmware exige 50 ms de apertura y 10 ms de cierre estable.

Los [registros guardados](../evidencias/banco-pc/) son salidas de esta prueba de software. El reloj avanza un milisegundo por paso y no atribuye tiempo al cálculo ni a las operaciones de entrada y salida. Por eso `latencia_ms=0.000` **no sirve para medir la latencia del Uno**. Las [mediciones del mismo proyecto ejecutado en el simulador](../../modelo-predictivo/contraste-wokwi.txt) se conservan con los [registros de Wokwi](../evidencias/wokwi/) en una carpeta distinta.

## Regresión del contador de lluvia

Durante una corrida en Wokwi se grabó la [señal del pulsador original en D2](contacto-b-original.vcd). Los cuatro intervalos de 30 s contienen respectivamente 2, 3, 3 y 2 cierres. Tras los rebotes, cada cierre se mantuvo entre 298 y 331 ms. En esa corrida, la versión anterior contabilizó 0, 3, 2 y 2.

El programa actual habilita un vuelco cuando el contacto permanece abierto al menos 50 ms. Lo cuenta una sola vez cuando el contacto permanece cerrado al menos 10 ms. La interrupción de D2 comprueba la duración del nivel anterior en cada cambio. El bucle también revisa el nivel cada milisegundo mientras está disponible. Dos observaciones seguidas del mismo nivel conservan su instante inicial.

`python probar_sketch.py` reproduce la grabación en el banco de PC. Los [resultados](../evidencias/banco-pc/contacto-D2.txt) dan 2, 3, 3 y 2 pulsos en cada una de estas condiciones.

| Entrega de interrupciones al programa | Disponibilidad del bucle principal |
|---|---|
| Por cada cambio de la grabación | Una revisión por milisegundo |
| Una notificación por ventana de 16 µs con cambios | Una revisión por milisegundo |
| Una notificación por ventana de 64 µs con cambios | Sin revisiones entre 1,9 y 3,5 s. Los dos primeros cierres transcurren dentro de la pausa. |

Las ventanas de 16 y 64 µs son condiciones impuestas en la PC para comprobar qué ocurre si se agrupan varios cambios. Un ensayo adicional verifica que arrancar con el contacto cerrado, un impulso de 2 ms y una reapertura de solo 20 ms no agreguen vuelcos. Las comprobaciones de PC conservan el firmware y sustituyen el reloj y las entradas físicas.

## Repetir A–D automáticamente en Wokwi

Esta alternativa mueve los controles virtuales de los sensores con las 25 filas de [casos.csv](../../modelo-predictivo/casos.csv). Desde esta carpeta puedes inspeccionar las instrucciones sin instalar paquetes ni usar una cuenta. El comando solo genera cuatro archivos YAML.

```sh
python escenarios_wokwi.py corrida
```

Para **ejecutarlos en Wokwi**, instala [Wokwi CLI](https://docs.wokwi.com/wokwi-ci/cli-installation), configura el token `WOKWI_CLI_TOKEN` en tu entorno y proporciona el archivo HEX compilado de este sketch para **Arduino Uno**. Usa una carpeta de salida dedicada y conserva el HEX de origen fuera de ella.

```sh
python escenarios_wokwi.py corrida --hex ruta/al/sketch.ino.hex
python ../../modelo-predictivo/evaluar.py --serial corrida
```

Cada caso arranca con su propio circuito. El escenario espera el anuncio de cada intervalo, ajusta temperatura y humedad y, cuando corresponde, presiona el botón de lluvia 150 ms y lo deja suelto 250 ms. La CLI guarda los cuatro registros seriales en `corrida/A.txt` a `corrida/D.txt`. El segundo comando aplica el [contraste con el modelo](../../modelo-predictivo/README.md). Para las capturas de la ventana y el sonido sigue la [guía del navegador](../README.md). La sintaxis se basa en los [escenarios de automatización](https://docs.wokwi.com/wokwi-ci/automation-scenarios) y las [opciones de la CLI](https://docs.wokwi.com/wokwi-ci/cli-usage).
