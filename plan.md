# Plan de trabajo: propuesta de detección de anomalías y ataques en el espectro

Este plan reparte el trabajo para convertir `Detección_de_anomalías_y_ataques_en_el_espectro_con_aprendizaje.md` en un informe de propuesta completo. El informe tiene que responder al tema 3 (vigilancia espectral no supervisada, resiliente a bajo SNR, sin conocer de antemano el ataque) y a los comentarios de revisión que sí aplican a esta propuesta.

Cada integrante escribe **un solo archivo** en la carpeta `docs/`. Cada archivo desarrolla **un solo modelo**. Esos seis archivos, juntos, son el informe.

| Integrante | Archivo | Modelo | Investigación que acompaña al modelo |
| --- | --- | --- | --- |
| Rubén | `docs/ruben.md` | 1. Detector de energía con umbral adaptativo | Elegir y explorar el dataset |
| Samy | `docs/samy.md` | 2. Réplica de MARSS | — |
| Daniela | `docs/daniela.md` | 3. Isolation Forest | Cómo la propuesta responde al problema, por qué hace falta aprendizaje no supervisado, y catálogo de ataques |
| Fabián | `docs/fabian.md` | 4. PCA por error de reconstrucción | Protocolo experimental: repeticiones, hiperparámetros y umbral |
| Kendry | `docs/kendry.md` | 5. Autoencoder convolucional (CAE) | Representación de los datos: features y espectrograma |
| Diego | `docs/diego.md` | 6. VAE o autoencoder adversarial (estilo SAIFE), uno de los dos | Validación estadística y criterio para elegir el modelo |

## Qué deficiencia cubre cada parte del informe

La propuesta actual deja estos huecos. Cada tarea de abajo existe para cerrar uno.

1. **Los datos no están elegidos ni explorados.** El documento nombra GNU Radio, RadioML, Electrosense y capturas con SDR, y no dice con cuál se trabaja ni cómo se ve. Sin eso no hay modelado ni experimento creíble. Lo cierra Rubén.
2. **El método del tema no está modelado.** MARSS se cita como marco y queda como alternativa opcional del quinto modelo, sin entradas, sin las dos etapas y sin forma de validarlo. Lo cierra Samy, y entra a la comparación con el mismo protocolo que los demás.
3. **La propuesta no vuelve al problema ni justifica el no supervisado.** Describe vigilancia espectral, bajo SNR y ataques desconocidos, pero no cierra cómo esta comparación responde eso, ni qué anomalías entran de verdad al test, ni por qué aquí hay que aprender solo lo normal en vez de clasificar ataques conocidos. Lo cierra Daniela.
4. **La modelación se queda corta.** En los modelos clásicos el documento habla de unos pocos estadísticos (media, varianza, entropía, curtosis) y en los profundos de “la imagen completa”, sin decir qué se extrae ni por qué. Lo cierra Kendry.
5. **La experimentación está solo esbozada.** Hay una lista de pasos y la frase “al menos 5 semillas”, sin número cerrado de repeticiones, sin rejilla de hiperparámetros, sin presupuesto de búsqueda y sin el procedimiento del umbral. Lo cierra Fabián.
6. **La decisión del modelo no tiene estadística.** El documento advierte que una sola corrida no alcanza, y no fija la prueba, los intervalos ni la regla para declarar un ganador antes de ver resultados. Lo cierra Diego.
7. **Hacen falta modelos distintos, especificados.** La revisión pidió una comparación amplia (en el curso pasado el mínimo que se recordaba era cinco) y modelos de verdad, no una regla con otro nombre. El informe compara seis: el detector de energía, PCA, Isolation Forest, el autoencoder convolucional, un modelo generativo (VAE o estilo SAIFE) y la réplica de MARSS.

## Reglas para que los seis archivos encajen

- El entrenamiento usa solo ventanas normales. Los ataques aparecen solo en el test.
- El umbral de cada modelo se fija en validación para la misma tasa de falsas alarmas. Nadie ajusta el umbral mirando los ataques.
- Todos escriben la entrada de su modelo a partir de la representación que cierre Kendry y del dataset que cierre Rubén.
- Todos validan con el protocolo que cierre Fabián y reportan el resultado con el análisis que cierre Diego.
- El texto de cada modelo se escribe para alguien que no ha visto el algoritmo: primero la idea, después la entrada, después qué calcula y al final cómo se sabe si sirvió.
- Cada definición y cada resultado lleva la referencia de donde salió. Si no se puede señalar el origen, no entra al informe.

## Referencias de lo que se define y de lo que se obtiene

Un cabo suelto es una cifra, una definición o un resultado que el lector no puede rastrear. Cada archivo cierra los suyos. Hay tres orígenes válidos, y hay que decir cuál es:

1. **Fuente externa.** Artículo, tesis, libro o ficha del dataset, con autor, año y enlace o identificador, en la frase que usa el dato.
2. **Otra parte de este informe.** El archivo y la sección: las particiones de Rubén, el catálogo de Daniela, el protocolo de Fabián, el vector de Kendry.
3. **El experimento propio**, cuando la corrida ya exista: modelo, semilla, partición y métrica, tal como quedaron definidos. Hasta que esa corrida no exista, no se escribe el número. Se escribe qué resultado se va a leer y de qué corrida.

Lo que el equipo fija (por ejemplo *k* = 5, falsas alarmas al 1 % o los pesos de la decisión) se marca como **decisión de este informe** y dice por qué se fijó. No se presenta como si lo hubiera publicado otro trabajo.

Al final de cada archivo va la bibliografía de lo citado ahí: autor, año, título y enlace o identificador. En el informe unido, toda cita aparece en esa lista y toda entrada de la lista se usa al menos una vez. Una hipótesis de este proyecto se etiqueta como hipótesis. Un número tomado de un paper lleva el paper en esa misma frase.

