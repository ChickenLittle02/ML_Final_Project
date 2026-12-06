# Detección de anomalías y ataques en el espectro con aprendizaje no supervisado en entornos de bajo SNR

*Documento de apoyo: conceptos, definición del problema y diseño de un proyecto de ML que compara cinco modelos.*

le da respuesta a este tema

3. Detección de Anomalías y Ataques en el Espectro mediante Aprendizaje No Supervisado en Entornos de Bajo SNR

· Contenidos principales: Implementación de un framework de vigilancia espectral (como MARSS) que utilice técnicas de aprendizaje automático no supervisado para detectar interferencias maliciosas o anomalías en tiempo real. Se enfatiza la resiliencia en condiciones de baja relación señal-ruido (SNR) y la capacidad de operar sin conocimiento previo de los patrones de ataque.

## 1. Resumen

Este documento explica el tema "Detección de anomalías y ataques en el espectro mediante aprendizaje no supervisado en entornos de bajo SNR". Primero responde las preguntas conceptuales (qué es la vigilancia espectral, qué es MARSS, qué tipos de interferencias y anomalías existen, qué significa resiliencia a bajo SNR). Después define el problema de forma precisa, argumenta que es viable como proyecto de aprendizaje automático y propone un diseño experimental para comparar cinco modelos y decidir cuál es el mejor.

Idea central: en el espectro radioeléctrico casi todo el tiempo hay tráfico normal y, de vez en cuando, aparece algo que no debería estar (una interferencia o un ataque). No tenemos ejemplos etiquetados de los ataques futuros, y además la señal anómala puede ser más débil que el ruido. El reto es detectarla igualmente, en tiempo real.

## 2. Conceptos clave

### 2.1 ¿Qué es la vigilancia espectral?

La vigilancia (o monitoreo) espectral es la observación continua del espectro radioeléctrico para saber quién transmite, en qué frecuencia, con qué potencia y durante cuánto tiempo. Se hace con sensores, normalmente radios definidas por software (SDR), que capturan señales y las convierten en representaciones como:

- **PSD** (densidad espectral de potencia): potencia por frecuencia en un instante.
- **Espectrograma**: PSD a lo largo del tiempo, es decir, una imagen de frecuencia contra tiempo.

Se usa para hacer cumplir regulaciones, compartir espectro de forma dinámica, detectar transmisores no autorizados y proteger comunicaciones (militares, críticas, IoT, GNSS) frente a interferencias. En redes tácticas y cognitivas es la base de la "conciencia del espectro": la red necesita saber qué pasa en el canal para evitar interferencias y jamming y mantener la calidad del servicio.

### 2.2 ¿Qué es MARSS, cómo funciona y para qué se usa?

**MARSS** significa *Machine Learning Aided Resilient Spectrum Surveillance* (vigilancia espectral resiliente asistida por aprendizaje automático). Es un framework académico de detección automática de interferencias, propuesto para redes inalámbricas tácticas cognitivas (trabajo de Eli Garlick y colaboradores, con tesis en la Universidad de Columbia Británica, 2024).

**Cómo funciona (en dos etapas):**

1. **Extracción de características**: parte de espectrogramas, suprime ruido e información de fondo y usa una red neuronal convolucional (CNN) con una función de pérdida diseñada por los autores para obtener una representación de baja dimensión que separe señal normal de interferencia.
2. **Detección de anomalías**: sobre esas características aplica un detector no supervisado para decidir si hay interferencia. Además, el trabajo se extiende con una clasificación multinivel para estimar *cuánta* interferencia hay.

La propiedad distintiva es que es **totalmente no supervisado**: detecta interferencias desconocidas y ocultas en varias bandas sin usar etiquetas previas. Se validó con simulaciones en GNU Radio y con experimentos por aire (over-the-air) usando SDR.

**Para qué se usa:** conciencia del espectro y detección de jamming/interferencia en redes tácticas y cognitivas, donde conviene que la red reaccione (cambiar de canal, ajustar potencia) cuando detecta algo anómalo.

### 2.3 ¿Es libre o de pago?

MARSS no es un producto comercial que yo haya podido identificar: es un **método de investigación publicado** en un artículo científico y en una tesis de maestría. Lo que se puede decir con seguridad:

- La **tesis** está en el repositorio abierto de la UBC (acceso libre).
- El **artículo** está en una revista del IEEE; el acceso puede requerir suscripción o acceso institucional.
- **No encontré evidencia de un código público oficial.** Esto no prueba que no exista, así que conviene buscar en el artículo/tesis un enlace a repositorio, o escribir a los autores.

Si no hay código, el camino habitual es **reimplementar la idea** (CNN o autoencoder para características más un detector no supervisado) con librerías libres como PyTorch, scikit-learn y GNU Radio, que es justo lo que propone este proyecto. Trabajos relacionados como SAIFE (autoencoder adversarial) y WANDA (características más One-Class SVM) también son artículos académicos y sirven como referencia.

### 2.4 ¿Qué son las interferencias maliciosas?

Una interferencia es cualquier energía radioeléctrica no deseada que degrada la recepción de una señal legítima. Es **maliciosa** cuando se genera de forma deliberada para dañar: impedir la comunicación (denegación de servicio), engañar al receptor o espiar sin ser detectado. El caso más conocido es el *jamming*.

Distinción útil: la interferencia **no maliciosa** (un microondas, un dispositivo mal configurado, otra red en el mismo canal) también es una anomalía para el detector, pero su causa y su respuesta son distintas.

### 2.5 ¿Qué tipos de interferencias existen?

**Por intención:**

| Tipo | Descripción |
| --- | --- |
| Maliciosa | Jamming, suplantación (spoofing), transmisores falsos |
| No intencional | Co-canal, canal adyacente, intermodulación, dispositivos ISM (microondas, Bluetooth en banda WiFi) |

**Tipos de jamming / ataques más comunes:**

| Tipo | Características |
| --- | --- |
| Tono continuo (CW) | Una portadora fija; fácil de ver, ocupa poco ancho de banda |
| Multitono | Varias portadoras a la vez |
| Barrido (sweep/chirp) | Un tono que recorre la banda en el tiempo |
| Ruido de banda ancha (barrage) | Ruido que cubre toda la banda; sube el piso de ruido |
| Banda parcial | Ruido solo sobre parte de la banda o de los canales útiles |
| Pulsado | Ráfagas cortas con ciclo de trabajo bajo; difícil de promediar |
| Reactivo | Transmite solo cuando detecta actividad legítima; ahorra energía y es más sigiloso |
| Engañoso / spoofing / replay | Imita o repite señales legítimas (por ejemplo GNSS falso) |
| LPI (baja probabilidad de intercepción) | Señales tipo ruido con espectro ensanchado (DSSS), diseñadas para ocultarse bajo el ruido |

Los últimos son los más relevantes para este tema: señales débiles, con aspecto de ruido, que los detectores clásicos pasan por alto.

### 2.6 ¿Qué son las anomalías en tiempo real?

Una **anomalía** es una observación que se desvía del comportamiento normal aprendido del espectro. **En tiempo real** significa que la decisión se toma mientras llegan los datos, dentro de un presupuesto de latencia, sobre ventanas deslizantes de señal:

- Cada ventana (por ejemplo, un fragmento de espectrograma) debe procesarse **antes de que llegue la siguiente**, o con un retraso acotado.
- El costo por ventana debe ser constante y bajo (memoria y cómputo limitados, a menudo en hardware embebido).
- La respuesta debe ser lo bastante rápida para que la red pueda reaccionar (cambiar de canal, alertar).

Por eso importa medir **latencia de inferencia** y no solo precisión.

### 2.7 ¿Qué tipos de anomalías existen?

**Taxonomía general de anomalías:**

| Tipo | Significado | Ejemplo en el espectro |
| --- | --- | --- |
| Puntual | Una observación aislada fuera de lo normal | Un pico de potencia súbito |
| Contextual | Normal en un contexto, anómala en otro | Transmisión legítima fuera de su horario o banda |
| Colectiva | Un conjunto de observaciones anómalas juntas | Patrón repetitivo de ráfagas (jammer pulsado) |

**Taxonomía específica del espectro:**

- **Presencia de una señal inesperada** en una banda (interferencia, intruso).
- **Ausencia de una señal esperada** (un transmisor legítimo deja de emitir, posible ataque o fallo).
- **Cambio de parámetros** de una señal conocida: potencia, ancho de banda, frecuencia central, modulación.
- **Elevación del piso de ruido** (típica de jamming de banda ancha).
- **Anomalías temporales**: patrones de ocupación que cambian con el tiempo.
- **Anomalías espaciales**: aparecen solo en ciertos sensores o ubicaciones.

