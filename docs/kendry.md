# Detección de anomalías en el espectro radioeléctrico: respuesta al problema e Isolation Forest

**Integrante:** Kendry. **Estado:** propuesta de investigación, sin resultados experimentales de RF todavía.

Este archivo cierra cuatro cosas: cómo la propuesta responde al tema 3, por qué hace falta aprendizaje no supervisado, el catálogo de ataques y la ficha del modelo 3, Isolation Forest. El dataset lo cierra `docs/ruben.md`. El vector de 12 características lo cierra `docs/daniela.md`. El protocolo lo cierra `docs/fabian.md`. El intervalo y la regla para declarar un ganador los cierra `docs/diego.md`. Lo que comparten los seis modelos está en `docs/contrato.md`, y aquí se cita.

La receta cerrada del banco es el generador `1.2` (`docs/ruben.md`, sección 10.7). El banco que está en disco sigue siendo el `1.1`. Isolation Forest lee el vector que `scripts/build_features.py` calcula sobre el espectrograma guardado (`docs/contrato.md`, cláusula 7). Cuando se regenere el banco `1.2`, se leen los archivos nuevos, con la misma receta.

Lo marcado como **decisión de este informe** lo fija el equipo. Cada una de esas decisiones lleva paper o criterio escrito.

## 1. Respuesta al Tema 3

El objetivo es detectar cambios anómalos del espectro radioeléctrico sin disponer de ejemplos de todos los ataques posibles, especialmente cuando la interferencia es débil. La propuesta compara seis métodos: detector de energía, réplica de MARSS, Isolation Forest, PCA, CAE y VAE (modelo 6). MARSS combina la extracción de representaciones convolucionales de espectrogramas con Isolation Forest (Garlick, 2024; Garlick et al., 2025). SAIFE y WANDA muestran otras estrategias de detección sin etiquetas de ataque (Rajendran et al., 2018; Gusain et al., 2024).

Cada observación es una ventana de 3,2768 ms del canal 6 cubano. El único banco es la simulación de `docs/ruben.md`; el canal, las cinco particiones y los archivos están en `docs/contrato.md`, cláusula 3. La prueba son dos archivos por semilla: `test_normal`, con 3 060 ventanas normales, y `test_attack`, con 2 940 ventanas con ataque. Esta etapa no tiene prueba con captura real, y eso se declara como límite (`docs/contrato.md`, cláusula 3.7). Según el modelo, se consume el espectrograma \(64 \times 64\) o el vector de 12 características (`docs/daniela.md`, sección 2.4).

- \(H_0\): actividad radioeléctrica legítima y ruido habitual. En este proyecto, esa clase normal es la que cierra Rubén en `docs/ruben.md`, sección 4: Wi-Fi del canal cubano, tráfico autorizado de corto alcance o control legal de drones, y silencio. El silencio es un estado normal más, no la definición entera de \(H_0\).
- \(H_1\): presencia de una interferencia de las seis familias del catálogo de la sección 3, sumada sobre el tráfico normal. En este experimento \(H_1\) no incluye ausencia de señal esperada ni cambio de parámetros de un emisor conocido: el silencio y la ocupación variable del Wi-Fi ya son \(H_0\).

Cada modelo devuelve una puntuación \(s(x)\). Se declara \(H_1\) si \(s(x) > \tau\) y \(H_0\) en caso contrario. El umbral \(\tau\) se fija exclusivamente con ventanas normales de validación, para tasas nominales de falsas alarmas de 1 % y 5 % (`docs/contrato.md`, cláusula 8). El entrenamiento no usa ataques. Las etiquetas de ataque no ajustan el modelo ni el umbral. Los ataques de desarrollo, tono y banda ancha, solo se miran en la semilla 0 para elegir hiperparámetros, con el presupuesto y el método de `docs/contrato.md`, cláusula 9. Los ataques no vistos no entran a esa elección.

El SNR se expresa como \(10\log_{10}(P_{\text{señal}}/P_{\text{ruido}})\). Si se mide la intensidad de la interferencia frente a ruido o frente a señal legítima, se indica la magnitud: INR o ISR. En el banco de Rubén el barrido de −10 a +20 dB, en pasos de 5 dB, es el INR del ataque, no el SNR de todo el canal (`docs/ruben.md`, sección 6; `docs/fabian.md`, paso 7). La resiliencia se mide con \(P_d\) frente a ese INR, a \(P_{fa}\) nominal fija. Tiempo real se entiende como latencia acotada por ventana, medida como fija `docs/contrato.md`, cláusula 12. Esa latencia se compara con los 3,2768 ms de la ventana. El informe no afirma que exista un sistema desplegado.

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