**Información nueva.** Al escribir va a hacer falta información que hoy no está en la propuesta ni en `state_of_art.md`: un detalle del método, un dato del conjunto, una fórmula, una métrica o un resultado publicado. Esa información entra con bibliografía. No se agrega de memoria ni desde una página sin ficha. Remitir a otra sección de este informe no sustituye la cita cuando el dato nació fuera del equipo. Si una decisión del equipo se apoya en un criterio publicado, ese criterio también se cita.

Mientras Rubén no cierre el dataset, el resto puede escribir con este supuesto, y lo corrige cuando `docs/ruben.md` esté: ventanas de espectrograma obtenidas por STFT, entrenamiento solo con espectro normal, ataques sintéticos o de laboratorio reservados al test, y un barrido de SNR de −10 dB a +20 dB.

## Qué tiene que traer la ficha de cada modelo

Estas secciones van en cada archivo, en este orden, para el único modelo de esa persona. La investigación adicional va en el mismo archivo, antes o después de la ficha, según se indica en cada apartado.

1. **Por qué sirve para este problema y qué se espera que permita.** Dos bloques, los dos obligatorios:
   - **Por qué sirve.** Qué rasgo de este problema (ataque no visto, señal cerca del ruido, decisión por ventana, espectro que casi siempre es normal) hace que este modelo aporte algo que los otros de la lista no aportan igual.
   - **Qué se espera que permita.** Qué decisión o qué comparación habilita: marcar la ventana, sostener la detección cuando cae el SNR, o medir el costo en latencia. Decir en qué condiciones se espera que sirva y en cuáles no. Es una hipótesis para el experimento, no un resultado.
   - En una frase, cómo se entrena solo con lo normal, o por qué el detector de energía entra en la comparación aunque no aprenda. El argumento completo de por qué hace falta aprendizaje no supervisado lo escribe Daniela. Esta frase tiene que coincidir con ese argumento.
2. **Cómo funciona, en sencillo.** Sin dar por sabido el algoritmo. Una analogía corta y después el mecanismo real.
3. **Qué hay que hacer con él en este proyecto.** Pasos de la propuesta: con qué datos se ajusta, qué se guarda, qué se calcula en una ventana nueva y qué decisión sale.
4. **Entradas.** Forma (un número, un vector o una imagen), tamaño esperado, unidades, normalización y de qué paso del pipeline sale. Incluir un ejemplo de una ventana normal y de una ventana con ataque.
5. **Qué hace el modelo con esas entradas.** Qué aprende usando solo lo normal, cómo convierte una ventana en una puntuación y cómo esa puntuación se compara con el umbral.
6. **Hiperparámetros a comparar.** Lista con el valor de partida y el rango que se va a probar. Marcar cuáles se eligen en validación y cuáles se dejan fijos.
7. **Cómo se valida.** Cómo se aplica el protocolo común a este modelo y qué saldría mal si se hiciera una sola corrida.
8. **Costo.** Qué se espera de latencia, memoria y tiempo de ajuste, y si cabe en una decisión por ventana.
9. **Cómo responde al problema original.** Retomar los dos bloques del punto 1 con el detalle ya escrito de entradas y puntuación: detección sin etiquetas de ataque, bajo SNR y a tiempo. Una frase de fortaleza y una de límite.
10. **Referencias de lo definido y de lo obtenido.** Al lado de cada definición (entrada, puntuación, umbral, hiperparámetro) y de cada resultado (cifra de un paper o cifra de una corrida), el origen según la regla de arriba. La información que no estaba en la propuesta ni en el estado del arte lleva cita bibliográfica. La lista final solo contiene lo citado en ese archivo.

## Rubén — dataset y detector de energía

Archivo: `docs/ruben.md`

**Deficiencia que cubre.** No hay un dataset elegido ni explorado, así que nadie puede decir con qué se entrena ni si el SNR bajo y los ataques desconocidos se pueden medir. El detector de energía tampoco está cerrado como línea base: sin él no se puede mostrar si aprender aporta algo frente a un umbral de potencia.

Rubén cierra con qué datos se trabaja y redacta el modelo 1. El resto depende de la decisión del dataset, así que esta parte va primero.

### Dataset

El documento de apoyo nombra simulaciones en GNU Radio o Python, RadioML, Electrosense y capturas con SDR, pero no elige ni describe ninguno. El informe tiene que quedar con una opción principal y una de respaldo.

Hay que hacer lo siguiente:

1. **Fijar los requisitos del conjunto**, antes de mirar nombres:
   - Se puede separar un tramo solo normal para entrenar y validar.
   - Los ataques se pueden dejar fuera del ajuste y del umbral.
   - Se puede variar o estimar el SNR, o la fuerza de la interferencia frente a la señal.
   - Se conoce la frecuencia de muestreo, la banda, la duración y el formato.
   - El tamaño alcanza para varias repeticiones y para un test con más de un tipo de ataque.
   - Es obtenible sin equipo propio. Una captura real pequeña puede complementar la simulación, no sustituirla si no da para el barrido de SNR.
2. **Comparar candidatos** en una tabla: nombre, si es real o simulado, banda, qué trae de “normal”, qué ataques trae, si el SNR es controlable, tamaño aproximado, licencia y enlace. Incluir al menos una simulación reproducible y un conjunto público real. Los conjuntos pensados para clasificar interferencias con etiqueta (por ejemplo FIOT o Indoor Jamming) solo entran si se explica cómo se usarían sin enseñarle el ataque al modelo: lo normal entrena, la etiqueta de ataque se guarda para el test.
3. **Elegir uno y justificar el descarte de los demás** en un párrafo por candidato. La justificación tiene que volver al problema: ataques no vistos, bajo SNR y decisión por ventana.
4. **Explorar el elegido** (o, si todavía no se puede descargar, explorar la documentación y una muestra mínima) y reportar:
   - Cuántas capturas o cuántos segundos hay, y cómo se parten en ventanas.
   - Cómo se ve el espectro normal: ocupación, piso de ruido, si cambia a lo largo del tiempo.
   - Qué ataques hay, cuántos de cada tipo y cuáles se reservan como no vistos.
   - Si las clases están desbalanceadas y por cuánto.
   - Huecos, saturaciones, tramos sin señal y deriva entre grabaciones o entre días.
   - Dos o tres figuras que el informe va a incluir: una PSD normal, un espectrograma normal y un espectrograma con un ataque débil.