### 2.8 ¿Qué es la resiliencia en condiciones de baja relación señal-ruido?

El **SNR** (relación señal-ruido) compara la potencia de la señal con la del ruido: SNR(dB) = 10·log10(P\_señal / P\_ruido). Con SNR bajo (cercano a 0 dB o negativo) la señal queda tan mezclada con el ruido que se distingue mal. En detección de interferencias también se usa la relación interferencia-señal (ISR) o señal-interferencia (SIR): una interferencia débil frente a la señal legítima es más difícil de ver.

**Resiliencia a bajo SNR** es la capacidad del sistema de mantener un buen desempeño de detección (alta probabilidad de detección con pocas falsas alarmas) a medida que el SNR cae, sin degradarse bruscamente. Los métodos clásicos (detector de energía, filtro adaptado, ciclostacionariedad) exigen SNR alto o conocimiento de la señal, y pierden detecciones cuando la interferencia es débil. Un método resiliente se evalúa trazando la **probabilidad de detección contra el SNR** y comprobando que la curva cae lentamente.

### 2.9 ¿A qué se llama "capacidad de operar sin conocimiento previo de los patrones de ataque"?

Es la capacidad de detectar un ataque **que el sistema nunca vio ni se le describió** durante el entrenamiento. Corresponde a la detección *zero-day* o de **ataques desconocidos**. En términos de ML:

- No hay **etiquetas** de ataque (no es aprendizaje supervisado).
- El modelo aprende solo cómo luce lo **normal** y marca como sospechoso lo que se aparta de eso.
- A diferencia de un sistema basado en firmas (que solo reconoce lo que ya conoce), generaliza a formas de onda y estrategias nuevas.

### 2.10 ¿Cómo se puede lograr esto último?

Las técnicas principales son:

1. **Modelar la normalidad (una clase)**: entrenar solo con señal normal (con una pequeña contaminación tolerada). Ejemplos: One-Class SVM, Isolation Forest, modelos de densidad.
2. **Error de reconstrucción**: un autoencoder (o VAE) aprende a reconstruir el espectro normal; lo anómalo se reconstruye mal y recibe una puntuación alta.
3. **Aprendizaje de características robustas al ruido**: suprimir el fondo y el ruido antes de modelar (como hace MARSS) para que la anomalía débil destaque.
4. **Umbral calibrado sin ataques**: fijar el umbral con datos normales de validación para una tasa de falsas alarmas objetivo (por ejemplo, 1 %), nunca con ejemplos de ataque.
5. **Adaptación continua**: reentrenar o actualizar el modelo de normalidad cuando el espectro legítimo cambia (deriva), para evitar falsas alarmas.
6. **Evaluación con ataques no vistos**: inyectar jammers sintéticos solo en test para medir la generalización.

## 3. Definición formal del problema

**Entrada.** Una secuencia de observaciones del espectro, representadas como ventanas x\_t (espectrogramas o PSD) de dimensión F × T, capturadas con una SDR.

**Hipótesis.** En cada ventana hay dos casos posibles:

- H0: solo señal legítima más ruido (normal).
- H1: señal legítima más ruido más una señal anómala (interferencia o ataque) con potencia relativa baja.

**Tarea.** Aprender una función de puntuación s(x\_t) tal que s sea alta bajo H1 y baja bajo H0, y decidir "anomalía" si s(x\_t) > τ, donde τ se fija para una tasa de falsas alarmas objetivo α.

**Restricciones del problema:**

- **Sin etiquetas de ataque**: el entrenamiento usa solo datos normales (o mayoritariamente normales).
- **Bajo SNR/SIR**: la anomalía puede estar por debajo o cerca del piso de ruido.
- **Desbalance extremo**: lo anómalo es muy poco frecuente.
- **Tiempo real**: latencia y cómputo acotados por ventana.
- **Generalización**: debe detectar tipos de ataque no vistos y tolerar cambios de banda y de canal.

**Objetivo de optimización:** maximizar la probabilidad de detección P\_d a falsas alarmas fijas P\_fa = α, en función del SNR y del tipo de ataque, minimizando la latencia.

## 4. ¿Es viable como proyecto de ML?

