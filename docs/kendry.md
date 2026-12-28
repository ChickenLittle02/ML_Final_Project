# Detección de anomalías en el espectro radioeléctrico: respuesta al problema e Isolation Forest

**Integrante:** Kendry. **Estado:** propuesta de investigación, sin resultados experimentales de RF todavía.

Este archivo cierra cuatro cosas: cómo la propuesta responde al tema 3, por qué hace falta aprendizaje no supervisado, el catálogo de ataques y la ficha del modelo 3, Isolation Forest. El dataset lo cierra `docs/ruben.md`. El vector de 12 características lo cierra `docs/daniela.md`. El protocolo lo cierra `docs/fabian.md`. El intervalo y la regla para declarar un ganador los cierra `docs/diego.md`.

La receta cerrada del banco es el generador `1.2` (`docs/ruben.md`, sección 10.8). El banco que está en disco sigue siendo el `1.1`. Isolation Forest lee los vectores calculados sobre el espectrograma ya guardado. Cuando se regenere el banco `1.2`, se leen los archivos nuevos, con la misma receta.

Lo marcado como **decisión de este informe** lo fija el equipo. Cada una de esas decisiones lleva paper o criterio escrito.

## 1. Respuesta al Tema 3

El objetivo es detectar cambios anómalos del espectro radioeléctrico sin disponer de ejemplos de todos los ataques posibles, especialmente cuando la interferencia es débil. La propuesta compara seis métodos: detector de energía, réplica de MARSS, Isolation Forest, PCA, CAE y VAE (modelo 6). MARSS combina la extracción de representaciones convolucionales de espectrogramas con Isolation Forest (Garlick, 2024; Garlick et al., 2025). SAIFE y WANDA muestran otras estrategias de detección sin etiquetas de ataque (Rajendran et al., 2018; Gusain et al., 2024).

Cada observación es una ventana de 65 536 muestras I/Q, 3,2768 ms a 20 millones de muestras por segundo, del canal 6 cubano a 2437 MHz y 20 MHz. El banco principal es la simulación de `docs/ruben.md`: ventanas sin solape, 6 000 de entrenamiento, 2 000 de validación, 6 000 de prueba y 300 de `dev_ataques` por semilla. WIRID queda como prueba de realismo, con reentrenamiento propio, y no entra al entrenamiento cubano (Rugeles, Guillén y Sampaio, 2024). Según el modelo, se consume el espectrograma \(64 \times 64\) o el vector de 12 características (`docs/daniela.md`, sección 2.4).

- \(H_0\): actividad radioeléctrica legítima y ruido habitual. En este proyecto, esa clase normal es la que cierra Rubén en `docs/ruben.md`, sección 4: Wi-Fi del canal cubano, tráfico autorizado de corto alcance o control legal de drones, y silencio. El silencio es un estado normal más, no la definición entera de \(H_0\).
- \(H_1\): presencia de una interferencia de las seis familias del catálogo de la sección 3, sumada sobre el tráfico normal. En este experimento \(H_1\) no incluye ausencia de señal esperada ni cambio de parámetros de un emisor conocido: el silencio y la ocupación variable del Wi-Fi ya son \(H_0\).

Cada modelo devuelve una puntuación \(s(x)\). Se declara \(H_1\) si \(s(x) > \tau\) y \(H_0\) en caso contrario. El umbral \(\tau\) se fija exclusivamente con ventanas normales de validación, para tasas nominales de falsas alarmas de 1 % y 5 % (`docs/fabian.md`, paso 4). El entrenamiento no usa ataques. Las etiquetas de ataque no ajustan el modelo ni el umbral. Los ataques de desarrollo, tono y banda ancha, solo se miran en la semilla 0 para elegir hiperparámetros, con el cribado y la confirmación de `docs/fabian.md`, paso 3. Los ataques no vistos no entran a esa elección.

El SNR se expresa como \(10\log_{10}(P_{\text{señal}}/P_{\text{ruido}})\). Si se mide la intensidad de la interferencia frente a ruido o frente a señal legítima, se indica la magnitud: INR o ISR. En el banco de Rubén el barrido de −10 a +20 dB, en pasos de 5 dB, es el INR del ataque, no el SNR de todo el canal (`docs/ruben.md`, sección 6; `docs/fabian.md`, paso 7). La resiliencia se mide con \(P_d\) frente a ese INR, a \(P_{fa}\) nominal fija. Tiempo real se entiende como latencia acotada por ventana, incluyendo extracción de características, puntuación y decisión. Esa latencia se compara con los 3,2768 ms de la ventana. El informe no afirma que exista un sistema desplegado.