**Por qué no basta una regla.** Una cadena de umbrales sobre la potencia o sobre unos pocos estadísticos también trabaja sin etiquetas de ataque, y no por eso aprende. El detector de energía es esa regla: parte del piso ya restado y compara la potencia (`docs/ruben.md`, sección 15). Isolation Forest aprende particiones de las 12 características. PCA aprende un subespacio. El CAE y el VAE aprenden a reconstruir el espectrograma. MARSS aprende una representación con la CNN y deja la decisión a PCA e Isolation Forest. Cuando la interferencia es débil o se parece al ruido, la potencia total casi no cambia. Ahí la regla de energía tiene poco que mirar, y los otros cinco modelos pueden usar la forma del espectro, el subespacio o la reconstrucción. Esa diferencia es una hipótesis del experimento, no un resultado.

**Cómo se usa la etiqueta.** Para tres cosas: apartar los ataques no vistos del catálogo, elegir hiperparámetros en la semilla 0 con las dos familias de desarrollo, y medir en la prueba. No para ajustar el modelo, la normalización ni el umbral.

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
| 1. Detector de energía | No aprende. Parte del piso que el banco ya trae restado y aplica un umbral (`docs/ruben.md`, sección 15.1) | Marcar anomalía cuando la interferencia sube la potencia de la ventana o de una subbanda | Aguantar a INR \(\le 0\) dB; ver el jamming de baja potencia, el pulso corto y la señal débil de aspecto ruidoso; nombrar el ataque |
| 2. Réplica de MARSS | Una CNN con Soft-HGR sobre espectrogramas normales; PCA e Isolation Forest sobre ese resumen (`docs/samy.md`, sección 1) | Marcar una ventana anómala a INR bajo, también en ataques no vistos, y medir si cabe en el tiempo de una ventana | Nombrar el ataque; detectar bien la banda ancha, que la tesis anticipa que puede confundir con ruido |
| 3. Isolation Forest | Particiones al azar de las 12 características (`docs/daniela.md`, sección 3) | Aislar combinaciones raras de features que el detector de energía y PCA no ven, con latencia todavía baja | Ver un patrón temporal que ninguna feature haya resumido; nombrar el ataque |
| 4. PCA | Un subespacio lineal de las 12 características (`docs/fabian.md`, ficha del modelo 4) | Detectar un ataque que cambia la forma del espectro, también si la potencia total casi no cambia | Capturar un patrón no lineal; ver el orden temporal; igualar al CAE en ataques débiles de patrón complejo |
| 5. CAE | A reconstruir espectrogramas normales (`docs/daniela.md`, sección 4.1) | Marcar una ventana cuya forma en tiempo y frecuencia se aleja de lo normal, también a INR bajo, si esa forma sigue visible después de restar el piso | Ser el más rápido; nombrar el tipo de ataque |
| 6. VAE | A reconstruir espectrogramas normales y a codificarlos en un latente cercano a \(N(0,I)\) (`docs/diego.md`) | Puntuación por ventana que junta reconstrucción y rareza latente; sostener la detección a INR \(\le 0\) dB, también en ataques no vistos | Nombrar el tipo de ataque; igualar la latencia de PCA o Isolation Forest |

## 3. Catálogo de anomalías

Este catálogo lo cierra este archivo. El banco generado de `docs/ruben.md` ya trae las seis familias, sumadas sobre tráfico normal. Taxonomía de partida: documento de apoyo del tema; antecedentes de vigilancia de interferencias (Garlick, 2024; Garlick et al., 2025; Gusain et al., 2024).

Hay dos papeles, y solo dos. **Desarrollo** quiere decir que esa familia puede aparecer en `dev_ataques` y servir, solo en la semilla 0, para elegir hiperparámetros. No entrena al modelo y no fija el umbral. **No visto** quiere decir que esa familia no influye en ninguna decisión: ni features hechas a su medida, ni hiperparámetros, ni umbral. Solo aparece en la prueba. En la prueba también hay muestras nuevas de las familias de desarrollo, distintas de las de `dev_ataques`, para informar por separado detección de tipos que sí entraron a la búsqueda y generalización a tipos que no influyeron en ninguna decisión.