Sí. Tiene todos los ingredientes de un buen proyecto: datos que se pueden generar (simulación en GNU Radio o Python, datasets públicos como RadioML o Electrosense, capturas con SDR), una formulación clara de ML no supervisado, métricas objetivas y literatura de referencia (MARSS, SAIFE, WANDA). Es adecuado para un curso, un trabajo de grado o la base de un artículo.

## 5. Los cinco modelos a comparar y cómo usarlos

La idea es cubrir familias distintas para que la comparación aporte conclusiones:

| # | Modelo | Familia | Idea |
| --- | --- | --- | --- |
| 1 | Detector de energía con umbral adaptativo | Clásico, sin ML | Línea base: lo que se hacía antes |
| 2 | PCA (error de reconstrucción) | Lineal | Línea base de ML simple y rápida |
| 3 | Isolation Forest o One-Class SVM | ML clásico | Detección de outliers sobre características |
| 4 | Autoencoder convolucional (CAE) | Deep learning | Error de reconstrucción sobre el espectrograma |
| 5 | VAE o autoencoder adversarial (estilo SAIFE) | Deep generativo | Espacio latente probabilístico |

Alternativa para el quinto: una CNN de características más un detector de una clase, al estilo MARSS.

### 5.1 Detector de energía

- **Entrada**: potencia media por banda o por ventana.
- **Cómo usarlo**: estimar el piso de ruido con datos normales y fijar un umbral (adaptativo) para el nivel de falsas alarmas deseado. Puntuación = energía medida.
- **Fortaleza**: simple y muy rápido. **Debilidad**: falla con interferencias débiles y con incertidumbre en el ruido.

### 5.2 PCA

- **Entrada**: espectrograma aplanado o características estadísticas.
- **Cómo usarlo**: ajustar PCA con datos normales; puntuación = error de reconstrucción (distancia al subespacio normal).
- **Librería**: scikit-learn (`PCA`).

### 5.3 Isolation Forest / One-Class SVM

- **Entrada**: vector de características por ventana (media y varianza por banda, entropía espectral, curtosis, etc.), con o sin reducción previa.
- **Cómo usarlo**: entrenar con datos normales; la puntuación es el *anomaly score* del modelo. En One-Class SVM se ajusta el parámetro ν y el kernel; en Isolation Forest, la contaminación esperada.
- **Librería**: scikit-learn (`IsolationForest`, `OneClassSVM`).

```python
from sklearn.ensemble import IsolationForest
model = IsolationForest(n_estimators=200, contamination="auto", random_state=0)
model.fit(X_normal)
score = -model.score_samples(X_test)   # mayor = más anómalo
```

### 5.4 Autoencoder convolucional (CAE)

- **Entrada**: espectrograma normalizado (por ejemplo 64×64, en dB).
- **Cómo usarlo**: entrenar solo con normales minimizando el error cuadrático medio de reconstrucción; puntuación = error por ventana. Probar con y sin supresión de ruido de fondo.
- **Librería**: PyTorch o TensorFlow.

```python
# esquema (PyTorch)
# encoder: Conv2d -> ReLU -> ... -> latente
# decoder: ConvTranspose2d -> ... -> reconstrucción
# pérdida: MSE(x, x_hat); score = MSE por muestra
```

### 5.5 VAE o autoencoder adversarial (estilo SAIFE)

- **Entrada**: PSD o espectrograma.
- **Cómo usarlo**: igual que el CAE, pero regularizando el espacio latente (VAE: término KL; AAE: discriminador sobre el latente). La puntuación combina error de reconstrucción y, opcionalmente, la probabilidad en el latente.
- **Referencia**: SAIFE logra detección y localización de anomalías sin supervisión sobre datos PSD.

## 6. Protocolo experimental

1. **Mismos datos para todos.** Un único dataset con particiones fijas:
   - Entrenamiento: solo señal normal más ruido.
   - Validación: solo normal, para fijar el umbral.
   - Test: normal más ataques de varios tipos.
2. **Barrido de condiciones.** Variar el SNR (por ejemplo, de −10 a +20 dB) y la relación interferencia-señal. El peso del análisis debe estar en el SNR bajo.
3. **Ataques no vistos.** Usar en test jammers de tipos distintos (tono, barrido, banda ancha, pulsado, baja potencia) para medir la generalización.
4. **Umbral equitativo.** Fijar el umbral de cada modelo con la misma tasa de falsas alarmas sobre validación (por ejemplo, 1 % o 5 %).
5. **Mismo presupuesto de tuning y repeticiones.** Misma búsqueda de hiperparámetros para todos y al menos 5 semillas, reportando media y desviación.
6. **Sin fuga de datos.** Ningún ataque se usa en entrenamiento ni para elegir el umbral.

