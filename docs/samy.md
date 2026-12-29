# Modelo 2: réplica de MARSS

**Responsable:** Samy

Este archivo cierra el núcleo algorítmico de MARSS: CNN con Soft-HGR, PCA, Isolation Forest, puntuación por ventana e hiperparámetros. El camino de los datos, la supresión de fondo y la doble validación GNU Radio / captura por aire los cierra Rubén en `docs/ruben.md`, sección 14. La entrada la cierra Daniela. El protocolo lo cierra Fabián. Lo que comparten los seis modelos está en `docs/contrato.md`, y aquí se cita por número de cláusula.

La receta cerrada del banco es el generador `1.2` (`docs/contrato.md`, cláusulas 1 a 3). El banco que está en disco sigue siendo el `1.1`. MARSS lee el espectrograma ya guardado. Esta ficha se escribe contra la receta `1.2`: en ella las ventanas vecinas se parecen (cláusula 2), y de eso depende cómo se arman los pares de la sección 0.1.

**Fuentes.** Se leyeron la tesis y el artículo IEEE.

- Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. Tesis de maestría, University of British Columbia. Las páginas citadas son las de la tesis.
- Garlick, E., Hesham, N., Hassan, M. Z., Ahmed, I., Chaaban, A. y Hossain, M. J. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. *IEEE Transactions on Machine Learning in Communications and Networking*, 3, 814–834. https://doi.org/10.1109/TMLCN.2025.3585849

Si la tesis y el artículo discrepan, se dice cuál se sigue y por qué.

Lo marcado como **decisión de este informe** o **simplificación de este informe** lo fija el equipo.

---

## 0. Qué es MARSS según la tesis y el artículo

MARSS tiene tres componentes en serie: una CNN, una capa PCA y un Isolation Forest (Garlick, 2024, sección 4.1; Garlick et al., 2025).

1. **Extracción de características.** Una CNN solo convolucional, sin capas densas, se entrena solo con espectrogramas normales usando la pérdida Soft-HGR (Garlick, 2024, secciones 2.6 y 4.4.1). No hay etiquetas: la pérdida usa pares de espectrogramas normales, y se entrenan dos CNN en paralelo. Al terminar se puede usar cualquiera de las dos, porque sus parámetros convergen a valores casi idénticos (Garlick, 2024, p. 10).
2. **Selección de características.** Los mapas de la CNN se aplanan y se reducen con PCA. La tesis deja 89 componentes, elegidos con Optuna (Garlick, 2024, sección 4.4.2). El artículo IEEE deja 165 componentes, también por optimización (Garlick et al., 2025, Feature Classification Module Design). Sin PCA, la tesis informa que la exactitud pasa de 85,74 % a 65,45 % (Garlick, 2024, tabla 5.2). El artículo informa el mismo salto: de 65,45 % a 85,74 % al poner PCA (Garlick et al., 2025, Impact of PCA on Model Performance).
3. **Clasificación.** Un Isolation Forest con `contamination="auto"` se ajusta sobre las componentes. La tesis y el artículo fijan el umbral \(\gamma\) mirando el test (Garlick, 2024, sección 4.4.3; Garlick et al., 2025, Feature Classification Module Design: \(\gamma = -0{,}1\)).

La «supresión de ruido y de fondo» del resumen no es un filtro de píxel aparte. La tesis y el artículo la atribuyen a Soft-HGR: la CNN se queda con lo común del par y deja fuera el ruido irrelevante (Garlick, 2024, p. 10; Garlick et al., 2025). El filtrado por umbral de píxel está en los niveles de potencia, que esta réplica deja fuera (sección 11).

### 0.1 La pérdida Soft-HGR, en sencillo

La correlación de Pearson mide si dos variables se mueven juntas en línea recta. La correlación máxima HGR busca las transformaciones \(f(X)\) y \(g(Y)\) que hacen a las dos variables lo más dependientes posible, aunque la relación no sea lineal (Garlick, 2024, definición 2.7). Soft-HGR relaja las restricciones y deja un objetivo que se puede entrenar por lotes (Wang et al., 2019, ecuación 17; Garlick, 2024, definición 2.8):

\[
\text{maximizar } E[f(X)^\top g(Y)] - \tfrac12 \operatorname{tr}(\operatorname{cov}(f(X))\cdot\operatorname{cov}(g(Y))), \quad E[f]=E[g]=0
\]

- El primer término premia que los dos resúmenes coincidan.
- El segundo término castiga que los resúmenes tengan varianza grande en todas las direcciones, y así evita inflar las salidas.

Dos redes miran dos ventanas normales. Se les premia cuando sus descripciones coinciden. Solo coincidirán en lo que de verdad tienen en común.

**Pares.** **Decisión de este informe.** Si \(X\) e \(Y\) fueran independientes, HGR sería 0 y el primer término no daría señal. El par tiene que compartir información. En la tesis los pares son archivos consecutivos de normales (Garlick, 2024, listado 6.3). El artículo arma pares con el DataLoader y los toma al azar del conjunto de normales (Garlick et al., 2025, algoritmo 1, Feature Extraction Module Design).

En esta réplica el par es (ventana \(t\), ventana \(t+1\)) de `train`. Las dos ventanas no comparten ninguna muestra. Lo que comparten es el estado del canal, que la receta `1.2` hace pasar de una ventana a la siguiente (`docs/contrato.md`, cláusula 2):

- el tipo de tráfico: la vecina es del mismo tipo el 95,4 % de las veces;
- la ocupación del Wi-Fi y su potencia, que se mantienen mientras dura la racha;
- el piso, que se mueve 0,02 dB de una ventana a la otra.