| Familia | Qué se ve | Por qué es difícil a INR bajo | Papel |
|---|---|---|---|
| Tono continuo | Traza estrecha, frecuencia fija, dura toda la ventana | A INR bajo el pico se acerca al piso; la energía total casi no sube | Desarrollo |
| Ruido de banda ancha | Fondo elevado en unos 16 MHz | Se parece a una subida de ruido; el umbral de energía se confunde con la variación del piso | Desarrollo |
| Barrido | Un tono que recorre 5 MHz a lo largo de la ventana | En cada instante ocupa poco; el promedio de la ventana lo diluye | No visto |
| Banda parcial | Ruido de 4 MHz en una parte del canal | No sube toda la banda; un umbral de potencia total puede no verlo | No visto |
| Pulsado | Ráfagas cortas de 51,2 a 204,8 µs | Dura poco; el promedio temporal lo borra. La ventana cuenta como ataque porque se le sumó un ataque (`docs/contrato.md`, cláusula 1) | No visto |
| Señal débil de aspecto ruidoso | Ruido de 2 MHz, toda la ventana, parecido al fondo | Casi no cambia la potencia ni la forma gruesa del espectro | No visto |

Los anchos y las duraciones son los del generador (`docs/ruben.md`, sección 5.1). Rubén deja ahí el criterio de cada valor. Este catálogo no vuelve a fijarlos.

**Cuentas del banco generado, por semilla** (`docs/ruben.md`, sección 5): 490 ventanas de prueba por familia; 70 por cada combinación de familia e INR; 300 de `dev_ataques` (150 de tono y 150 de banda ancha, a −10, −5 y 0 dB, sobre ventanas normales nuevas); 980 ventanas de prueba de tipos de desarrollo y 1 960 de tipos no vistos. Esas cuentas se vuelven a comprobar cuando exista el banco `1.2`.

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

1. Leer el vector de 12 características, sin z-score, de `<partición>_feat.npy` (`docs/contrato.md`, cláusula 7).
2. En la semilla 0, fijar `n_estimators` con la curva de estabilidad y buscar `max_samples` (sección 4.6).
3. En cada semilla de evaluación, de la 1 a la 10, ajustar el z-score y el bosque con el mismo subconjunto de `train`: el submuestreo del 90 % por tramos, con el sorteo común (`docs/contrato.md`, cláusulas 6 y 13).
4. Calcular \(-\)`score_samples` sobre `val` y fijar el umbral al 1 %, y al 5 % como contraste (`docs/contrato.md`, cláusula 8).
5. Guardar el bosque, el escalador, la semilla, los umbrales y el *hash*.
6. Correr la prueba una sola vez, sobre `test_normal` y `test_attack`. El barrido se informa por INR y por familia.

La inversión de signo sale de la convención de scikit-learn: `score_samples` da valores más bajos a lo anómalo, y el contrato pide «mayor = más anómalo» (`docs/contrato.md`, cláusula 8).

### 4.4 Entradas

El modelo consume una matriz \(N \times 12\): \(N\) ventanas y las 12 características de Daniela. Una ventana nueva entra como un vector de 12 números. No recibe muestras I/Q, etiquetas ni el espectrograma entero. Las 12 características se calculan sobre el espectrograma guardado, el mismo que leen el CAE, el VAE y MARSS.

La lista F1 a F12, la cuenta de cada una y qué ayuda a ver están en `docs/daniela.md`, sección 3.2. Este archivo no redefine el vector.

**Z-score.** La media y la desviación son parte del modelo: se ajustan con las mismas ventanas que el bosque. En la validación cruzada, con los 4 bloques de ajuste de cada pliegue; en las semillas 1 a 10, con el subconjunto de `train` de esa corrida (`docs/contrato.md`, cláusula 6).

**Por qué escalar, si al bosque no le hace falta.** Isolation Forest corta una variable cada vez, en un punto al azar entre el mínimo y el máximo que ve el nodo. Restar una constante y dividir por un número positivo mueve los cortes junto con los datos, así que la partición es la misma. Se escala para que lea la misma entrada que PCA, que sí lo necesita. Si cada modelo escalara distinto, la diferencia entre los dos mezclaría el modelo con la entrada. Si una característica queda constante en las ventanas de ajuste, se declara el fallo y no se divide por cero. Si una ventana trae un valor no finito, se declara el fallo y no se imputa en silencio (`docs/daniela.md`, sección 2).

MARSS usa vectores latentes extraídos de espectrogramas mediante una CNN, no estas 12 características (Garlick, 2024). Esa diferencia es la que permite preguntar cuánto aporta aprender la representación. SAIFE trabaja sobre PSD y WANDA investiga detección sin etiquetas de señales RF de baja probabilidad de intercepción; son antecedentes del problema, no la entrada de este modelo.

#### 4.4.1 Aplicación al banco

