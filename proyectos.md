Los tres requisitos que describiste se pueden cumplir en un solo proyecto: una cota \(\Omega(n \log n)\) por reducción, un algoritmo de una de las tres técnicas con su demostración, y una NP-dureza a un paso de un clásico del libro. Lo aleatorio y lo que va de los esquemas de aproximación en adelante no hace falta tocarlo.

La página o la animación sirve para recorrer la reducción y el algoritmo. Lo que se evalúa sigue siendo la demostración escrita a mano, en la forma del libro: modelo y reducción para la cota, correctitud y costo para la estrategia, y las dos direcciones para la NP-dureza.

## 1. La cartelera

Una línea de tiempo donde cada película es un intervalo. Es el proyecto que yo haría, porque las tres preguntas salen del mismo objeto.

**Fundamentos.** Decidir si todas las funciones caben en una sola sala es \(\Omega(n \log n)\) en el modelo de comparaciones. Cada número \(x\) de una instancia de distinción de elementos se vuelve una función que empieza y termina en \(x\): hay dos iguales si y solo si dos funciones se solapan. El libro ya usa esa reducción para el par más cercano; aquí el problema de llegada es otro, y la cota se hereda igual.

**Estrategia, goloso.** El mínimo de salas es la máxima cantidad de funciones que contienen un mismo instante. Se ordena por hora de inicio y se asigna cada función a una sala libre, o se abre una. La correctitud es un invariante del barrido: el número de salas abiertas nunca baja de la profundidad, y al terminar la iguala. El costo es \(O(n \log n)\), que cierra con la cota de arriba.

**Estrategia, dinámica.** Con un valor por película y un bono que depende de la película anterior (el género que acabas de pasar), el estado es la última película elegida, no solo el prefijo. La recurrencia mira las anteriores que ya terminaron, se demuestra por optimalidad de ese estado y sale \(O(n^2)\). El hueco respecto del ejercicio de intervalos con pesos del resumen es ese bono: sin él, el estado sobra.

**NP.** Tres patrocinadores deben recibir películas cuyos costos sumen exactamente lo mismo. Es NP-completo por reducción desde partición, que el libro deja resuelta al probar suma de subconjuntos. Si los números \(a_1,\dots,a_n\) suman \(2S\), se agrega un costo nuevo \(S\) y se pregunta si todo se reparte en tres grupos de suma \(S\). Si había partición, los dos grupos y el \(\{S\}\) sirven. Al revés, el grupo que contiene a \(S\) no puede llevar nada más, y los otros dos parten los \(a_i\). En la página se ve la barra \(S\) entrar a la instancia y salir sola en su columna.

## 2. La parábola

Es la versión más limpia de la pregunta típica de fundamentos, y se anima bien: los puntos suben a la curva y el contorno los devuelve ordenados.

**Fundamentos.** La envolvente convexa de \(n\) puntos es \(\Omega(n \log n)\). Dados números \(x_1,\dots,x_n\), se construyen los puntos \((x_i, x_i^2)\). Están sobre una parábola, así que todos están en la envolvente, y recorrerla desde el más a la izquierda los entrega ordenados por \(x\). Un algoritmo de envolvente ordena. Por tanto ninguna envolvente puede costar \(o(n \log n)\) en el modelo donde ordenar cuesta eso, que es el del capítulo 5.

**Estrategia, divide y vencerás.** Se parte el conjunto por la abscisa mediana, se resuelven las dos mitades y se mezclan por las dos tangentes externas. Hallar cada tangente es lineal en los puntos de las dos envolventes ya ordenadas. La recurrencia es \(T(n) = 2T(n/2) + O(n)\), o sea \(O(n \log n)\). La correctitud del mezclado es el invariante de que las dos cadenas son envolventes y las tangentes dejan a todos los puntos del otro lado. Coincide con la cota.

**NP.** Cada punto trae además un peso entero. ¿Se pueden partir los puntos en tres grupos cuyos pesos sumen igual? Es el mismo problema de los tres patrocinadores, con la misma reducción desde partición. La geometría no interviene en esa prueba: los pesos son datos aparte. Conviene escribirlo así, para que la reducción no parezca usar la parábola.

La página tiene dos modos. En uno se arrastran puntos y se ve el corte, las dos mitades y las tangentes. En el otro, los mismos puntos caen sobre \(y = x^2\) y el contorno se lee como el arreglo ordenado: esa vista es la demostración de la cota, no una decoración.

## 3. Tres piezas separadas

Sirve si el trabajo es de una persona y cada tema se quiere mostrar en su propia pantalla, sin forzar una historia común. Cada pieza es una respuesta de examen con una animación corta.

**Fundamentos.** Mezclar dos listas ordenadas de tamaño \(n\) cuesta \(2n-1\) comparaciones, que es la cota del capítulo 5, pero el proyecto la usa como escalón: decidir si \(n\) intervalos de la recta tienen algún solape también es \(\Omega(n \log n)\), por la reducción a distinción de elementos de la cartelera. La animación es el adversario contestando comparaciones. No repitas el torneo del segundo mayor ni la matriz ordenada: esos ya son ejercicios.

**Estrategia.** Elige una sola técnica y un problema que no esté resuelto en los resúmenes.