Un par tomado al azar, como el del artículo, coincide en el tipo solo el 54 % de las veces (\(0{,}2^2 + 0{,}7^2 + 0{,}1^2\)) y no comparte ocupación ni potencia. Tendría menos en común, y Soft-HGR tendría menos que aprender.

Esta decisión solo vale con la receta `1.2`. En el banco `1.1` cada ventana se sortea por separado, y el par \((t, t+1)\) es un par al azar. La corrida de humo de la sección 6.1 lo comprueba: si se barajan los pares, \(H\) tiene que bajar.

**Qué pares se usan.** Los dos miembros de un par están siempre en el mismo bloque de la validación cruzada y en el mismo subconjunto de ajuste. Un par que cruza la frontera de un bloque se descarta de ese pliegue (`docs/fabian.md`, paso 2).

---

## 1. Por qué sirve para este problema y qué se espera que permita

**Por qué sirve.** El enunciado pide aprender una representación de lo normal sin catálogo de ataques y puntuar una interferencia aunque sea débil o desconocida. La tesis lo motiva con la imposibilidad de etiquetar todas las interferencias (Garlick, 2024, sección 3.2.1). Frente a los otros modelos, MARSS separa la representación aprendida del detector. Eso permite medir si aprender la representación aporta algo frente a las 12 características del modelo 3.

**Qué se espera que permita** (hipótesis, no resultado):

- Marcar una ventana anómala a INR bajo, también en ataques no vistos: barrido, banda parcial, pulso y señal débil (`docs/kendry.md`, sección 3).
- Medir si la detección cabe en el tiempo de una ventana.
- **No se espera** que nombre el ataque. Tampoco que funcione bien con banda ancha: la tesis anticipa que puede confundirla con ruido (Garlick, 2024, sección 6.2). Esto pesa en la búsqueda: la banda ancha es una de las dos familias de `dev_ataques`, así que la mitad del criterio con el que se eligen los hiperparámetros mide justo el caso donde se espera fallar. Se deja así, porque el criterio es el mismo para los seis modelos (`docs/contrato.md`, cláusula 10), y la sección 4 explica qué se hace para no empeorarlo.

**Entrenamiento solo con lo normal.** La CNN, la PCA y el Isolation Forest se ajustan solo con ventanas normales. Es la misma condición de `docs/kendry.md`, sección 2.

## 2. Cómo funciona, en sencillo

Dos redes gemelas miran pares de ventanas normales vecinas y aprenden a describirlas de forma que las descripciones coincidan. Una ventana nueva se describe con una de esas redes. Si la descripción cae donde casi nunca caen las ventanas normales, el Isolation Forest la aísla en pocos cortes y la puntuación sube.

Mecanismo: espectrograma guardado \(\to\) CNN \(\to\) vector \(\to\) PCA \(\to\) Isolation Forest \(\to\) \(s(x) > \tau_\alpha\).

El tamaño del vector depende de la CNN que gane la búsqueda. Con la receta de partida, 4 capas y 21 filtros en la última, tiene \(21 \times 5 \times 5 = 525\) valores. La búsqueda no deja que pase de 1 024 (sección 6). PCA se ajusta sobre el tamaño que deje la CNN ganadora.

## 3. Qué hay que hacer con él en este proyecto

1. Leer el `*_spec.npy` ya guardado. El camino desde la ventana hasta esa imagen lo cierra `docs/ruben.md`, sección 14.1.
2. Ajustar el z-score de la imagen con las mismas ventanas con las que se ajusta la CNN. Es parte del modelo y se guarda con él (`docs/contrato.md`, cláusula 6).
3. En la semilla 0, buscar la CNN y la segunda etapa juntas, con el espacio de la sección 6 y el presupuesto común (`docs/contrato.md`, cláusula 9).
4. Ajustar la CNN con pares \((t, t+1)\), minimizando \(-\)Soft-HGR. Guardar \(f_\theta\).
5. Aplicar \(f_\theta\) a las ventanas de ajuste, aplanar, estandarizar y ajustar PCA e Isolation Forest.
6. Fijar el umbral al 1 % y al 5 % con `val` (`docs/contrato.md`, cláusula 8).
7. Correr la prueba una sola vez (`docs/fabian.md`, paso 8).

Se guardan los pesos, el escalador, la PCA, el bosque, los dos umbrales, la semilla y el *hash*.

## 4. Entradas

- **Forma:** el mismo tensor \(1 \times 64 \times 64\) del CAE y del VAE. El primer eje de la imagen es el tiempo, 64 columnas de 51,2 µs. El segundo es la frecuencia, 64 franjas de 312,5 kHz (`docs/contrato.md`, cláusula 5).
- **Qué se lee.** El espectrograma ya guardado. No se recalcula la STFT (`docs/daniela.md`, sección 2; `docs/fabian.md`, paso 1).
- **Unidades:** dB sobre el piso de cada franja, que ya viene restado. Después, el z-score del paso 2 de la sección 3.
- **Simplificación de este informe.** La tesis usa imágenes RGB de \(400 \times 400\) en PNG, divididas entre 255 (Garlick, 2024, sección 4.3). El artículo usa PNG RGB de \(256 \times 256\), también divididas entre 255 (Garlick et al., 2025, Dataset Generation). Aquí se usa un canal en dB. El color de un mapa codifica la potencia de forma no lineal y en tres canales redundantes. El dB conserva la magnitud. El artículo mide que generar la imagen y guardarla en disco es el paso más caro de una predicción: unos 181 ms de ida y vuelta, frente a menos de 1 ms del modelo sin esa imagen (Garlick et al., 2025, Analysis of Time Complexity). Aquí el espectrograma ya está en un arreglo numérico.

**Supresión de fondo en esta réplica.**