### Por qué no basta un detector de potencia

Tandra y Sahai (2008) mostraron que, si el nivel de ruido no se conoce con exactitud, el detector de energía deja de ser fiable por debajo de cierto nivel, aunque se tomen muchas muestras. Tres situaciones motivan la comparación:

1. Interferencia débil: la variación de potencia puede resultar indistinguible de las fluctuaciones del ruido.
2. Interferencia pulsada: el promedio temporal puede diluir una ráfaga breve.
3. Señal de aspecto ruidoso: una observación puede tener potencia semejante a lo normal, aunque presente diferencias estructurales.

Son limitaciones esperadas, no garantías de que los modelos de aprendizaje funcionen mejor. Si la anomalía y la normalidad son indistinguibles en la representación, ningún modelo puede separarlas de manera fiable. Si los modelos no mejoran al detector de energía en las condiciones acordadas, se informa el resultado, conforme al criterio estadístico de Diego.

## 2. Justificación del aprendizaje no supervisado

No se conocen de antemano todos los patrones anómalos futuros. Un clasificador supervisado de categorías de ataque requiere ejemplos etiquetados de esas categorías; su generalización a ataques nuevos no está garantizada. Por ello se utiliza detección de novedad: ajustar el modelo solo con ventanas normales y detectar observaciones atípicas. Esta es una aplicación de detección de anomalías sin etiquetas de ataque, aunque la selección de datos normales requiere conocimiento previo del entorno (Liu, Ting y Zhou, 2008; Garlick, 2024; Rajendran et al., 2018).

**Qué no se tiene.** El ataque futuro no viene etiquetado. Un clasificador supervisado solo reconoce los tipos que se le mostraron en el entrenamiento, y el tema pide detectar interferencias que el sistema no conoce.

**Qué permite.** Aprender cómo se ve el espectro legítimo, que es casi todo el tiempo, y marcar la ventana que se aparta de eso. Eso incluye un tipo de ataque que no estuvo en el diseño del experimento.

**Qué no permite.** No pone nombre al ataque ni dice la intención de quien transmite. La decisión del proyecto es «normal o anomalía».

**Por qué no basta una regla.** Una cadena de umbrales sobre la potencia o sobre unos pocos estadísticos también trabaja sin etiquetas de ataque, y no por eso aprende. El detector de energía es esa regla: estima un piso y compara la potencia (`docs/ruben.md`, sección 15). Isolation Forest aprende particiones de las 12 características. PCA aprende un subespacio. El CAE y el VAE aprenden a reconstruir el espectrograma. MARSS aprende una representación con la CNN y deja la decisión a PCA e Isolation Forest. Cuando la interferencia es débil o se parece al ruido, la potencia total casi no cambia. Ahí la regla de energía tiene poco que mirar, y los otros cinco modelos pueden usar la forma del espectro, el subespacio o la reconstrucción. Esa diferencia es una hipótesis del experimento, no un resultado.

**Cómo se usa la etiqueta.** Solo para medir en el test y para apartar los ataques no vistos del catálogo. No para ajustar el modelo ni el umbral.

**Entrenar no es lo mismo que mirar un ataque para elegir o para medir.** El no supervisado de este informe significa que cada modelo ajusta pesos, bosque, PCA, piso o normalización solo con ventanas normales. Ninguna interferencia entra a ese ajuste. Aparte hay tres usos de los ataques, y ninguno reentrena el modelo:

- **Diseño de features.** El vector tabular lo cierra Daniela. Una feature hecha a la medida de una familia no vista convertiría al modelo en un detector de esa firma, aunque el bosque se siga entrenando solo con normales.
- **Elección de hiperparámetros.** En la semilla 0 se comparan configuraciones ya entrenadas con normales, midiendo detección sobre `dev_ataques`. Esas ventanas no actualizan el modelo. Después los valores se congelan.
- **Prueba.** Las seis familias aparecen una sola vez, para medir. El resultado no se usa para volver a entrenar ni para mover el umbral.

MARSS sigue la misma regla de entrenamiento: la CNN, la PCA y el Isolation Forest se ajustan solo con pares o ventanas normales (`docs/samy.md`). La tesis evaluó una sola interferencia y fijó el umbral mirando el test; esta réplica no copia esa fuga.

Una transmisión legítima novedosa también puede causar una falsa alarma.

### Tabla de los seis modelos

Cada fila sale del dueño de ese modelo. Todas las expectativas son hipótesis del proyecto.

