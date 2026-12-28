# Modelo 2: réplica de MARSS

**Responsable:** Samy

Este archivo cierra el núcleo algorítmico de MARSS: CNN con Soft-HGR, PCA, Isolation Forest, puntuación por ventana e hiperparámetros. El camino de los datos, la supresión de fondo y la doble validación GNU Radio / captura por aire los cierra Rubén en `docs/ruben.md`, sección 14. La entrada la cierra Daniela. El protocolo lo cierra Fabián.

La receta cerrada del banco es el generador `1.2` (`docs/ruben.md`, sección 10.8). El banco que está en disco sigue siendo el `1.1`. MARSS lee el espectrograma ya guardado. Cuando se regenere el banco `1.2`, se leen los archivos nuevos, con la misma receta.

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

**Pares.** **Decisión de este informe.** Si \(X\) e \(Y\) fueran independientes, HGR sería 0 y el primer término no daría señal. El par tiene que compartir información. En la tesis los pares son archivos consecutivos de normales (Garlick, 2024, listado 6.3). El artículo arma pares con el DataLoader y los toma al azar del conjunto de normales (Garlick et al., 2025, algoritmo 1, Feature Extraction Module Design). En esta réplica el par es (ventana \(t\), ventana \(t+1\)) de la misma partición de entrenamiento normal, sin solape (`docs/ruben.md`, secciones 3 y 5). Las ventanas vecinas comparten el tráfico Wi-Fi y el piso del receptor. Un par al azar, como el del artículo, mezclaría silencio con Wi-Fi y dejaría menos en común.

---

## 1. Por qué sirve para este problema y qué se espera que permita

**Por qué sirve.** El enunciado pide aprender una representación de lo normal sin catálogo de ataques y puntuar una interferencia aunque sea débil o desconocida. La tesis lo motiva con la imposibilidad de etiquetar todas las interferencias (Garlick, 2024, sección 3.2.1). Frente a los otros modelos, MARSS separa la representación aprendida del detector. Eso permite medir si aprender la representación aporta algo frente a las 12 características del modelo 3.

**Qué se espera que permita** (hipótesis, no resultado):

- Marcar una ventana anómala a INR bajo, también en ataques no vistos: barrido, banda parcial, pulso y señal débil (`docs/kendry.md`, sección 3).
- Medir si la detección cabe en el tiempo de una ventana.
- **No se espera** que nombre el ataque. Tampoco que funcione bien con banda ancha: la tesis anticipa que puede confundirla con ruido (Garlick, 2024, sección 6.2).

**Entrenamiento solo con lo normal.** La CNN, la PCA y el Isolation Forest se ajustan solo con ventanas normales. Es la misma condición de `docs/kendry.md`, sección 2.

## 2. Cómo funciona, en sencillo

Dos redes gemelas miran pares de ventanas normales vecinas y aprenden a describirlas de forma que las descripciones coincidan. Una ventana nueva se describe con una de esas redes. Si la descripción cae donde casi nunca caen las ventanas normales, el Isolation Forest la aísla en pocos cortes y la puntuación sube.

Mecanismo: espectrograma guardado \(\to\) CNN \(\to\) vector \(\to\) PCA \(\to\) Isolation Forest \(\to\) \(s(x) > \tau_\alpha\).

Con 4 capas y ancho \(\times 1\), el vector tiene 525 valores. Con 3 capas, la última salida queda en \(40 \times 9 \times 9 = 3240\) valores. PCA se ajusta sobre el tamaño que deje la CNN ganadora.

## 3. Qué hay que hacer con él en este proyecto

1. Leer el `*_spec.npy` ya guardado y aplicar el z-score de Train \(H_0\). El camino desde la ventana hasta esa imagen lo cierra `docs/ruben.md`, sección 14.1.
2. En la semilla 0, elegir la CNN y después la segunda etapa con el cribado y la confirmación de Fabián.
3. Ajustar la CNN con pares \((t, t+1)\) de Train \(H_0\), minimizando \(-\)Soft-HGR. Guardar \(f_\theta\).
4. Aplicar \(f_\theta\) a Train \(H_0\), aplanar, estandarizar y ajustar PCA e Isolation Forest.
5. Fijar el umbral al 1 % y al 5 % con la validación normal (`docs/fabian.md`, paso 4).
6. Correr la prueba una sola vez (`docs/fabian.md`, paso 8).