1. Restar el piso y aplicar el z-score, igual que el CAE y el VAE. Eso va encendido (`docs/daniela.md`, sección 2.3; `docs/ruben.md`, sección 14.2). Diego deja escrito que no hay otra supresión en el pipeline común (`docs/diego.md`, sección 4.1).
2. Soft-HGR, que la tesis y el artículo atribuyen como el efecto de quedarse con lo común y filtrar el ruido.
3. El umbral de píxel de los niveles de potencia queda fuera, porque esos niveles quedan fuera.

No hay una tercera limpieza. Rubén cierra esa misma regla en el bloque operativo (`docs/ruben.md`, sección 14.2). Este archivo no la redefine.

**Aumentación.** La tesis y el artículo mueven el brillo de la imagen entre 0 y 20 % porque su fondo, un canal vacío simulado, era demasiado uniforme (Garlick, 2024, p. 22; Garlick et al., 2025, Dataset Generation). La versión anterior de esta ficha lo tradujo a un desplazamiento de \(\pm 1\) dB por ventana. Aquí se cambia, por dos razones.

1. **El motivo de la tesis ya no aplica.** En la receta `1.2` el fondo no es uniforme: el piso deriva dentro de \(\pm 0{,}5\) dB y el Wi-Fi cambia entre 15 y 25 dB de una racha a otra (`docs/contrato.md`, cláusulas 1 y 2).
2. **La aumentación enseña a ignorar lo que cambia dentro del par.** Soft-HGR premia que las dos descripciones coincidan. Si a cada ventana del par se le suma un desplazamiento distinto, la red aprende que ese desplazamiento no importa. Un ataque de banda ancha sube el nivel de las celdas que ocupa en \(10\log_{10}(1 + \text{INR})\): 0,41 dB a \(-10\) dB, 1,19 dB a \(-5\) dB y 3,01 dB a 0 dB. Con \(\pm 1\) dB, un cambio del tamaño de los dos ataques más débiles queda dentro de lo que la red aprendió a ignorar.

Por eso la aumentación no se fija: **se busca** entre dos opciones, sin aumentación o \(\pm 0{,}5\) dB (sección 6). El \(\pm 0{,}5\) es el rango en que el piso se mueve de verdad dentro de una captura. Cuando hay aumentación, cada ventana del par recibe su propio desplazamiento, sumado en dB antes del z-score, y solo durante el entrenamiento de la CNN. La banda ancha está en `dev_ataques`, así que la búsqueda mide si la aumentación ciega a la red.

## 5. Qué hace el modelo con esas entradas

**Arquitectura** (Garlick, 2024, tabla 4.1), adaptada a \(64 \times 64 \times 1\), receta de partida:

| Capa | Filtros | Kernel | Padding | Salida |
|---|---|---|---|---|
| Conv1 + ReLU + MaxPool \(2\times 2\) | 53 | \(3\times 3\) | 2 | \(53 \times 33 \times 33\) |
| Conv2 + ReLU + MaxPool \(2\times 2\) | 21 | \(3\times 3\) | 2 | \(21 \times 17 \times 17\) |
| Conv3 + ReLU + MaxPool \(2\times 2\) | 40 | \(3\times 3\) | 2 | \(40 \times 9 \times 9\) |
| Conv4 + ReLU + MaxPool \(2\times 2\) | 21 | \(3\times 3\) | 2 | \(21 \times 5 \times 5 = 525\) |

Son 25 749 parámetros en esa receta. Sin capas densas (Garlick, 2024, p. 23). El artículo usa la misma familia de CNN de cuatro bloques convolucionales (Garlick et al., 2025, tabla 3). Los filtros, el número de capas y el padding de esta tabla son el punto de partida de la búsqueda, no un valor fijo (sección 6).

**Pérdida.** Por lote de \(m\) pares, con \(f_i = f_\theta(x_i)\) y \(g_i = g_\phi(y_i)\) aplanados (Wang et al., 2019, algoritmo 2; Garlick, 2024, algoritmo 1):

1. Centrar por componente.
2. Covarianzas \(C_f\) y \(C_g\).
3. \(H = \frac{1}{m-1}\sum_i f_i^\top g_i - \tfrac12 \operatorname{tr}(C_f C_g)\).
4. Pérdida \(= -H\).

**Decisión de este informe:** se implementa la fórmula de Wang et al. (2019), no el listado 6.1 de la tesis. Ese listado usa `torch.max` del producto, suma solo tres elementos de la diagonal y centra con la media de todo el tensor (Garlick, 2024, p. 51). Con la fórmula del artículo de Soft-HGR cada término tiene el significado de la sección 0.1.

**El lote importa más que en otras redes.** \(C_f\) y \(C_g\) se estiman con las \(m\) muestras del lote. Una covarianza estimada con \(m\) muestras tiene rango \(m - 1\) como máximo. Con la receta de partida el vector tiene 525 valores y la tesis usa lotes de 32: las dos matrices de \(525 \times 525\) salen de 31 direcciones. Por eso el tamaño de lote entra a la búsqueda (sección 6).

**Puntuación.** \(z = \operatorname{PCA}(\operatorname{escalado}(f_\theta(x)))\), \(s(x) = -\)`IsolationForest.score_samples(z)`. Mayor = más anómalo. `contamination` no interviene.

## 6. Hiperparámetros: espacio de búsqueda

La versión anterior de esta ficha tenía una rejilla de 20 combinaciones: 12 para la CNN y 8 para la segunda etapa. Los filtros eran los de la tesis multiplicados por 0,5, 1 y 2. Tenía dos problemas. El tope de 20 se había fijado para que cupieran las rejillas, así que el presupuesto decidía qué se buscaba. Y los filtros de la tesis salieron de Optuna con imágenes RGB de \(400 \times 400\): multiplicarlos no dice por qué valen en una imagen de un canal y \(64 \times 64\).