| Modelo | Qué aprende de lo normal | Qué se espera que permita (hipótesis) | Qué no se espera que permita |
| --- | --- | --- | --- |
| 1. Detector de energía | No aprende. Estima un piso con ventanas normales y aplica un umbral (`docs/ruben.md`, sección 15.1) | Marcar anomalía cuando la interferencia sube la potencia de la ventana o de una subbanda | Aguantar a INR \(\le 0\) dB; ver el jamming de baja potencia, el pulso corto y la señal débil de aspecto ruidoso; nombrar el ataque |
| 2. Réplica de MARSS | Una CNN con Soft-HGR sobre espectrogramas normales; PCA e Isolation Forest sobre ese resumen (`docs/samy.md`, sección 1) | Marcar una ventana anómala a INR bajo, también en ataques no vistos, y medir si cabe en el tiempo de una ventana | Nombrar el ataque; detectar bien la banda ancha, que la tesis anticipa que puede confundir con ruido |
| 3. Isolation Forest | Particiones al azar de las 12 características (`docs/daniela.md`, sección 3) | Aislar combinaciones raras de features que el detector de energía y PCA no ven, con latencia todavía baja | Ver un patrón temporal que ninguna feature haya resumido; nombrar el ataque |
| 4. PCA | Un subespacio lineal de las 12 características (`docs/fabian.md`, ficha del modelo 4) | Detectar un ataque que cambia la forma del espectro, también si la potencia total casi no cambia | Capturar un patrón no lineal; ver el orden temporal; igualar al CAE en ataques débiles de patrón complejo |
| 5. CAE | A reconstruir espectrogramas normales (`docs/daniela.md`, sección 4.1) | Marcar una ventana cuya forma en tiempo y frecuencia se aleja de lo normal, también a INR bajo, si esa forma sigue visible después de restar el piso | Ser el más rápido; nombrar el tipo de ataque |
| 6. VAE | A reconstruir espectrogramas normales y a codificarlos en un latente cercano a \(N(0,I)\) (`docs/diego.md`) | Puntuación por ventana que junta reconstrucción y rareza latente; sostener la detección a INR \(\le 0\) dB, también en ataques no vistos | Nombrar el tipo de ataque; igualar la latencia de PCA o Isolation Forest |

## 3. Catálogo de anomalías

Este catálogo lo cierra este archivo. El banco generado de `docs/ruben.md` ya trae las seis familias, sumadas sobre tráfico normal. Taxonomía de partida: documento de apoyo del tema; antecedentes de vigilancia de interferencias (Garlick, 2024; Garlick et al., 2025; Gusain et al., 2024). WIRID, si se usa, entra después como prueba de realismo y no cambia este catálogo.

Hay dos papeles, y solo dos. **Desarrollo** quiere decir que esa familia puede aparecer en `dev_ataques` y servir, solo en la semilla 0, para elegir hiperparámetros. No entrena al modelo y no fija el umbral. **No visto** quiere decir que esa familia no influye en ninguna decisión: ni features hechas a su medida, ni hiperparámetros, ni umbral. Solo aparece en la prueba. En la prueba también hay muestras nuevas de las familias de desarrollo, distintas de las de `dev_ataques`, para informar por separado detección de tipos que sí entraron a la búsqueda y generalización a tipos que no influyeron en ninguna decisión.

| Familia | Qué se ve | Por qué es difícil a INR bajo | Papel |
|---|---|---|---|
| Tono continuo | Traza estrecha, frecuencia fija, dura toda la ventana | A INR bajo el pico se acerca al piso; la energía total casi no sube | Desarrollo |
| Ruido de banda ancha | Fondo elevado en unos 16 MHz | Se parece a una subida de ruido; el umbral de energía se confunde con la variación del piso | Desarrollo |
| Barrido | Un tono que recorre 5 MHz a lo largo de la ventana | En cada instante ocupa poco; el promedio de la ventana lo diluye | No visto |
| Banda parcial | Ruido de 4 MHz en una parte del canal | No sube toda la banda; un umbral de potencia total puede no verlo | No visto |
| Pulsado | Ráfagas cortas de 51,2 a 204,8 µs | Dura poco; el promedio temporal lo borra. La ventana cuenta como ataque si el pulso cae dentro, aunque no cubra el 50 % del tiempo | No visto |
| Señal débil de aspecto ruidoso | Ruido de 2 MHz, toda la ventana, parecido al fondo | Casi no cambia la potencia ni la forma gruesa del espectro | No visto |

Los anchos y las duraciones son los del generador (`docs/ruben.md`, sección 5.1). Rubén deja ahí el criterio de cada valor. Este catálogo no vuelve a fijarlos.

