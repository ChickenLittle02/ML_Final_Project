# Plan de trabajo: propuesta de detección de anomalías y ataques en el espectro

Este plan reparte el trabajo para convertir `Detección_de_anomalías_y_ataques_en_el_espectro_con_aprendizaje.md` en un informe de propuesta completo. El informe tiene que responder al tema 3 (vigilancia espectral no supervisada, resiliente a bajo SNR, sin conocer de antemano el ataque) y a los comentarios de revisión que sí aplican a esta propuesta.

Cada integrante escribe **un solo archivo** en la carpeta `docs/`. Cada archivo desarrolla **un solo modelo**. Esos seis archivos, juntos, son el informe.

| Integrante | Archivo | Modelo | Investigación que acompaña al modelo |
| --- | --- | --- | --- |
| Rubén | `docs/ruben.md` | 1. Detector de energía con umbral adaptativo | Elegir y explorar el dataset. Primera mitad operativa de MARSS: cómo llegan los datos al modelo, supresión previa de ruido/fondo (en coordinación con el pipeline de Daniela) y doble validación en GNU Radio y SDR over-the-air (OTA) |
| Samy | `docs/samy.md` | 2. Réplica de MARSS: núcleo algorítmico | Las 2 etapas (CNN + pérdida Soft-HGR o simplificación documentada + detector de una clase), la decisión sobre niveles de interferencia y la diferenciación frente al CAE de Daniela y al VAE de Diego (modelo 6). El bloque de datos y validación operativa de MARSS lo cubre Rubén |
| Kendry | `docs/kendry.md` | 3. Isolation Forest | Cómo la propuesta responde al problema, por qué hace falta aprendizaje no supervisado, y catálogo de ataques |
| Fabián | `docs/fabian.md` | 4. PCA por error de reconstrucción | Protocolo experimental: repeticiones, hiperparámetros y umbral |
| Daniela | `docs/daniela.md` | 5. Autoencoder convolucional (CAE) | Representación de los datos: pipeline único, catálogo de features tabulares, regla de normalización ajustada solo en Train \(H_0\) sin normalizar por ventana individual, y espectrograma \(64 \times 64\) |
| Diego | `docs/diego.md` | 6. Autoencoder variacional (VAE) | Validación estadística y criterio para elegir el modelo |

## Modelos cerrados de la comparación

**Decisión de este informe.** La comparación usa exactamente estos seis modelos. Ningún archivo deja un modelo como opción abierta, ni cambia el modelo 6 por SAIFE, por un autoencoder adversarial o por un “modelo generativo” sin nombre.

| N.º | Modelo | Dueño | Archivo |
| --- | --- | --- | --- |
| 1 | Detector de energía con umbral adaptativo | Rubén | `docs/ruben.md` |
| 2 | Réplica de MARSS | Samy | `docs/samy.md` |
| 3 | Isolation Forest | Kendry | `docs/kendry.md` |
| 4 | PCA por error de reconstrucción | Fabián | `docs/fabian.md` |
| 5 | Autoencoder convolucional (CAE) | Daniela | `docs/daniela.md` |
| 6 | Autoencoder variacional (VAE) | Diego | `docs/diego.md` |

El modelo 6 es el VAE que eligió Diego. SAIFE y el autoencoder adversarial quedan fuera de la comparación. Pueden citarse como antecedente o para justificar el descarte; no entran como modelo, no consumen una entrada propia y no aparecen en la tabla de hiperparámetros ni en la regla de decisión. Toda mención al modelo de Diego nombra el modelo 6 y el VAE.

## Qué deficiencia cubre cada parte del informe

La propuesta actual deja estos huecos. Cada tarea de abajo existe para cerrar uno.

1. **Los datos no están elegidos ni explorados.** El documento nombra GNU Radio, RadioML, Electrosense y capturas con SDR, y no dice con cuál se trabaja ni cómo se ve. Sin eso no hay modelado ni experimento creíble. Lo cierra Rubén. En el mismo archivo queda la primera mitad operativa de MARSS: el camino de los datos hasta el modelo, la supresión previa de ruido y fondo, y la doble validación en GNU Radio y SDR over-the-air.
2. **El método del tema no está modelado.** MARSS se cita como marco y queda como alternativa opcional del quinto modelo, sin entradas, sin las dos etapas y sin forma de validarlo. El núcleo algorítmico lo cierra Samy: CNN, pérdida Soft-HGR o simplificación documentada, detector de una clase, niveles de interferencia y diferencia frente al CAE de Daniela y al VAE de Diego (modelo 6). El bloque de datos y validación operativa lo cierra Rubén. La réplica entra a la comparación con el mismo protocolo que los demás.
3. **La propuesta no vuelve al problema ni justifica el no supervisado.** Describe vigilancia espectral, bajo SNR y ataques desconocidos, pero no cierra cómo esta comparación responde eso, ni qué anomalías entran de verdad al test, ni por qué aquí hay que aprender solo lo normal en vez de clasificar ataques conocidos. Lo cierra Kendry.
4. **La modelación se queda corta.** En los modelos clásicos el documento habla de unos pocos estadísticos (media, varianza, entropía, curtosis) y en los profundos de “la imagen completa”, sin decir qué se extrae ni por qué. Lo cierra Daniela.
5. **La experimentación está solo esbozada.** Hay una lista de pasos y la frase “al menos 5 semillas”, sin número cerrado de repeticiones, sin rejilla de hiperparámetros, sin presupuesto de búsqueda y sin el procedimiento del umbral. Lo cierra Fabián.
6. **La decisión del modelo no tiene estadística.** El documento advierte que una sola corrida no alcanza, y no fija la prueba, los intervalos ni la regla para declarar un ganador antes de ver resultados. Lo cierra Diego. El modelo 6 queda cerrado como VAE; SAIFE queda fuera, con el párrafo de justificación de ese archivo.
7. **Hacen falta modelos distintos, especificados.** La revisión pidió una comparación amplia (en el curso pasado el mínimo que se recordaba era cinco) y modelos de verdad, no una regla con otro nombre. El informe compara los seis modelos de la tabla «Modelos cerrados de la comparación»: detector de energía, réplica de MARSS, Isolation Forest, PCA, CAE y VAE. El modelo 6 es el VAE.

## Reglas para que los seis archivos encajen

- El entrenamiento usa solo ventanas normales. Los ataques de desarrollo, tono y banda ancha, solo se miran en la semilla 0 para elegir hiperparámetros. Los ataques no vistos aparecen solo en el test.
- El umbral de cada modelo se fija en validación para la misma tasa de falsas alarmas. Nadie ajusta el umbral mirando los ataques.
- Cada modelo llega a la comparación en una versión fuerte, no con una configuración al azar. La búsqueda sigue el procedimiento de «Cómo se elige la configuración de cada modelo».
- Todos escriben la entrada de su modelo a partir de la representación que cierre Daniela y del dataset que cierre Rubén.
- Todos validan con el protocolo que cierre Fabián y reportan el resultado con el análisis que cierre Diego.
- El modelo 6 es el VAE de Diego. Nadie lo nombra SAIFE, autoencoder adversarial ni “modelo generativo” sin decir que es el VAE.
- El texto de cada modelo se escribe para alguien que no ha visto el algoritmo: primero la idea, después la entrada, después qué calcula y al final cómo se sabe si sirvió.
- Cada definición y cada resultado lleva la referencia de donde salió. Si no se puede señalar el origen, no entra al informe.
- Toda decisión del proyecto tiene un sustento válido: un paper, u un criterio de decisión escrito. Si no hay paper, hay que decir qué criterio llevó a elegirla, por qué esa opción y por qué se dejaron las otras. Una etiqueta «decisión de este informe» sin ese criterio no basta. Si una decisión ya tomada no tiene paper ni criterio, no se deja en blanco: se busca el paper, o se escribe el criterio, hasta que la decisión quede sustentada.

## Referencias de lo que se define y de lo que se obtiene

Un cabo suelto es una cifra, una definición o un resultado que el lector no puede rastrear. Cada archivo cierra los suyos. Hay tres orígenes válidos, y hay que decir cuál es:

1. **Fuente externa.** Artículo, tesis, libro o ficha del dataset, con autor, año y enlace o identificador, en la frase que usa el dato.
2. **Otra parte de este informe.** El archivo y la sección: las particiones de Rubén, el catálogo de Kendry, el protocolo de Fabián, el vector de Daniela.
3. **El experimento propio**, cuando la corrida ya exista: modelo, semilla, partición y métrica, tal como quedaron definidos. Hasta que esa corrida no exista, no se escribe el número. Se escribe qué resultado se va a leer y de qué corrida.