Ahora se separan tres cosas (`docs/contrato.md`, cláusula 9):

- **El espacio** lo fija este modelo, con argumentos que salen de nuestra entrada.
- **El presupuesto** es el común: \(N = 50\) intentos para cada uno de los seis modelos, o menos para todos si no caben en la GPU. Son los mismos 50 que usó el artículo de MARSS (Garlick et al., 2025, Training Procedure and Hyperparameter Optimization).
- **El método** es Optuna (Akiba et al., 2019) con poda, que es lo que usan la tesis y el artículo. La receta publicada se encola como intento 0.

Un intento propone la CNN y la segunda etapa a la vez, como en el artículo. MARSS cuenta como un solo modelo: los 50 intentos son para las dos etapas juntas.

### 6.1 Qué se busca

| Hiperparámetro | Intento 0 | Espacio | Origen |
| :--- | :--- | :--- | :--- |
| Capas convolucionales \(L\) | 4 | \(\{3, 4\}\) | Buscado |
| Filtros de las capas interiores | 53, 21, 40 | Entero entre 8 y 64, en escala logarítmica, cada capa por separado | Buscado |
| Filtros de la última capa | 21 | Entero entre 8 y \(\lfloor 1\,024 / \text{lado}^2 \rfloor\), en escala logarítmica | Buscado |
| Padding | 2 | \(\{1, 2\}\) | Buscado |
| Tasa de aprendizaje (Adam) | \(10^{-3}\) | Entre \(10^{-4}\) y \(3 \cdot 10^{-3}\), en escala logarítmica | Buscado |
| Tamaño de lote | 32 | \(\{32, 64, 128, 256\}\) | Buscado |
| Aumentación | \(\pm 0{,}5\) dB | \(\{\)sin aumentación, \(\pm 0{,}5\) dB\(\}\) | Buscado |
| PCA | Varianza 0,95 | Sin PCA, o varianza entre 0,80 y 0,99 | Buscado |
| Isolation Forest, `max_samples` | 256 | Entero entre 64 y 1 024, en escala logarítmica | Buscado |

**Por qué 3 o 4 capas.** Cada capa es una convolución \(3 \times 3\) y un max-pool \(2 \times 2\). Con eso, una celda de la salida ve un cuadrado de la imagen que crece con cada capa:

| Capas | Lado que ve una celda de salida | En frecuencia | En tiempo |
| ---: | ---: | ---: | ---: |
| 2 | 10 celdas | 3,1 MHz | 0,51 ms |
| 3 | 22 celdas | 6,9 MHz | 1,13 ms |
| 4 | 46 celdas | 14,4 MHz | 2,36 ms |
| 5 | 94 celdas | más que la imagen | más que la ventana |

Con 2 capas una celda ve 3,1 MHz, menos que los 4 MHz del ataque de banda parcial (`docs/contrato.md`, cláusula 3.3). Con 5 capas ve más que la imagen entera, y el mapa de salida queda en \(3 \times 3\). Quedan 3 y 4. Cuatro es además la receta publicada.

**Por qué filtros entre 8 y 64, capa por capa.** La receta 53-21-40-21 salió de la búsqueda de la tesis con otra imagen. Aquí cada capa se busca por separado, y los valores de la tesis quedan dentro del rango y son el intento 0. Con 8 filtros en las cuatro capas la red tiene 1 832 parámetros; con el máximo, unos 97 600. La receta publicada tiene 25 749: el rango va de catorce veces menos a casi cuatro veces más. La escala es logarítmica para que probar la mitad sea tan probable como probar el doble. No se sube de 64 porque la tesis necesitó 26 mil parámetros para imágenes con 480 000 valores, y las nuestras tienen 4 096.

**Por qué la última capa tiene otro tope.** El vector que sale de la CNN mide \(d = c_L \times \text{lado}^2\), con \(c_L\) los filtros de la última capa. Ese vector entra a una PCA y sus covarianzas entran a la pérdida. Las dos cosas se estiman con unas 4 860 ventanas de ajuste. Se pide \(d \le 1\,024\), para que haya cerca de cinco ventanas por dimensión. Sin ese tope, 3 capas con 64 filtros darían \(64 \times 81 = 5\,184\) dimensiones, más que ventanas. Los topes quedan así:

| Capas | Padding | Lado del mapa de salida | Máximo de filtros en la última capa |
| ---: | ---: | ---: | ---: |
| 4 | 2 | 5 | 40 |
| 4 | 1 | 4 | 64 |
| 3 | 2 | 9 | 12 |
| 3 | 1 | 8 | 16 |

**Por qué se busca el padding.** La tesis usa padding 2 con un kernel de \(3 \times 3\), que agranda el mapa en cada capa. En una imagen de 400 celdas de lado, dos celdas de borde son el 0,5 %. En una de 64 son el 3 % por cada lado, y esas celdas valen 0, que tras el z-score es el nivel medio. Padding 1 no añade más borde del que el kernel necesita. No hay un argumento para preferir uno, así que se mide.

**Por qué esa tasa de aprendizaje.** \(10^{-3}\) es el valor por defecto de Adam (Kingma y Ba, 2015). Soft-HGR no es convexa y su segundo término depende de covarianzas estimadas con ruido, así que el rango deja ir diez veces más lento y tres veces más rápido.

**Por qué se busca el lote.** Por la razón de la sección 5: decide con cuántas muestras se estiman las covarianzas. 32 es el valor de la tesis y del artículo (Garlick, 2024, p. 25). 256 es el tope porque con unas 4 860 ventanas de ajuste deja 19 pasos por época; un lote mayor daría muy pocas actualizaciones.