Se guardan los pesos, el escalador, la PCA, el bosque, los dos umbrales, la semilla y el *hash*.

## 4. Entradas

- **Forma:** el mismo tensor \(1 \times 64 \times 64\) del CAE y del VAE (`docs/daniela.md`, sección 2.4). Daniela guarda 64 franjas de frecuencia y 64 columnas de tiempo. Esta réplica no cambia esos ejes.
- **Qué se lee.** El espectrograma ya guardado. No se recalcula la STFT (`docs/daniela.md`, sección 2; `docs/fabian.md`, paso 1).
- **Unidades:** dB sobre el piso de Train \(H_0\). Después, z-score de Train \(H_0\).
- **Simplificación de este informe.** La tesis usa imágenes RGB de \(400 \times 400\) en PNG, divididas entre 255 (Garlick, 2024, sección 4.3). El artículo usa PNG RGB de \(256 \times 256\), también divididas entre 255 (Garlick et al., 2025, Dataset Generation). Aquí se usa un canal en dB. El color de un mapa codifica la potencia de forma no lineal y en tres canales redundantes. El dB conserva la magnitud. El artículo mide que generar la imagen y guardarla en disco es el paso más caro de una predicción: unos 181 ms de ida y vuelta, frente a menos de 1 ms del modelo sin esa imagen (Garlick et al., 2025, Analysis of Time Complexity). Aquí el espectrograma ya está en un arreglo numérico.

**Supresión de fondo en esta réplica.**

1. Restar el piso y aplicar el z-score, igual que el CAE y el VAE. Eso va encendido (`docs/daniela.md`, sección 2.3; `docs/ruben.md`, sección 14.2). Diego deja escrito que no hay otra supresión en el pipeline común (`docs/diego.md`, sección 4.1).
2. Soft-HGR, que la tesis y el artículo atribuyen como el efecto de quedarse con lo común y filtrar el ruido.
3. El umbral de píxel de los niveles de potencia queda fuera, porque esos niveles quedan fuera.

No hay una tercera limpieza. Rubén cierra esa misma regla en el bloque operativo (`docs/ruben.md`, sección 14.2). Este archivo no la redefine.

**Aumentación.** **Decisión de este informe.** La tesis y el artículo mueven el brillo entre 0 y 20 % porque un fondo plano era demasiado uniforme (Garlick, 2024, p. 22; Garlick et al., 2025, Dataset Generation). En dB, se suma a toda la ventana un desplazamiento uniforme en \([-1, +1]\) dB durante el entrenamiento. Esa es la misma escala que Rubén ya usa entre capturas (`docs/ruben.md`, sección 7).

## 5. Qué hace el modelo con esas entradas

**Arquitectura** (Garlick, 2024, tabla 4.1), adaptada a \(64 \times 64 \times 1\), receta de partida de 4 capas y ancho \(\times 1\):

| Capa | Filtros | Kernel | Padding | Salida |
|---|---|---|---|---|
| Conv1 + ReLU + MaxPool \(2\times 2\) | 53 | \(3\times 3\) | 2 | \(53 \times 33 \times 33\) |
| Conv2 + ReLU + MaxPool \(2\times 2\) | 21 | \(3\times 3\) | 2 | \(21 \times 17 \times 17\) |
| Conv3 + ReLU + MaxPool \(2\times 2\) | 40 | \(3\times 3\) | 2 | \(40 \times 9 \times 9\) |
| Conv4 + ReLU + MaxPool \(2\times 2\) | 21 | \(3\times 3\) | 2 | \(21 \times 5 \times 5 = 525\) |

Unos 26 mil parámetros en esa receta. Sin capas densas (Garlick, 2024, p. 23). El artículo usa la misma familia de CNN de cuatro bloques convolucionales (Garlick et al., 2025, tabla 3).

**Pérdida.** Por lote de \(m\) pares, con \(f_i = f_\theta(x_i)\) y \(g_i = g_\phi(y_i)\) aplanados (Wang et al., 2019, algoritmo 2; Garlick, 2024, algoritmo 1):

1. Centrar por componente.
2. Covarianzas \(C_f\) y \(C_g\).
3. \(H = \frac{1}{m-1}\sum_i f_i^\top g_i - \tfrac12 \operatorname{tr}(C_f C_g)\).
4. Pérdida \(= -H\).

