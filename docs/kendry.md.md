# Detección de anomalías en el espectro radioeléctrico: respuesta al problema e Isolation Forest

**Integrante:** Kendry. **Estado:** propuesta de investigación, sin resultados experimentales de RF todavía.

**Alcance:** se sigue el Plan de Estudio Individual de Kendry [I2], que asigna Isolation Forest y el catálogo de anomalías. Por aclaración de Kendry, las responsabilidades atribuidas a Daniela en el plan general [I1] corresponden a Kendry y viceversa. El archivo documenta Isolation Forest; la representación común de datos corresponde a Daniela.

## 1. Respuesta al Tema 3

El objetivo es detectar cambios anómalos del espectro radioeléctrico sin disponer de ejemplos de todos los ataques posibles, especialmente cuando la interferencia es débil. La propuesta compara seis métodos, incluyendo el detector de energía como línea base y una réplica de MARSS [I1, I2, I3]. MARSS combina la extracción de representaciones convolucionales de espectrogramas con Isolation Forest [3, 4]; otros antecedentes, SAIFE y WANDA, muestran estrategias diferentes de detección sin etiquetas de ataque [5, 6].

Cada observación es una ventana de espectrograma de F frecuencias por T instantes, obtenida de una sub-banda definida en el dataset. La sección 4.3 del estado del arte [I4] propone utilizar como banco principal capturas reales de Wi-Fi de 2,4 GHz de WIRID-LAB [9] y como segundo banco WASD [11]. Según el modelo, se consume esta matriz o un vector de características extraído de ella. Se plantean dos hipótesis [I3]:

- H₀: actividad radioeléctrica legítima y ruido habitual.
- H₁: observación que se aparta de la normalidad (por presencia de interferencia, ausencia de señal esperada o cambio de parámetros).

Cada modelo devuelve una puntuación s(x); se declara H₁ si s(x) > τ y H₀ en caso contrario. El umbral τ se fija exclusivamente con ventanas normales de validación, para tasas nominales de falsas alarmas de 1 % y 5 % (decisión del equipo [I1, I2]). Las etiquetas se reservan para construir y evaluar el test; no intervienen en el ajuste. Para resolver la ambigüedad del plan general respecto a ataques de desarrollo, se propone elegir hiperparámetros con validación normal y congelar todo antes del test.

El SNR se expresa como 10 log₁₀(P_señal/P_ruido). Si se mide la intensidad de la interferencia frente a ruido o frente a señal legítima, se debe indicar explícitamente la magnitud (INR o ISR, respectivamente), sin confundirla con el SNR de la señal legítima. El barrido de −10 a +20 dB, en pasos de 5 dB, es una decisión del proyecto; Rubén y Fabián deben fijar la magnitud exacta y la convención usada en todos los modelos [I1, I3]. La resiliencia se mide con P_d frente a esa magnitud a P_fa nominal fija. Tiempo real se entiende como latencia acotada por ventana, incluyendo extracción de características, puntuación y decisión. Se comparará esa latencia con el intervalo de llegada de ventanas, no se afirmará que existe un sistema desplegado.

### Por qué no basta un detector de potencia

El estado del arte (§1.8) vincula esta limitación con el muro de SNR: bajo incertidumbre en la potencia del ruido, aumentar el tiempo de observación no garantiza una detección robusta mediante energía [I4, 12]. Tres situaciones motivan la comparación [I3, 3, 4, 6]:

1. Interferencia débil: la variación de potencia puede resultar indistinguible de las fluctuaciones del ruido.
2. Interferencia pulsada: el promedio temporal puede diluir una ráfaga breve.
3. Señal de aspecto ruidoso: una observación puede tener potencia semejante a lo normal, aunque presente diferencias estructurales.

Son limitaciones esperadas, no garantías de que los modelos de ML funcionen mejor. Si la anomalía y la normalidad son indistinguibles en la representación, ningún modelo puede separarlas de manera fiable. Si los modelos no mejoran al detector de energía en las condiciones acordadas, se informará el resultado sin ocultarlo, conforme al criterio estadístico de Diego.