**Por qué se busca la aumentación.** Sección 4.

**Por qué se busca la varianza de la PCA.** La tesis deja 89 componentes y el artículo 165. Las dos cifras salieron de Optuna con otra imagen y otro \(H_0\). Aquí se busca la varianza, y el número de componentes se adapta a lo que la CNN haya aprendido. Por debajo de 0,80 se tira demasiada variación de lo normal. Por encima de 0,99 el número de componentes se acerca al tamaño del vector. «Sin PCA» repite la ablación de la tesis, tabla 5.2, y del artículo.

**Por qué `max_samples` entre 64 y 1 024.** 256 es el valor de Liu, Ting y Zhou (2008), que afirman que subirlo aporta poco. El rango prueba esa afirmación con nuestros datos, cuatro veces por debajo y cuatro por encima. La versión anterior lo dejaba fijo en 256 solo para no pasar del tope de 20.

### 6.2 Qué no se busca

| Hiperparámetro | Valor | Origen |
| :--- | :--- | :--- |
| Kernel | \(3 \times 3\) | Heredado con argumento |
| Pooling | Max-pool \(2 \times 2\) tras cada capa | Heredado con argumento |
| Épocas | Hasta 50, con parada temprana | Heredado con argumento |
| Paciencia de la parada temprana | 5 épocas | Fijado por criterio |
| Isolation Forest, `n_estimators` | El menor valor en que la puntuación se estabiliza | Fijado por criterio |
| Isolation Forest, `max_features`, `bootstrap` | `1.0`, `False` | Heredado con argumento |

**Kernel y pooling.** Son los de la tesis (Garlick, 2024, tabla 4.1). Valen aquí porque lo más fino que hay que ver mide una celda: un tono ocupa una franja y un pulso entre una y cuatro columnas. \(3 \times 3\) es el kernel más pequeño que tiene centro. Lo que una celda de salida alcanza a ver se controla con el número de capas, que sí se busca.

**Épocas.** La tesis y el artículo usan 50 (Garlick, 2024, p. 25; Garlick et al., 2025). La tesis entrenó con 500 imágenes en lotes de 32: unos 16 pasos por época y unos 780 en total. Aquí, con el lote más grande, hay 19 pasos por época y unos 950 en 50 épocas. El tope de 50 nunca deja menos pasos que los de la tesis.

**Parada temprana.** No mira `val`, que solo sirve para el umbral (`docs/contrato.md`, cláusula 8). Se aparta un 10 % de las ventanas de ajuste, por tramos enteros, que no entra al descenso por gradiente. Al final de cada época se calcula \(H\) sobre ese 10 % completo, de una vez y no por lotes, para que las covarianzas salgan de unas 540 muestras. Si \(H\) no mejora en 5 épocas, se para y se guardan los pesos de la mejor. La paciencia de 5 es la misma del CAE y del VAE, para que los tres modelos con épocas paren con la misma regla. El criterio de ese 5 está pendiente para los tres (`docs/contrato.md`, cláusula 15).

**`n_estimators`.** Más árboles no cambian lo que el bosque estima: bajan el ruido de la puntuación. No tiene sentido buscarlo junto con lo demás. Con la receta de partida se ajusta el bosque 10 veces para cada valor de \(\{50, 100, 200, 400\}\) y se mira cuánto cambia el umbral \(\tau_\alpha\) de una repetición a otra. Se toma el menor valor en que duplicar los árboles mueve \(\tau_\alpha\) menos que su desviación entre repeticiones. La curva va al informe. El punto de partida es 100 (Liu, Ting y Zhou, 2008).

**`max_features = 1.0` y `bootstrap = False`.** Con punto decimal: todas las componentes en cada árbol. El entero 1 sería una sola (`docs/contrato.md`, cláusula 14). El muestreo sin reemplazo es el del artículo de Isolation Forest. Son los mismos valores del modelo 3 (`docs/kendry.md`), para que la diferencia entre los dos modelos sea la entrada.

### 6.3 Cómo corre un intento

1. Optuna propone una configuración completa: CNN, PCA y bosque.
2. Se entrena la CNN en un pliegue, con los cuatro primeros bloques de ajuste y el último de evaluación.
3. Cada 5 épocas se ajustan el escalador, la PCA y el bosque sobre el vector de esa época, y se mide el objetivo: la \(P_d\) media en `dev_ataques` a \(-10\), \(-5\) y 0 dB, con el umbral provisional al 1 %. Si la falsa alarma pasa de \(2\alpha\), el objetivo vale 0.
4. Desde la época 10, un intento que va peor que la mediana de los anteriores en esa misma época se corta. Antes de la época 10 no se corta ninguno: es el mismo plazo mínimo del cribado de `docs/fabian.md`, paso 3.
5. Los 4 mejores intentos pasan a los 5 pliegues completos, y de ahí sale la configuración ganadora con el criterio de `docs/contrato.md`, cláusula 10.

**Qué es «más simple» en MARSS,** para el desempate de esa cláusula: menos parámetros en la CNN; a igualdad, menos componentes en la PCA.

Son 11 dimensiones para 50 intentos. No alcanza para explorar todas las combinaciones, y por eso el intento 0 es la receta publicada: lo peor que puede pasar es que la búsqueda no la mejore, y eso también se informa.

### 6.4 Desarrollo del modelo