**Decisión de este informe:** se implementa la fórmula de Wang et al. (2019), no el listado 6.1 de la tesis. Ese listado usa `torch.max` del producto, suma solo tres elementos de la diagonal y centra con la media de todo el tensor (Garlick, 2024, p. 51). Con la fórmula del artículo de Soft-HGR cada término tiene el significado de la sección 0.1.

**Puntuación.** \(z = \operatorname{PCA}(\operatorname{escalado}(f_\theta(x)))\), \(s(x) = -\)`IsolationForest.score_samples(z)`. Mayor = más anómalo. `contamination` no interviene.

## 6. Hiperparámetros a comparar

Presupuesto de Fabián: 12 combinaciones para la CNN y 8 para la segunda etapa. Cuentan como un solo modelo.

### Por qué rejilla y no Optuna

La tesis y el artículo IEEE dejan que Optuna pruebe muchas combinaciones de la CNN, la PCA y el bosque. El artículo hace 50 intentos y busca la mayor exactitud en el conjunto de entrenamiento, que solo tiene normales (Garlick et al., 2025, Training Procedure and Hyperparameter Optimization). Optuna es un programa que va proponiendo combinaciones y se queda con las que mejor puntúan. Aquí se usa una lista fija, por una razón sencilla: este proyecto compara seis modelos, y busca un MARSS fuerte dentro de esa comparación. Si solo MARSS tuviera cincuenta intentos de Optuna, y el CAE solo seis combinaciones, MARSS podría ganar por haber buscado más. Por eso los seis modelos usan una lista corta de valores, escrita antes de buscar, con el mismo tope y el mismo criterio. En MARSS esa lista tiene 20 combinaciones: 12 de la CNN y 8 de la segunda etapa. Con 20 valores la lista se puede probar entera, se puede repetir y se puede enseñar en el informe: se probaron estas, ganó esta. Optuna tendría sentido si la lista creciera tanto que no cupiera en el tope. Con las rejillas actuales, la lista es más clara y deja la comparación en igualdad. Lo que sí se toma de la tesis y del artículo es el método: dos etapas, Soft-HGR, PCA e Isolation Forest.

### Rejilla

| Hiperparámetro | Partida | Rango | Se elige en |
|---|---|---|---|
| Capas convolucionales | 4 | \(\{3, 4\}\) | semilla 0 |
| Ancho (multiplica 53-21-40-21) | \(\times 1\) | \(\{\times 0{,}5, \times 1, \times 2\}\) | semilla 0 |
| Tasa de aprendizaje (Adam) | \(10^{-3}\) | \(\{10^{-3}, 3\cdot 10^{-4}\}\) | semilla 0 |
| PCA | varianza 0,95 | \(\{0{,}90, 0{,}95, 0{,}99\}\) o sin PCA | semilla 0 |
| Isolation Forest, `n_estimators` | 100 | \(\{100, 200\}\) | semilla 0 |
| Kernel, padding, pooling | \(3\times 3\), 2, \(2\times 2\) | fijos | — |
| Lote, épocas | 32; hasta 50 | fijos, con parada temprana | — |
| IF `max_samples`, `max_features`, `bootstrap` | 256; 1,0; False | fijos | — |
| Aumentación | \(\pm 1\) dB | fija | — |

CNN: \(2 \times 3 \times 2 = 12\). Segunda etapa: \(4 \times 2 = 8\).

**Por qué 3 o 4 capas.** **Decisión de este informe.** 4 capas es la receta de la tesis y del artículo. 3 capas pregunta si este espectrograma, más pequeño que el PNG de \(400 \times 400\) de la tesis y que el de \(256 \times 256\) del artículo, necesita menos red. 2 capas se aleja de la receta publicada. 5 capas agranda la búsqueda sin una razón de este banco.

**Por qué los tres anchos.** **Decisión de este informe.** \(\times 1\) es la receta publicada. \(\times 0{,}5\) y \(\times 2\) preguntan si hace falta la mitad o el doble de filtros. Un abanico más fino no cabe en las 12 combinaciones de la CNN.

**Por qué esas dos tasas.** **Decisión de este informe.** \(10^{-3}\) es una tasa habitual de Adam. \(3\cdot 10^{-4}\) es más lenta y pregunta si Soft-HGR, que no es convexa, necesita pasos más cortos. El CAE busca \(10^{-4}\) y \(10^{-3}\) porque su pérdida es reconstrucción. MARSS no copia esa rejilla: su pérdida es otra.