Lo que el equipo fija (por ejemplo *k* = 5, falsas alarmas al 1 % o los pesos de la decisión) se marca como **decisión de este informe**. Esa marca sola no cierra la decisión. Hay que escribir el criterio que llevó a tomarla, por qué se eligió esa opción y por qué se descartaron las otras que estaban sobre la mesa. Si un paper respalda el criterio, se cita. Si el paper no fija el número, el criterio del equipo queda escrito igual. No se presenta como si lo hubiera publicado otro trabajo.

**Criterio válido.** Un criterio de decisión es válido cuando un lector puede repetir el razonamiento: qué se quería proteger o medir, qué opciones había, y qué costo o qué riesgo hacía preferible la opción elegida. «Porque sí», «porque es habitual» o «porque el equipo lo decidió» no alcanzan. Si falta el paper o el criterio, se busca hasta encontrarlo. Una decisión ya tomada no se borra por no tener todavía ese sustento: se completa. Al final se revisa que cada decisión de los seis archivos y de este plan cumpla esta regla.

Al final de cada archivo va la bibliografía de lo citado ahí: autor, año, título y enlace o identificador. En el informe unido, toda cita aparece en esa lista y toda entrada de la lista se usa al menos una vez. Una hipótesis de este proyecto se etiqueta como hipótesis. Un número tomado de un paper lleva el paper en esa misma frase.

**Información nueva.** Al escribir va a hacer falta información que hoy no está en la propuesta ni en `state_of_art.md`: un detalle del método, un dato del conjunto, una fórmula, una métrica o un resultado publicado. Esa información entra con bibliografía. No se agrega de memoria ni desde una página sin ficha. Remitir a otra sección de este informe no sustituye la cita cuando el dato nació fuera del equipo. Si una decisión del equipo se apoya en un criterio publicado, ese criterio también se cita.

El dataset de este informe quedó cerrado en `docs/ruben.md`. La receta de esta etapa es el generador `1.2`, con las decisiones de la sección 10.8 de ese archivo. El banco que está en disco sigue siendo el `1.1`. Se regenera al final, cuando el resto de la propuesta ya esté unificado. El canal es la simulación en GNU Radio / Python del canal Wi-Fi cubano, Canal 6 a \(2437\text{ MHz}\), \(B = 20\text{ MHz}\), \(f_s = 20\text{ MS/s}\), piso de partida \(-98\text{ dBm}\) (\(-101\text{ dBm}\) térmicos más \(3\text{ dB}\) de figura de ruido) con variación \(\pm 1\text{ dB}\) entre capturas y \(\pm 0{,}5\text{ dB}\) dentro de una captura, marco regulatorio cubano MINCOM Res. 70/2021, 98/2019, 95/2019, 67/2021 y 79/2022, ventanas sin solape de \(65.536\) muestras (\(3{,}2768\text{ ms}\)), espectrograma \(64 \times 64\) en memoria: STFT de 256, Hann, sin solape, suma de 4 franjas, máximo de 4 tiempos, y piso estimado en esa misma rejilla. \(H_0\) es tráfico legal más ruido, o silencio: \(20\%\) silencio, \(70\%\) Wi-Fi y \(10\%\) Wi-Fi con corto alcance o control legal de drones. Cada semilla tiene \(14.300\) ventanas: \(6.000\) Train / \(2.000\) Val / \(6.000\) Test (\(3.060\) normales + \(2.940\) con ataque) y \(300\) de `dev_ataques`. Hay 11 semillas: la 0 elige hiperparámetros y las 1 a 10 dan el resultado. El barrido de interferencia va de \(-10\) a \(+20\text{ dB}\). WIRID queda como prueba de realismo, con reentrenamiento propio, y no entra al entrenamiento cubano. El resto escribe con ese cierre. Si un archivo todavía usa otro banco, otra tasa de muestreo, otra partición u otra receta de espectrograma, lo corrige contra `docs/ruben.md`. La receta exacta del espectrograma se cita desde `docs/ruben.md`, secciones 7.3 y 8.

## Qué tiene que traer la ficha de cada modelo

Estas secciones van en cada archivo, en este orden, para el único modelo de esa persona. La investigación adicional va en el mismo archivo, antes o después de la ficha, según se indica en cada apartado.

1. **Por qué sirve para este problema y qué se espera que permita.** Dos bloques, los dos obligatorios:
   - **Por qué sirve.** Qué rasgo de este problema (ataque no visto, señal cerca del ruido, decisión por ventana, espectro que casi siempre es normal) hace que este modelo aporte algo que los otros de la lista no aportan igual.
   - **Qué se espera que permita.** Qué decisión o qué comparación habilita: marcar la ventana, sostener la detección cuando cae el INR, o medir el costo en latencia. Decir en qué condiciones se espera que sirva y en cuáles no. Es una hipótesis para el experimento, no un resultado.
   - En una frase, cómo se entrena solo con lo normal, o por qué el detector de energía entra en la comparación aunque no aprenda. El argumento completo de por qué hace falta aprendizaje no supervisado lo escribe Kendry. Esta frase tiene que coincidir con ese argumento.
2. **Cómo funciona, en sencillo.** Sin dar por sabido el algoritmo. Una analogía corta y después el mecanismo real.
3. **Qué hay que hacer con él en este proyecto.** Pasos de la propuesta: con qué datos se ajusta, qué se guarda, qué se calcula en una ventana nueva y qué decisión sale.
4. **Entradas.** Forma (un número, un vector o una imagen), tamaño esperado, unidades, normalización y de qué paso del pipeline sale. Incluir un ejemplo de una ventana normal y de una ventana con ataque.
5. **Qué hace el modelo con esas entradas.** Qué aprende usando solo lo normal, cómo convierte una ventana en una puntuación y cómo esa puntuación se compara con el umbral.
6. **Hiperparámetros a comparar.** Lista con el valor de partida, tomado de una receta ya seria de ese método, y el rango que se va a probar. Marcar cuáles se eligen en validación y cuáles se dejan fijos. La configuración final no se elige al azar: sale de la búsqueda de la semilla 0, con el procedimiento común.
7. **Cómo se valida.** Cómo se aplica el protocolo común a este modelo y qué saldría mal si se hiciera una sola corrida.
8. **Costo.** Qué se espera de latencia, memoria y tiempo de ajuste, y si cabe en una decisión por ventana.
9. **Cómo responde al problema original.** Retomar los dos bloques del punto 1 con el detalle ya escrito de entradas y puntuación: detección sin etiquetas de ataque, INR bajo y a tiempo. Una frase de fortaleza y una de límite.
10. **Referencias de lo definido y de lo obtenido.** Al lado de cada definición (entrada, puntuación, umbral, hiperparámetro) y de cada resultado (cifra de un paper o cifra de una corrida), el origen según la regla de arriba. La información que no estaba en la propuesta ni en el estado del arte lleva cita bibliográfica. Si un valor lo fija el equipo, la ficha escribe el criterio, por qué esa opción y por qué no las otras. La lista final solo contiene lo citado en ese archivo.

## Rubén — dataset, detector de energía y primera mitad operativa de MARSS

Archivo: `docs/ruben.md`

**Deficiencia que cubre.** No hay un dataset elegido ni explorado, así que nadie puede decir con qué se entrena ni si el SNR bajo y los ataques desconocidos se pueden medir. El detector de energía tampoco está cerrado como línea base: sin él no se puede mostrar si aprender aporta algo frente a un umbral de potencia. MARSS, además, se validó en la tesis con simulaciones en GNU Radio y con experimentos por aire (over-the-air) usando SDR, y la propuesta no dice cómo llegan los datos al modelo ni cómo se suprime el ruido y el fondo antes de esa red.

Rubén cierra con qué datos se trabaja, redacta el modelo 1 y deja escrita la primera mitad operativa de MARSS. El resto depende de la decisión del dataset, así que esta parte va primero. El núcleo algorítmico de MARSS (las dos etapas, Soft-HGR, el detector de una clase, los niveles de interferencia y la diferencia frente al CAE y al VAE de Diego, modelo 6) lo escribe Samy.

### Dataset

El documento de apoyo nombra simulaciones en GNU Radio o Python, RadioML, Electrosense y capturas con SDR, pero no elige ni describe ninguno. El informe tiene que quedar con una opción principal y una de respaldo.

**Decisión ya cerrada: Propuesta 1.** El banco principal de este informe es la simulación en GNU Radio / Python, con estos parámetros. Quedan como decisión de este informe, ya tomada:

- Banda ISM de \(2{,}4\text{ GHz}\), Canal 6 a \(2437\text{ MHz}\), \(B = 20\text{ MHz}\), \(f_s = 20\text{ MS/s}\).
- Piso de partida \(-98\text{ dBm}\), con variación \(\pm 1\text{ dB}\) entre capturas y \(\pm 0{,}5\text{ dB}\) dentro de una captura. \(-101\text{ dBm}\) queda como ruido térmico ideal de referencia.
- Marco regulatorio cubano MINCOM: Res. 70/2021, 98/2019, 95/2019, 67/2021 y 79/2022.
- Ventanas sin solape de \(65.536\) muestras, \(3{,}2768\text{ ms}\) a \(20\text{ MS/s}\).
- Espectrograma \(64 \times 64\), calculado en memoria, según la receta de `docs/ruben.md`, secciones 7.3 y 8.
- \(H_0\): Wi-Fi, corto alcance autorizado o control legal de drones, y silencio.
- \(14.300\) ventanas por semilla: \(6.000\) Train / \(2.000\) Val / \(6.000\) Test y \(300\) de `dev_ataques`.
- Barrido de interferencia de \(-10\) a \(+20\text{ dB}\).

Hay que hacer lo siguiente, y dejarlo alineado con esa Propuesta 1:

1. **Fijar los requisitos del conjunto**, antes de mirar nombres:
   - Se puede separar un tramo solo normal para entrenar y validar.
   - Los ataques se pueden dejar fuera del ajuste y del umbral.
   - Se puede variar o estimar el INR del ataque, o la fuerza de la interferencia frente al ruido. En este banco esa magnitud es el INR, no el SNR de todo el canal (`docs/ruben.md`, sección 6).
   - Se conoce la frecuencia de muestreo, la banda, la duración y el formato.
   - El tamaño alcanza para varias repeticiones y para un test con más de un tipo de ataque.
   - Es obtenible sin equipo propio. Una captura real pequeña puede complementar la simulación, no sustituirla si no da para el barrido de INR.
2. **Comparar candidatos** en una tabla: nombre, si es real o simulado, banda, qué trae de “normal”, qué ataques trae, si el INR es controlable, tamaño aproximado, licencia y enlace. Incluir al menos una simulación reproducible y un conjunto público real. Los conjuntos pensados para clasificar interferencias con etiqueta (por ejemplo FIOT o Indoor Jamming) solo entran si se explica cómo se usarían sin enseñarle el ataque al modelo: lo normal entrena, la etiqueta de ataque se guarda para el test.
3. **Elegir uno y justificar el descarte de los demás** en un párrafo por candidato. La justificación tiene que volver al problema: ataques no vistos, bajo SNR y decisión por ventana. La opción principal es la Propuesta 1 de arriba.
4. **Explorar el elegido** (o, si todavía no se puede descargar, explorar la documentación y una muestra mínima) y reportar:
   - Cuántas capturas o cuántos segundos hay, y cómo se parten en ventanas.
   - Cómo se ve el espectro normal: ocupación, piso de ruido, si cambia a lo largo del tiempo.
   - Qué ataques hay y cuántos de cada tipo. El papel de desarrollo o no visto lo cita desde el catálogo de Kendry.
   - Si las clases están desbalanceadas y por cuánto.
   - Huecos, saturaciones, tramos sin señal y deriva entre grabaciones o entre días.
   - Dos o tres figuras que el informe va a incluir: una PSD normal, un espectrograma normal y un espectrograma con un ataque débil.
5. **Definir las particiones y dejarlas escritas:**
   - Entrenamiento: solo normal. \(6.000\) ventanas.
   - Validación: solo normal, para el umbral de falsas alarmas. \(2.000\) ventanas. Los hiperparámetros se eligen en la semilla 0, con validación cruzada sobre el entrenamiento y con `dev_ataques`.
   - Test: normal más ataques. \(6.000\) ventanas. Una parte de los tipos de ataque no se usa para elegir nada.
   - El corte respeta el tiempo. No se mezclan ventanas vecinas entre entrenamiento y test.
6. **Decir cómo se reproduce:** semilla de la simulación o identificador de las capturas, tamaño de ventana, solapamiento y versión de la herramienta.

### Primera mitad operativa de MARSS

Este bloque es de Rubén. Samy no lo reescribe: en `docs/samy.md` se remite aquí y se pasa al núcleo algorítmico. Quedó escrito en `docs/ruben.md`, sección 14.

Hay que dejar cerrado, con el mismo rigor de referencias que el resto del archivo:

1. **Cómo llegan los datos al modelo.** De la captura o de la simulación de la Propuesta 1 a la ventana de \(65.536\) muestras, y de ahí al espectrograma \(64 \times 64\) que consume la red de MARSS. El camino tiene que ser el mismo pipeline único que cierra Daniela. No se inventa otra tasa de muestreo, otra ventana ni otro tamaño de imagen solo para MARSS.
2. **Supresión previa de ruido y fondo.** Qué se resta, qué se umbraliza o qué se deja pasar antes de la CNN, en coordinación con el pipeline de Daniela. Decir qué se estima solo con Train \(H_0\), qué se aplica igual a validación y test, y qué no se puede hacer ventana a ventana si eso borra un cambio de potencia. Si la tesis atribuye parte de esa supresión a la propia pérdida, se distingue lo que es preprocesamiento de este informe de lo que aprende la red, y se cita la tesis en esa frase.
3. **Doble validación en GNU Radio y SDR over-the-air (OTA).** Cómo se comprueba el mismo camino de datos en simulación GNU Radio / Python y, cuando haya radio, en una captura SDR por aire. Decir qué se mide en cada banco, qué no se puede afirmar si falta la captura OTA, y que el umbral y el entrenamiento siguen usando solo lo normal. La captura OTA no sustituye el barrido de INR de la Propuesta 1 si no da para ese barrido.

### Modelo 1. Detector de energía con umbral adaptativo

Es la línea base. No aprende una representación: estima el piso de lo normal y marca lo que lo supera. Sirve para medir si el resto aporta algo cuando la interferencia es débil o no es un simple aumento de potencia.

En el archivo, además de la plantilla común, dejar explícito:

- La entrada es la potencia de la ventana, o la potencia por subbanda, no el espectrograma entero.
- El umbral sale de los cuantiles de la energía en validación normal, para la tasa de falsas alarmas acordada.
- “Adaptativo” significa que el piso se reestima con un tramo reciente de ventanas declaradas normales, y hay que decir cada cuántas ventanas y con qué regla se evita que un ataque largo contamine ese piso.
- Este modelo se espera débil con jamming de baja potencia, pulsado de ciclo corto y señales parecidas al ruido. Eso es justo lo que el problema pide detectar. Hay que escribirlo como hipótesis, no como resultado.

**Por qué sirve y qué se espera que permita.**

- Sirve como piso del problema: la vigilancia espectral ya usaba un umbral de energía, y el informe tiene que medir si los modelos que aprenden lo normal detectan algo que ese umbral no ve.
- Se espera que permita dos cosas. Declarar “anomalía” cuando la interferencia sube la potencia de la ventana, y dejar en evidencia los ataques del catálogo de Kendry que no se ven así (débiles, pulsados, con aspecto de ruido). No se espera que nombre el tipo de ataque ni que aguante a INR bajo.
- No aprende. Entra en la comparación para que el resto demuestre que el no supervisado aporta algo. Esa frase tiene que coincidir con la justificación que escribe Kendry.

**Referencias.** Cada dato del conjunto (banda, duración, tamaño, licencia, si el INR viene etiquetado) cita la ficha del dataset o el procedimiento de simulación, y esa ficha entra en la bibliografía. Lo que salga de la exploración (ocupación, desbalance, figuras) cita la muestra usada: qué archivos y qué ventana. El umbral de energía cita el trabajo del que se toma el método. Lo que sea una elección de este informe se etiqueta como tal y lleva el criterio: por qué esa opción y por qué no las otras. Si para describir el conjunto o el detector hace falta un dato que no está en la propuesta ni en el estado del arte, se busca la fuente y se agrega a la bibliografía de `docs/ruben.md`. El camino de datos de MARSS, la supresión de fondo y la doble validación GNU Radio / OTA citan la tesis o el artículo de MARSS cuando el dato sale de ahí, y citan el pipeline de Daniela cuando el dato es de este informe.

## Samy — núcleo algorítmico de MARSS

Archivo: `docs/samy.md`

**Deficiencia que cubre.** El tema pide un framework de vigilancia al estilo MARSS, y la propuesta solo lo resume en dos frases y lo deja como alternativa del modelo 6. Falta el modelo: qué entra, qué aprende sin etiquetas de ataque, cómo puntúa una ventana y cómo se valida a bajo SNR. Sin esa ficha, el proyecto no responde al método que el propio enunciado pone en el centro. El modelo 6 de este informe es el VAE de Diego.