**1. Cómo desarrollaron este modelo los trabajos citados.** La tesis y el artículo eligen juntos los hiperparámetros de la CNN, de la PCA y del bosque con Optuna (Garlick, 2024, tabla 4.2; Garlick et al., 2025, Training Procedure and Hyperparameter Optimization). El artículo hace 50 intentos y busca la mayor exactitud sobre el conjunto de entrenamiento, que solo tiene normales. De ahí salen los filtros 53-21-40-21 y los 89 o 165 componentes de la PCA. El entrenamiento usa 500 imágenes de un canal vacío, lotes de 32 y 50 épocas. El umbral \(\gamma\) de la decisión se fija mirando el test. La pérdida viene de Wang et al. (2019), y los valores de partida del bosque, 100 árboles y submuestras de 256, de Liu, Ting y Zhou (2008).

**2. Qué cambia en nuestro caso.**

| | Tesis y artículo | Este proyecto |
| :--- | :--- | :--- |
| Imagen | PNG RGB de \(400 \times 400\) o \(256 \times 256\) | Un canal, \(64 \times 64\), en dB sobre el piso |
| Lo normal | Canal vacío | Silencio, Wi-Fi y corto alcance |
| Ventanas de entrenamiento | 500 | 6 000 por semilla |
| Pares | Archivos consecutivos, o al azar | Ventanas vecinas de un banco con memoria |
| Objetivo de la búsqueda | Exactitud sobre normales de entrenamiento | \(P_d\) en ataques de desarrollo, con la falsa alarma controlada |
| Umbral | Mirando el test | Con `val`, sin ver ataques |

El objetivo de la búsqueda es el cambio de más peso. Maximizar la exactitud sobre normales premia a la configuración que menos alarmas da, detecte o no. Aquí la falsa alarma se fija y se compara la detección.

**3. Receta de partida, y de dónde sale cada número.** Es el intento 0 de la tabla de la sección 6.1. Cuatro capas, filtros 53-21-40-21, kernel 3, padding 2, lote 32 y hasta 50 épocas salen de la tesis (Garlick, 2024, tabla 4.1 y p. 25). La tasa \(10^{-3}\) es el valor por defecto de Adam (Kingma y Ba, 2015). La varianza de 0,95 en la PCA es decisión de este informe: el punto medio del rango. Los 256 de `max_samples` son de Liu, Ting y Zhou (2008). La aumentación de \(\pm 0{,}5\) dB es lo más cercano, en este banco, al cambio de brillo de la tesis.

**4. Qué se busca y en qué rango.** Secciones 6.1 y 6.2.

**5. Cómo se sabe que el modelo está roto antes de buscar.** La corrida de humo entrena la receta de partida en la semilla 0 y mira cinco cosas:

1. **\(H\) sube y queda por encima de 0** en el 10 % apartado. Si se queda en 0, los pares no comparten nada o la pérdida está mal escrita.
2. **Con los pares barajados, \(H\) baja.** Se reentrena emparejando cada ventana con otra al azar. Si \(H\) no baja, las vecinas no aportan nada y la decisión de la sección 0.1 no se sostiene. Con el banco `1.1` es lo que se espera ver.
3. **La salida no colapsa.** La varianza de cada componente del vector no es casi cero. Si lo es, la red aprendió una salida constante.
4. **Las dos redes coinciden.** La tesis dice que sus parámetros convergen a valores casi idénticos (Garlick, 2024, p. 10). Se comprueba que la puntuación de `val` con una red y con la otra da casi el mismo orden.
5. **La falsa alarma queda cerca del 1 %** en la mitad del bloque que no fijó el umbral. Si el modelo marca casi todo, falla el escalado o la orientación de la puntuación.

**6. Qué se espera ver si el modelo sirve** (hipótesis):

- Que supere al Isolation Forest del modelo 3 en los ataques con forma: barrido, pulso y banda parcial. Los dos usan el mismo bosque; si la representación aprendida aporta algo, se ve ahí.
- Que quede cerca del detector de energía, o por debajo, en banda ancha a INR bajo.
- Que la configuración ganadora no tenga aumentación, o que con aumentación la \(P_d\) en banda ancha a \(-10\) y \(-5\) dB sea menor.
- Que el lote ganador sea mayor que 32.

Si la tercera o la cuarta no se cumplen, el argumento de las secciones 4 y 5 no pesa en este banco, y el informe lo dice.

## 7. Cómo se valida

Se aplica `docs/contrato.md` y el protocolo de `docs/fabian.md`:

- **Semilla 0:** la búsqueda de la sección 6.3, y la confirmación de los 4 mejores intentos en 5 bloques.
- **Pares:** los dos miembros de un par están siempre en el mismo bloque.
- **Elección:** \(P_d\) media en `dev_ataques` a \(-10\), \(-5\) y 0 dB, con falsa alarma \(\le 2\alpha\) (cláusula 10).
- **Parada temprana:** con el 10 % apartado del ajuste, nunca con `val` (cláusula 8).
- **Umbral:** con `val`, al 1 % y al 5 % (cláusula 8).
- **Semillas 1 a 10**, o 1 a 5 si la GPU no alcanza (cláusula 13). Submuestreo del 90 % por tramos, con el sorteo común (cláusula 6).
- **Prueba:** una sola vez por semilla, sobre `test_normal` y `test_attack` (cláusula 3).
- **Métrica principal:** \(P_d\) media a INR \(\le 0\) dB sobre las seis familias, al 1 % (cláusula 11). Se informa además por INR y por familia, con el intervalo bootstrap de `docs/diego.md`.
- La doble validación, simulación y captura por aire, la cierra `docs/ruben.md`, sección 14.3. Esta etapa mide en el banco simulado. Sin la captura por aire, el informe no afirma detección en una antena.

**Qué saldría mal con una sola corrida.** La CNN parte de pesos al azar y Soft-HGR no es convexa. El Isolation Forest añade su propio azar.