**Cuentas del banco generado, por semilla** (`docs/ruben.md`, sección 5): 490 ventanas de prueba por familia; 70 por cada combinación de familia e INR; 300 de `dev_ataques` (150 de tono y 150 de banda ancha, a −10, −5 y 0 dB); 980 ventanas de prueba de tipos de desarrollo y 1 960 de tipos no vistos. Esas cuentas se vuelven a comprobar cuando exista el banco `1.2`.

**Por qué este reparto.** **Decisión de este informe.** Tono y banda ancha son los dos extremos de ocupación: una raya estrecha y un ruido casi de todo el canal. Alcanzan para preguntar, antes de la prueba, si una configuración detecta algo a INR bajo. Barrido, banda parcial, pulso y señal débil son formas distintas: movimiento en frecuencia, ocupación parcial, duración corta y aspecto de ruido. Si esas cuatro no entran ni al diseño de features ni a la búsqueda, el test mide si el modelo generaliza. Reservar solo el pulso y la señal débil, o solo el barrido, dejaría demasiadas familias influyendo en el diseño. Meter las seis en desarrollo dejaría el test sin familias no vistas, y no se podría medir esa generalización.

**Features.** Ninguna feature se diseña mirando una familia no vista. Tampoco hace falta un detector dedicado de tono o de banda ancha: esas dos familias sirven para elegir hiperparámetros, no para convertir el vector en un clasificador de jammers. El vector sigue siendo un resumen de la ventana. La lista concreta la cierra Daniela: 12 características (`docs/daniela.md`, sección 3). F11, el movimiento del pico, ayuda a ver un barrido. No es un detector de barrido: no se ajusta con ataques de esa familia, y el barrido sigue siendo no visto (`docs/daniela.md`, sección 3.2).

**La señal débil no se informa como LPI.** LPI quiere decir *Low Probability of Intercept*: una señal pensada para que un receptor ajeno casi no la note, a menudo débil y con aspecto de ruido. Una forma habitual de fabricarla es DSSS, *Direct Sequence Spread Spectrum*: la potencia se reparte en una banda ancha con un código rápido, y quien no tiene el código ve algo parecido al ruido (Gusain et al., 2024). El generador no hace eso. Pone ruido filtrado de 2 MHz con aspecto de fondo (`docs/ruben.md`, sección 5.1). Eso sirve para el caso difícil del tema: interferencia débil, parecida al ruido. No sirve para afirmar que se detectó una LPI.

**Anomalías del tema que no son jammer, fuera de este experimento.**

- Ausencia de señal esperada: fuera. El silencio y los huecos entre ráfagas son \(H_0\).
- Cambio de ancho de banda o de potencia de un transmisor conocido: fuera. No hay un transmisor identificado que seguir, y la ocupación legal ya varía.
- Subida del piso de ruido: no es una familia aparte. Queda cubierta por el ruido de banda ancha.

El corto alcance y el control legal de drones forman parte de \(H_0\): su presencia no equivale a una anomalía. Se congela la representación y los hiperparámetros antes del test.

## 4. Modelo 3: Isolation Forest

### 4.1 Por qué sirve y qué se espera que permita

Isolation Forest, propuesto por Liu, Ting y Zhou en 2008 y ampliado en 2012, detecta observaciones difíciles de encontrar en el comportamiento habitual mediante particiones aleatorias. Puede separar combinaciones de características que un umbral unidimensional o un subespacio lineal no distingue. Se ajusta únicamente con las ventanas normales del proyecto.

Cubre el hueco de un modelo clásico no lineal: PCA solo ve relaciones en línea recta, y el detector de energía solo ve potencia. Isolation Forest tiene que mostrar si un conjunto de árboles, sobre el mismo vector de 12 características, ya separa anomalías que esos dos no ven.

**Hipótesis, no resultado.** Se espera que aísle combinaciones raras de features que el detector de energía y PCA dejan pasar, con latencia todavía baja. No se garantiza la detección a INR bajo: depende de que el vector conserve alguna diferencia entre \(H_0\) y \(H_1\). No reconoce un patrón temporal que ninguna feature haya resumido, y no nombra el ataque.

### 4.2 Cómo funciona en sencillo

Imaginemos varias casas próximas en un barrio y una casa aislada en el campo. Si hacemos cortes aleatorios en un mapa, normalmente hacen falta menos cortes para separar la casa aislada. Isolation Forest aplica esa idea a puntos en un espacio de características. Cada árbol selecciona aleatoriamente una variable y un punto de corte dentro de su rango observado; repite la partición en sus ramas hasta alcanzar una condición de parada. Varios árboles reducen la dependencia de un corte particular (Liu, Ting y Zhou, 2008, 2012). No es Random Forest de clasificación: no usa etiquetas, impureza de clases ni votación de categorías.