5. **Definir las particiones y dejarlas escritas:**
   - Entrenamiento: solo normal.
   - Validación: solo normal, para hiperparámetros y para el umbral de falsas alarmas.
   - Test: normal más ataques. Una parte de los tipos de ataque no se usa para elegir nada.
   - El corte respeta el tiempo. No se mezclan ventanas vecinas entre entrenamiento y test.
6. **Decir cómo se reproduce:** semilla de la simulación o identificador de las capturas, tamaño de ventana, solapamiento y versión de la herramienta.

### Modelo 1. Detector de energía con umbral adaptativo

Es la línea base. No aprende una representación: estima el piso de lo normal y marca lo que lo supera. Sirve para medir si el resto aporta algo cuando la interferencia es débil o no es un simple aumento de potencia.

En el archivo, además de la plantilla común, dejar explícito:

- La entrada es la potencia de la ventana, o la potencia por subbanda, no el espectrograma entero.
- El umbral sale de los cuantiles de la energía en validación normal, para la tasa de falsas alarmas acordada.
- “Adaptativo” significa que el piso se reestima con un tramo reciente de ventanas declaradas normales, y hay que decir cada cuántas ventanas y con qué regla se evita que un ataque largo contamine ese piso.
- Este modelo se espera débil con jamming de baja potencia, pulsado de ciclo corto y señales parecidas al ruido. Eso es justo lo que el problema pide detectar. Hay que escribirlo como hipótesis, no como resultado.

**Por qué sirve y qué se espera que permita.**

- Sirve como piso del problema: la vigilancia espectral ya usaba un umbral de energía, y el informe tiene que medir si los modelos que aprenden lo normal detectan algo que ese umbral no ve.
- Se espera que permita dos cosas. Declarar “anomalía” cuando la interferencia sube la potencia de la ventana, y dejar en evidencia los ataques del catálogo de Daniela que no se ven así (débiles, pulsados, con aspecto de ruido). No se espera que nombre el tipo de ataque ni que aguante a SNR bajo.
- No aprende. Entra en la comparación para que el resto demuestre que el no supervisado aporta algo. Esa frase tiene que coincidir con la justificación que escribe Daniela.

**Referencias.** Cada dato del conjunto (banda, duración, tamaño, licencia, si el SNR viene etiquetado) cita la ficha del dataset o el procedimiento de simulación, y esa ficha entra en la bibliografía. Lo que salga de la exploración (ocupación, desbalance, figuras) cita la muestra usada: qué archivos y qué ventana. El umbral de energía cita el trabajo del que se toma el método. Lo que sea una elección de este informe se etiqueta como tal. Si para describir el conjunto o el detector hace falta un dato que no está en la propuesta ni en el estado del arte, se busca la fuente y se agrega a la bibliografía de `docs/ruben.md`.

## Samy — réplica de MARSS

Archivo: `docs/samy.md`

**Deficiencia que cubre.** El tema pide un framework de vigilancia al estilo MARSS, y la propuesta solo lo resume en dos frases y lo deja como alternativa del modelo generativo. Falta el modelo: qué entra, qué aprende sin etiquetas de ataque, cómo puntúa una ventana y cómo se valida a bajo SNR. Sin esa ficha, el proyecto no responde al método que el propio enunciado pone en el centro.

MARSS (*Machine Learning Aided Resilient Spectrum Surveillance*) es el framework del tema: una tesis de Eli Garlick (University of British Columbia, 2024) y el artículo asociado. No hay un código oficial del que se pueda partir. La réplica es una versión de curso, escrita para que el equipo pueda implementarla después con PyTorch y scikit-learn, fiel a las dos etapas del método y explícita en lo que se simplifica.

Samy lee la tesis (repositorio abierto de la UBC) y el artículo, y baja el método a esta propuesta. La explicación va en sencillo, con la plantilla común, y además deja cerrados estos puntos.

**Las dos etapas, las dos son obligatorias.**

1. **Sacar una representación.** El espectrograma de Kendry entra a una limpieza de fondo y de ruido, y después a una red convolucional. La red se entrena solo con ventanas normales. No clasifica ataques. Aprende un vector corto que resume cómo se ve el espectro normal. En la tesis esa red se entrena con la pérdida Soft-HGR (correlación máxima de Hirschfeld–Gebelein–Rényi, en versión suave): se buscan transformaciones de lo normal que queden lo más ligadas posible entre sí, y ese es el resumen que se guarda. Hay que explicar esa pérdida con palabras, sin dar por sabido el nombre, y dejarla como la pérdida titular de la réplica.
2. **Detectar la anomalía.** Sobre ese vector se ajusta un detector de una clase, también solo con resúmenes de ventanas normales. Una ventana nueva se pasa por la misma red y el detector devuelve la puntuación. Si pasa el umbral fijado a la misma tasa de falsas alarmas que los demás modelos, se marca anomalía. Ese detector es la segunda etapa de esta réplica. No es otro modelo de la comparación.

**Qué cuenta como réplica y qué hay que declarar como simplificación.**