**Reparto con Rubén.** El bloque de datos y de validación operativa de MARSS lo cubre Rubén en `docs/ruben.md`: cómo llegan los datos al modelo, la supresión previa de ruido y fondo (en coordinación con el pipeline de Daniela) y la doble validación en GNU Radio y SDR over-the-air (OTA). Samy asume el núcleo algorítmico de MARSS (Modelo 2): las 2 etapas (CNN + pérdida Soft-HGR o simplificación documentada + detector de una clase), la decisión sobre niveles de interferencia y la diferenciación frente al CAE de Daniela y al VAE de Diego (modelo 6). En este archivo se remite a Rubén para el camino de datos y no se reescribe ese bloque.

MARSS (*Machine Learning Aided Resilient Spectrum Surveillance*) es el framework del tema: una tesis de Eli Garlick (University of British Columbia, 2024) y el artículo asociado. No hay un código oficial del que se pueda partir. La réplica es una versión de curso, escrita para que el equipo pueda implementarla después con PyTorch y scikit-learn, fiel a las dos etapas del método y explícita en lo que se simplifica.

Samy lee la tesis (repositorio abierto de la UBC) y el artículo, y baja el método a esta propuesta. La explicación va en sencillo, con la plantilla común, y además deja cerrados estos puntos.

**Las dos etapas, las dos son obligatorias.**

1. **Sacar una representación.** El espectrograma de Daniela entra a la limpieza de fondo y de ruido que cierra Rubén, y después a una red convolucional. La red se entrena solo con ventanas normales. No clasifica ataques. Aprende un vector corto que resume cómo se ve el espectro normal. En la tesis esa red se entrena con la pérdida Soft-HGR (correlación máxima de Hirschfeld–Gebelein–Rényi, en versión suave): se buscan transformaciones de lo normal que queden lo más ligadas posible entre sí, y ese es el resumen que se guarda. Hay que explicar esa pérdida con palabras, sin dar por sabido el nombre, y dejarla como la pérdida titular de la réplica.
2. **Detectar la anomalía.** Sobre ese vector se ajusta un detector de una clase, también solo con resúmenes de ventanas normales. Una ventana nueva se pasa por la misma red y el detector devuelve la puntuación. Si pasa el umbral fijado a la misma tasa de falsas alarmas que los demás modelos, se marca anomalía. Ese detector es la segunda etapa de esta réplica. No es otro modelo de la comparación.

**Qué cuenta como réplica y qué hay que declarar como simplificación.**

- La estructura se mantiene: limpieza, red convolucional, vector latente, detector no supervisado, puntuación por ventana.
- La entrada es el mismo espectrograma normalizado que usan el CAE de Daniela y el VAE de Diego (modelo 6). No se inventa otro tamaño de imagen.
- La limpieza de fondo usa la variante de supresión que defina Daniela en el pipeline, coordinada con el bloque operativo de Rubén, y se dice si en MARSS va encendida, apagada o las dos entran a la comparación.
- Si reproducir Soft-HGR tal cual se sale del alcance, se escribe la versión simplificada, qué término de la tesis se conserva y qué se cambia. La red sigue entrenándose solo con lo normal y sigue entregando un vector. Una réplica que solo aplique un detector de una clase sobre las features hechas a mano no cuenta como MARSS: la red tiene que aprender el vector.
- El detector de la segunda etapa se elige y se justifica. Punto de partida: un detector de una clase sobre el vector de la red, o la distancia del vector al grupo de vectores normales. El umbral y las semillas son los del protocolo de Fabián. Los hiperparámetros de esta segunda etapa cuentan dentro del presupuesto de búsqueda de MARSS.

**En qué se diferencia de los otros dos modelos profundos.**

- El CAE de Daniela puntúa qué tan mal reconstruye la imagen. MARSS no necesita reconstruir el espectrograma: puntúa qué tan raro es el vector que la red sacó de esa imagen.
- El modelo 6, el VAE de Diego, también comprime y reconstruye, y además regulariza el resumen interno. MARSS usa la pérdida de la tesis para describir lo normal y deja la decisión al detector de una clase puesto encima.
- Esas diferencias tienen que quedar escritas. Si no, la comparación repite tres veces la misma idea y no se sabe qué pregunta responde cada red.

**Extensión de la tesis que hay que decidir por escrito.** El trabajo original estima también *cuánta* interferencia hay, en varios niveles. La comparación común del proyecto usa solo la puntuación de anomalía, para que MARSS se mida igual que los demás. Aparte se dice si la réplica incluye esa salida de niveles: cuántos niveles, de dónde sale la intensidad (del simulador, por ejemplo la relación interferencia-señal) y que esa etiqueta no dice el tipo de ataque ni se toma de los ataques reservados como no vistos. Si los niveles se dejan fuera, se declara como trabajo futuro en un párrafo. Lo que no puede quedar fuera es la detección no supervisada en dos etapas.

**Por qué sirve y qué se espera que permita.**

- Sirve porque el enunciado pide exactamente esto: aprender una representación de lo normal, sin catálogo de ataques, y puntuar la interferencia aunque venga débil y con una forma que el sistema no vio. Las dos etapas son la razón de incluirlo, no el hecho de que sea una red.
- Se espera que permita marcar una ventana anómala a INR bajo, también en los ataques que Kendry reserve como no vistos, y medir si esa detección cabe en el tiempo de una ventana. No se espera que diga el nombre del ataque. La comparación común usa solo la puntuación de anomalía.
- La expectativa, tomada del propio método, es que aguante mejor que el detector de energía y que PCA cuando el INR es bajo, a costa de más latencia que los modelos tabulares. El protocolo de Fabián tiene que poder rechazar esa expectativa. El entrenamiento solo con lo normal tiene que quedar escrito en los mismos términos que la justificación del no supervisado de Kendry.

**Hiperparámetros, pocos.** Tamaño del vector latente, profundidad o ancho de la red, tasa de aprendizaje, limpieza encendida o apagada, y el parámetro principal del detector de la segunda etapa. El resto se fija antes de buscar. El número de combinaciones no puede ser mayor que el del CAE ni que el del VAE de Diego: si no, un modelo gana por haber tenido más intentos.

**Referencias.** Cada pieza de la réplica (etapas, pérdida, niveles de interferencia, resultado publicado) cita la tesis o el artículo en el párrafo donde se usa, y la entrada queda en la bibliografía. Lo mínimo es la tesis de Garlick (UBC, 2024, https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512) y el artículo MARSS en IEEE. Si Soft-HGR, la red o un resultado se explican con otra fuente, esa fuente va en la frase y en la bibliografía. Lo que se simplifique se marca como simplificación de este informe y apunta al punto de la tesis que no se reproduce. El camino de los datos, la supresión previa y la doble validación GNU Radio / OTA se citan como `docs/ruben.md`, no se vuelven a definir aquí. Si al bajar el método al proyecto hace falta información que no está en la propuesta ni en el estado del arte, no se escribe sin esa bibliografía.

## Kendry — respuesta al problema e Isolation Forest

Archivo: `docs/kendry.md`

**Deficiencia que cubre.** La revisión pidió volver al problema original: decir cómo esta propuesta detecta interferencias desconocidas, débiles y a tiempo, y no solo describir modelos sueltos. También quedó el aviso de que una cadena de reglas estadísticas no es, por sí sola, un proyecto de aprendizaje automático. El documento de apoyo tiene la taxonomía general de interferencias, pero no la lista que el experimento va a usar ni el argumento que une datos, modelos y métricas con el enunciado.

### Cómo responde esta propuesta al tema

Redactar una sección corta, apoyada en el documento de detección y en el estado del arte, que responda con hechos:

- Qué observa el sistema (ventanas de espectro) y qué decide (normal o anomalía), enlazado con la vigilancia espectral.
- Por qué no hace falta la etiqueta del ataque para entrenar, y en qué momento del experimento sí se usa esa etiqueta (solo para medir).
- Qué significa resiliencia a interferencia débil en este informe: la curva de probabilidad de detección contra INR, con la tasa de falsas alarmas fija. El tema habla de bajo SNR; en este banco la magnitud medida es el INR (`docs/ruben.md`, sección 6).
- Qué significa tiempo real aquí: una puntuación por ventana, con latencia medida, no un sistema desplegado.
- Por qué el problema no se resuelve con una regla fija. Incluir al menos tres casos del propio tema en los que mirar “si la potencia pasa un número” no alcanza: interferencia por debajo del ruido, ráfagas cortas y señales de baja probabilidad de intercepción. Ahí es donde entran los modelos que aprenden la forma de lo normal.
- Cómo se leerá el resultado: si los modelos que aprenden no superan al detector de energía en INR bajo, el informe lo dirá. Los seis modelos, incluida la réplica de MARSS, entran en esa lectura con la misma regla de decisión que cierra Diego.