## 2. Justificación del aprendizaje no supervisado

No se conocen de antemano todos los patrones anómalos futuros. Un clasificador supervisado de categorías de ataque requiere ejemplos etiquetados de esas categorías; su generalización a ataques nuevos no está garantizada. Por ello se utiliza detección de novedad: ajustar el modelo solo con ventanas normales y detectar observaciones atípicas. Esta es una aplicación de detección de anomalías sin etiquetas de ataque, aunque la selección de datos normales requiere conocimiento previo del entorno [1, 2, 3, 4].

A diferencia del umbral de energía, Isolation Forest aprende particiones de los datos; PCA aprende un subespacio; los modelos convolucionales aprenden representaciones o reconstrucciones. El objetivo no es identificar el nombre, autor o intención del ataque, sino emitir una alerta de posible anomalía. Una transmisión legítima novedosa también puede causar una falsa alarma.

### Tabla integradora (provisional; validar con cada integrante)

| Modelo | Qué ajusta con lo normal | Hipótesis de utilidad | Límite esperado |
|---|---|---|---|
| Detector de energía | Referencia de potencia y umbral; no aprende representación | Línea base rápida | Variaciones sutiles de potencia |
| PCA | Subespacio lineal | Detectar desviaciones de la estructura lineal | Relaciones no lineales |
| Isolation Forest | Particiones aleatorias de características | Detectar combinaciones atípicas con bajo costo | Pierde estructura temporal no representada |
| CAE | Reconstrucción de espectrogramas normales | Detectar patrones tiempo-frecuencia anómalos | Puede reconstruir también anomalías |
| VAE o AAE | Representación latente regularizada y reconstrucción | Comparar una representación generativa | Mayor complejidad; puede reconstruir anomalías |
| MARSS | Representación CNN y detector sobre el latente | Detección con supresión de fondo y características aprendidas | Costo y dependencia de la representación |

Origen: fichas propuestas en [I1, I3] y antecedentes [1, 4, 5]. Todas las expectativas son hipótesis del proyecto; el modelo generativo y las filas de otros integrantes están pendientes de confirmación.

## 3. Catálogo de anomalías

Propuesta de test en datos grabados o simulaciones offline, sin emisiones radioeléctricas de interferencia. Taxonomía de partida: documento de apoyo [I3]; antecedentes de vigilancia de interferencias [3, 4, 6]. Las características y asignaciones de la tabla son propuestas del equipo, no resultados publicados. El estado del arte (§4.3) propone WIRID-LAB como base real y TorchSig como herramienta de simulación offline [I4, 9, 10]. Rubén debe confirmar los archivos concretos, particiones y clases disponibles. El conjunto WASD incluye mediciones LTE/5G y anomalías sintéticas de tono, barrido y pulso, por lo que ofrece un banco complementario y no una réplica idéntica del entorno Wi-Fi [11].

| Anomalía | Aspecto tiempo-frecuencia | Rasgo candidato | Representación de prueba offline | Uso propuesto |
|---|---|---|---|---|
| Tono continuo | Traza estrecha persistente | Pico/promedio, entropía | Componente estrecha persistente | Tipo conocido para diseño; muestras solo en test |
| Barrido | Traza con frecuencia variable | Variación del centroide o pico | Traza de frecuencia variable | Tipo conocido para diseño; muestras solo en test |
| Ruido de banda ancha | Fondo elevado | Energía total, piso de ruido | Elevación difusa del fondo | Tipo conocido para diseño; muestras solo en test |
| Banda parcial | Energía concentrada en parte de la banda | Energía por subbanda | Perturbación de una región espectral | Tipo conocido para diseño; muestras solo en test |
| Pulsado | Cambios breves en el tiempo | No diseñar un rasgo dedicado usando esta clase | Perturbación intermitente | Reservado como no visto |
| Señal débil tipo LPI | Patrón difuso difícil de distinguir | No diseñar rasgo dedicado usando esta clase | Anomalía débil de aspecto ruidoso | Reservado como no visto |
| Ausencia de señal esperada | Desaparición de actividad habitual | Ocupación | Segmento con actividad esperada ausente | Condicional a actividad normal identificable |
| Cambio de ancho de banda | Cambio de extensión espectral | Ancho de banda ocupado | Variación del ancho observado | Condicional a dataset |
| Cambio de potencia | Desplazamiento de nivel de una señal | Energía por subbanda | Variación de amplitud observada | Condicional a dataset |
| Subida de piso de ruido | Elevación del fondo | Estimación del piso | Cambio de fondo | Incluir si no duplica banda ancha |