- La estructura se mantiene: limpieza, red convolucional, vector latente, detector no supervisado, puntuación por ventana.
- La entrada es el mismo espectrograma normalizado que usan el CAE y el modelo de Diego. No se inventa otro tamaño de imagen.
- La limpieza de fondo usa la variante de supresión que defina Kendry, y se dice si en MARSS va encendida, apagada o las dos entran a la comparación.
- Si reproducir Soft-HGR tal cual se sale del alcance, se escribe la versión simplificada, qué término de la tesis se conserva y qué se cambia. La red sigue entrenándose solo con lo normal y sigue entregando un vector. Una réplica que solo aplique un detector de una clase sobre las features hechas a mano no cuenta como MARSS: la red tiene que aprender el vector.
- El detector de la segunda etapa se elige y se justifica. Punto de partida: un detector de una clase sobre el vector de la red, o la distancia del vector al grupo de vectores normales. El umbral y las semillas son los del protocolo de Fabián. Los hiperparámetros de esta segunda etapa cuentan dentro del presupuesto de búsqueda de MARSS.

**En qué se diferencia de los otros dos modelos profundos.**

- El CAE puntúa qué tan mal reconstruye la imagen. MARSS no necesita reconstruir el espectrograma: puntúa qué tan raro es el vector que la red sacó de esa imagen.
- El modelo de Diego también comprime y reconstruye, y además regulariza el resumen interno. MARSS usa la pérdida de la tesis para describir lo normal y deja la decisión al detector de una clase puesto encima.
- Esas diferencias tienen que quedar escritas. Si no, la comparación repite tres veces la misma idea y no se sabe qué pregunta responde cada red.

**Extensión de la tesis que hay que decidir por escrito.** El trabajo original estima también *cuánta* interferencia hay, en varios niveles. La comparación común del proyecto usa solo la puntuación de anomalía, para que MARSS se mida igual que los demás. Aparte se dice si la réplica incluye esa salida de niveles: cuántos niveles, de dónde sale la intensidad (del simulador, por ejemplo la relación interferencia-señal) y que esa etiqueta no dice el tipo de ataque ni se toma de los ataques reservados como no vistos. Si los niveles se dejan fuera, se declara como trabajo futuro en un párrafo. Lo que no puede quedar fuera es la detección no supervisada en dos etapas.

**Por qué sirve y qué se espera que permita.**

- Sirve porque el enunciado pide exactamente esto: aprender una representación de lo normal, sin catálogo de ataques, y puntuar la interferencia aunque venga débil y con una forma que el sistema no vio. Las dos etapas son la razón de incluirlo, no el hecho de que sea una red.
- Se espera que permita marcar una ventana anómala a SNR bajo, también en los ataques que Daniela reserve como no vistos, y medir si esa detección cabe en el tiempo de una ventana. No se espera que diga el nombre del ataque. La comparación común usa solo la puntuación de anomalía.
- La expectativa, tomada del propio método, es que aguante mejor que el detector de energía y que PCA cuando el SNR es bajo, a costa de más latencia que los modelos tabulares. El protocolo de Fabián tiene que poder rechazar esa expectativa. El entrenamiento solo con lo normal tiene que quedar escrito en los mismos términos que la justificación del no supervisado de Daniela.

**Hiperparámetros, pocos.** Tamaño del vector latente, profundidad o ancho de la red, tasa de aprendizaje, limpieza encendida o apagada, y el parámetro principal del detector de la segunda etapa. El resto se fija antes de buscar. El número de combinaciones no puede ser mayor que el del CAE ni que el del modelo generativo de Diego: si no, un modelo gana por haber tenido más intentos.

**Referencias.** Cada pieza de la réplica (etapas, pérdida, niveles de interferencia, resultado publicado) cita la tesis o el artículo en el párrafo donde se usa, y la entrada queda en la bibliografía. Lo mínimo es la tesis de Garlick (UBC, 2024, https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512) y el artículo MARSS en IEEE. Si Soft-HGR, la red o un resultado se explican con otra fuente, esa fuente va en la frase y en la bibliografía. Lo que se simplifique se marca como simplificación de este informe y apunta al punto de la tesis que no se reproduce. Si al bajar el método al proyecto hace falta información que no está en la propuesta ni en el estado del arte, no se escribe sin esa bibliografía.

## Daniela — respuesta al problema e Isolation Forest

Archivo: `docs/daniela.md`

**Deficiencia que cubre.** La revisión pidió volver al problema original: decir cómo esta propuesta detecta interferencias desconocidas, débiles y a tiempo, y no solo describir modelos sueltos. También quedó el aviso de que una cadena de reglas estadísticas no es, por sí sola, un proyecto de aprendizaje automático. El documento de apoyo tiene la taxonomía general de interferencias, pero no la lista que el experimento va a usar ni el argumento que une datos, modelos y métricas con el enunciado.

### Cómo responde esta propuesta al tema

Redactar una sección corta, apoyada en el documento de detección y en el estado del arte, que responda con hechos:

- Qué observa el sistema (ventanas de espectro) y qué decide (normal o anomalía), enlazado con la vigilancia espectral.
- Por qué no hace falta la etiqueta del ataque para entrenar, y en qué momento del experimento sí se usa esa etiqueta (solo para medir).
- Qué significa resiliencia a bajo SNR en este informe: la curva de probabilidad de detección contra SNR, con la tasa de falsas alarmas fija.
- Qué significa tiempo real aquí: una puntuación por ventana, con latencia medida, no un sistema desplegado.
- Por qué el problema no se resuelve con una regla fija. Incluir al menos tres casos del propio tema en los que mirar “si la potencia pasa un número” no alcanza: interferencia por debajo del ruido, ráfagas cortas y señales de baja probabilidad de intercepción. Ahí es donde entran los modelos que aprenden la forma de lo normal.
- Cómo se leerá el resultado: si los modelos que aprenden no superan al detector de energía en SNR bajo, el informe lo dirá. Los seis modelos, incluida la réplica de MARSS, entran en esa lectura con la misma regla de decisión que cierra Diego.

### Por qué importa el aprendizaje no supervisado aquí

Esta sección es obligatoria. La propuesta dice que el sistema es no supervisado y no explica por qué ese es el tipo de aprendizaje que el problema pide. Hay que escribirlo con el enunciado en la mano, no como una definición genérica de “no supervisado”.

