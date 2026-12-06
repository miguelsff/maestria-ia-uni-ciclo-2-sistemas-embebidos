# Cómo explicar los proyectos de sistemas embebidos

Estas instrucciones se aplican a las respuestas, planes, informes, diapositivas y guías de este repositorio.

- Escribe en español, con respuestas cortas y precisas. Supón que quien lee conoce tecnología, pero puede desconocer la actividad donde se aplicará el proyecto.
- Antes de presentar la solución, cuenta una situación concreta en dos o tres frases. Explica quién hace el trabajo, cómo funciona normalmente, qué decisión le cuesta tomar y qué consecuencia tiene equivocarse. Introduce los sensores y el modelo después de que se entienda por qué esa decisión importa.
- Conserva el término técnico y preséntalo en su contexto la primera vez que aparezca. Indica a qué se refiere en este proyecto, por qué hace falta, en qué momento interviene y quién usa lo que produce. Si su origen puede confundirse, distingue entre una pieza que se instala, un dato que se obtiene al medir y un resultado que calcula el programa. Después puedes usar el nombre corto.
- Explica también las palabras propias del lugar o del oficio. Para introducir una construcción, un objeto o una práctica poco conocida, describe primero con palabras cotidianas qué vería o haría la persona y para qué sirve. Después dale su nombre. Aplica esto también a las siglas y evita explicar una palabra desconocida con otra que requiera explicación.
- Cada respuesta, informe o presentación debe entenderse por sí solo. Si el título necesita un término que aún no has explicado, usa una descripción cotidiana en el título e introduce el nombre en el primer párrafo.
- Cuando presentes una medición, indica qué se mide y qué significa el valor si puede confundirse. Por ejemplo, distingue la humedad del aire de la cantidad de agua en el suelo.
- En las simulaciones, identifica el dispositivo real, qué lo representa en pantalla y qué acción se puede observar. Si todavía no se ha elegido un modelo de dispositivo, describe el tipo previsto sin inventar una marca o referencia.

## Ejemplo aplicado a la protección de cultivos

> En Imata, algunas familias cultivan verduras dentro de una estructura cubierta con plástico que deja pasar la luz del sol y ayuda a conservar el calor. Esa estructura se llama **fitotoldo**. La familia abre una ventana para ventilar durante el día y la cierra cuando baja la temperatura para que escape menos calor.

## Ejemplo aplicado al riego

Para presentar el problema a alguien que nunca ha regado un cultivo:

> Después del riego, la tierra guarda agua que las plantas van tomando por las raíces. Quien cuida el cultivo debe decidir cuándo volver a regar. Si lo hace demasiado pronto, puede gastar agua que todavía no hacía falta. Si espera demasiado, las raíces pueden pasar un tiempo sin suficiente agua.

En lugar de «la sonda indica 22 %», escribe:

> Para saber cuánta agua queda bajo la superficie, usaríamos una **sonda de humedad del suelo**. Es un sensor físico que se conectaría al Arduino y se instalaría en la tierra al montar el sistema. La misma sonda permanecería allí. En cada medición, el Arduino leería su señal para estimar la humedad. Si las lecturas muestran que la tierra se está secando, esa información ayudaría a decidir si conviene regar.

Al explicar la demostración, añade:

> En Wokwi giramos una perilla para simular la lectura del sensor. Así podemos probar qué hace el Arduino cuando el suelo se va secando.

Antes de entregar, lee el título y el primer párrafo como alguien que nunca ha realizado esa actividad. ¿Podría explicar con sus propias palabras dónde ocurre, qué hace la persona y sobre qué objeto actúa el sistema? Si necesita conocer un término de antemano, reescribe su primera mención. Haz la misma comprobación al introducir cada componente.