- Goloso: las salas de la cartelera.
- Divide y vencerás: la envolvente de la parábola.
- Dinámica: la sucesión de películas con bono según la anterior. Otra opción igual de concreta es partir una hilera de \(n\) números en dos bloques contiguos una y otra vez, pagando la suma del bloque, y guardar en el estado los dos extremos. Eso es programación dinámica sobre intervalos; el ejercicio de Knuth del capítulo 12 pide además la optimización de la franja, así que aquí basta la recurrencia cúbica bien demostrada, sin la franja.

**NP.** Un problema nuevo, con una reducción de una página desde un clásico que el libro ya cerró. La de partición hacia tres grupos de suma igual vale, y se anima con tres columnas. Otra, si prefieres grafos: cada estudiante trae una lista de tamaño 2 o 3 y hay que elegir a lo sumo \(k\) películas de modo que toda lista quede tocada. Con listas de tamaño 2 es cubrimiento de vértices disfrazado de pares; las listas de tamaño 3 salen de un vértice auxiliar por arista, y las dos direcciones se escriben con el presupuesto \(k\) sin cambiar. Es el paso inmediato después de cubrimiento de vértices, que es el clásico del capítulo 16, y no es el set cover que el capítulo 18 ya demuestra.

## Cuál entregar

La cartelera, entera. Tiene las tres preguntas sobre el mismo dato, la cota y el goloso se tocan (las dos hablan de la profundidad), y la reducción de los tres patrocinadores cabe en media página con las dos direcciones separadas.

La parábola es mejor si quien corrige pide literalmente una demostración de \(\Omega(n \log n)\) al estilo del capítulo 5: la reducción desde ordenar se ve en el dibujo. En ese caso la dinámica de la cartelera se puede añadir como la pieza de estrategia que a la parábola le falta, y con eso no dependes de un solo goloso.

En los tres proyectos la página muestra instancias, el adversario o el gadget, y un caso chico recorrido paso a paso. El PDF lleva, por cada pieza, el enunciado con su modelo, la demostración y el costo.





Sí. Con un solo problema, el festival, se puede hacer un sitio que se juega como una campaña corta: la misma cartelera en cuatro actos. Quien juega no escucha una explicación y sigue. Cada acto le pide una decisión, le muestra la entrada donde esa decisión se rompe, y solo entonces deja pasar.

El dato es uno solo. Doce películas, cada una con inicio, fin, valor, género y costo. Los cuatro actos leen ese dato y preguntan cosas distintas.

## Acto 1. ¿Cabe en una sala?

Entrenas la cota. El juego te da números y te pide convertir cada número \(x\) en una función que empieza y termina en \(x\). Hay dos números iguales si y solo si dos funciones se pisan. Si la traducción falla en una dirección, el juego arma el contraejemplo: o dos iguales que no se pisan, o dos que se pisan con todos los números distintos.

Después te ofrece un atajo: mirar pares al azar y declarar que cabe en una sala. Pasa festivales generados al azar y falla en uno fabricado, con dos funciones degeneradas escondidas. Esa pantalla es la del libro: la prueba que uno escribe primero no ve el caso que la reducción nombra. El cierre del acto es la frase que tienes que poder decir en la oral: en comparaciones, el problema es \(\Omega(n \log n)\) porque distinción de elementos se reduce a él.

## Acto 2. Cuántas salas

Entrenas el goloso. Arrastras las funciones a salas sobre la línea de tiempo. El marcador es el número de salas. La profundidad, el máximo de funciones vivas en un mismo instante, aparece como una línea horizontal: ninguna asignación puede quedar por debajo.

Luego eliges una regla entre tres: la que empieza antes, la que termina antes, la más larga. El juego busca un festival chico donde la regla abre de más, y lo pone al lado del óptimo. La que ordena por inicio y reutiliza una sala libre no tiene contraejemplo: un cursor recorre el día y, en cada instante, las salas abiertas igualan a la profundidad. Ese cursor es el invariante. Si en un paso no cuadra, el acto no cierra.

## Acto 3. La función de gala

Entrenas la dinámica. Ahora cada película suma un bono según el género de la anterior, así que no basta guardar el mejor prefijo: el estado es la última película elegida. Con seis películas llenas la tabla celda a celda. Si usas la recurrencia de intervalos sin bono, el juego responde con un festival de tres películas donde ese número no es el óptimo, y marca la celda que mintió. Al terminar, recuperas la selección siguiendo los predecesores, de la última celda hacia atrás.

## Acto 4. Tres patrocinadores

Entrenas la reducción. Los costos se parten en tres grupos de suma igual. Primero es un rompecabezas, con números chicos. Después el juego te da una instancia de partición, suma \(2S\), y te pide construir la instancia del festival: agregas la barra de costo \(S\). Comprueba las dos direcciones por separado. Si la de vuelta está mal escrita, mete un costo positivo junto a \(S\) y la suma deja de cuadrar. El acto termina cuando las dos direcciones valen en la instancia y puedes borrar los números concretos sin que el argumento se caiga.

## Cómo se cierra

Un festival final usa las mismas doce películas y no deja saltar actos: traduces un número a una función, asignas las salas con la regla que sobrevivió, llenas cuatro celdas de la tabla y colocas la barra \(S\).

Un video por acto, de tres o cuatro minutos, grabado sobre esa pantalla mientras se dice la demostración, alcanza para la exposición. El video no sustituye el PDF: ahí van el modelo, el invariante, la recurrencia y las dos direcciones, escritos a mano. La página es lo que se recorre en la oral, con el caso en que la regla falsa falla y el caso en que la reducción cierra.