**Por qué se busca la varianza.** **Decisión de este informe.** 89 sale de Optuna en la tesis. 165 sale de Optuna en el artículo. Las dos cifras pertenecen a otra imagen y a otro \(H_0\). Aquí se busca la varianza, y \(k\) se adapta a lo que la CNN haya aprendido. 0,90, 0,95 y 0,99 cubren un subespacio estrecho, uno medio y uno amplio. Por debajo de 0,90 se tira demasiada variación de lo normal. Por encima de 0,99, \(k\) se acerca al tamaño del vector. «Sin PCA» repite la ablación de la tesis, tabla 5.2, y del artículo.

**Por qué 100 y 200 árboles.** Liu, Ting y Zhou (2008) usan 100. 200 pregunta si la puntuación se estabiliza. 300 queda para el modelo 3, que es solo el bosque (`docs/kendry.md`, sección 4.6).

**Por qué `max_samples = 256` fijo.** 256 es el valor de Liu, Ting y Zhou (2008). El presupuesto de MARSS ya está en 20. Si también se buscaran 128, 256 y 512, la segunda etapa pasaría de 8 a 24. El modelo 3 sí busca esos tres tamaños, porque ahí el bosque es el modelo entero. La pregunta «¿aporta aprender la representación?» se mide con el mismo tipo de bosque y la misma `max_features = 1`. `bootstrap = False` copia el muestreo sin reemplazo del artículo de Isolation Forest.

**Por qué lote 32 y hasta 50 épocas.** El texto de la tesis dice 50 épocas y lote 32 (Garlick, 2024, p. 25). El artículo también usa lote 32 y 50 épocas (Garlick et al., 2025, Training Procedure and Hyperparameter Optimization). El código de la tesis dice 10 y 16. Esta réplica sigue el texto: 32 y hasta 50, con parada temprana mirando \(H\) en validación normal.

## 6.1 Desarrollo del modelo

1. Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. Tesis de maestría, University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
2. Garlick, E., Hesham, N., Hassan, M. Z., Ahmed, I., Chaaban, A. y Hossain, M. J. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. *IEEE Transactions on Machine Learning in Communications and Networking*, 3, 814–834. https://doi.org/10.1109/TMLCN.2025.3585849
3. Wang, L., Wu, J., Huang, S.-L., Zheng, L., Xu, X., Zhang, L. y Huang, J. (2019). An efficient approach to informative feature extraction from multimodal data. *AAAI 2019*. https://arxiv.org/abs/1811.08979
4. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2008). Isolation Forest. *2008 Eighth IEEE International Conference on Data Mining*, 413–422. https://doi.org/10.1109/ICDM.2008.17
5. Akiba, T., Sano, S., Yanase, T., Ohta, T. y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2623–2631. https://doi.org/10.1145/3292500.3330701

## 7. Cómo se valida

Se aplica el protocolo de `docs/fabian.md`:

- Semilla 0: cribado de la CNN con un pliegue y tope de 10 épocas; confirmación de las 4 mejores en 5 bloques, con parada temprana. CNN congelada. Después, cribado y confirmación de la segunda etapa.
- Los dos miembros de un par están siempre en el mismo bloque.
- Elección por \(P_d\) en `dev_ataques` a −10, −5 y 0 dB, con \(P_{fa} \le 2\alpha\).
- Umbral en validación normal, paso 4 de Fabián.
- Semillas 1 a 10, mínimo 5. Submuestreo del 90 % por tramos.
- Test una sola vez por semilla.
- Métricas por INR y por familia. Intervalo bootstrap de Diego.
- La doble validación, simulación y captura por aire, la cierra `docs/ruben.md`, sección 14.3. Esta etapa mide en el banco simulado. Si falta la captura por aire, el informe no afirma detección en una antena.

**Qué saldría mal con una sola corrida.** La CNN parte de pesos al azar y Soft-HGR no es convexa. El Isolation Forest añade su propio azar.

**Corrección respecto de la tesis y del artículo.** Los dos fijan \(\gamma\) mirando el test (Garlick, 2024, sección 4.4.3; Garlick et al., 2025). Esta réplica fija \(\tau_\alpha\) solo con normales de validación. Hay que esperar cifras distintas de las publicadas.

## 8. Costo