**Corrección respecto de la tesis y del artículo.** Los dos fijan \(\gamma\) mirando el test (Garlick, 2024, sección 4.4.3; Garlick et al., 2025). Esta réplica fija \(\tau_\alpha\) solo con normales de validación. Hay que esperar cifras distintas de las publicadas.

## 8. Costo

- **Latencia.** Se mide como fija `docs/contrato.md`, cláusula 12: desde que el espectrograma \(64 \times 64\) está en memoria hasta la decisión. En MARSS eso incluye el z-score, una pasada por la CNN, el escalado, la PCA, el bosque y la comparación con el umbral. Se mide en CPU, con lote de 1. La tesis mide menos de 1 ms por muestra sin contar la imagen (Garlick, 2024, tabla 5.7), y el artículo dice lo mismo: generar y guardar la imagen lleva el ciclo a unos 181 ms (Garlick et al., 2025, Analysis of Time Complexity). Esas cifras son contexto. No se escribe 0,97 ms como resultado de este banco.
- **Entrenamiento.** Dos CNN. En la semilla 0 hay como máximo 5 999 pares \((t, t+1)\). En las semillas 1 a 10, con el 90 % de las ventanas y el 10 % apartado para la parada, quedan unas 4 860 ventanas de ajuste. GPU recomendada.
- **Búsqueda.** 50 intentos de un pliegue, con poda, más 4 configuraciones por 5 pliegues. El tiempo no se puede escribir hasta medir una época en la corrida de humo.
- **Memoria.** Los pesos de la receta de partida ocupan poco. Se mide en la corrida.

## 9. Cómo responde al problema original

MARSS aprende cómo se ve el espectro normal a partir de pares de ventanas vecinas, sin etiqueta de ataque, y puntúa cada ventana por lo rara que es su representación.

- **Fortaleza:** es el método que el tema pone en el centro, y el único que aprende la representación por separado del detector.
- **Límite:** la evidencia publicada sale de un \(H_0\) de canal vacío y de una sola forma de interferencia, y el umbral se ajustó con el test. Este experimento mide el caso con Wi-Fi dentro de lo normal.

**Fila para la tabla de `docs/kendry.md`.** Ya está copiada allí: modelo 2.

## 10. Lectura crítica: qué se toma y qué no

| Punto | Dónde | Qué hace esta réplica |
|---|---|---|
| \(H_0\) = canal vacío; 500 imágenes | Tesis, sección 4.3; artículo, sección de experimentos | \(H_0\) de Rubén, con Wi-Fi |
| Una sola interferencia de audio | Tesis, secciones 4.3 y 6.2; artículo, limitaciones | Catálogo de Kendry |
| PCA de 89 componentes | Tesis, sección 4.4.2 | Se elige por varianza en la semilla 0 |
| PCA de 165 componentes | Artículo, Feature Classification Module Design | Se elige por varianza en la semilla 0 |
| Umbral mirando el test | Tesis, sección 4.4.3; artículo, Feature Classification Module Design, \(\gamma = -0{,}1\) | Validación normal |
| Optuna, 50 intentos, maximizando la exactitud sobre normales de entrenamiento | Tesis, tabla 4.2; artículo, Training Procedure and Hyperparameter Optimization | Optuna, con el presupuesto común y la \(P_d\) de desarrollo como objetivo, sección 6 |
| Entrenar sin Wi-Fi como señal por defecto | Artículo, Contributions | Aquí el Wi-Fi es \(H_0\) |
| Niveles de potencia | Tesis, sección 4.5; artículo, Multi-Level Classification of Interference | Fuera, sección 11 |
| Validación OTA con USRP | Artículo, Experimental Performance Evaluation | La cierra Rubén, `docs/ruben.md`, sección 14.3 |
| Imagen PNG \(400 \times 400\) | Tesis, sección 4.3 | Espectrograma \(64 \times 64\) de Daniela |
| Imagen PNG \(256 \times 256\) | Artículo, Dataset Generation | El mismo espectrograma \(64 \times 64\) |
| Pares al azar del conjunto normal | Artículo, algoritmo 1 | Pares \((t, t+1)\) de un banco con memoria, sección 0.1 |
| Filtros 53-21-40-21, lote 32 | Tesis, tabla 4.1 y p. 25 | Son el intento 0; se buscan, sección 6.1 |
| Cambio de brillo de 0 a 20 % | Tesis, p. 22; artículo, Dataset Generation | Se busca entre sin aumentación y \(\pm 0{,}5\) dB, sección 4 |

Las cifras publicadas quedan como contexto. No son resultados de este banco: el umbral de esos trabajos miró el test.

## 11. Extensión de niveles de interferencia: fuera de la comparación

La tesis y el artículo clasifican la potencia en niveles con umbrales de píxel y una regla lógica (Garlick, 2024, sección 4.5; Garlick et al., 2025). Se deja como trabajo futuro, por tres razones:

1. Pide potencia calibrada en dBm. Este banco trabaja en dB sobre el piso.
2. Los umbrales son reglas fijadas a mano.
3. Añadiría una salida que los otros cinco modelos no tienen.

Si se retomara, los niveles saldrían del INR del generador, nunca de un ataque no visto.

## 12. Diferencias con los otros modelos

- **Frente al CAE:** el CAE puntúa qué tan mal reconstruye. MARSS puntúa qué tan rara es la representación.
- **Frente al VAE:** el VAE reconstruye y regulariza el latente. MARSS deja la decisión a PCA e Isolation Forest.
- **Frente al Isolation Forest del modelo 3:** el detector final es el mismo tipo de bosque, con `max_features = 1.0` y `bootstrap = False`, y los dos buscan `max_samples`. La diferencia es la entrada: 12 características hechas a mano, o una representación aprendida y reducida con PCA.