Los seis primeros tipos se proponen como catálogo principal; el estado del arte contempla cinco familias sintéticas para el banco principal, mientras que la señal débil de aspecto ruidoso se mantiene como extensión pendiente de disponibilidad y de acuerdo con el plan individual [I2, I4]. Los restantes se incluirán si es posible distinguir cambios anómalos de la variabilidad legítima; de lo contrario se declararán fuera del alcance, justificándolo. El estado del arte (§4.3) identifica CIPSEC como respaldo con capturas de cuatro tipos de interferencia; no se da por incluida su licencia ni su suficiencia para repeticiones independientes. Bluetooth, drones y tonos grabados solo se incorporarán si Rubén confirma fuentes y contexto: su mera presencia no equivale a una anomalía. Ninguna clase reservada se utilizará para diseñar características específicas, ajustar hiperparámetros o calibrar umbrales. Se congelará la representación antes del test. Una simulación de aspecto ruidoso no demuestra por sí misma que la señal sea LPI en condiciones reales.

## 4. Modelo 3: Isolation Forest

### 4.1. Por qué sirve y qué se espera que permita

Isolation Forest (iForest), propuesto por Liu, Ting y Zhou en 2008 y ampliado en 2012 [1, 2], detecta observaciones difíciles de encontrar en el comportamiento habitual mediante particiones aleatorias. Puede separar combinaciones de características que un umbral unidimensional o un subespacio lineal no distingue. Se ajusta únicamente con las ventanas normales del proyecto.

Hipótesis: puede mejorar la detección respecto al detector de energía y PCA para determinadas anomalías, manteniendo bajo costo en CPU. No se garantiza la detección a bajo SNR; depende de que la representación preserve alguna diferencia entre H₀ y H₁. No reconoce patrones temporales que no estén codificados en el vector.

### 4.2. Cómo funciona en sencillo

Imaginemos varias casas próximas en un barrio y una casa aislada en el campo. Si hacemos cortes aleatorios en un mapa, normalmente hacen falta menos cortes para separar la casa aislada. Isolation Forest aplica esa idea a puntos en un espacio de características. Cada árbol selecciona aleatoriamente una variable y un punto de corte dentro de su rango observado; repite la partición en sus ramas hasta alcanzar una condición de parada. Varios árboles reducen la dependencia de un corte particular [1, 2]. No es Random Forest de clasificación: no usa etiquetas, impureza de clases ni votación de categorías.

### 4.3. Qué hacer en el proyecto

1. Recibir los vectores de entrenamiento, validación y test de la representación común. Ajustar el preprocesamiento únicamente con el bloque de entrenamiento normal.
2. Construir el bosque con `fit(X_train_normal)`.
3. Calcular `-score_samples(X_val_normal)` y obtener el cuantil correspondiente a la tasa nominal de falsas alarmas.
4. Guardar el bosque, esquema y escalador de características, semilla, umbrales y versiones.
5. Para cada nueva ventana, extraer el mismo vector, aplicar la misma transformación y calcular la puntuación.
6. Comparar con el umbral congelado y evaluar contra las etiquetas de test.

La inversión de signo se basa en la convención de scikit-learn [7]; el protocolo es decisión del equipo [I1, I2].

### 4.4. Entradas y requisitos de los datos