- **Banco:** el de `docs/contrato.md`, cláusula 3. Receta `1.2`; en disco, `1.1` hasta regenerar.
- **Ajuste:** solo `train`, que es normal. En la semilla 0 son 4 800 ventanas por pliegue; en las semillas 1 a 10, unas 5 400.
- **Umbral:** solo `val`, 2 000 ventanas normales.
- **Elección:** `dev_ataques`, que solo tiene tono y banda ancha. Las familias no vistas no se usan para construir características ni para elegir hiperparámetros.
- **Prueba:** `test_normal` y `test_attack`, con el catálogo de la sección 3.
- **Unidades de partida:** dB sobre el piso, que ya viene restado en el banco (`docs/contrato.md`, cláusula 5). Después entra el z-score del vector.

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

La versión anterior de esta ficha tenía una rejilla de 9 combinaciones: tres valores de `n_estimators` por tres de `max_samples`. Se había recortado para caber en un tope común de 20. Ahora el espacio lo fija el modelo y el presupuesto lo fija la comparación (`docs/contrato.md`, cláusula 9).

| Parámetro | Receta de partida | Valor o espacio | Origen |
| :--- | :--- | :--- | :--- |
| `max_samples` | 256 | Entero entre 64 y 1 024, en escala logarítmica | Buscado |
| `n_estimators` | 100 | El menor valor en que la puntuación se estabiliza, entre 50, 100, 200 y 400 | Fijado por criterio |
| `max_features` | `1.0` | `1.0` | Heredado con argumento |
| `bootstrap` | `False` | `False` | Heredado con argumento |
| `contamination` | `auto` | `auto` | Fijado por criterio |
| `random_state` | La semilla de la corrida | La semilla de la corrida | Fijado por criterio |

El significado de cada parámetro es el de scikit-learn (Pedregosa et al., 2011; documentación de `IsolationForest`).

**Cómo se busca.** Optuna (Akiba et al., 2019), con el muestreador TPE, los \(N = 50\) intentos comunes y los 5 pliegues desde el principio, porque un intento cuesta segundos. No hace falta cribado. La receta de partida se encola como intento 0, con semilla fija del muestreador, y se guarda el estudio completo. Se elige por \(P_d\) media en `dev_ataques` con la falsa alarma controlada (`docs/contrato.md`, cláusulas 9 y 10).

**Por qué 50 intentos para un solo parámetro.** El espacio son 961 enteros, así que 50 intentos no lo agotan. Con menos quizá bastaría, pero los seis modelos reciben el mismo presupuesto y aquí un intento es barato. Con un solo parámetro, además, el estudio guardado se puede dibujar como una curva: \(P_d\) en `dev_ataques` frente a `max_samples`. Si la curva es plana, el informe dice que ese valor apenas importa en este banco.

**Por qué `max_samples` entre 64 y 1 024.** Decide cuántas ventanas normales ve cada árbol y hasta qué profundidad crece: el límite es \(\lceil\log_2\psi\rceil\), o sea 6 niveles con 64, 8 con 256 y 10 con 1 024.

- **El centro es 256**, el valor del artículo. Sus autores dicen que da suficiente detalle en datos muy distintos (Liu, Ting y Zhou, 2008, sección 4.1).
- **Hacia abajo, 64.** En su barrido, uno de los dos conjuntos grandes ya estaba cerca del óptimo con 128 (sección 5.2). 64 baja un paso más, para ver dónde empieza a perder.
- **Hacia arriba, 1 024.** El otro conjunto grande necesitó 512. Además, aquí se entrena solo con normales. En ese caso el artículo encontró que la detección baja un poco y que se recupera con una submuestra mayor: 512 en un conjunto y 8 192 en el otro (sección 5.4). 1 024 dobla el primero de esos valores y es cerca de la quinta parte de las 4 800 ventanas de ajuste de un pliegue.
- **Es el mismo rango que usa el bosque de MARSS** (`docs/samy.md`, sección 6.1). Así, la diferencia entre los dos modelos es la entrada y no la búsqueda.
- **Límite del rango.** Si gana un valor pegado a 1 024, el informe lo dice: indicaría que este banco pide submuestras mayores.