- **Inferencia:** CNN, PCA y bosque. La tesis mide menos de 1 ms por muestra sin contar la imagen (Garlick, 2024, tabla 5.7). El artículo dice lo mismo: el modelo, sin generar la imagen, queda bajo 1 ms, y generar y guardar la imagen lleva el ciclo a unos 181 ms (Garlick et al., 2025, Analysis of Time Complexity). Aquí la latencia se mide en la corrida, con lote de 1, incluyendo la lectura del espectrograma ya guardado. No se escribe 0,97 ms como resultado de este banco.
- **Entrenamiento:** dos CNN. Hay como máximo 5 999 pares \((t, t+1)\) en las 6 000 ventanas de Train \(H_0\). GPU recomendada.
- **Memoria:** los pesos de la receta de partida ocupan poco. Se mide en la corrida.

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
| Optuna, 50 intentos | Tesis, tabla 4.2; artículo, Training Procedure and Hyperparameter Optimization | Rejilla de 20, sección 6 |
| Entrenar sin Wi-Fi como señal por defecto | Artículo, Contributions | Aquí el Wi-Fi es \(H_0\) |
| Niveles de potencia | Tesis, sección 4.5; artículo, Multi-Level Classification of Interference | Fuera, sección 11 |
| Validación OTA con USRP | Artículo, Experimental Performance Evaluation | La cierra Rubén, `docs/ruben.md`, sección 14.3 |
| Imagen PNG \(400 \times 400\) | Tesis, sección 4.3 | Espectrograma \(64 \times 64\) de Daniela |
| Imagen PNG \(256 \times 256\) | Artículo, Dataset Generation | El mismo espectrograma \(64 \times 64\) |
| Pares al azar del conjunto normal | Artículo, algoritmo 1 | Pares \((t, t+1)\) |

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
- **Frente al Isolation Forest del modelo 3:** el detector final es el mismo tipo de bosque, con `max_features = 1` y `bootstrap = False`. El modelo 3 busca `max_samples`; MARSS lo deja en 256, por el tope de 20. La diferencia principal es la entrada: 12 características hechas a mano, o representación aprendida y reducida con PCA.

## 13. Decisiones y origen

| Decisión | Origen |
| --- | --- |
| CNN, Soft-HGR, PCA, Isolation Forest | Garlick (2024); Garlick et al. (2025) |
| Fórmula de Soft-HGR | Wang et al. (2019) |
| Pares \((t, t+1)\) | **Decisión de este informe.** Sección 0.1 |
| Espectrograma guardado \(64 \times 64\) y z-score | `docs/daniela.md`, sección 2; `docs/ruben.md`, sección 14.1 |
| Supresión: piso, z-score y Soft-HGR | Sección 4; `docs/diego.md`; `docs/ruben.md`, sección 14.2 |
| Doble validación simulación / captura por aire | `docs/ruben.md`, sección 14.3 |
| Aumentación \(\pm 1\) dB | **Decisión de este informe.** Sección 4 |
| Rejilla en vez de Optuna | Párrafo de la sección 6; `docs/fabian.md`, paso 6 |
| Valores de la rejilla | Sección 6 |
| `max_samples = 256` fijo en MARSS | Liu, Ting y Zhou (2008); tope de 20 |
| Umbral, semillas, cribado | `docs/fabian.md` |
| Receta `1.2`, disco `1.1` | `docs/ruben.md`, sección 10.8 |

## Referencias

1. Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
2. Garlick, E., Hesham, N., Hassan, M. Z., Ahmed, I., Chaaban, A. y Hossain, M. J. (2025). Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept. *IEEE Transactions on Machine Learning in Communications and Networking*, 3, 814–834. https://doi.org/10.1109/TMLCN.2025.3585849
3. Wang, L. et al. (2019). An efficient approach to informative feature extraction from multimodal data. *AAAI*. https://arxiv.org/abs/1811.08979
4. Liu, F. T., Ting, K. M. y Zhou, Z.-H. (2008). Isolation Forest. *IEEE ICDM*, 413–422. https://doi.org/10.1109/ICDM.2008.17
5. Akiba, T., Sano, S., Yanase, T., Ohta, T. y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *Proceedings of the 25th ACM SIGKDD International Conference on Knowledge Discovery & Data Mining*, 2623–2631. https://doi.org/10.1145/3292500.3330701
6. Dataset, espectrograma y bloque operativo de MARSS: `docs/ruben.md`.
7. Pipeline y CAE: `docs/daniela.md`.
8. Protocolo: `docs/fabian.md`.
9. Catálogo y Isolation Forest: `docs/kendry.md`.
10. VAE y estadística: `docs/diego.md`.