## 7. Métricas

| Métrica | Para qué sirve |
| --- | --- |
| AUC-ROC y AUC-PR | Calidad de la puntuación sin depender del umbral (la PR es más informativa con desbalance) |
| P\_d vs. SNR a P\_fa fija | Gráfica principal: resiliencia a bajo SNR |
| Tasa de falsas alarmas | Costo operativo de los falsos positivos |
| Latencia de inferencia y memoria | Viabilidad en tiempo real |
| Tiempo de entrenamiento y n.º de parámetros | Costo de desarrollo y despliegue |
| Robustez a ataques no vistos y a cambio de condiciones | Generalización |

## 8. Cómo decidir cuál es el mejor modelo

"Mejor" depende del criterio, así que se define antes de correr los experimentos. Dos opciones:

- **Tabla de decisión ponderada**, por ejemplo: 50 % detección a bajo SNR, 20 % falsas alarmas, 20 % latencia, 10 % generalización. Se normaliza cada métrica y se calcula una puntuación total.
- **Ranking promedio** de cada modelo en todas las condiciones.

Para respaldarlo estadísticamente se puede usar una **prueba de Friedman con post-hoc de Nemenyi** o intervalos de confianza sobre las repeticiones, de modo que no se declare ganador por una diferencia que es ruido.

Expectativa razonable (no una conclusión): el detector de energía debería fallar a bajo SNR; PCA e Isolation Forest serán rápidos pero más limitados; los modelos profundos probablemente ganen en detección a costa de latencia. El resultado interesante es el compromiso entre rendimiento y costo, y puede haber ganadores distintos según el criterio elegido.

## 9. Riesgos y precauciones

- **Sesgo del simulador**: si todo es sintético, los modelos pueden parecer demasiado buenos. Conviene añadir aunque sea un conjunto de capturas reales.
- **Fuga de datos**: nunca usar ataques en entrenamiento ni en la elección del umbral.
- **Umbral sensible**: un modelo puede parecer mejor solo por un umbral mejor ajustado; por eso se iguala la tasa de falsas alarmas.
- **Deriva del espectro**: lo normal cambia con el tiempo; hay que planificar reentrenamiento o evaluar con datos de otros días.
- **Reproducibilidad**: fijar semillas, versiones y particiones, y documentar la generación de datos.

## 10. Plan por fases

| Fase | Actividades | Entregable |
| --- | --- | --- |
| 1. Revisión | Leer MARSS, SAIFE y WANDA; definir el alcance | Marco teórico y objetivos |
| 2. Datos | Simular señales normales y jammers; opcional, capturas con SDR; construir particiones | Dataset reproducible |
| 3. Preprocesamiento | STFT, espectrogramas, normalización, supresión de ruido | Pipeline de datos |
| 4. Modelos | Implementar los 5 modelos con interfaz común | Código y modelos entrenados |
| 5. Evaluación | Barrido de SNR, ataques no vistos, métricas, pruebas estadísticas | Tablas y gráficas |
| 6. Decisión | Aplicar el criterio ponderado y analizar compromisos | Modelo recomendado y justificación |
| 7. Informe | Redacción, limitaciones y trabajo futuro | Documento final |

## 11. Referencias

- MARSS: *Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept* (IEEE, ISSN 2831-316X). Tesis relacionada: E. Garlick, *An unsupervised machine learning approach to real-time spectrum sensing*, University of British Columbia, 2024 (https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512).
- SAIFE: S. Rajendran, W. Meert, V. Lenders, S. Pollin, *Unsupervised Wireless Spectrum Anomaly Detection with Interpretable Features* (https://arxiv.org/abs/1807.08316).
- WANDA: K. Gusain, Z. Hassan, D. Couto et al., *Automated and Blind Detection of Low Probability of Intercept RF Anomaly Signals*, 2024 (https://dspace.mit.edu/handle/1721.1/158078).
- J. Xu et al., *Noise Attention based Spectrum Anomaly Detection Method for Unauthorized Bands* (https://arxiv.org/abs/2104.08517).