**Por qué `n_estimators` no se busca.** Más árboles no cambian lo que el bosque estima. Promedian más cortes al azar y bajan el ruido de la puntuación. Buscarlo gastaría intentos en elegir la repetición con más suerte. Se fija con el mismo criterio que MARSS: con `max_samples` en 256 se ajusta el bosque 10 veces, con semillas distintas, para 50, 100, 200 y 400 árboles, y se mira cuánto cambia el umbral \(\tau_\alpha\) entre repeticiones. Se toma el menor valor en que duplicar los árboles mueve \(\tau_\alpha\) menos que su desviación entre repeticiones. La curva va al informe. El punto de partida es 100: el artículo observa que las longitudes de camino suelen converger bastante antes (Liu, Ting y Zhou, 2008, sección 4.1). Si la búsqueda elige otro `max_samples`, la comprobación se repite con ese valor.

**Por qué `max_features = 1.0`.** Con punto decimal: las 12 características disponibles en cada árbol. El entero `1` dejaría una sola característica por árbol, y el bosque no podría ver combinaciones, que es justo lo que se le pide. Con 12 columnas, usarlas todas es barato. El azar queda en qué característica corta cada nodo y dónde.

**Por qué `bootstrap = False`.** El artículo toma cada submuestra sin reemplazo. Repetir ventanas dentro de una submuestra dejaría menos ventanas distintas por árbol sin aportar nada.

**Por qué no se busca `contamination`.** En scikit-learn solo mueve `offset_`, el punto de corte interno, y no cambia `score_samples`. El umbral de este proyecto sale de `val`. Buscarla gastaría intentos sin cambiar el detector.

**Qué es «más simple» en este modelo,** para el desempate de `docs/contrato.md`, cláusula 10: menor `max_samples`. Da árboles menos profundos, con menos nodos y menos pasos por ventana.

### 4.7 Validación y salida

Se aplica `docs/contrato.md`, el protocolo de `docs/fabian.md` y el análisis de `docs/diego.md`:

- **Semilla 0:** la curva de `n_estimators` y la búsqueda de `max_samples` de la sección 4.6, en cinco bloques temporales (cláusulas 2 y 9). La detección se mide sobre `dev_ataques`: tono y banda ancha a −10, −5 y 0 dB.
- **Semillas 1 a 10,** o 1 a 5 para los seis modelos si la GPU no alcanza (cláusula 13): se reajustan el z-score y el bosque con la configuración congelada.
- **Umbral:** con `val`, al 1 % y al 5 % (cláusula 8). Con 2 000 ventanas, el umbral al 1 % se apoya en unas 20 alarmas. En la prueba se informa la \(P_{fa}\) obtenida.
- **Prueba:** una sola vez por semilla, sobre `test_normal` y `test_attack` (cláusula 3).
- **Métrica principal:** \(P_d\) media a INR \(\le 0\) dB sobre las seis familias, con el umbral al 1 % (cláusula 11).

**Qué saldría mal con una sola corrida.** El bosque sortea ventanas, características y cortes. Con una sola semilla no se sabe si una ventaja frente a PCA es del modelo o de ese sorteo.

En test se registran \(P_d\), \(P_{fa}\), AUROC, AUC-PR, resultados por familia y por INR, latencia, memoria y tiempo de ajuste. Se informan media, desviación e intervalo bootstrap (`docs/diego.md`). La latencia es la de `docs/contrato.md`, cláusula 12: desde que el espectrograma está en memoria hasta la decisión. En este modelo incluye calcular las 12 características, aplicar el z-score, recorrer el bosque y comparar con el umbral. No se informan cifras hasta realizar las corridas.

```python
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# X_fit, X_val, X_test_normal, X_test_attack: las 12 características, sin z-score.
# X_fit son los 4 bloques de ajuste del pliegue, o el 90 % de train en las semillas 1 a 10.
# 100 y 256 son la receta de partida, el intento 0 de la búsqueda.
# seed es la semilla de esa corrida.
assert np.isfinite(X_fit).all() and (X_fit.std(axis=0) > 0).all()

model = make_pipeline(
    StandardScaler(),  # se ajusta con X_fit, igual que el bosque
    IsolationForest(
        n_estimators=100,
        max_samples=256,
        contamination="auto",
        max_features=1.0,  # con punto: todas las características
        bootstrap=False,
        random_state=seed,
    ),
)
model.fit(X_fit)

val_scores = np.sort(-model.score_samples(X_val))
alpha = 0.01
tau = val_scores[int(np.ceil((1 - alpha) * len(val_scores))) - 1]

false_alarms = -model.score_samples(X_test_normal) > tau
detections = -model.score_samples(X_test_attack) > tau
```

Esqueleto de la API. No sustituye el protocolo completo ni el dataset. El z-score va dentro del modelo, así que se ajusta de nuevo en cada pliegue y en cada semilla.

### 4.8 Costo y requisitos de ejecución