### 4.3 Qué hacer en el proyecto

1. Recibir el vector de 12 características, con el z-score de Train \(H_0\) (`docs/daniela.md`, secciones 2.3 y 3).
2. En la semilla 0, elegir `n_estimators` y `max_samples` con el cribado y la confirmación de Fabián y `dev_ataques`.
3. En cada semilla de evaluación, del 1 al 10, ajustar el bosque solo con Train \(H_0\), después del submuestreo del 90 % por tramos.
4. Calcular \(-\)`score_samples` sobre la validación normal y fijar el umbral al 1 %, y al 5 % como contraste.
5. Guardar el bosque, el escalador, la semilla, los umbrales y el *hash*.
6. Correr la prueba una sola vez. El barrido se informa por INR y por familia.

La inversión de signo sale de la convención de scikit-learn: `score_samples` da valores más bajos a lo anómalo, y este protocolo pide «mayor = más anómalo» (`docs/fabian.md`, paso 4).

### 4.4 Entradas

El modelo consume una matriz \(N \times 12\): \(N\) ventanas y las 12 características de Daniela. Una ventana nueva entra como un vector de 12 números. No recibe muestras I/Q, etiquetas ni el espectrograma entero. Las 12 características se calculan sobre el espectrograma guardado, el mismo que leen el CAE, el VAE y MARSS.

| ID | Nombre | Qué ayuda a ver |
| :---: | :--- | :--- |
| F1 | Energía total | subida de potencia de banda ancha |
| F2 | Elevación sobre el piso | cuánto se levanta la ventana sobre el piso ya restado |
| F3 | Entropía espectral | un tono concentra la masa; el ruido la reparte |
| F4 | Asimetría de \(P(f)\) | un lado de la banda más cargado que el otro |
| F5 | Curtosis de \(P(f)\) | un pico estrecho frente al resto |
| F6 | Centroide espectral | desplazamiento de la masa en frecuencia |
| F7 | Ancho efectivo | ocupación ancha o estrecha |
| F8 | Pico a promedio | un tono o un pulso frente a la media |
| F9 | Número de picos | varias rayas en la banda |
| F10 | Fracción de franjas ocupadas | ocupación parcial de la banda |
| F11 | Movimiento del pico | un barrido mueve el pico; un tono lo deja quieto |
| F12 | Factor de ráfaga | ráfagas cortas frente a una ocupación estable |

La cuenta de cada fila está en `docs/daniela.md`, sección 3.2. Este archivo no redefine el vector.

**Z-score.** Las 12 características se calculan primero en su unidad natural. Después se aplica el z-score con media y desviación de Train \(H_0\). **Criterio.** Isolation Forest corta por variable, así que una transformación afín positiva no cambia el orden de los cortes. Aun así lee el mismo vector escalado que PCA (`docs/daniela.md`, sección 2.4). Si cada modelo escalara distinto, la diferencia entre PCA y el bosque mezclaría el modelo con la entrada. No se normaliza cada ventana por su cuenta: eso borraría un cambio de potencia que el detector tiene que ver. Si una característica queda constante en Train \(H_0\), se declara el fallo y no se divide por cero. Si una ventana trajera un valor no finito, se declara el fallo y no se imputa en silencio (`docs/daniela.md`, sección 2).

MARSS usa vectores latentes extraídos de espectrogramas mediante una CNN, no estas 12 características (Garlick, 2024). Esa diferencia es la que permite preguntar cuánto aporta aprender la representación. SAIFE trabaja sobre PSD y WANDA investiga detección sin etiquetas de señales RF de baja probabilidad de intercepción; son antecedentes del problema, no la entrada de este modelo.

#### 4.4.1 Aplicación al banco

- **Banco principal:** simulación del canal Wi-Fi cubano, canal 6, 20 MHz, 20 millones de muestras por segundo. Receta `1.2`; disco `1.1` hasta regenerar. \(H_0\) es Wi-Fi, corto alcance autorizado o control legal de drones, y silencio.
- **Datos de prueba:** el catálogo de la sección 3, con ataques sumados sobre tráfico normal. Las familias no vistas no se usan para construir características ni para elegir hiperparámetros. `dev_ataques` solo tiene tono y banda ancha.
- **Particiones, por semilla:** 6 000 de entrenamiento solo normal, 2 000 de validación solo normal, 6 000 de prueba (3 060 normales y 2 940 con ataque) y 300 de desarrollo. El corte es temporal. No hay solape entre ventanas.
- **Prueba de realismo:** WIRID, si hay tiempo, se reentrena aparte a 15 millones de muestras por segundo. El modelo cubano no lee esas ventanas.
- **Unidades de partida:** dB respecto del piso estimado con Train \(H_0\). Después entra el z-score del vector.