El modelo consume una matriz numérica X de dimensión N × d: N ventanas y d características por ventana. Una nueva ventana se presenta con forma 1 × d. No recibe directamente muestras IQ, etiquetas ni espectrogramas completos. La representación común debe derivar de la misma STFT que los demás modelos [I1, I2]. Se propone el siguiente ejemplo ilustrativo de seis características; la lista final y d dependen de Daniela:

| Característica | Unidad o escala | Normal (ejemplo) | Atípica (ejemplo) |
|---|---|---:|---:|
| Energía media | dB relativos a una referencia fija | −75 | −74 |
| Piso de ruido estimado | dB relativos | −91 | −91 |
| Entropía espectral normalizada | Adimensional | 0.82 | 0.47 |
| Relación pico/promedio | Adimensional (potencia lineal) | 3.1 | 12.8 |
| Ancho de banda ocupado | Fracción de banda | 0.55 | 0.25 |
| Ocupación temporal | Fracción de ventana | 0.70 | 0.72 |

Estos valores son inventados para explicar el formato; no provienen de una captura ni garantizan una detección. Las características deben mantener orden, significado, unidades, resolución y tratamiento de datos faltantes idénticos entre particiones. El proyecto propone entradas finitas, control de valores inválidos y normalización ajustada solo con datos normales de entrenamiento. La estandarización z=(x−μ)/σ facilita compartir la entrada con PCA, aunque iForest no la exige intrínsecamente: sus cortes son por variable y una transformación afín positiva conserva el orden relativo. Las variables constantes deben manejarse sin división por cero. No normalizar cada ventana de manera que se pierdan cambios de potencia de interés. Evitar ventanas solapadas en particiones diferentes.

Antecedentes: MARSS utiliza vectores latentes extraídos de espectrogramas mediante una CNN, no los estadísticos manuales de este modelo [3, 4]. SAIFE trabaja sobre PSD y WANDA investiga detección sin etiquetas de señales RF de baja probabilidad de intercepción [5, 6]; son antecedentes del problema, no pruebas de que exijan la misma entrada que iForest. La dimensión final del vector, la STFT y el tamaño de las ventanas siguen pendientes de la representación común. La ficha de WIRID-LAB informa 15 millones de muestras por segundo y capturas de un segundo por punto de medición [9]; esto describe la adquisición, no el número de características ni la duración de cada ventana que recibirá iForest.

#### 4.4.1. Aplicación al banco de datos propuesto en el estado del arte

- **Banco principal (WIRID-LAB):** el estado del arte [I4, §4.3] identifica tráfico Wi-Fi de 2,4 GHz y registros separados de tráfico limpio e interferido. Se deben comprobar los metadatos y la integridad de los archivos de la fuente [9] antes de seleccionar los registros normales. La ubicación de adquisición y las condiciones de captura no prueban que la normalidad aprendida represente el espectro cubano.
- **Datos de prueba:** el catálogo de la sección 3 se aplica a grabaciones y simulaciones exclusivamente offline; el estado del arte propone TorchSig [10]. Las familias reservadas no se utilizan para construir características específicas ni ajustar el modelo. Las perturbaciones de test que compartan una captura de origen deben permanecer en la misma partición que dicha captura, para impedir fuga de información.
- **Banco secundario (WASD):** el repositorio documenta 19 bandas LTE/5G y 85 500 espectrogramas, con matrices normales/anómalas y metadatos [11]. En este proyecto se propone evaluar por separado (a) el traslado directo del modelo Wi-Fi, solo si es posible igualar significado y unidades de las características, y (b) un modelo ajustado y calibrado únicamente sobre normalidad LTE/5G, con test independiente. No confundir el segundo caso con generalización sin reentrenamiento. Se requiere confirmar si la representación disponible permite calcular todas las columnas del vector; en caso contrario, no comparar directamente los resultados.
- **Partición y formatos:** conservar los metadatos SigMF (frecuencia, frecuencia de muestreo, formato numérico y demás parámetros disponibles), dividir por captura original antes de crear ventanas y aplicar las transformaciones con parámetros ajustados exclusivamente sobre entrenamiento normal. Los valores de potencia absoluta requieren calibración del receptor; de no existir, emplear unidades relativas coherentes [I4, §4.1; 13].