### Por qué importa el aprendizaje no supervisado aquí

Esta sección es obligatoria. La propuesta dice que el sistema es no supervisado y no explica por qué ese es el tipo de aprendizaje que el problema pide. Hay que escribirlo con el enunciado en la mano, no como una definición genérica de “no supervisado”.

- **Qué no se tiene.** El ataque futuro no viene etiquetado. Un clasificador supervisado solo reconoce los tipos que se le mostraron en el entrenamiento, y el tema pide detectar interferencias que el sistema no conoce.
- **Qué permite.** Aprender cómo se ve el espectro legítimo, que es casi todo el tiempo, y marcar la ventana que se aparta de eso. Eso incluye un tipo de ataque que no estuvo en el diseño del experimento.
- **Qué no permite.** No pone nombre al ataque ni dice la intención de quien transmite. La decisión del proyecto es “normal o anomalía”. Nombrar el jammer sería otro problema.
- **Por qué no basta una regla.** Una cadena de umbrales sobre la potencia o sobre cuatro estadísticos también trabaja sin etiquetas de ataque, y no por eso aprende. Hay que separar las dos cosas: el detector de energía es la regla; los otros cinco modelos aprenden lo normal. El párrafo tiene que decir en qué se nota la diferencia cuando la interferencia es débil o se parece al ruido.
- **Cómo se usa la etiqueta, si existe.** Solo para medir en el test y, si Kendry lo deja escrito en el catálogo, para apartar los ataques no vistos. No para ajustar el modelo ni el umbral.
- **Cierre con los seis modelos.** Una tabla corta: modelo, qué aprende de lo normal (o qué no aprende, en el detector de energía), qué se espera que permita en este problema y qué no se espera que permita. Cada dueño redacta la fila de su modelo en su archivo; Kendry arma la tabla y comprueba que las seis filas digan lo mismo que esta sección.

### Catálogo de ataques que va a ver el experimento

El catálogo ya quedó cerrado en `docs/kendry.md`, sección 3, sobre el banco generado de Rubén. Hay seis familias. Desarrollo: tono continuo y ruido de banda ancha. Esas dos pueden entrar a `dev_ataques` y servir, solo en la semilla 0, para elegir hiperparámetros. No entrenan al modelo y no fijan el umbral. No vistos: barrido, banda parcial, pulso y señal débil de aspecto ruidoso. Esas cuatro no influyen en ninguna decisión y solo aparecen en la prueba. La señal débil no se informa como LPI: el generador pone ruido de 2 MHz con aspecto de fondo, no una forma de onda DSSS pensada para ocultarse.

Las anomalías del tema que no son jammer quedan fuera, con la razón escrita en ese mismo catálogo: la ausencia de señal esperada choca con el silencio dentro de \(H_0\); el cambio de ancho de banda o de potencia pediría seguir a un transmisor conocido; la subida del piso queda cubierta por el ruido de banda ancha.

Ese catálogo es el que Daniela usa para justificar features y el que Fabián usa para el barrido de tipos de ataque. Un ataque reservado como no visto no puede ser el que se usó para inventar una feature hecha a su medida. El entrenamiento sigue siendo solo con ventanas normales.

### Modelo 3. Isolation Forest

La idea sencilla: el modelo aísla cada ventana haciendo cortes al azar en las features. Lo normal está rodeado de ventanas parecidas y cuesta aislarlo. Lo raro se separa en pocos cortes. La puntuación mide esa facilidad de aislamiento.

Cubre el hueco de un modelo clásico no lineal: PCA solo ve relaciones en línea recta, y el detector de energía solo ve potencia. Isolation Forest es el que tiene que mostrar si un conjunto de árboles, sobre el vector de features, ya separa anomalías que esos dos no ven.

Precisar en la plantilla:

- Entrada: el mismo vector tabular que PCA, después del escalado que fije Daniela.
- Se ajusta solo con ventanas normales.
- Hiperparámetros a comparar: número de árboles y tamaño de la muestra de cada árbol. La contaminación queda fija en `auto`: con `-score_samples` y el umbral del protocolo no cambia la puntuación (`docs/kendry.md`, sección 4.6). No se calibra con ataques reales.
- Decir cómo se lee `score_samples` para que una puntuación alta signifique “más anómalo”, igual que en el resto de modelos.
- Límite esperado: no mira el orden dentro de la ventana. Un patrón que solo existe como secuencia depende de que las features ya lo hayan resumido.

**Por qué sirve y qué se espera que permita.**

- Sirve porque varias anomalías del catálogo no son un simple aumento de energía ni una desviación en línea recta: un tono, un pulso o una subida del piso se ven como combinaciones raras de features. El bosque puede aislar esas combinaciones habiendo visto solo ventanas normales.
- Se espera que permita una puntuación de anomalía sobre el mismo vector que PCA, para ver si la no linealidad detecta ataques que PCA y el detector de energía dejan pasar, con latencia todavía baja. No se espera que vea un patrón temporal que ninguna feature haya resumido, ni que nombre el ataque.
- Se ajusta solo con lo normal. Esa condición tiene que quedar alineada con la sección de aprendizaje no supervisado del mismo archivo.

**Referencias.** Cada tipo de ataque y cada cifra tomada de la literatura cita su fuente en esa frase, con la entrada en la bibliografía. La justificación del no supervisado cita el enunciado y los trabajos en los que se apoya. En la tabla de los seis modelos, una celda que sea hipótesis de este proyecto se etiqueta así, y una celda tomada de un paper lleva la cita. El catálogo no mezcla las dos sin decir cuál es cuál. Isolation Forest cita el método con el que se define la puntuación. Si el catálogo o el argumento necesitan un dato que no está en la propuesta ni en el estado del arte, ese dato entra con su bibliografía.

## Fabián — PCA y protocolo experimental

Archivo: `docs/fabian.md`

**Deficiencia que cubre.** Lo que hay de experimento es la base mínima: mismas particiones, un barrido de SNR y “al menos 5 semillas”. Falta el resto: cuántas repeticiones, qué parámetros se comparan, cuántas combinaciones se permiten y cómo se fija el umbral sin mirar los ataques. PCA, además, está nombrado y no está especificado como modelo (entrada, número de componentes, puntuación y validación).

### Protocolo que todos van a seguir

Escribirlo como receta, en este orden:

1. **Una sola fuente de datos y tres particiones fijas**, las de Rubén. Nombrar la fracción o la regla de corte temporal.
2. **Validación para elegir hiperparámetros.** Validación cruzada en *k* bloques sobre el entrenamiento normal, con *k* = 5. En el banco de Rubén las ventanas no se solapan; igual no se mezclan ventanas vecinas del mismo tramo en bloques distintos, porque comparten el estado del tráfico y el piso. El criterio de elección es la detección en `dev_ataques`, o la estabilidad del umbral, según se defina aquí. Los ataques marcados como no vistos no entran a esta elección. La búsqueda no prueba 20 combinaciones completas a ciegas: sigue el cribado y la confirmación de «Cómo se elige la configuración de cada modelo».
3. **Umbral.** Sobre la validación normal, el umbral de cada modelo deja la misma tasa de falsas alarmas. Fijar el valor principal en 1 % y repetir el informe también al 5 %, para ver si el orden de los modelos cambia.
4. **Repeticiones.** Mínimo 5 semillas. Proponer 10 si el costo de los modelos profundos lo permite, y dejar la regla: si hay que bajar de 10, se baja para todos por igual y se escribe el motivo. Cada semilla reentrena. Se reporta media, desviación e intervalo de confianza.
5. **El mismo presupuesto de búsqueda para todos.** Definir cuántas combinaciones de hiperparámetros puede probar cada modelo, o el mismo tiempo máximo de búsqueda. Nadie afina el suyo a mano después de ver el test. Nadie elige la configuración al azar: se parte de la receta de la ficha y se confirma con el procedimiento común.
6. **Barrido de condiciones.** INR de −10 dB a +20 dB en pasos de 5 dB, con el peso del análisis en 0 dB y por debajo. El banco de Rubén ya trae ese barrido etiquetado (`docs/ruben.md`, sección 6). Repetir el barrido para cada tipo de ataque de la tabla de Kendry.
7. **Test final, una sola vez por semilla.** Cuando hiperparámetros y umbral ya están elegidos, se corre en el test. Ese resultado no se usa para volver a elegir.
8. **Qué se guarda de cada corrida:** semilla, partición, hiperparámetros, umbral, métricas por INR y por ataque, latencia por ventana y memoria.

Incluir una tabla “parámetro que se compara / parámetro que se deja fijo” con una fila por modelo, usando las listas que cada integrante ponga en su archivo. La réplica de MARSS lleva su fila, con la red y el detector de la segunda etapa dentro del mismo presupuesto. Si alguna lista no llega, dejar la fila marcada como pendiente en vez de inventar un rango.