El algoritmo original aprovecha el submuestreo (Liu, Ting y Zhou, 2008, 2012). Como aproximación, para \(M\) árboles y \(\psi\) muestras por árbol, construir el bosque requiere del orden de \(M\psi\log\psi\); puntuar una ventana, del orden de \(M\log\psi\). Se suma el costo de calcular las 12 características de la ventana y su z-score, que entran en la latencia (`docs/contrato.md`, cláusula 12).

| Recurso | Recomendación para este banco |
|---|---|
| CPU | Cualquier laptop. Isolation Forest de scikit-learn no pide GPU |
| RAM | 8 GB. Una matriz de 6 000 \(\times\) 12 en float64 ocupa menos de 1 MB |
| Disco | El banco se lee por semilla y por partición. Conviene guardar los vectores y no cargar todo el I/Q en RAM |
| Software | Python, NumPy, scikit-learn y Optuna. Las versiones van en el `requirements.txt` único del proyecto (`docs/contrato.md`, cláusula 14) |

La latencia por ventana todavía no está medida. Se medirá en la corrida, en CPU, con lote de 1 y en la misma máquina que los demás modelos (`docs/contrato.md`, cláusula 12). Hubo una prueba de humo con datos tabulares artificiales, en scikit-learn 1.8.0, que comprobó el ajuste y el cálculo de puntuaciones. Esa prueba no acredita rendimiento ni latencia sobre el banco de espectro.

### 4.9 Cómo responde al problema original

**Qué aporta.** Aprende particiones de las 12 características normales sin etiquetas de ataque y da una puntuación por ventana. Permite ver si la no linealidad, sobre el mismo vector que PCA, detecta ataques que la regla de energía y el subespacio lineal dejan pasar.

**Límites.** Si los cambios anómalos no quedan en las 12 características, el bosque no puede recuperarlos. Un cambio legítimo del entorno puede elevar las falsas alarmas. No mira el orden dentro de la ventana, salvo lo que F11 y F12 ya resumen.

**Hipótesis a comprobar.** Isolation Forest supera al detector de energía y a PCA en ataques que combinan varias features de forma rara, a INR \(\le 0\) dB. Pierde frente al CAE cuando el patrón solo existe en la imagen tiempo-frecuencia.

**Fila para la tabla de la sección 2.** Ya está copiada arriba: modelo 3.

### 4.10 Desarrollo del modelo

**1. Cómo desarrollaron este modelo los trabajos citados.** Liu, Ting y Zhou (2008) no hacen una búsqueda para cada conjunto de datos. Fijan 100 árboles y submuestras de 256 y usan esos valores por defecto en doce conjuntos tabulares, desde 351 hasta 567 497 filas y desde 3 hasta 274 columnas. Aparte estudian cada decisión: barren la submuestra de 2 a 32 768 en los dos conjuntos más grandes (sección 5.2) y comparan entrenar con anomalías y sin ellas (sección 5.4). Entrenando solo con normales, el AUC baja de 0,9997 a 0,9919 en un conjunto y de 0,8817 a 0,8802 en el otro. Con una submuestra mayor vuelve a 0,9997 y a 0,884. Garlick et al. (2025) usan el bosque como última etapa de MARSS y eligen sus valores con Optuna, junto con los de la CNN y la PCA, en 50 intentos sobre un conjunto de entrenamiento que solo tiene normales (`docs/samy.md`, sección 6.4).

**2. Qué cambia en nuestro caso.**

| | Liu, Ting y Zhou (2008) | Este proyecto |
| :--- | :--- | :--- |
| Entrada | Tablas de otros dominios, de 3 a 274 columnas | 12 características de un espectrograma en dB sobre el piso |
| Datos de ajuste | Casi siempre con anomalías dentro | Solo normales |
| Lo normal | La clase mayoritaria del conjunto | Silencio, Wi-Fi y Wi-Fi con corto alcance |
| Ventanas | De 351 a 567 497 | 6 000 por semilla: 4 800 por pliegue o unas 5 400 en evaluación |
| Cómo se mide | AUC, sin umbral | \(P_d\) con el umbral al 1 % de falsa alarma |

Pesa más el segundo cambio. Una razón del artículo para usar submuestras pequeñas es evitar que muchas anomalías juntas se tapen entre sí dentro del árbol (sección 3). Aquí no hay anomalías en el ajuste, así que esa razón pierde fuerza. Queda la otra: cuántas ventanas normales hacen falta para describir tres tipos de tráfico. Por eso el rango llega a cuatro veces el valor del artículo.