- **Qué no se tiene.** El ataque futuro no viene etiquetado. Un clasificador supervisado solo reconoce los tipos que se le mostraron en el entrenamiento, y el tema pide detectar interferencias que el sistema no conoce.
- **Qué permite.** Aprender cómo se ve el espectro legítimo, que es casi todo el tiempo, y marcar la ventana que se aparta de eso. Eso incluye un tipo de ataque que no estuvo en el diseño del experimento.
- **Qué no permite.** No pone nombre al ataque ni dice la intención de quien transmite. La decisión del proyecto es “normal o anomalía”. Nombrar el jammer sería otro problema.
- **Por qué no basta una regla.** Una cadena de umbrales sobre la potencia o sobre cuatro estadísticos también trabaja sin etiquetas de ataque, y no por eso aprende. Hay que separar las dos cosas: el detector de energía es la regla; los otros cinco modelos aprenden lo normal. El párrafo tiene que decir en qué se nota la diferencia cuando la interferencia es débil o se parece al ruido.
- **Cómo se usa la etiqueta, si existe.** Solo para medir en el test y, si Daniela lo deja escrito en el catálogo, para apartar los ataques no vistos. No para ajustar el modelo ni el umbral.
- **Cierre con los seis modelos.** Una tabla corta: modelo, qué aprende de lo normal (o qué no aprende, en el detector de energía), qué se espera que permita en este problema y qué no se espera que permita. Cada dueño redacta la fila de su modelo en su archivo; Daniela arma la tabla y comprueba que las seis filas digan lo mismo que esta sección.

### Catálogo de ataques que va a ver el experimento

Esta lista es parte de volver al problema: sin ella, “detectar ataques” no dice cuáles. No repetir la taxonomía entera del documento de apoyo. Dejar la lista que de verdad entra al test, con una fila por ataque:

| Ataque | Qué se ve en tiempo y en frecuencia | Por qué es difícil a bajo SNR | Qué rasgo tabular lo delata | ¿Se usa para diseñar features o se reserva como no visto? |
| --- | --- | --- | --- | --- |

Cubrir, como mínimo: tono continuo, barrido, ruido de banda ancha, banda parcial, pulsado y una señal débil de aspecto ruidoso. Marcar cuáles existen en el dataset de Rubén y cuáles habría que simular encima de las capturas normales.

Añadir la otra familia de anomalías del tema, aunque no sea un jammer: ausencia de una señal que debería estar, cambio de ancho de banda o de potencia de un transmisor conocido, y subida del piso de ruido. Decir cuáles entran en este proyecto y cuáles quedan fuera, con una razón.

Esta tabla es la que Kendry usa para justificar features y la que Fabián usa para el barrido de tipos de ataque. Un ataque reservado como no visto no puede ser el que se usó para inventar una feature hecha a su medida. Hay que dejar esa separación escrita.

### Modelo 3. Isolation Forest

La idea sencilla: el modelo aísla cada ventana haciendo cortes al azar en las features. Lo normal está rodeado de ventanas parecidas y cuesta aislarlo. Lo raro se separa en pocos cortes. La puntuación mide esa facilidad de aislamiento.

Cubre el hueco de un modelo clásico no lineal: PCA solo ve relaciones en línea recta, y el detector de energía solo ve potencia. Isolation Forest es el que tiene que mostrar si un conjunto de árboles, sobre el vector de features, ya separa anomalías que esos dos no ven.

Precisar en la plantilla:

- Entrada: el mismo vector tabular que PCA, después del escalado que fije Kendry.
- Se ajusta solo con ventanas normales.
- Hiperparámetros a comparar: número de árboles, tamaño de la muestra de cada árbol y la contaminación esperada. La contaminación no se calibra con ataques reales.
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
2. **Validación para elegir hiperparámetros.** Validación cruzada en *k* bloques sobre el entrenamiento normal, con *k* = 5, sin mezclar ventanas solapadas del mismo tramo en bloques distintos. El criterio de elección es la detección en un subconjunto de ataques de desarrollo, o la estabilidad del umbral, según se defina aquí. Los ataques marcados como no vistos no entran a esta elección.
3. **Umbral.** Sobre la validación normal, el umbral de cada modelo deja la misma tasa de falsas alarmas. Fijar el valor principal en 1 % y repetir el informe también al 5 %, para ver si el orden de los modelos cambia.
4. **Repeticiones.** Mínimo 5 semillas. Proponer 10 si el costo de los modelos profundos lo permite, y dejar la regla: si hay que bajar de 10, se baja para todos por igual y se escribe el motivo. Cada semilla reentrena. Se reporta media, desviación e intervalo de confianza.
5. **El mismo presupuesto de búsqueda para todos.** Definir cuántas combinaciones de hiperparámetros puede probar cada modelo, o el mismo tiempo máximo de búsqueda. Nadie afina el suyo a mano después de ver el test.
6. **Barrido de condiciones.** SNR de −10 dB a +20 dB en pasos de 5 dB, con el peso del análisis en 0 dB y por debajo. Si el dataset no trae SNR etiquetado, describir cómo se mezcla el ataque con el ruido para fabricar esos puntos. Repetir el barrido para cada tipo de ataque de la tabla de Daniela.
7. **Test final, una sola vez por semilla.** Cuando hiperparámetros y umbral ya están elegidos, se corre en el test. Ese resultado no se usa para volver a elegir.
8. **Qué se guarda de cada corrida:** semilla, partición, hiperparámetros, umbral, métricas por SNR y por ataque, latencia por ventana y memoria.

Incluir una tabla “parámetro que se compara / parámetro que se deja fijo” con una fila por modelo, usando las listas que cada integrante ponga en su archivo. La réplica de MARSS lleva su fila, con la red y el detector de la segunda etapa dentro del mismo presupuesto. Si alguna lista no llega, dejar la fila marcada como pendiente en vez de inventar un rango.