### Cómo se elige la configuración de cada modelo

**Decisión de este informe.** Cada modelo se desarrolla hasta una versión fuerte y después se compara con los demás en el mismo conjunto. La configuración que entra al test no se toma al azar ni se copia sin más de un paper. Sale de una búsqueda corta, igual para todos, hecha solo en la semilla 0. Así se puede justificar por qué se usó esa configuración: ganó el cribado y la confirmación, con el mismo criterio que los otros cinco modelos.

El objetivo no es exprimir cada red hasta el último hiperparámetro. Es evitar dos fallos: dejar un modelo con valores de fábrica, y gastar el tiempo del curso en una búsqueda enorme. Un modelo queda fuerte cuando parte de una receta seria y la búsqueda confirma cuál de unas pocas variantes detecta mejor los ataques de desarrollo, con la falsa alarma controlada.

**Por qué no se busca en las semillas de evaluación.** Las semillas 1 a 10 dan el resultado. Si en cada una se volviera a buscar, el modelo quedaría afinado a ese banco y la comparación mediría la búsqueda, no el detector. La semilla 0 busca una vez. Después esa configuración queda congelada.

**Procedimiento, en este orden.**

1. **Una sola preparación de datos.** Se calculan una vez los espectrogramas y el vector de cada semilla, y se guardan. Los seis modelos leen esos archivos. Nadie vuelve a hacer la STFT en cada intento.
2. **Receta de partida seria.** Cada ficha declara un valor de partida tomado de lo que ese método ya demostró, adaptado a este banco: detector de energía con potencia total y subbandas; PCA con varianza entre 80 % y 99 %; Isolation Forest con 100 o 200 árboles; CAE y VAE con la misma arquitectura; MARSS con la CNN de la tesis, adaptada a \(64 \times 64\). No se empieza de cero ni se sortea la configuración.
3. **Corrida de humo.** En la semilla 0 se entrena esa receta. Si la pérdida no baja, o el modelo marca casi todo como anomalía, se corrige el código antes de buscar. Buscar sobre un modelo roto gasta tiempo y no mejora el resultado.
4. **Cribado barato.** Se prueban las combinaciones declaradas, hasta 20, con un solo pliegue: el último bloque temporal queda de evaluación. En el CAE, el VAE y la CNN de MARSS el cribado tiene además un tope de 10 épocas. Se miden dos cosas: que la falsa alarma quede cerca del 1 %, y la detección en `dev_ataques` a INR −10, −5 y 0 dB. Los ataques no vistos no entran. El procedimiento completo está en `docs/fabian.md`, paso 3.
5. **Confirmación.** Solo las 4 mejores pasan a los 5 pliegues completos. De esas 4 sale la ganadora. Primero se descartan las de falsa alarma inestable. Entre las que quedan, se elige la de mayor detección media en desarrollo. Si empatan, se deja la más simple.
6. **Pocas cosas móviles.** Las épocas no se buscan: se cortan cuando la validación normal deja de mejorar. El tamaño de imagen no se busca: ya es \(64 \times 64\). En MARSS no se buscan kernel, padding ni pooling. En Isolation Forest no se busca `contamination`, porque el umbral es el del protocolo.
7. **Congelar y evaluar.** La configuración ganadora queda fija. Las semillas 1 a 10 solo reentrenan esa configuración, sacan el umbral de validación normal y miran el test una vez. No se vuelve a buscar.
8. **Misma regla si falta GPU.** Si no alcanzan las 10 semillas, se baja a 5 para los seis modelos. Un modelo profundo con 10 semillas y otro con 3 no se comparan.

**Qué se guarda para justificar la elección.** Por cada modelo: la receta de partida, las combinaciones del cribado, las 4 que pasaron a confirmación, la ganadora, la falsa alarma y la detección de desarrollo de esa ganadora, y la semilla 0. Sin ese registro, la configuración final no entra al informe.

**Qué no se hace.** No se usa Optuna con más intentos solo para un modelo. No se busca el tamaño de imagen. No se reajusta después de ver el test. No se pagan 5 pliegues completos para cada combinación que el cribado ya descartó. No se recalculan los espectrogramas en cada corrida. Si una red no supera al detector de energía en `dev_ataques`, no se le da más búsqueda a escondidas: se deja el resultado y se informa.

**Orden de corrida.** Primero energía, PCA e Isolation Forest, que caben en CPU. Después, en GPU, CAE y VAE con la misma red. MARSS al final, porque entrena dos CNN.

Este procedimiento ya está escrito en `docs/fabian.md`, paso 3. Cada ficha declara su receta de partida y su rango. Nadie inventa otra búsqueda para su modelo.

### Modelo 4. PCA por error de reconstrucción

PCA es el aprendizaje automático más simple de la comparación. Con espectro normal busca unas pocas direcciones que resumen las ventanas. Una ventana nueva se proyecta ahí y se reconstruye. Si la reconstrucción se aleja del original, la puntuación sube.

Hace falta en la comparación porque el documento lo nombra como línea base lineal y no dice con qué entrada se ajusta ni cómo se elige el número de componentes. Sin eso, no se puede saber si un modelo más complejo gana por la no linealidad o solo por estar mejor escrito.

En la plantilla hay que precisar:

- La entrada es el vector de features de Daniela, no una foto sin procesar. Decir qué pasa si se probara también el espectrograma aplanado y por qué esa variante entra o no en la comparación.
- Qué se ajusta: el número de componentes, con la varianza explicada en validación y con la detección a falsas alarmas fijas. No elegir el número de componentes en el test.
- La puntuación es el error de reconstrucción de esa ventana.
- El límite esperado: solo ve relaciones en línea recta. Sirve de puente entre el detector de energía y los modelos no lineales.

**Por qué sirve y qué se espera que permita.**

- Sirve porque el espectro normal ocupa pocas formas repetidas (bandas ocupadas, piso de ruido, ocupación estable) y una interferencia saca la ventana de ese subespacio aunque la potencia total casi no cambie. Eso es lo que un umbral de energía no mira.
- Se espera que permita una puntuación por error de reconstrucción, entrenada solo con lo normal, útil cuando la anomalía cambia la forma del espectro y no solo su energía. No se espera que separe bien un ataque débil cuya huella no es lineal, ni un patrón que solo existe en el orden temporal de la ventana.
- La fila de este modelo en la tabla de no supervisado de Kendry sale de este apartado.

**Referencias.** Si *k*, la tasa de falsas alarmas, el número de semillas o la rejilla de INR salen de un criterio publicado, se cita ese criterio en la bibliografía. Si los fija el equipo, se etiquetan como decisión de este informe y se escribe el criterio: por qué ese valor y por qué no los otros. Cada métrica que el protocolo mande reportar queda definida en palabras y con la referencia bibliográfica del método. PCA cita el criterio con el que se elige el número de componentes. No se anticipa un resultado del experimento con un número que todavía no existe: se dice qué cifra se va a leer y de qué corrida. Si el protocolo necesita una definición que no está en la propuesta ni en el estado del arte, se agrega con su bibliografía.

## Daniela — CAE y representación de los datos

Archivo: `docs/daniela.md`

**Deficiencia que cubre.** La modelación actual no dice qué variables usan los modelos. O se quedan en cuatro estadísticos de la potencia, o reciben el espectrograma entero sin justificar tamaño, normalización ni qué información se conserva. La revisión señaló justo eso: faltan features, y una imagen completa no sustituye el modelado.

### Del registro a la ventana

El pipeline único ya quedó cerrado en `docs/daniela.md`, sección 2, sobre la receta de `docs/ruben.md`, secciones 7.3 y 8. El plan no conserva otra receta. Los pasos que cualquiera puede repetir son estos:

1. Lectura de la captura o de la simulación que eligió Rubén.
2. Particionado en ventanas de \(65.536\) muestras, sin solape.
3. Lectura del espectrograma ya guardado. No se recalcula otra STFT. La receta es: STFT de 256, Hann, sin solape; suma de 4 franjas en potencia lineal; máximo de 4 tiempos; dB menos el piso de Train \(H_0\) estimado en esa misma rejilla.
4. Limpieza mínima: qué se hace con saturaciones y con tramos vacíos. No borrar anomalías “porque se ven raras”.
5. Dos salidas paralelas de la misma ventana:
   - **Imagen:** espectrograma de tamaño fijo \(64 \times 64\). Justificarlo frente a \(128 \times 128\) por costo. Después del dB sobre el piso, z-score con media y desviación de Train \(H_0\). No se normaliza cada ventana por separado: una normalización por ventana individual borra cambios de potencia que el detector tiene que ver.
   - **Vector:** las 12 features de `docs/daniela.md`, calculadas en potencia lineal \(10^{S/10}\) y escaladas con media y desviación de Train \(H_0\). Tampoco se reescala cada ventana por su cuenta.

