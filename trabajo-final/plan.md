# Plan de trabajo · Alerta de lluvia para el secado de café en patio

**Propósito.** Avisar al responsable del patio cuando el pluviómetro registre lluvia para que pueda cubrir el café pergamino. La guía peruana de INACAL sobre secado sustenta la necesidad de proteger el producto del rehumedecimiento [1]. El resultado medible será el tiempo que tarda el dispositivo en avisar desde el primer pulso. El tiempo que tarda la persona en cubrir el café y la reducción de pérdidas quedan fuera de la validación.

**Alcance.** Prototipo con firmware Arduino simulado en Wokwi para el Grupo 3 de la sección C. Se entregarán un informe, el proyecto reproducible y una presentación. El plan excluye la producción de video.

## 1. Qué se entregará

Rutas previstas dentro de `trabajo-final/entregables/`.

| Entregable | Archivos | Criterio de cierre |
|---|---|---|
| Informe IEEE | `informe.docx` editable | Incluye cada sección de `enunciado/tf.md`, esquema legible, referencias y resultados medidos. |
| Proyecto Wokwi | `wokwi/sketch.ino`, `wokwi/diagram.json`, `wokwi/libraries.txt`, `wokwi/README.md` y `wokwi/escenarios.csv` | Un integrante puede copiar los archivos a un proyecto Arduino Uno, compilar el firmware en Wokwi y repetir los casos siguiendo el README. |
| Presentación | `presentacion.pptx` editable | Explica el problema, muestra el circuito y presenta resultados consistentes con el informe en Word. |

## 2. Orden de ejecución

| Etapa | Acción | Evidencia para pasar a la siguiente etapa |
|---|---|---|
| 1. Sustentar el caso | Revisar la guía INACAL [1]. Obtener el CSV y el diccionario de SENAMHI [2]. Identificar una estación próxima a una zona cafetalera con registros horarios completos de las tres variables. | Registrar estación, ubicación, periodo, unidades y procedencia. Si faltan datos útiles en la estación preferida, elegir otra y documentarlo. |
| 2. Preparar escenarios | Seleccionar horas secas y lluviosas de la misma estación. Guardar un extracto con estación, fecha, hora, temperatura (°C), humedad relativa (%) y precipitación (mm en el intervalo). Comprobar los códigos de faltantes antes de elegir filas. | `escenarios.csv` con valores de origen y columnas de prueba para pulsos esperados y alarma esperada. Separar los casos históricos de los ensayos técnicos creados por el grupo. |
| 3. Diseñar y programar | Dibujar el esquema, elegir componentes y desarrollar el firmware descrito abajo. Preparar instrucciones para ajustar el DHT22 y accionar el pulsador en Wokwi. | Compilación y ejecución en Wokwi con las tres lecturas visibles y la alarma operativa. |
| 4. Validar | Ejecutar la matriz de pruebas. Conservar los registros seriales, la traza de tiempos y capturas del circuito en reposo y con alarma. | Tabla con valores esperados, observados, diferencias y veredicto. Registrar también los fallos. |
| 5. Redactar el informe | Completar el informe IEEE con las fuentes y evidencias de las etapas anteriores. Usar el ejemplo de `trabajo-final/ejemplo/` como referencia de presentación y `tf.md` como lista de requisitos. | DOCX revisado, con figuras, tablas y referencias legibles. |
| 6. Preparar el PPT | Resumir el informe con un esquema, dos capturas comparables y una tabla breve de resultados. | PPTX revisado contra los valores finales del informe y probado en modo presentación. |

## 3. Circuito y regla de alarma

| Elemento | Función |
|---|---|
| Arduino Uno | Leer sensores, contar pulsos y activar la alarma local. |
| DHT22 | Leer temperatura y humedad relativa **del aire**. Ambas sirven para describir las condiciones del patio. |
| Pluviómetro de balancín, emulado por un pulsador | Cada vuelco cierra un contacto. En Wokwi, una pulsación representa ese cierre. Elegir un modelo comercial de referencia y tomar de su ficha la resolución en mm por pulso. |
| LED con resistencia y buzzer | Dar aviso visible y audible. El LED permite medir cuándo se activó la alarma. |
| Monitor serial | Mostrar temperatura, humedad relativa, precipitación acumulada desde el inicio del ensayo y estado de alarma. |

**Regla propuesta.** Al primer cierre válido del contacto, activar LED y buzzer. Contar una sola vez cada cierre aunque el contacto rebote. Mantener el aviso hasta que el operador lo reconozca enviando `R` por el monitor serial. Conservar el acumulado y permitir que el siguiente pulso válido active un nuevo aviso. Una humedad alta por sí sola no dispara la alarma. Atender el contacto sin esperar al siguiente muestreo del DHT22.

**Cómo entran los datos reales.** Cada fila histórica es un ensayo independiente. Reiniciar el circuito, fijar la temperatura y la humedad del DHT22 y aplicar los pulsos equivalentes a la precipitación de esa hora. Si la resolución del modelo es (r) mm/pulso, reproducir el entero más cercano a (P/r) y registrar la diferencia entre la precipitación histórica y la representada. Elegir para la demostración al menos una hora con lluvia claramente representable. Un valor positivo inferior a medio pulso puede quedar sin aviso. Documentarlo como límite de resolución.

El Arduino siempre lee sus entradas. El CSV sirve para preparar ensayos reproducibles. SENAMHI proporciona acumulados horarios y se desconoce en qué instante ocurrió cada vuelco. Por ello, la secuencia de pulsos dentro de la simulación es una decisión de prueba.

### Criterios de simplicidad del código