La elección de estos bancos procede de la revisión del equipo, no de una exploración experimental propia. Se ha contrastado la ficha bibliográfica de WIRID-LAB y la documentación pública de WASD, pero no se han descargado ni analizado sus archivos. El volumen definitivo y la disponibilidad de todas las clases dependen de la revisión de Rubén.

### 4.5. Qué aprende y cómo procesa los datos

En el ajuste se toma una submuestra de ψ ventanas para cada árbol, se eligen características y cortes aleatorios, y se construyen nodos y ramas. Cambian la estructura del árbol, los umbrales de sus nodos y las hojas; no hay pesos neuronales, descenso de gradiente, épocas ni función de pérdida que optimizar. Al terminar, el bosque queda congelado.

En inferencia se recorre cada árbol con el vector nuevo, evaluando los cortes ya aprendidos. Se obtiene la longitud de camino h(x), con una corrección cuando una hoja contiene varias muestras. La formulación original usa [1, 2]:

$$s(x)=2^{-E[h(x)]/c(\psi)}$$

$$c(n)=2H_{n-1}-2(n-1)/n,\quad n>1$$

H es el número armónico y c(n) normaliza la longitud de camino esperada; c(1)=0. Los caminos cortos producen puntuaciones mayores. La puntuación es un grado de rareza, no una probabilidad calibrada de ataque. En scikit-learn `score_samples` tiene el signo contrario al de la formulación habitual; por ello se emplea `-score_samples` [7].

### 4.6. Hiperparámetros

Valores propuestos, no óptimos demostrados. Ajustar la rejilla al presupuesto común de Fabián.

| Parámetro | Inicial | Alternativas | Efecto |
|---|---|---|---|
| `n_estimators` | 100 | 100, 200, 300 | Más árboles estabilizan la puntuación, con mayor costo |
| `max_samples` | 256 | 128, 256, 512 (si hay suficientes filas) | Resolución de las particiones y costo |
| `contamination` | `auto` | 0.01 y 0.05, solo para ilustrar el umbral interno | Cambia el `offset_`, no las puntuaciones de `score_samples` |
| `max_features` | 1.0 | Fijo | Todas las columnas disponibles por árbol |
| `bootstrap` | False | Fijo | Submuestreo sin reemplazo |
| `random_state` | Semilla del protocolo | 5–10 semillas | Reproducibilidad |

Fuente del significado de parámetros: [7]. Con puntuación `-score_samples` y umbral externo, variar `contamination` no aporta una configuración distinta del detector; se deja en `auto` en las corridas comparativas. No confundir contaminación supuesta con falsa alarma medida en validación. La rejilla de 9 combinaciones es candidata, sujeta a aprobación y presupuesto.

### 4.7. Validación y salida

Se sigue el protocolo de Fabián y Diego [I1, I2]: cinco bloques temporales para validación cruzada dentro del entrenamiento, como mínimo cinco semillas independientes (diez si el equipo puede), mismos datos y presupuesto de búsqueda para todos. No se toca el test hasta congelar el modelo. Se propone seleccionar con estabilidad del umbral y de la falsa alarma en bloques normales, considerando costo, sin optimizar detección sobre ataques. Este criterio no garantiza máxima detección y debe acordarse con Fabián.

$$\tau_\alpha=Q_{1-\alpha}(s(X_{val,normal}))$$

Si s(x)>τ, salida 1 (anomalía); si s(x)≤τ, salida 0 (normal). Por ejemplo, con un umbral hipotético de 0.60, una puntuación 0.43 resulta normal y 0.71 anómala. Las cifras son ilustrativas, no resultados RF. El cuantil empírico aproxima la tasa deseada; empates, tamaño finito y cambios del entorno pueden hacer que la P_fa real difiera. Se recomienda contar con miles de ventanas normales de validación independientes o considerar la dependencia temporal e incertidumbre al estimar colas del 1 %.