Escribir qué modelos consumen imagen (CAE, el VAE de Diego y la réplica de MARSS) y cuáles consumen vector (PCA e Isolation Forest). El detector de energía usa solo el subconjunto de potencia: F1 y las cuatro subbandas, en dB sobre el piso, sin z-score (`docs/ruben.md`, sección 15.4). MARSS no usa el vector hecho a mano: usa el espectrograma y aprende su propio vector. Todos parten de la misma ventana. Restar el piso ya es el preprocesamiento común. La supresión previa de ruido y fondo que MARSS necesita se coordina con este pipeline y con el bloque operativo de Rubén.

### Catálogo de features

El vector ya quedó cerrado en `docs/daniela.md`, sección 3: 12 features, calculadas sobre el espectrograma guardado, en potencia lineal cuando la cuenta es de energía o de forma. Cada feature lleva la fórmula, qué ayuda a ver y el costo. F10 es la fracción de franjas cuya potencia media supera 6 dB sobre el piso. El detector de energía no lee las 12: lee F1 y las cuatro subbandas. Una feature hecha a la medida de un ataque no visto no entra.

### Modelo 5. Autoencoder convolucional

La idea sencilla: la red aprende a comprimir y a reconstruir espectrogramas normales. Cuando llega una ventana distinta, la reconstrucción sale peor y el error se usa como puntuación.

El documento lo deja en un esquema de tres líneas. Falta la entrada real, la pérdida, los hiperparámetros que sí se comparan y la diferencia entre puntuar la imagen y puntuar un vector. Sin eso, el CAE no se puede comparar con PCA ni con MARSS.

Precisar:

- Entrada: el espectrograma normalizado, con el tamaño \(64 \times 64\) que queda fijado arriba. Un canal, dB sobre el piso y z-score de Train \(H_0\). La última capa del decodificador es lineal, porque esa entrada puede ser negativa.
- Entrenamiento: solo normales, pérdida de error cuadrático medio. Restar el piso ya es el preprocesamiento común. No se abre otra variante de supresión solo para el CAE.
- Esquema de la red en palabras: tres bloques de convolución, latente de \(C\) canales con forma \(C \times 8 \times 8\), y qué se deja fijo para no disparar el número de pruebas.
- Hiperparámetros a comparar, pocos y declarados: \(C \in \{32, 64, 128\}\), tasa de aprendizaje y parada temprana sobre el error de validación normal. La parada no mira ataques.
- La puntuación es el error de reconstrucción por ventana. Opcional, si cabe en el presupuesto de Fabián: comparar error global contra un mapa de error por zonas, que dice *dónde* está la anomalía.
- Costo: número de parámetros aproximado y por qué este tamaño sigue siendo evaluable en una computadora normal.

**Por qué sirve y qué se espera que permita.**

- Sirve porque un barrido, un pulso o un tono dejan una forma en el espectrograma que el vector de features aplana. El autoencoder aprende a rehacer solo las formas normales y usa el error como puntuación, sin haber visto el ataque.
- Se espera que permita detectar anomalías cuya firma es espacial en tiempo y frecuencia, también a INR bajo si restar el piso deja esa firma visible, y localizar la zona anómala si se compara el error por regiones. No se espera que sea el más rápido ni que clasifique el tipo de interferencia.
- El entrenamiento es solo con espectrogramas normales. Hay que decirlo con las mismas condiciones que la justificación del no supervisado de Kendry, y devolverle la fila de este modelo para su tabla.

**Referencias.** Cada feature lleva la fórmula y, si la definición viene de un trabajo, la cita en la misma fila y en la bibliografía. Si la define este informe, la fila lo dice y escribe el criterio: por qué esa feature y por qué no otra. El tamaño de la STFT y del espectrograma cita la fuente o se marca como decisión con su criterio. El CAE cita la pérdida y el criterio de parada. No puede quedar un nombre de feature, ni un tamaño de imagen, sin origen. Si hace falta una feature o un paso de la STFT que no está en la propuesta ni en el estado del arte, se documenta con la bibliografía de donde se toma.

## Diego — VAE, validación y decisión

Archivo: `docs/diego.md`

**Deficiencia que cubre.** La propuesta dice que el ganador no se elige con una sola corrida y nombra Friedman y Nemenyi, pero no fija el nivel de significación, los intervalos ni los pesos de la decisión. También deja el quinto modelo como “VAE o autoencoder adversarial” sin elegir uno ni describirlo. Una comparación no puede incluir un modelo que sigue siendo una opción abierta. En este informe esa opción ya está cerrada: el modelo 6 es el VAE.

### Modelo 6. Autoencoder variacional (VAE)

**Decisión ya cerrada.** El modelo 6 de este informe es el Autoencoder Variacional (VAE) que eligió Diego. SAIFE queda descartado. El archivo deja esa elección escrita y el párrafo de justificación del descarte. El informe implementa un solo modelo 6: el VAE.

La idea sencilla del VAE: igual que el autoencoder, aprende a reconstruir lo normal, pero obliga a que el resumen interno se parezca a una distribución conocida. La puntuación puede mezclar “qué tan mal reconstruye” y “qué tan raro es ese resumen”.

**Párrafo de justificación del descarte de SAIFE.** SAIFE es la referencia del documento para detección no supervisada sobre datos de espectro: una red reconstruye la PSD normal y otra vigila que el resumen interno no se salga de la forma acordada. Al quedar el VAE como modelo 6, ese párrafo tiene que decir qué del artículo de SAIFE queda fuera y por qué no entra a la comparación: discriminadores adversariales, rama semisupervisada o cualquier pieza que pida etiquetas, umbral distinto del común, o un cambio de representación solo para este modelo. El VAE se queda porque compara de forma limpia con el CAE de Daniela (misma entrada, misma reconstrucción, más el término que regulariza el latente) y porque se entrena con una sola red y una sola pérdida, dentro del mismo presupuesto de búsqueda.

Precisar:

- Entrada: la misma imagen \(64 \times 64\) que usa el CAE de Daniela. No cambiar de representación solo para este modelo.
- Misma red que el CAE, incluida la salida lineal. El centro pasa a un mapa \(C \times 8 \times 8\) con media y varianza. En la semilla 0, \(C\) y la tasa de aprendizaje quedan congeladas con el ganador del CAE. El VAE busca \(\beta\) y \(\lambda\).
- Qué término extra se suma al error de reconstrucción (el término que regulariza el latente) y qué peso de ese término entra a la búsqueda de hiperparámetros.
- En qué se separa de la réplica de MARSS. Los dos aprenden un resumen de lo normal. Este modelo reconstruye la entrada y regulariza ese resumen. MARSS lleva la pérdida de la tesis y un detector de una clase encima, y entra a la misma comparación como modelo distinto.
- Límite esperado: más capacidad de detección y más costo. La hipótesis, para comprobarla con el protocolo de Fabián, es que gana a INR bajo y pierde en latencia frente al detector de energía, PCA e Isolation Forest. Si empata o pierde contra la réplica de MARSS, el informe lo reporta con la regla de abajo.

**Por qué sirve y qué se espera que permita.**

- Sirve porque no basta con reconstruir: hace falta un resumen de lo normal que no se salga de una forma conocida. Una interferencia débil, parecida al ruido, puede colarse en el error de un autoencoder y quedar rara en ese resumen. Por eso entra el VAE, modelo 6, además del CAE y de MARSS.
- Se espera que permita una puntuación que junte reconstrucción y rareza del resumen, entrenada solo con espectro normal, y ver si eso sostiene la detección a INR bajo en los ataques no vistos. No se espera que nombre el ataque ni que iguale la latencia de PCA o de Isolation Forest.
- La fila de la tabla de no supervisado de Kendry tiene que usar esta puntuación y estas condiciones, no las de SAIFE, que quedó fuera de la comparación.

### Cómo se valida y cómo se elige el modelo

Escribir el plan de análisis que se aplica a las repeticiones de Fabián. Esta parte cubre el hueco de decidir el modelo a ojo o con la semilla que salió mejor.