- Concentrar el firmware en `sketch.ino`. Declarar los pines y los parámetros conocidos como constantes. Extraer funciones cuando aclaren una operación o eliminen lógica repetida.
- Usar `setup()` para inicializar el circuito y `loop()` para atender el pulsador, el comando `R` y el muestreo periódico del DHT22. Usar `millis()` para gestionar el antirrebote y el muestreo sin bloquear la alarma.
- Aplicar los escenarios del CSV desde Wokwi según el README. El firmware solo necesita leer los sensores, contar pulsos, mostrar valores y gestionar el aviso.
- Antes de cerrar la validación, revisar todo el sketch y retirar código sin uso, lógica duplicada y dependencias innecesarias. Repetir las pruebas de conteo, rearme y latencia después de simplificarlo.

## 4. Pruebas y criterios propuestos

Las metas siguientes son de diseño. Completar los resultados únicamente después de ejecutar el circuito.

| Prueba | Procedimiento | Criterio |
|---|---|---|
| Lectura de variables | Aplicar dos pares distintos de temperatura y humedad y una cantidad conocida de pulsos. | Registrar las tres variables con sus unidades. Temperatura y humedad coinciden con los ajustes a la precisión mostrada. |
| Seco y húmedo sin lluvia | Ejecutar una hora seca real y un caso controlado de humedad alta sin pulsos. | Cero activaciones en ambos casos. |
| Lluvia registrada | Reproducir dos horas lluviosas con distintos acumulados. | Aviso al primer pulso. Conteo igual al aplicado. Informar error absoluto en mm frente al registro de SENAMHI. |
| Rebote y rearme | Pulsar una vez con rebote habilitado, mantener el contacto, soltar, reconocer con `R` y volver a pulsar. | Un conteo por pulsación, dos avisos distinguibles y conservación del acumulado. |
| Tiempo de respuesta | Conectar el analizador lógico de Wokwi al contacto y al LED. Medir desde el primer flanco de cierre hasta la activación del LED en 10 ensayos. | Meta propuesta de latencia máxima ≤ 100 ms de tiempo simulado. Reportar máximo y cantidad de ensayos que cumplen. |

La latencia comienza cuando el pluviómetro entrega señal. Queda fuera el tiempo que tarda en llenarse el balancín desde las primeras gotas. Tampoco se mide humedad interna del grano.

## 5. Contenido del informe y de la presentación

**Informe IEEE**

1. Carátula con los integrantes indicados en `tf.md`, resumen en español y abstract en inglés.
2. Situación problemática, contexto documentado del secado en patio, justificación y viabilidad técnica, operativa y económica. Estado del arte con al menos cinco referencias pertinentes e imágenes relacionadas con ellas.
3. Tres aportes propuestos que deberán sustentarse frente a los antecedentes. Evaluar el aviso local con confirmación del operador, la reproducción de episodios peruanos y la medición reproducible de latencia. Explicar su aporte en este contexto sin atribuirles novedad mundial.
4. Objetivo general y tres objetivos específicos verificables. Hardware para adquirir las tres variables, software para detectar el pulso y activar el aviso, y validación para cuantificar conteo, falsas activaciones y latencia.
5. Lista de materiales, tablas comparativas de sensores y actuadores, alcance y limitaciones. Incluir el pluviómetro físico de referencia y distinguirlo del pulsador usado en la simulación.
6. Desarrollo de hardware y software. Incluir esquema con alimentación, pines, señales, resistencias y frecuencia de la placa. Documentar interfaces, bibliotecas, diagrama de flujo y código Arduino.
7. Procedimientos, resultados cuantificables, una conclusión por objetivo con evidencia y recomendaciones. Numerar figuras y tablas, indicar autoría o fuente y citarlas en el texto.
8. Reconocimientos por uso de IA antes de las referencias IEEE. En anexos incluir las consultas utilizadas con servicio, fecha y prompt, junto con las capturas y registros del desarrollo.

**PPT propuesto de siete diapositivas**

1. Título, integrantes y objetivo.
2. Qué ocurre cuando la lluvia alcanza el café y qué decisión toma el responsable.
3. Estación SENAMHI y dos registros reales, uno seco y uno lluvioso.
4. Circuito Wokwi con las tres variables y las salidas identificadas.
5. Cuándo se dispara y cómo se reconoce la alarma, con capturas antes y después.
6. Resultados medidos de conteo, falsas activaciones y latencia máxima.
7. Conclusiones por objetivo, límites de la simulación y fuentes principales.

## Fuentes iniciales

1. [INACAL, guía de implementación de la NTP 209.312:2020, apartado de secado de café](https://hub.unido.org/sites/default/files/publications/GQSP%20PER%C3%9A%20-%20Gu%C3%ADa%20110%20-%20NTP%20209.312.2020%20CAF%C3%89.%20Buenas%20pr%C3%A1cticas%20agr%C3%ADcolas%20para%20prevenir%20la%20formaci%C3%B3n%20de%20mohos.pdf#page=30).
2. [SENAMHI, variables meteorológicas de las estaciones automáticas de intercambio internacional](https://www.datosabiertos.gob.pe/dataset/variables-meteorologicas-de-las-estaciones-autom%C3%A1ticas-de-intercambio-internacional-servicio). [Registro alternativo en ALICIA, con enlace al CSV institucional](https://alicia.concytec.gob.pe/vufind/Record/SEAM_28032c740124bd04c8f2a7b4e5f205f0/Details).
3. Documentación de Wokwi para el [DHT22](https://docs.wokwi.com/parts/wokwi-dht22), el [contacto con rebote](https://docs.wokwi.com/parts/wokwi-pushbutton) y el [analizador lógico](https://docs.wokwi.com/parts/wokwi-logic-analyzer).