En test se registran P_d=TP/(TP+FN), P_fa=FP/(FP+TN), AUC-ROC, AUC-PR, resultados por clase y nivel de SNR, latencia, memoria y tiempo de ajuste. Se informan media, desviación e intervalos según el protocolo común; la latencia debe incluir preprocesamiento además de inferencia. Las métricas y su selección son las del documento de apoyo [I3]. Una corrida única no permite evaluar la variabilidad por cortes aleatorios. No se informan cifras hasta realizar las corridas RF.

```python
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# X_train_normal, X_val_normal, X_test: matrices del pipeline común.
# Si ya se entregan escaladas, no repetir el escalado.
scaler = StandardScaler().fit(X_train_normal)
Xtr = scaler.transform(X_train_normal)
Xva = scaler.transform(X_val_normal)
Xte = scaler.transform(X_test)
model = IsolationForest(n_estimators=100, max_samples=256,
                        contamination='auto', random_state=42, n_jobs=-1)
model.fit(Xtr)
val_scores = -model.score_samples(Xva)
thresholds = {a: float(np.quantile(val_scores, 1-a)) for a in (0.01, 0.05)}
test_scores = -model.score_samples(Xte)
predictions = {a: (test_scores > tau).astype(int) for a, tau in thresholds.items()}
```

Esqueleto de implementación basado en [7, 8]. No sustituye el protocolo completo ni el dataset.

### 4.8. Costo y requisitos de ejecución

El algoritmo original aprovecha submuestreo y presenta costo moderado [1, 2]. Como aproximación, para M árboles y ψ muestras por árbol, construir el bosque requiere O(M ψ log ψ) en condiciones típicas; puntuar una ventana requiere O(M log ψ) y almacenar los árboles O(M ψ). Se debe sumar el costo de las características, carga de datos y del preprocesamiento.

| Recurso | Recomendación orientativa para el proyecto |
|---|---|
| CPU | Procesador de 64 bits, 2 núcleos como punto de partida, 4 o más recomendados |
| RAM | 4 GB para pruebas pequeñas; 8 GB recomendados; 16 GB si se cargan muchos datos |
| GPU | No necesaria para Isolation Forest en scikit-learn |
| Disco | 1–2 GB libres para entorno; espacio adicional según dataset |
| Software | Python 3.11 o superior compatible con las versiones elegidas; NumPy, scikit-learn, opcionalmente SciPy, pandas y matplotlib |
| Plataforma | Windows/Linux/macOS; Kaggle o Colab opcionales |

Instalación básica: `python -m pip install numpy scikit-learn scipy pandas matplotlib`. Registrar versiones de Python y librerías al ejecutar. Las cifras de hardware son recomendaciones del proyecto, no mínimos oficiales. La adquisición a 15 Msps de WIRID-LAB [9] puede exigir más memoria y disco durante la lectura y transformación de IQ que durante el ajuste de iForest. Conviene procesar por captura o lotes y guardar los vectores tabulares sin cargar todo el IQ en RAM. La RAM depende de N y d: una matriz de 100 000 × 30 en float64 ocupa aproximadamente 24 MB antes de copias, árboles y demás datos. El modelo puede ejecutarse localmente sin Kaggle; no se ha confirmado el hardware personal de Kendry ni el volumen definitivo del dataset. Se realizó una prueba de humo con datos tabulares artificiales, no con espectro RF, en scikit-learn 1.8.0, que comprobó el ajuste y cálculo de puntuaciones. No acredita rendimiento ni latencia sobre el dataset real.

### 4.9. Cómo responde al problema original

Fortaleza: aprende particiones de características normales sin etiquetas de ataque y permite una puntuación por ventana con costo relativamente reducido. Límite: si los cambios anómalos no quedan representados en las características, el bosque no puede recuperarlos; cambios legítimos del entorno pueden elevar las falsas alarmas. Se comprobará si aporta resiliencia a bajo SNR frente al detector de energía, sin asumir el resultado.