### 4.5 Qué aprende y cómo procesa los datos

En el ajuste se toma una submuestra de \(\psi\) ventanas para cada árbol, se eligen características y cortes aleatorios, y se construyen nodos y ramas. Cambian la estructura del árbol, los umbrales de sus nodos y las hojas. No hay pesos neuronales, descenso de gradiente, épocas ni función de pérdida que optimizar. Al terminar, el bosque queda congelado.

En inferencia se recorre cada árbol con el vector nuevo. Se obtiene la longitud de camino \(h(x)\), con una corrección cuando una hoja contiene varias muestras. La formulación original usa (Liu, Ting y Zhou, 2008, 2012):

\[
s(x)=2^{-E[h(x)]/c(\psi)}
\]

\[
c(n)=2H_{n-1}-2(n-1)/n,\quad n>1
\]

\(H\) es el número armónico y \(c(n)\) normaliza la longitud de camino esperada; \(c(1)=0\). Los caminos cortos producen puntuaciones mayores. La puntuación es un grado de rareza, no una probabilidad calibrada de ataque. En scikit-learn `score_samples` tiene el signo contrario; por ello se emplea \(-\)`score_samples`.

### 4.6 Hiperparámetros

La búsqueda sigue el presupuesto de `docs/fabian.md`: 9 combinaciones, cribado de un pliegue y confirmación de las 4 mejores en los 5 pliegues. Isolation Forest no recorre épocas.

| Parámetro | Receta de partida | Se busca | Fijo |
|---|---|---|---|
| `n_estimators` | 100 | 100, 200, 300 | |
| `max_samples` | 256 | 128, 256, 512 | |
| `contamination` | `auto` | | `auto` |
| `max_features` | 1,0 | | 1,0 |
| `bootstrap` | False | | False |
| `random_state` | la semilla del protocolo | | la semilla de esa corrida |

Fuente del significado de parámetros: documentación de scikit-learn. Receta de partida: Liu, Ting y Zhou (2008) usan 100 árboles y una submuestra de 256.

**Por qué 100, 200 y 300 árboles.** **Decisión de este informe.** El artículo usa 100 como valor de partida. 200 y 300 preguntan si la puntuación se estabiliza con más árboles, a costa de latencia. Por encima de 300 el bosque tabular dejaría de ser el modelo barato de la comparación frente a PCA y al detector de energía.

**Por qué 128, 256 y 512.** **Decisión de este informe.** El artículo recomienda 256: con esa submuestra el aislamiento ya se estabiliza, y subirla aporta poco y cuesta más (Liu, Ting y Zhou, 2008, sección 4). Con 6 000 ventanas de entrenamiento, y con 5 400 después del submuestreo del 90 %, los tres valores caben. 128 es una muestra más corta. 512 pregunta si este banco necesita más que el valor del artículo. `max_samples="auto"` en scikit-learn usa \(\min(256, n)\), así que con este banco no aporta un valor distinto de 256.

**Por qué no se busca `contamination`.** **Decisión de este informe.** Con \(-\)`score_samples` y el umbral del protocolo, `contamination` cambia el `offset_` interno y no la puntuación. Buscarla gastaría combinaciones sin cambiar el detector. El umbral sale de la validación normal, no de una contaminación supuesta.

**Por qué `max_features = 1` y `bootstrap = False`.** El artículo submuestrea sin reemplazo (Liu, Ting y Zhou, 2008). Con \(d = 12\), usar todas las características en cada árbol es barato y deja el azar en el corte, no en un subconjunto de columnas. MARSS deja `max_features = 1` y `bootstrap = False` iguales. `max_samples` en MARSS queda fijo en 256, porque su presupuesto ya está en 20 (`docs/samy.md`, sección 6). Aquí sí se busca `max_samples`, porque el bosque es el modelo entero.

Eso da \(3 \times 3 = 9\) combinaciones. Caben en el tope de 20.

### 4.7 Validación y salida

Se sigue el protocolo de `docs/fabian.md` y el análisis de `docs/diego.md`:

- Semilla 0: cribado de un pliegue sobre las 9 combinaciones; confirmación de las 4 mejores en cinco bloques temporales; detección sobre `dev_ataques`, tono y banda ancha a −10, −5 y 0 dB.
- Semillas 1 a 10: reentrenar la configuración congelada, umbral al 1 % y al 5 %, prueba una sola vez.
- Diez semillas de evaluación, mínimo cinco, igual para todos.
- Los ataques no vistos no entran a la elección. El umbral sale solo de la validación normal.

\[
\tau_\alpha = s_{(\lceil(1-\alpha)N\rceil)}
\]

Si \(s(x) > \tau\), la ventana es anómala. El cuantil empírico aproxima la tasa deseada. Con 2 000 ventanas de validación, el umbral al 1 % se apoya en unas 20 alarmas (`docs/fabian.md`, paso 4). En test se informa la \(P_{fa}\) obtenida.

En test se registran \(P_d\), \(P_{fa}\), AUROC, AUC-PR, resultados por familia y por INR, latencia, memoria y tiempo de ajuste. Se informan media, desviación e intervalo bootstrap (`docs/diego.md`). La latencia incluye la lectura del vector ya calculado y la puntuación. No se informan cifras hasta realizar las corridas.

```python
import numpy as np
from sklearn.ensemble import IsolationForest

# X_train, X_val, X_test: 12 características ya con z-score de Train H0.
# 100 y 256 son la receta de partida. La ganadora sale del cribado y la confirmación.
# random_state es la semilla de esa corrida, no un valor fijo 42.
model = IsolationForest(
    n_estimators=100,
    max_samples=256,
    contamination="auto",
    max_features=1.0,
    bootstrap=False,
    random_state=seed,
)
model.fit(X_train)
val_scores = -model.score_samples(X_val)
# El umbral sigue la fórmula de docs/fabian.md, paso 4.
test_scores = -model.score_samples(X_test)
```

Esqueleto de la API. No sustituye el protocolo completo ni el dataset. Si el pipeline ya entrega el vector escalado, no se vuelve a ajustar el z-score.

### 4.8 Costo y requisitos de ejecución

El algoritmo original aprovecha el submuestreo (Liu, Ting y Zhou, 2008, 2012). Como aproximación, para \(M\) árboles y \(\psi\) muestras por árbol, construir el bosque requiere del orden de \(M\psi\log\psi\); puntuar una ventana, del orden de \(M\log\psi\). Se suma el costo de leer el vector ya calculado.

| Recurso | Recomendación para este banco |
|---|---|
| CPU | Cualquier laptop. Isolation Forest de scikit-learn no pide GPU |
| RAM | 8 GB. Una matriz de 6 000 \(\times\) 12 en float64 ocupa menos de 1 MB |
| Disco | El banco se lee por semilla y por partición. Conviene guardar los vectores y no cargar todo el I/Q en RAM |
| Software | Python 3.9 o superior, NumPy y scikit-learn |

La latencia por ventana todavía no está medida. Se medirá en la corrida, con lote de 1, en la misma máquina que los demás modelos (`docs/fabian.md`, paso 9). Hubo una prueba de humo con datos tabulares artificiales, en scikit-learn 1.8.0, que comprobó el ajuste y el cálculo de puntuaciones. Esa prueba no acredita rendimiento ni latencia sobre el banco de espectro.

### 4.9 Cómo responde al problema original

**Qué aporta.** Aprende particiones de las 12 características normales sin etiquetas de ataque y da una puntuación por ventana. Permite ver si la no linealidad, sobre el mismo vector que PCA, detecta ataques que la regla de energía y el subespacio lineal dejan pasar.

**Límites.** Si los cambios anómalos no quedan en las 12 características, el bosque no puede recuperarlos. Un cambio legítimo del entorno puede elevar las falsas alarmas. No mira el orden dentro de la ventana, salvo lo que F11 y F12 ya resumen.

**Hipótesis a comprobar.** Isolation Forest supera al detector de energía y a PCA en ataques que combinan varias features de forma rara, a INR \(\le 0\) dB. Pierde frente al CAE cuando el patrón solo existe en la imagen tiempo-frecuencia.

**Fila para la tabla de la sección 2.** Ya está copiada arriba: modelo 3.

### 4.10 Desarrollo del modelo

1. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2008). Isolation Forest. *2008 Eighth IEEE International Conference on Data Mining*, 413–422. https://doi.org/10.1109/ICDM.2008.17
2. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2012). Isolation-based anomaly detection. *ACM Transactions on Knowledge Discovery from Data*, 6(1). https://doi.org/10.1145/2133360.2133363
3. Hariri, S., Carrasco Kind, M. y Brunner, R. J. (2021). Extended Isolation Forest. *IEEE Transactions on Knowledge and Data Engineering*, 33(4), 1479–1489. https://doi.org/10.1109/TKDE.2019.2947676
4. Garlick, E., Hesham, N., Hassan, M. Z., Ahmed, I., Chaaban, A. y Hossain, M. J. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. *IEEE Transactions on Machine Learning in Communications and Networking*, 3, 814–834. https://doi.org/10.1109/TMLCN.2025.3585849
5. Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016

## 5. Decisiones y origen

| Decisión | Origen |
| --- | --- |
| \(H_0\), particiones, INR, anchos de los ataques | `docs/ruben.md`, secciones 4, 5 y 6 |
| Receta `1.2`, disco `1.1` | `docs/ruben.md`, sección 10.8 |
| Vector de 12 y z-score de Train \(H_0\) | `docs/daniela.md`, secciones 2.3, 2.4 y 3 |
| Catálogo, papeles de desarrollo y no visto, LPI, anomalías que no son jammer | Sección 3 de este archivo |
| Umbral, semillas, cribado, 90 %, registro | `docs/fabian.md` |
| Intervalo bootstrap y pruebas | `docs/diego.md` |
| Isolation Forest y puntuación por longitud de camino | Liu, Ting y Zhou (2008, 2012) |
| \(-\)`score_samples` | Documentación de scikit-learn; `docs/fabian.md`, paso 4 |
| Rejilla de 9; `contamination` fija; `max_features`; `bootstrap` | Liu, Ting y Zhou (2008) para 100 y 256; criterio de la sección 4.6 para el resto |
| 1 % y 5 % | `docs/fabian.md`, paso 4 |

**Resultados.** Todavía no hay corridas de este modelo sobre el banco. Cuando existan, cada cifra apunta a la corrida: modelo, semilla, partición y métrica.

## 6. Verificación

- [x] El catálogo cierra las seis familias, el papel de cada una y las anomalías que no son jammer.
- [x] Isolation Forest lee las 12 características de Daniela, con el mismo z-score que PCA.
- [x] La rejilla queda en 9 combinaciones. `contamination` no se busca.
- [x] La tabla de los seis modelos copia la fila de cada dueño.
- [x] El barrido se informa por INR. El banco se nombra como receta `1.2` y disco `1.1`.
- [x] Cada decisión de este archivo tiene paper o criterio escrito.

## Bibliografía

1. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2008). Isolation Forest. *2008 Eighth IEEE International Conference on Data Mining*, 413–422. https://doi.org/10.1109/ICDM.2008.17
2. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2012). Isolation-based anomaly detection. *ACM Transactions on Knowledge Discovery from Data*, 6(1). https://doi.org/10.1145/2133360.2133363
3. Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. Tesis de maestría, University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
4. Garlick, E. et al. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. IEEE. https://ieeexplore.ieee.org/document/11068948/
5. Rajendran, S., Meert, W., Lenders, V. y Pollin, S. (2018). SAIFE: Unsupervised wireless spectrum anomaly detection with interpretable features. https://arxiv.org/abs/1807.08316
6. Gusain, A. et al. (2024). Automated and blind detection of low probability of intercept RF anomaly signals. MIT DSpace. https://dspace.mit.edu/handle/1721.1/158078
7. Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
8. Scikit-learn developers. IsolationForest. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html
9. Rugeles, J., Guillén, E. y Sampaio Cardoso, L. (2024). WiFi 2.4 GHz jamming attack scenario P2 measurements using ADALM Pluto and Maia SDR. Zenodo. https://doi.org/10.5281/zenodo.10456777
10. Tandra, R. y Sahai, A. (2008). SNR walls for signal detection. *IEEE Journal of Selected Topics in Signal Processing*, 2(1), 4–17. https://doi.org/10.1109/JSTSP.2007.914879
11. Dataset, particiones, INR y detector de energía: `docs/ruben.md`.
12. Representación, vector de 12 y CAE: `docs/daniela.md`.
13. Protocolo experimental y PCA: `docs/fabian.md`.
14. Réplica de MARSS: `docs/samy.md`.
15. VAE, intervalo y pruebas: `docs/diego.md`.
16. Hariri, S., Carrasco Kind, M. y Brunner, R. J. (2021). Extended Isolation Forest. *IEEE Transactions on Knowledge and Data Engineering*, 33(4), 1479–1489. https://doi.org/10.1109/TKDE.2019.2947676
17. Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016