**3. Receta de partida, y de dónde sale cada número.** Es la columna «Receta de partida» de la sección 4.6, y el intento 0 de la búsqueda. Los 100 árboles, las submuestras de 256 y el muestreo sin reemplazo son de Liu, Ting y Zhou (2008). `max_features = 1.0` deja que cada nodo elija entre todas las características, como en el artículo. `contamination = "auto"` no afecta a la puntuación.

**4. Qué se busca y en qué rango.** Se busca `max_samples`, de 64 a 1 024. `n_estimators` se fija por estabilidad. Los argumentos están en la sección 4.6.

**5. Cómo se sabe que el modelo está roto antes de buscar.** La corrida de humo ajusta la receta de partida en la semilla 0 y mira cinco cosas:

1. **Las 12 características varían** en las ventanas de ajuste, y todos los valores son finitos. Una columna constante no aporta ningún corte.
2. **La puntuación no es casi la misma para todas las ventanas.** Si lo es, el bosque no distingue nada, o el vector llegó mal.
3. **La orientación es la correcta.** Un vector inventado, con las 12 características a 10 desviaciones de la media, saca más puntuación que casi todas las ventanas normales. Si sale al revés, falta el signo menos.
4. **La falsa alarma queda cerca del 1 %** en la mitad del bloque que no fijó el umbral. Si se dispara, el ajuste y la evaluación se escalaron distinto o se mezclaron las particiones.
5. **Dos semillas del bosque ordenan parecido** las mismas ventanas. Si no, hacen falta más árboles.

**6. Qué se espera ver si el modelo sirve** (hipótesis):

- Que supere a PCA en los ataques que rompen una combinación de características sin que ninguna, por separado, salga de lo normal.
- Que supere al detector de energía en el pulso y en la banda parcial a INR \(\le 0\) dB, porque el vector guarda la forma y las ráfagas además de la potencia.
- Que quede por debajo de MARSS y del CAE donde la diferencia solo está en la imagen de tiempo y frecuencia.
- Que la \(P_d\) cambie poco entre submuestras cercanas a 256. Si gana un valor mucho mayor, coincide con lo que el artículo vio al entrenar solo con normales.

Si la primera no se cumple, la no linealidad del bosque no aporta nada sobre estas 12 características, y el informe lo dice.

## 5. Decisiones y origen

| Decisión | Origen |
| --- | --- |
| \(H_0\), particiones, INR, anchos de los ataques | `docs/ruben.md`, secciones 4, 5 y 6 |
| Receta `1.2`, disco `1.1` | `docs/ruben.md`, sección 10.7 |
| Vector de 12 características | `docs/daniela.md`, sección 3; `docs/contrato.md`, cláusula 7 |
| Z-score ajustado con las ventanas del modelo | `docs/contrato.md`, cláusula 6 |
| Catálogo, papeles de desarrollo y no visto, LPI, anomalías que no son jammer | Sección 3 de este archivo |
| Umbral, búsqueda, selección y semillas | `docs/contrato.md`, cláusulas 8, 9, 10 y 13 |
| Submuestreo del 90 % y registro | `docs/contrato.md`, cláusula 6; `docs/fabian.md` |
| Latencia | `docs/contrato.md`, cláusula 12 |
| Intervalo bootstrap y pruebas | `docs/diego.md` |
| Isolation Forest y puntuación por longitud de camino | Liu, Ting y Zhou (2008, 2012) |
| \(-\)`score_samples` | Documentación de scikit-learn; `docs/contrato.md`, cláusula 8 |
| Receta de partida: 100 árboles, submuestra de 256, sin reemplazo | Liu, Ting y Zhou (2008), sección 4 |
| Rango de `max_samples`; criterio de `n_estimators`; `contamination` fija | **Decisión de este informe**, sección 4.6 |
| 1 % y 5 % | `docs/contrato.md`, cláusula 8; `docs/fabian.md`, paso 4 |

**Resultados.** Todavía no hay corridas de este modelo sobre el banco. Cuando existan, cada cifra apunta a la corrida: modelo, semilla, partición y métrica.

## 6. Verificación

- [x] El catálogo cierra las seis familias, el papel de cada una y las anomalías que no son jammer.
- [x] Isolation Forest lee las 12 características de Daniela, con el z-score ajustado en cada pliegue, igual que PCA.
- [x] Se busca `max_samples` entre 64 y 1 024. `n_estimators` se fija por estabilidad y `contamination` no se busca.
- [x] Cada hiperparámetro lleva su origen, y ninguno queda sin sustento.
- [ ] La tabla de los seis modelos copia la fila de cada dueño. Se vuelve a revisar cuando Fabián y Daniela cierren sus fichas.
- [x] El barrido se informa por INR. El banco se nombra como receta `1.2` y disco `1.1`.
- [x] Cada decisión de este archivo tiene paper o criterio escrito.