### 4.10. Trazabilidad y referencias

Las definiciones de árbol, puntuación y submuestreo se apoyan en [1, 2]; el API, la orientación del score y los hiperparámetros en [7, 8]; los antecedentes RF en [3–6, 12]; los datos y formatos en [9–11, 13]; el diseño experimental y las métricas seleccionadas en [I1–I4]. Las dimensiones, catálogo final, rejilla aprobada y requisitos medidos deben actualizarse cuando se cierren las dependencias. Los resultados propios deberán citar modelo, versión, semilla, partición y métrica.

## Bibliografía

1. Liu, F. T., Ting, K. M., y Zhou, Z.-H. (2008). *Isolation Forest*. IEEE ICDM, 413–422. https://doi.org/10.1109/ICDM.2008.17
2. Liu, F. T., Ting, K. M., y Zhou, Z.-H. (2012). *Isolation-Based Anomaly Detection*. ACM TKDD, 6(1). https://doi.org/10.1145/2133360.2133363
3. Garlick, E. (2024). *An unsupervised machine learning approach to real-time spectrum sensing in dynamic communication channels*. University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
4. Garlick et al. (2025). *Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept*. IEEE. https://ieeexplore.ieee.org/document/11068948/
5. Rajendran, S., Meert, W., Lenders, V., y Pollin, S. (2018). *Unsupervised Wireless Spectrum Anomaly Detection with Interpretable Features*. https://arxiv.org/abs/1807.08316
6. Gusain et al. (2024). *Automated and Blind Detection of Low Probability of Intercept RF Anomaly Signals*. https://dspace.mit.edu/handle/1721.1/158078
7. Scikit-learn developers (s. f.). *IsolationForest — API reference*. https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html
8. Scikit-learn developers (s. f.). *StandardScaler — API reference*. https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html

9. Rugeles, J., Guillen, E., y Sampaio Cardoso, L. (2024). *WiFi 2.4 GHz Jamming attack scenario P2 measurements using ADALM Pluto and Maia SDR*. Zenodo. https://doi.org/10.5281/zenodo.10456777
10. TorchDSP (s. f.). *TorchSig: A PyTorch Signals Toolkit* [software]. https://torchsig.com/ ; https://github.com/TorchDSP/torchsig
11. Kim, J., Kim, H., y Kim, B. (2024). *Wireless Anomaly Signal Dataset (WASD): An Open Dataset for Wireless Cellular Spectrum Monitoring and Anomaly Detection*. IEEE Access. https://doi.org/10.1109/ACCESS.2024.3521946 ; https://github.com/bk-squared/WASD
12. Tandra, R., y Sahai, A. (2008). *SNR Walls for Signal Detection*. IEEE Journal of Selected Topics in Signal Processing, 2(1), 4–17. https://doi.org/10.1109/JSTSP.2007.914879
13. SigMF (s. f.). *Signal Metadata Format Specification*. https://sigmf.org/

### Documentos internos aportados por el equipo

- [I1] *Plan de trabajo: propuesta de detección de anomalías y ataques en el espectro* (plan.md, copia suministrada).
- [I2] *Plan de Estudio Individual: Kendry — Respuesta al Problema, Aprendizaje No Supervisado, Catálogo de Ataques y Modelo 3 (Isolation Forest)*.
- [I3] *Detección de anomalías y ataques en el espectro con aprendizaje no supervisado en entornos de bajo SNR* (documento de apoyo).

- [I4] *Estado del Arte: Monitoreo y Gestión del Espectro Radioeléctrico mediante Aprendizaje Automático* (state_of_art.md, copia suministrada; especialmente §§1.8, 4.1, 4.3 y 5.2).

**Pendientes de integración:** confirmar archivos y particiones del banco propuesto, representación, convenciones de SNR/INR/ISR, tabla de modelos y presupuesto experimental. La normativa cubana y antecedentes nacionales deben verificarse en fuentes oficiales antes de usarlos para fijar frecuencias; no se han incorporado valores de banda ni atribuciones no verificadas.