1. **Dentro de cada modelo.** Media, desviación e intervalo de confianza de cada métrica, por INR y por tipo de ataque. El intervalo es bootstrap percentil, como cierra `docs/diego.md`. Si dos semillas discrepan mucho, el informe lo muestra. No se publica la semilla que salió mejor.
2. **Entre modelos.** Prueba de Friedman sobre las condiciones de INR bajo \(\times\) familia, y comparación post-hoc de Nemenyi, en la métrica principal (detección a INR bajo con falsas alarmas fijas). Decir el nivel de significación (0,05) antes de correr nada. Las semillas no son los bloques: son repeticiones del mismo canal.
3. **Métrica principal y métricas de apoyo.** Dejarlas alineadas con el documento de apoyo:
   - Curva de probabilidad de detección contra INR, a falsas alarmas fijas.
   - AUC-ROC y AUC-PR de la puntuación, porque el umbral no tiene que ser la única lectura y hay desbalance.
   - Tasa de falsas alarmas medida en el test, para comprobar que el umbral se cumplió.
   - Latencia por ventana, memoria, tiempo de ajuste y número de parámetros.
   - Caída de detección al pasar de los ataques de desarrollo a los ataques no vistos.
4. **Regla de decisión, escrita antes de los resultados.** Tabla ponderada con pesos fijos: 50 % detección a INR bajo, 20 % falsas alarmas, 20 % latencia, 10 % generalización a ataques no vistos. Normalizar cada métrica entre modelos y calcular un total. Además, un ranking promedio por condición, para ver si el ganador de la tabla ponderada pierde en algún escenario concreto.
5. **Qué queda fuera de la decisión.** Elegir el modelo por la mejor corrida, cambiar los pesos después de ver el test, o declarar ganador cuando Nemenyi no separa al primero del segundo. En ese caso el informe reporta empate y recomienda por costo. El solape de intervalos se muestra; no declara el empate por sí solo.

Cerrar con los riesgos que el documento de apoyo ya nombra, bajados a este protocolo: sesgo de simular todos los ataques, fuga de una ventana de ataque hacia el entrenamiento, umbral distinto entre modelos y deriva de lo normal entre días. Para cada riesgo, una comprobación concreta que el experimento sí hace.

**Referencias.** Friedman, Nemenyi y los intervalos citan el método en la bibliografía. Cualquier porcentaje o AUC sacado de SAIFE, de MARSS o de otro trabajo lleva la cita en esa frase y la entrada en la lista. Los pesos de la tabla se marcan como decisión de este informe y llevan el criterio: por qué esos pesos y por qué no otros. El VAE cita el artículo del que sale. El descarte de SAIFE cita el artículo de SAIFE. Cuando haya resultados propios, cada cifra de la tabla final apunta a la corrida: modelo, semilla, partición y métrica definida por Fabián. Un resultado publicado que se agregue al comparar, y que no estuviera ya en la propuesta ni en el estado del arte, entra con su bibliografía. Un resultado sin esa punta queda fuera del informe.

## Orden de trabajo

El informe se estanca si todos escriben la entrada del modelo antes de saber qué dato, qué ataques y qué vector existen. El orden es este:

1. **Rubén** publica en `docs/ruben.md` la elección del dataset, la exploración, las particiones y la primera mitad operativa de MARSS (camino de los datos, supresión de ruido/fondo y doble validación GNU Radio / OTA). Puede dejar el detector de energía para el mismo archivo, en una segunda pasada.
2. **Kendry** publica cómo la propuesta responde al problema, por qué hace falta aprendizaje no supervisado y el catálogo de ataques compatible con ese dataset. La tabla de los seis modelos se completa cuando cada dueño haya escrito la fila del suyo.
3. **Daniela** publica el pipeline, el vector de features, la regla de normalización y el espectrograma \(64 \times 64\), usando el catálogo de Kendry.
4. **Samy** puede leer la tesis y el artículo de MARSS desde el primer día. La ficha del núcleo algorítmico se cierra cuando Daniela ya fijó el espectrograma y cuando Rubén ya cerró el camino de datos, la supresión de fondo y la doble validación, porque esa es la entrada de la red.
5. **Cada integrante** completa la ficha de su único modelo con las entradas ya definidas.
6. **Fabián** cierra la tabla de hiperparámetros con lo que cada ficha propuso, incluida la de MARSS, y numera el protocolo. En el mismo archivo queda PCA y el procedimiento de cribado y confirmación de la semilla 0.
7. **Diego** cierra validación, pruebas y regla de decisión, citando el protocolo de Fabián. Los seis modelos de la tabla cerrada, réplica de MARSS incluida, entran en la prueba y en la tabla ponderada. El modelo 6 es el VAE.

## Cómo se lee el informe completo

Cuando los seis archivos estén, el informe queda en este orden:

1. `docs/kendry.md` — respuesta al problema, por qué el no supervisado, ataques e Isolation Forest.
2. `docs/ruben.md` — datos, exploración, particiones, primera mitad operativa de MARSS y detector de energía.
3. `docs/daniela.md` — ventanas, features, espectrograma y CAE.
4. `docs/fabian.md` — PCA y protocolo experimental.
5. `docs/samy.md` — núcleo algorítmico de MARSS.
6. `docs/diego.md` — VAE, estadística y elección del modelo.

Si más adelante se quiere un único PDF, se concatenan en ese orden y se unifica la bibliografía. Al unirla se comprueba que toda cita tenga su entrada y que toda entrada esté citada al menos una vez.

## Listo cuando

- Cada archivo en `docs/` desarrolla un solo modelo, con la plantilla completa, y dice qué deficiencia de la propuesta cierra.
- `docs/ruben.md` deja cerrado el dataset de la Propuesta 1, explorado y partido, con los demás candidatos descartados por escrito, y cubre la primera mitad operativa de MARSS: cómo llegan los datos al modelo, la supresión previa de ruido/fondo en coordinación con el pipeline de Daniela, y la doble validación en GNU Radio y SDR over-the-air (OTA).
- `docs/samy.md` es el núcleo algorítmico de MARSS en dos etapas: red convolucional entrenada solo con lo normal y detector de una clase sobre el vector, con entrada, puntuación, hiperparámetros, decisión sobre niveles de interferencia y la diferencia frente al CAE de Daniela y al VAE de Diego. El bloque de datos y validación operativa remite a `docs/ruben.md`.
- La réplica de MARSS está dentro del protocolo común: mismas particiones, misma tasa de falsas alarmas, mismas semillas y la misma regla para elegir ganador.
- `docs/kendry.md` dice cómo el conjunto de la propuesta responde al enunciado, por qué aquí hace falta aprendizaje no supervisado y qué ataques entran al test. La tabla de esa sección tiene una fila por modelo, coherente con lo que escribió cada dueño.
- Cada ficha de modelo dice por qué ese modelo sirve para este problema y qué se espera que permita, como hipótesis, no como resultado.
- Hay un dataset elegido, explorado y partido, y los otros candidatos están descartados por escrito.
- El vector de features está listado rasgo por rasgo y el espectrograma tiene tamaño \(64 \times 64\) y normalización ajustada solo en Train \(H_0\), sin normalizar por ventana individual. La receta es la de `docs/ruben.md`, secciones 7.3 y 8: STFT de 256, Hann, sin solape, suma de 4 franjas, máximo de 4 tiempos, y piso en esa misma rejilla. Ningún archivo conserva el promedio \(4 \times 8\).
- El protocolo tiene número de semillas, *k* de la validación, tasa de falsas alarmas, rejilla de INR y presupuesto de búsqueda. Cada modelo declara receta de partida, cribado, confirmación y configuración ganadora de la semilla 0. Esa configuración no se elige al azar.
- Los seis modelos de la comparación quedan cerrados: detector de energía, réplica de MARSS, Isolation Forest, PCA, CAE y VAE. El modelo 6 es el VAE de Diego, con SAIFE descartado y el párrafo de justificación escrito.
- La regla para declarar un ganador está escrita con pesos 50 % / 20 % / 20 % / 10 % y con Friedman y Nemenyi a \(\alpha = 0{,}05\), antes de depender de un resultado.
- Cualquier sección se puede leer sola y se entiende qué entra al modelo, qué hace con eso y cómo se va a saber si sirvió para el problema del espectro.
- Cada definición y cada resultado, propio o tomado de otro trabajo, tiene origen: bibliografía, otra sección de este informe o corrida (modelo, semilla, partición y métrica). Lo que fija el equipo está marcado como decisión de este informe. La información nueva, la que no estaba en la propuesta ni en el estado del arte, tiene cita bibliográfica en la frase y entrada en la lista. No queda una cifra ni una definición sin esa punta, ni una referencia en la lista que nadie use.
- **Revisión final de las decisiones.** Al cerrar el informe se recorre cada decisión de `plan.md` y de los seis archivos. Si hay paper, la cita está en la frase. Si no hay paper, está escrito el criterio: qué se quería proteger o medir, qué opciones había, por qué se eligió esa y por qué se dejaron las otras. Si una decisión ya tomada todavía no tiene paper ni criterio, se busca el sustento y se escribe. No se deja en blanco.