### Modelo 4. PCA por error de reconstrucción

PCA es el aprendizaje automático más simple de la comparación. Con espectro normal busca unas pocas direcciones que resumen las ventanas. Una ventana nueva se proyecta ahí y se reconstruye. Si la reconstrucción se aleja del original, la puntuación sube.

Hace falta en la comparación porque el documento lo nombra como línea base lineal y no dice con qué entrada se ajusta ni cómo se elige el número de componentes. Sin eso, no se puede saber si un modelo más complejo gana por la no linealidad o solo por estar mejor escrito.

En la plantilla hay que precisar:

- La entrada es el vector de features de Kendry, no una foto sin procesar. Decir qué pasa si se probara también el espectrograma aplanado y por qué esa variante entra o no en la comparación.
- Qué se ajusta: el número de componentes, con la varianza explicada en validación y con la detección a falsas alarmas fijas. No elegir el número de componentes en el test.
- La puntuación es el error de reconstrucción de esa ventana.
- El límite esperado: solo ve relaciones en línea recta. Sirve de puente entre el detector de energía y los modelos no lineales.

**Por qué sirve y qué se espera que permita.**

- Sirve porque el espectro normal ocupa pocas formas repetidas (bandas ocupadas, piso de ruido, ocupación estable) y una interferencia saca la ventana de ese subespacio aunque la potencia total casi no cambie. Eso es lo que un umbral de energía no mira.
- Se espera que permita una puntuación por error de reconstrucción, entrenada solo con lo normal, útil cuando la anomalía cambia la forma del espectro y no solo su energía. No se espera que separe bien un ataque débil cuya huella no es lineal, ni un patrón que solo existe en el orden temporal de la ventana.
- La fila de este modelo en la tabla de no supervisado de Daniela sale de este apartado.

**Referencias.** Si *k*, la tasa de falsas alarmas, el número de semillas o la rejilla de SNR salen de un criterio publicado, se cita ese criterio en la bibliografía. Si los fija el equipo, se etiquetan como decisión de este informe. Cada métrica que el protocolo mande reportar queda definida en palabras y con la referencia bibliográfica del método. PCA cita el criterio con el que se elige el número de componentes. No se anticipa un resultado del experimento con un número que todavía no existe: se dice qué cifra se va a leer y de qué corrida. Si el protocolo necesita una definición que no está en la propuesta ni en el estado del arte, se agrega con su bibliografía.

## Kendry — CAE y representación de los datos

Archivo: `docs/kendry.md`

**Deficiencia que cubre.** La modelación actual no dice qué variables usan los modelos. O se quedan en cuatro estadísticos de la potencia, o reciben el espectrograma entero sin justificar tamaño, normalización ni qué información se conserva. La revisión señaló justo eso: faltan features, y una imagen completa no sustituye el modelado.

### Del registro a la ventana

Describir el pipeline único, en pasos que cualquiera pueda repetir:

1. Lectura de la captura o de la simulación que eligió Rubén.
2. Particionado en ventanas, con duración, solapamiento y qué se hace en los bordes.
3. STFT: tamaño de FFT, ventana, solape y si la potencia se pasa a dB.
4. Limpieza mínima: qué se hace con saturaciones y con tramos vacíos. No borrar anomalías “porque se ven raras”.
5. Dos salidas paralelas de la misma ventana:
   - **Imagen:** espectrograma de tamaño fijo (proponer 64×64 y justificarlo frente a 128×128 por costo). Normalización calculada solo con el entrenamiento normal.
   - **Vector:** la lista de features de abajo, escalada con media y desviación del entrenamiento normal.

Escribir qué modelos consumen imagen (CAE, el modelo de Diego y la réplica de MARSS) y cuáles consumen vector (detector de energía, PCA, Isolation Forest). El detector de energía usa solo el subconjunto de features de potencia. MARSS no usa el vector hecho a mano: usa el espectrograma y aprende su propio vector. Todos parten de la misma ventana.

### Catálogo de features

Proponer un vector concreto, bastante más amplio que media, varianza, máximo y curtosis. Para cada feature: fórmula en palabras, qué ataque de la tabla de Daniela ayuda a ver y coste aproximado de calcularla. Punto de partida, para completar y podar con justificación:

- Energía total y energía por subbanda.
- Estimación del piso de ruido y cuánto se levanta la ventana sobre ese piso.
- Entropía espectral.
- Asimetría y curtosis de la PSD.
- Centroide espectral y ancho espectral.
- Relación pico a promedio y número de picos.
- Ancho de banda ocupado y fracción de bins ocupados.
- Ocupación temporal dentro de la ventana.
- Variación, a lo largo de la ventana, de la frecuencia del pico (pista de un barrido).
- Una medida simple de periodicidad o de ráfagas (pista de un pulsado).

Decir cuáles se calculan siempre y cuáles serían trampa si se diseñan mirando un ataque que se declaró no visto.

### Modelo 5. Autoencoder convolucional

La idea sencilla: la red aprende a comprimir y a reconstruir espectrogramas normales. Cuando llega una ventana distinta, la reconstrucción sale peor y el error se usa como puntuación.

El documento lo deja en un esquema de tres líneas. Falta la entrada real, la pérdida, los hiperparámetros que sí se comparan y la diferencia entre puntuar la imagen y puntuar un vector. Sin eso, el CAE no se puede comparar con PCA ni con MARSS.

Precisar:

