## Línea A: ¿cuándo va a quedar libre una frecuencia?

### De qué se trata

Imaginen que estamos escuchando una frecuencia durante todo el día y anotando, momento a momento, qué tan fuerte llega la señal. A veces hay alguien transmitiendo y a veces el canal está vacío. Esos ratos vacíos se llaman espacios en blanco: huecos en los que, en principio, otra persona podría transmitir sin molestar a nadie.

El problema es que saber que el canal está libre *ahora* no alcanza. Si alguien quiere usarlo, necesita anticipar si va a seguir libre dentro de un rato. Esta línea del proyecto intenta exactamente eso: mirar cómo se comportó la potencia en los últimos instantes y predecir si el siguiente momento va a estar libre o ocupado.

### Con qué datos lo haríamos

Usaríamos mediciones reales, no simuladas. La primera opción es el conjunto LOG-a-TEC, que registra tráfico en la banda de 868 megahercios. La alternativa es AERPAW Packapalooza 2025, que trae mediciones reales de potencia tomadas en un festival.

### Cómo lo haríamos, en palabras sencillas

Primero convertimos esas mediciones de potencia en una etiqueta simple: libre o ocupado. Para eso comparamos cada lectura con un umbral de energía que se ajusta a las condiciones del momento. Si la potencia supera el umbral, marcamos ocupado; si no, marcamos libre. Así armamos la columna que el modelo tiene que aprender a predecir.

Después le mostramos al modelo una ventana del pasado. Cada ejemplo de entrenamiento no es una sola medición, sino las últimas N potencias seguidas. La pregunta que le hacemos es: dado lo que acaba de pasar, ¿el siguiente instante está libre o ocupado?

El orden del tiempo importa mucho, así que no barajamos los datos. Tomamos el día en orden: el primer 70% de las horas sirve para entrenar, el 15% siguiente para ajustar los parámetros del modelo, y el último 15% se reserva intacto para la prueba final. Si mezcláramos las horas al azar, el modelo vería mediciones casi idénticas a las del examen durante el entrenamiento, porque dos lecturas de radio seguidas se parecen mucho. Los números saldrían inflados y no estaríamos midiendo si de verdad sabe predecir el futuro.

### Qué modelos comparamos

Los tres responden la misma pregunta —dado lo que acaba de pasar, ¿el siguiente instante está libre o ocupado?— pero no la miran igual. Van de lo más simple a lo más elaborado, para ver en qué momento deja de hacer falta complicarse.

1. **Detector de energía con umbral fijo.** No aprende nada. Se elige un número de potencia y, en cada instante, se compara la lectura de ese momento con ese número: si lo pasa, ocupado; si no, libre. No usa la ventana de potencias pasadas ni intenta adivinar el futuro: solo dice cómo está el canal ahora. Lo usamos como piso. Si el Bosque Aleatorio o la LSTM no le ganan en la prueba, el aprendizaje automático no está aportando nada útil en estos datos.
2. **Bosque Aleatorio.** Aquí sí hay entrenamiento. Cada ejemplo es una fila de una tabla: las últimas N potencias, una al lado de la otra, y la etiqueta de lo que pasó justo después (libre o ocupado). El modelo arma muchos árboles de decisión que votan entre sí. El objetivo es ver si, con ese recuento del pasado reciente tratado como columnas, un modelo clásico ya encuentra patrones del tipo “cuando las últimas lecturas venían bajando, lo que sigue suele estar libre”. No le importa el orden como una historia: le importa qué valores aparecen en la ventana.
3. **Red LSTM.** También se entrena con las últimas N potencias y también predice el instante siguiente, pero se las damos en orden, una detrás de otra, como una secuencia. La red va guardando una memoria corta de cómo venía evolucionando la señal, no solo de qué números había. El objetivo es ver si esa memoria ayuda a anticipar rachas: por ejemplo, un canal que se ocupa a ratos cortos y luego se suelta, algo que en una tabla plana se aplana. Si le gana al Bosque Aleatorio, el orden del tiempo estaba aportando información que la tabla no aprovechaba.

### Cómo sabríamos si funcionó

No nos quedamos con un solo número. Medimos precisión y F1-Score, y también dos medidas que en radio importan mucho: la probabilidad de detección (qué tan seguido acertamos cuando el canal sí está ocupado) y la probabilidad de falsa alarma (qué tan seguido decimos ocupado cuando en realidad estaba libre). Con esas cuatro cifras, graficadas, se puede ver cuál de los tres modelos anticipa mejor los huecos libres que todavía no han ocurrido.

---

## Línea B: ¿qué tipo de interferencia es esta?