## 13. Decisiones y origen

| Decisión | Origen |
| --- | --- |
| CNN, Soft-HGR, PCA, Isolation Forest | Garlick (2024); Garlick et al. (2025) |
| Fórmula de Soft-HGR | Wang et al. (2019) |
| Pares \((t, t+1)\) | **Decisión de este informe.** Sección 0.1; `docs/contrato.md`, cláusula 2 |
| Espectrograma guardado \(64 \times 64\), ejes y unidades | `docs/contrato.md`, cláusula 5 |
| z-score ajustado con las ventanas de ajuste | `docs/contrato.md`, cláusula 6 |
| Supresión: piso, z-score y Soft-HGR | Sección 4; `docs/diego.md`; `docs/ruben.md`, sección 14.2 |
| Doble validación simulación / captura por aire | `docs/ruben.md`, sección 14.3 |
| Aumentación buscada, sin o \(\pm 0{,}5\) dB | **Decisión de este informe.** Sección 4 |
| Tamaño de lote buscado | **Decisión de este informe.** Sección 5 |
| Espacio de búsqueda y sus rangos | **Decisión de este informe.** Sección 6.1 |
| Tope de 1 024 en el tamaño del vector | **Decisión de este informe.** Sección 6.1 |
| Valores fijos | Sección 6.2 |
| Optuna con poda, 50 intentos, receta publicada como intento 0 | `docs/contrato.md`, cláusula 9; Garlick et al. (2025) |
| Las dos etapas se buscan juntas | Garlick et al. (2025); `docs/contrato.md`, cláusula 9 |
| Parada temprana fuera de `val` | `docs/contrato.md`, cláusula 8 |
| Umbral, semillas, criterio de selección | `docs/contrato.md`, cláusulas 8, 10 y 13; `docs/fabian.md` |
| Latencia | `docs/contrato.md`, cláusula 12 |
| Receta `1.2`, disco `1.1` | `docs/contrato.md`, cláusula 1 |

## 14. Cinco preguntas de defensa

**1. ¿Qué son \(X\) e \(Y\) en la pérdida Soft-HGR, y por qué el par tiene que compartir información?**
Son dos ventanas normales vecinas: la \(t\) y la \(t+1\). La pérdida premia que las descripciones de las dos coincidan. Si las ventanas no tuvieran nada en común, no habría nada en qué coincidir y la red no aprendería. Lo que comparten es el estado del canal: tipo de tráfico, ocupación, potencia del Wi-Fi y piso. Eso es justo la descripción de lo normal.

**2. ¿Por qué hay una PCA entre la CNN y el bosque?**
El Isolation Forest corta al azar en una dimensión cada vez. Con cientos de dimensiones, la mayoría de los cortes caen en direcciones que no separan nada. La PCA deja las direcciones donde lo normal de verdad varía. La tesis lo mide: sin PCA la exactitud baja de 85,74 % a 65,45 % (Garlick, 2024, tabla 5.2). Aquí «sin PCA» entra a la búsqueda para comprobarlo con nuestros datos.

**3. Los filtros salieron de una imagen RGB de \(400 \times 400\). ¿Por qué valen aquí?**
No se da por hecho que valgan. Son el punto de partida de la búsqueda. Cada capa busca sus filtros entre 8 y 64, el número de capas se elige por lo que una celda de salida alcanza a ver en nuestra imagen, y el tamaño del vector se limita por las ventanas que hay para estimarlo. Si gana la receta de la tesis, queda medido; si no, queda medido también.

**4. ¿En qué se diferencia MARSS del CAE, si los dos aprenden solo de lo normal?**
El CAE aprende a reconstruir la ventana y da la alarma cuando reconstruye mal. MARSS no reconstruye: aprende una descripción de la ventana y pregunta, con un detector aparte, si esa descripción es rara. Por eso se puede cambiar el detector sin reentrenar la red, y por eso se puede comparar con el modelo 3, que usa el mismo bosque sobre 12 características hechas a mano.

**5. ¿Por qué las cifras de esta réplica van a salir peores que las de la tesis?**
Por tres razones. La tesis fijó su umbral mirando el test, y aquí se fija con ventanas normales de validación. Su «normal» era un canal vacío, y el nuestro lleva Wi-Fi, que se parece más a un ataque. Y probó una sola forma de interferencia, mientras que aquí hay seis familias, cuatro de ellas nunca vistas durante la búsqueda.

## Referencias

1. Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
2. Garlick, E., Hesham, N., Hassan, M. Z., Ahmed, I., Chaaban, A. y Hossain, M. J. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. *IEEE Transactions on Machine Learning in Communications and Networking*, 3, 814–834. https://doi.org/10.1109/TMLCN.2025.3585849
3. Wang, L. et al. (2019). An efficient approach to informative feature extraction from multimodal data. *AAAI*. https://arxiv.org/abs/1811.08979
4. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2008). Isolation Forest. *IEEE ICDM*, 413–422. https://doi.org/10.1109/ICDM.2008.17
5. Akiba, T., Sano, S., Yanase, T., Ohta, T. y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2623–2631. https://doi.org/10.1145/3292500.3330701
6. Kingma, D. P. y Ba, J. (2015). Adam: A method for stochastic optimization. *International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1412.6980
7. Lo común a los seis modelos: `docs/contrato.md`.
8. Dataset, espectrograma y bloque operativo de MARSS: `docs/ruben.md`.
9. Pipeline y CAE: `docs/daniela.md`.
10. Protocolo: `docs/fabian.md`.
11. Catálogo e Isolation Forest: `docs/kendry.md`.
12. VAE y estadística: `docs/diego.md`.