## 7. Cinco preguntas de defensa

**1. ¿Por qué un punto raro queda aislado con menos cortes que uno normal?**
Cada corte elige una característica y un punto al azar entre el mínimo y el máximo del nodo. Un punto raro tiene mucho espacio vacío alrededor, así que es probable que un corte caiga en ese hueco y lo deje solo pronto. Uno normal está rodeado de vecinos y hacen falta muchos cortes para separarlo. Por eso un camino corto da una puntuación alta.

**2. ¿Por qué no se usa `contamination` para decidir la alarma?**
Porque pide suponer qué fracción de los datos es anómala, y nuestro entrenamiento no tiene ataques. Además, solo mueve el punto de corte interno, no la puntuación. El umbral sale de las 2 000 ventanas normales de `val`, igual que en los otros cinco modelos, y así todos se comparan con la misma tasa de falsas alarmas.

**3. ¿Qué pasa con la puntuación si se sube `max_samples`, y por qué 256 es el valor del artículo?**
Cada árbol ve más ventanas y crece más, así que describe lo normal con más detalle, pero cuesta más. Si hubiera anomalías en el ajuste, también se taparían más entre sí. Los autores usan 256 porque les dio suficiente detalle en datos muy distintos y subirlo no mejoraba la detección. También vieron que, al entrenar solo con normales, una submuestra mayor ayuda. Ese es nuestro caso, y por eso se busca entre 64 y 1 024.

**4. ¿Por qué hace falta aprendizaje no supervisado en este problema?**
Porque el ataque futuro no viene etiquetado. Un clasificador supervisado aprende los tipos que se le enseñan, y nada garantiza que reconozca uno nuevo. Lo que sí abunda es espectro normal. Se aprende cómo es y se marca lo que se aparta. A cambio, el modelo no dice qué ataque es, y una señal legítima nueva también puede dar una alarma.

**5. ¿Qué diferencia hay entre un ataque de desarrollo y uno no visto, y por qué importa?**
Los de desarrollo, tono y banda ancha, se miran en la semilla 0 para elegir hiperparámetros. Los no vistos, barrido, banda parcial, pulso y señal débil, no influyen en ninguna decisión y solo aparecen en la prueba. Ninguno de los dos entrena al modelo. Importa porque la detección en los no vistos mide si el modelo generaliza. Si también hubieran servido para elegir, no se sabría.

## Bibliografía

1. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2008). Isolation Forest. *2008 Eighth IEEE International Conference on Data Mining*, 413–422. https://doi.org/10.1109/ICDM.2008.17
2. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2012). Isolation-based anomaly detection. *ACM Transactions on Knowledge Discovery from Data*, 6(1). https://doi.org/10.1145/2133360.2133363
3. Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. Tesis de maestría, University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
4. Garlick, E., Hesham, N., Hassan, M. Z., Ahmed, I., Chaaban, A. y Hossain, M. J. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. *IEEE Transactions on Machine Learning in Communications and Networking*, 3, 814–834. https://doi.org/10.1109/TMLCN.2025.3585849
5. Rajendran, S., Meert, W., Lenders, V. y Pollin, S. (2018). SAIFE: Unsupervised wireless spectrum anomaly detection with interpretable features. https://arxiv.org/abs/1807.08316
6. Gusain, K. et al. (2024). Automated and blind detection of low probability of intercept RF anomaly signals. MIT DSpace. https://dspace.mit.edu/handle/1721.1/158078
7. Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
8. Akiba, T., Sano, S., Yanase, T., Ohta, T. y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2623–2631. https://doi.org/10.1145/3292500.3330701
9. Scikit-learn developers. IsolationForest. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html
10. Tandra, R. y Sahai, A. (2008). SNR walls for signal detection. *IEEE Journal of Selected Topics in Signal Processing*, 2(1), 4–17. https://doi.org/10.1109/JSTSP.2007.914879
11. Dataset, particiones, INR y detector de energía: `docs/ruben.md`.
12. Representación, vector de 12 y CAE: `docs/daniela.md`.
13. Protocolo experimental y PCA: `docs/fabian.md`.
14. Réplica de MARSS: `docs/samy.md`.
15. VAE, intervalo y pruebas: `docs/diego.md`.
16. Contrato común de los seis modelos: `docs/contrato.md`.