### De qué se trata

La línea anterior pregunta si un canal está libre o no. Esta pregunta es otra: cuando hay una señal que no debería estar ahí, ¿de qué clase de interferencia se trata?

No todas las interferencias se ven igual. Un tono fijo, un barrido que recorre frecuencias, un pulso corto y un ruido blanco dejan huellas distintas. Saber cuál es ayuda a entender qué está molestando la comunicación y, en un sistema real, a decidir cómo responder. Aquí el modelo no predice el futuro: clasifica una muestra que ya tenemos en una de cinco categorías: sin interferencia, tono puro, barrido (chirp), pulso o ruido blanco.

### Con qué datos lo haríamos

También con datos reales de laboratorio. La opción principal es el conjunto de Fraunhofer para señales de navegación por satélite (GNSS), en concreto el subconjunto FIOT. La alternativa es una muestra del conjunto Indoor Jamming Scenarios, que registra escenarios de interferencia en interiores.

### Cómo lo haríamos, en palabras sencillas

Partimos de las muestras ya etiquetadas: cada grabación viene con el nombre de la interferencia que le pusieron en el laboratorio. A partir de ahí probamos dos maneras distintas de mirar la misma señal, para ver cuál le resulta más fácil al modelo.

La primera manera resume cada muestra en unos pocos números. Calculamos, por código, la media, la varianza, el valor máximo y la curtosis de la potencia. Es decir: qué tan fuerte es en promedio, qué tanto varía, cuál fue el pico y qué tan “puntiaguda” es la distribución. Esos cuatro números, junto con la etiqueta, van a una tabla en CSV. Es una descripción corta y barata de calcular.

La segunda manera no resume: dibuja la señal. Con la transformada de Fourier de tiempo corto convertimos cada muestra en un espectrograma, que es una imagen donde un eje es el tiempo, el otro es la frecuencia y el color indica la potencia. Cada imagen queda en 128 por 128 píxeles. Un tono puro, un barrido y un pulso se ven distintos en esa imagen, y eso es lo que queremos que la red aprenda a reconocer.

Antes de entrenar apartamos un 20% de los archivos y no los tocamos hasta el final. Esos son el examen. El resto se usa para que los modelos aprendan.

### Qué modelos comparamos

Los dos clasifican la misma muestra en una de las cinco clases. Cambian la forma de mostrarle la señal y, con eso, qué tipo de pista puede usar cada uno.

1. **Bosque Aleatorio sobre la tabla.** Cada grabación entra como una fila de cuatro números: media, varianza, máximo y curtosis de la potencia, más la etiqueta que ya traía el laboratorio. Igual que en la otra línea, muchos árboles votan y el bosque dice la clase. El objetivo es ver si ese resumen corto ya separa las interferencias. Un tono fijo y un ruido blanco, por ejemplo, no tienen la misma varianza ni el mismo pico, y eso puede bastar. Si con cuatro números el bosque acierta bien y rápido, no hace falta convertir cada muestra en una imagen.
2. **Red convolucional pequeña sobre el espectrograma.** La misma grabación entra ahora como una imagen de 128 por 128. La red tiene tres capas que van recorriendo la imagen buscando formas: una raya horizontal (un tono que se queda en una frecuencia), una diagonal (un barrido que se mueve) o una mancha corta (un pulso). Al final dice una de las cinco clases. El objetivo es ver si esas formas, que los cuatro números aplastan, permiten distinguir interferencias que en la tabla se parecen. La dejamos chica a propósito: queremos saber si una red modesta, que quepa en una computadora normal, ya ve lo que el resumen numérico no ve.

Los dos modelos ven las mismas grabaciones y las mismas clases. Lo que cambia es la pista que les damos y, por lo tanto, el tipo de error que esperamos que cometa cada uno.

### Cómo sabríamos si funcionó

Una exactitud global puede esconder que el modelo acierta siempre la clase fácil y falla en las difíciles. Por eso armamos la matriz de confusión completa: una tabla que dice, clase por clase, con cuál otra se confunde. Por ejemplo, si el pulso se parece tanto al ruido blanco que el modelo los mezcla. Además calculamos el F1-Score macro, que promedia el rendimiento de las cinco clases por igual, sin dejar que la clase más numerosa domine el resultado.

Y como esto tendría que correr en una computadora común, también medimos cuántos milisegundos tarda cada modelo en clasificar una muestra. No basta con que acierte: queremos ver si la red de imágenes, que suele ver mejor las formas raras, sigue siendo práctica, o si la tabla con el Bosque Aleatorio llega casi igual de lejos y mucho más rápido.