- Entrada: el espectrograma normalizado, con el tamaño que quede fijado arriba. Decir si entra un canal (potencia) y en qué unidades.
- Entrenamiento: solo normales, pérdida de error cuadrático medio. Incluir una variante con y sin supresión del fondo, porque el documento de apoyo la deja abierta: definir qué es “supresión” en un paso reproducible.
- Esquema de la red en palabras: cuántos bloques de convolución se proponen como punto de partida, tamaño del latente a comparar y qué se deja fijo para no disparar el número de pruebas.
- Hiperparámetros a comparar, pocos y declarados: tamaño del latente, tasa de aprendizaje y número de épocas con parada temprana sobre el error de validación normal. La parada no mira ataques.
- La puntuación es el error de reconstrucción por ventana. Opcional, si cabe en el presupuesto de Fabián: comparar error global contra un mapa de error por zonas, que dice *dónde* está la anomalía.
- Costo: número de parámetros aproximado y por qué este tamaño sigue siendo evaluable en una computadora normal.

**Por qué sirve y qué se espera que permita.**

- Sirve porque un barrido, un pulso o un tono dejan una forma en el espectrograma que el vector de features aplana. El autoencoder aprende a rehacer solo las formas normales y usa el error como puntuación, sin haber visto el ataque.
- Se espera que permita detectar anomalías cuya firma es espacial en tiempo y frecuencia, también a SNR bajo si la supresión de fondo deja esa firma visible, y localizar la zona anómala si se compara el error por regiones. No se espera que sea el más rápido ni que clasifique el tipo de interferencia.
- El entrenamiento es solo con espectrogramas normales. Hay que decirlo con las mismas condiciones que la justificación del no supervisado de Daniela, y devolverle la fila de este modelo para su tabla.

**Referencias.** Cada feature lleva la fórmula y, si la definición viene de un trabajo, la cita en la misma fila y en la bibliografía. Si la define este informe, la fila lo dice. El tamaño de la STFT y del espectrograma cita la fuente o se marca como decisión. El CAE cita la pérdida y el criterio de parada. No puede quedar un nombre de feature, ni un tamaño de imagen, sin origen. Si hace falta una feature o un paso de la STFT que no está en la propuesta ni en el estado del arte, se documenta con la bibliografía de donde se toma.

## Diego — modelo generativo, validación y decisión

Archivo: `docs/diego.md`

**Deficiencia que cubre.** La propuesta dice que el ganador no se elige con una sola corrida y nombra Friedman y Nemenyi, pero no fija el nivel de significación, los intervalos ni los pesos de la decisión. También deja el quinto modelo como “VAE o autoencoder adversarial” sin elegir uno ni describirlo. Una comparación no puede incluir un modelo que sigue siendo una opción abierta.

### Modelo 6. VAE o autoencoder adversarial

Elegir **uno** como modelo titular y dejar el otro fuera de la comparación, con un párrafo de por qué ese otro no entra. No implementar los dos: el informe tiene un solo modelo generativo.

La idea sencilla, si queda el VAE: igual que el autoencoder, aprende a reconstruir lo normal, pero obliga a que el resumen interno se parezca a una distribución conocida. La puntuación puede mezclar “qué tan mal reconstruye” y “qué tan raro es ese resumen”.

La idea sencilla, si queda SAIFE: una red reconstruye la PSD normal y otra vigila que el resumen interno no se salga de la forma acordada. Lo anómalo falla en la reconstrucción. SAIFE es la referencia del documento para detección no supervisada sobre datos de espectro; si se elige el VAE, el párrafo de descarte tiene que decir qué del artículo de SAIFE queda fuera.

Precisar:

- Entrada: la misma imagen, o la misma PSD, que usa el CAE. No cambiar de representación solo para este modelo.
- Qué término extra se suma al error de reconstrucción (el término que regulariza el latente) y qué peso de ese término entra a la búsqueda de hiperparámetros.
- En qué se separa de la réplica de MARSS. Los dos aprenden un resumen de lo normal. Este modelo reconstruye la entrada y regulariza ese resumen. MARSS lleva la pérdida de la tesis y un detector de una clase encima, y entra a la misma comparación como modelo distinto.
- Límite esperado: más capacidad de detección y más costo. La hipótesis, para comprobarla con el protocolo de Fabián, es que gana a SNR bajo y pierde en latencia frente al detector de energía, PCA e Isolation Forest. Si empata o pierde contra la réplica de MARSS, el informe lo reporta con la regla de abajo.

**Por qué sirve y qué se espera que permita.**

- Sirve porque no basta con reconstruir: hace falta un resumen de lo normal que no se salga de una forma conocida. Una interferencia débil, parecida al ruido, puede colarse en el error de un autoencoder y quedar rara en ese resumen. Por eso entra un modelo generativo además del CAE y de MARSS.
- Se espera que permita una puntuación que junte reconstrucción y rareza del resumen, entrenada solo con espectro normal, y ver si eso sostiene la detección a SNR bajo en los ataques no vistos. No se espera que nombre el ataque ni que iguale la latencia de PCA o de Isolation Forest.
- La fila de la tabla de no supervisado de Daniela tiene que usar esta puntuación y estas condiciones, no las del modelo que se haya dejado fuera de la comparación.

### Cómo se valida y cómo se elige el modelo

Escribir el plan de análisis que se aplica a las repeticiones de Fabián. Esta parte cubre el hueco de decidir el modelo a ojo o con la semilla que salió mejor.

1. **Dentro de cada modelo.** Media, desviación e intervalo de confianza de cada métrica, por SNR y por tipo de ataque. Si dos semillas discrepan mucho, el informe lo muestra. No se publica la semilla que salió mejor.
2. **Entre modelos.** Prueba de Friedman sobre las repeticiones y comparación post-hoc de Nemenyi, hecha por separado en la métrica principal (detección a bajo SNR con falsas alarmas fijas). Decir el nivel de significación (0,05) antes de correr nada.
3. **Métrica principal y métricas de apoyo.** Dejarlas alineadas con el documento de apoyo:
   - Curva de probabilidad de detección contra SNR, a falsas alarmas fijas.
   - AUC-ROC y AUC-PR de la puntuación, porque el umbral no tiene que ser la única lectura y hay desbalance.
   - Tasa de falsas alarmas medida en el test, para comprobar que el umbral se cumplió.
   - Latencia por ventana, memoria, tiempo de ajuste y número de parámetros.
   - Caída de detección al pasar de los ataques usados en el diseño a los ataques no vistos.
4. **Regla de decisión, escrita antes de los resultados.** Tabla ponderada con pesos fijos: 50 % detección a bajo SNR, 20 % falsas alarmas, 20 % latencia, 10 % generalización a ataques no vistos. Normalizar cada métrica entre modelos y calcular un total. Además, un ranking promedio por condición, para ver si el ganador de la tabla ponderada pierde en algún escenario concreto.
5. **Qué queda fuera de la decisión.** Elegir el modelo por la mejor corrida, cambiar los pesos después de ver el test, o declarar ganador cuando el intervalo de las repeticiones se solapa y la prueba no separa a los modelos. En ese caso el informe reporta empate y recomienda por costo.

Cerrar con los riesgos que el documento de apoyo ya nombra, bajados a este protocolo: sesgo de simular todos los ataques, fuga de una ventana de ataque hacia el entrenamiento, umbral distinto entre modelos y deriva de lo normal entre días. Para cada riesgo, una comprobación concreta que el experimento sí hace.

**Referencias.** Friedman, Nemenyi y los intervalos citan el método en la bibliografía. Cualquier porcentaje o AUC sacado de SAIFE, de MARSS o de otro trabajo lleva la cita en esa frase y la entrada en la lista. Los pesos de la tabla se marcan como decisión de este informe. El modelo generativo elegido cita el artículo del que sale. Cuando haya resultados propios, cada cifra de la tabla final apunta a la corrida: modelo, semilla, partición y métrica definida por Fabián. Un resultado publicado que se agregue al comparar, y que no estuviera ya en la propuesta ni en el estado del arte, entra con su bibliografía. Un resultado sin esa punta queda fuera del informe.

## Orden de trabajo

El informe se estanca si todos escriben la entrada del modelo antes de saber qué dato, qué ataques y qué vector existen. El orden es este:

1. **Rubén** publica en `docs/ruben.md` la elección del dataset, la exploración y las particiones. Puede dejar el detector de energía para el mismo archivo, en una segunda pasada.
2. **Daniela** publica cómo la propuesta responde al problema, por qué hace falta aprendizaje no supervisado y el catálogo de ataques compatible con ese dataset. La tabla de los seis modelos se completa cuando cada dueño haya escrito la fila del suyo.
3. **Kendry** publica el pipeline y el vector de features, usando el catálogo de Daniela.
4. **Samy** puede leer la tesis y el artículo de MARSS desde el primer día. La ficha de la réplica se cierra cuando Kendry ya fijó el espectrograma y la supresión de fondo, porque esa es la entrada de la red.
5. **Cada integrante** completa la ficha de su único modelo con las entradas ya definidas.
6. **Fabián** cierra la tabla de hiperparámetros con lo que cada ficha propuso, incluida la de MARSS, y numera el protocolo. En el mismo archivo queda PCA.
7. **Diego** cierra validación, pruebas y regla de decisión, citando el protocolo de Fabián. Los seis modelos, réplica de MARSS incluida, entran en la prueba y en la tabla ponderada.

## Cómo se lee el informe completo

Cuando los seis archivos estén, el informe queda en este orden:

1. `docs/daniela.md` — respuesta al problema, por qué el no supervisado, ataques e Isolation Forest.
2. `docs/ruben.md` — datos, exploración, particiones y detector de energía.
3. `docs/kendry.md` — ventanas, features, espectrograma y CAE.
4. `docs/fabian.md` — PCA y protocolo experimental.
5. `docs/samy.md` — réplica de MARSS.
6. `docs/diego.md` — modelo generativo, estadística y elección del modelo.

Si más adelante se quiere un único PDF, se concatenan en ese orden y se unifica la bibliografía. Al unirla se comprueba que toda cita tenga su entrada y que toda entrada esté citada al menos una vez.

## Listo cuando

- Cada archivo en `docs/` desarrolla un solo modelo, con la plantilla completa, y dice qué deficiencia de la propuesta cierra.
- `docs/samy.md` es la réplica de MARSS en dos etapas: red convolucional entrenada solo con lo normal y detector de una clase sobre el vector, con entrada, puntuación, hiperparámetros y la diferencia frente al CAE y al modelo generativo.
- La réplica de MARSS está dentro del protocolo común: mismas particiones, misma tasa de falsas alarmas, mismas semillas y la misma regla para elegir ganador.
- `docs/daniela.md` dice cómo el conjunto de la propuesta responde al enunciado, por qué aquí hace falta aprendizaje no supervisado y qué ataques entran al test. La tabla de esa sección tiene una fila por modelo, coherente con lo que escribió cada dueño.
- Cada ficha de modelo dice por qué ese modelo sirve para este problema y qué se espera que permita, como hipótesis, no como resultado.
- Hay un dataset elegido, explorado y partido, y los otros candidatos están descartados por escrito.
- El vector de features está listado rasgo por rasgo y el espectrograma tiene tamaño y normalización.
- El protocolo tiene número de semillas, *k* de la validación, tasa de falsas alarmas, rejilla de SNR y presupuesto de búsqueda.
- La regla para declarar un ganador está escrita con pesos y con la prueba estadística, antes de depender de un resultado.
- Cualquier sección se puede leer sola y se entiende qué entra al modelo, qué hace con eso y cómo se va a saber si sirvió para el problema del espectro.
- Cada definición y cada resultado, propio o tomado de otro trabajo, tiene origen: bibliografía, otra sección de este informe o corrida (modelo, semilla, partición y métrica). Lo que fija el equipo está marcado como decisión de este informe. La información nueva, la que no estaba en la propuesta ni en el estado del arte, tiene cita bibliográfica en la frase y entrada en la lista. No queda una cifra ni una definición sin esa punta, ni una referencia en la lista que nadie use.
