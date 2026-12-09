# Detección de anomalías y ataques en el espectro con aprendizaje no supervisado en entornos de bajo SNR

*Documento de apoyo: conceptos, definición del problema y diseño de un proyecto de ML que compara cinco modelos.*

le da respuesta a este tema

3. Detección de Anomalías y Ataques en el Espectro mediante Aprendizaje No Supervisado en Entornos de Bajo SNR

· Contenidos principales: Implementación de un framework de vigilancia espectral (como MARSS) que utilice técnicas de aprendizaje automático no supervisado para detectar interferencias maliciosas o anomalías en tiempo real. Se enfatiza la resiliencia en condiciones de baja relación señal-ruido (SNR) y la capacidad de operar sin conocimiento previo de los patrones de ataque.

## 1. Resumen

Este documento explica el tema "Detección de anomalías y ataques en el espectro mediante aprendizaje no supervisado en entornos de bajo SNR". Primero responde las preguntas conceptuales (qué es la vigilancia espectral, qué es MARSS, qué tipos de interferencias y anomalías existen, qué significa resiliencia a bajo SNR). Después define el problema, recoge qué proyectos parecidos ya existen y cuál es el aporte de este diseño, argumenta que es viable como proyecto de aprendizaje automático y propone un experimento para comparar cinco modelos y decidir cuál es el mejor.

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

Sí. Tiene todos los ingredientes de un buen proyecto: datos que se pueden generar o descargar (sección 6), una formulación clara de ML no supervisado, métricas objetivas y literatura de referencia (MARSS, SAIFE, WANDA). La sección 5 fija en qué se separa este diseño de esa literatura. Es adecuado para un curso, un trabajo de grado o la base de un artículo.

## 5. Proyectos parecidos y aporte de este trabajo

Búsqueda hecha en diciembre de 2026 sobre los artículos que este documento ya usa como marco (MARSS, SAIFE, WANDA y Xu et al.) y sobre benchmarks posteriores de detección no supervisada en espectrogramas, en arXiv y en revistas IEEE, hasta 2026. La pregunta era concreta: si alguien ya comparó, con el mismo dato y el mismo protocolo, las cinco familias de la sección 7.

Dentro de esa búsqueda no aparece un proyecto igual. Sí aparecen comparaciones parciales. En casi todas, alguno de estos detectores sirve de línea de base para mostrar que un método nuevo gana. El resultado que publican es ese método. El resultado de este proyecto es la comparación equilibrada.

### 5.1. Qué hay publicado

| Trabajo | Qué publica | Qué coincide con este diseño | Qué queda fuera |
| --- | --- | --- | --- |
| SAIFE, Rajendran et al., 2019 [2] | Un autoencoder adversarial sobre PSD. En datos sintéticos supera a One-Class SVM, Isolation Forest, LODA y covarianza robusta. En una captura SDR, a SNR alto el SVM y LODA empatan o quedan por encima; a SNR bajo gana SAIFE. La precisión se da con falsas alarmas fijas al 1 % | Entrenamiento de la normalidad, umbral a tasa de falsas alarmas fija, y una lectura distinta en SNR alto y bajo | El umbral de energía, el PCA y un autoencoder convolucional como modelos propios. El objetivo es SAIFE, no el orden entre cinco familias |
| MARSS, Garlick, 2024, y el artículo IEEE de 2025 [1] | Una CNN que comprime el espectrograma y un Isolation Forest encima. En el conjunto UHF la exactitud es 85,74 %, por encima de k-NN (76,38 %), ABOD (71,62 %), Isolation Forest solo (68,51 %), un autoencoder (60,71 %) y One-Class SVM (59,36 %). La ventaja se mantiene cuando la interferencia cae bajo el piso de ruido | Lista cercana de detectores de una clase, espectrograma, y el caso de interferencia débil. El PCA entra como reducción de las características de MARSS (165 componentes) | El PCA queda como paso interno, no como detector de reconstrucción. La tabla no incluye el umbral de energía ni un VAE, y no trae la curva de detección contra SNR con la misma tasa de falsas alarmas para todos, ni la latencia de los cinco, ni Friedman |
| WANDA, 2024 [3] | Una CNN con pérdida HGR y un One-Class SVM, para una señal Bluetooth escondida en Wi-Fi. Barre la relación señal-interferencia de −10 a +20 dB. Sobre el espectrograma crudo, One-Class SVM, Isolation Forest y SVDD se quedan con un AUC pobre; con las características de la CNN sube | El mismo intervalo de −10 a +20 dB, sin etiquetas de ataque, y dos de los detectores clásicos de este diseño | El aporte es el extractor. No entran el umbral de energía, el PCA, el autoencoder convolucional ni el VAE |
| Xu et al., 2022 [4] | Una puntuación (PER) sobre un VAE convolucional, en bandas no autorizadas. Con falsas alarmas al 5 %, la recall de una anomalía QPSK pasa de 80 % a 93 %. En AUC, para GMSK, chirp, QPSK y 16QAM, esa puntuación queda por encima de MSE, MAE, One-Class SVM, LOF, envoltura elíptica e Isolation Forest | Falsas alarmas fijas, tipos de anomalía que incluyen chirp, y varios detectores clásicos al lado de un VAE | Esos detectores clásicos miran el código del VAE, no una entrada propia. No hay barrido de SNR ni umbral de energía |
| Benchmark OFDMA, Schösser et al., 2026 [26] | Un conjunto público de espectrogramas de una fábrica, con cinco jammers (ruido de banda ancha, engañoso, de pilotos, saltos y barrido) y particiones ya hechas: el entrenamiento no supervisado solo lleva muestras normales. El modelo no supervisado publicado es un VAE convolucional. También corrieron un detector de energía por píxel y un One-Class SVM: en la mayoría de los jammers dieron un AUC más bajo que el VAE, y esas cifras no entran en el artículo; quedan en el repositorio | El problema es el mismo: anomalía en el espectrograma, sin etiquetas de ataque en el entrenamiento, y con tipos de jammer distintos. Energía, One-Class SVM y VAE ya se probaron en el mismo banco | El proyecto es el dataset. El artículo compara el VAE con una ResNet supervisada para caracterizar los datos, y dice expresamente que esas líneas de base no compiten por el estado del arte. No corren PCA, Isolation Forest ni autoencoder convolucional, ni semillas ni Friedman |
| Varotto, Valentin y Tomasin, 2024 [27] | Capturas reales de un enlace 5G con un jammer de ruido de banda ancha. Comparan un autoencoder convolucional, entrenado solo sin jammer y con umbral sobre el error de reconstrucción, contra una CNN supervisada. Reportan falsa alarma, fallo de detección y costo de cómputo | Espectrograma, una clase normal, y umbral sobre el error | Un solo tipo de ataque y dos modelos |
| GRETEL, 2026 [28] | Una red de grafos sobre la PSD. A SNR de hasta unos −35 dB supera en F1 y AUC a autoencoders, a un autoencoder con memoria, a un método de destilación, a Isolation Forest y a One-Class SVM, y publica FLOPs, memoria y latencia | Varios detectores no supervisados, SNR muy bajo y costo de cómputo en la misma evaluación | El modelo nuevo es otro. No están el umbral de energía, el PCA ni la separación entre autoencoder convolucional y VAE como la pregunta del experimento |

### 5.2. Por qué no hay un proyecto idéntico

Tres rasgos se repiten en la tabla, y los tres explican el hueco.

El artículo está escrito para un detector. SAIFE, MARSS, WANDA, Xu et al. y GRETEL presentan un método y arman la tabla para ese método. El presupuesto de ajuste, el número de semillas y una prueba de Friedman sobre las cinco familias no forman parte de lo que esos trabajos se proponen publicar.

Las listas de modelos se solapan y no se cierran. SAIFE tiene el autoencoder adversarial y los detectores de una clase. MARSS tiene Isolation Forest, autoencoder y One-Class SVM, con el PCA como paso interno. WANDA barre de −10 a +20 dB con One-Class SVM e Isolation Forest. El benchmark OFDMA junta energía, One-Class SVM y VAE, y deja las dos primeras cifras fuera del artículo. Ninguna de esas tablas trae a la vez el umbral de energía, el PCA como detector de reconstrucción, Isolation Forest o One-Class SVM, el autoencoder convolucional y el VAE.

El banco y la pregunta cambian de un artículo a otro. PSD de una red de sensores, espectrogramas UHF simulados en GNU Radio, Bluetooth dentro de Wi-Fi, bandas ISM, OFDMA de una fábrica y un jammer de ruido en un enlace 5G real no son el mismo experimento. Un porcentaje de una de esas tablas no se puede leer como el resultado de las otras.

### 5.3. Aporte de este diseño

El aporte, según ese mapa, es la comparación que esas tablas dejan abierta. Este proyecto no propone un sexto detector para ganarles. Mide, en las mismas condiciones, el orden entre las cinco familias que la literatura ya usa por separado.

1. **La comparación es el resultado.** Los cinco modelos ven el mismo dato, el mismo tope de falsas alarmas, el mismo presupuesto de hiperparámetros y al menos cinco semillas (sección 8).
2. **La gráfica principal es la detección contra el SNR en la zona baja**, con un tipo de ataque que no entró al entrenamiento. SAIFE separa SNR alto y bajo para su modelo. WANDA barre de −10 a +20 dB para su extractor. Aquí el barrido es el eje en el que se ordenan las cinco familias.
3. **La latencia entra en la decisión.** Un modelo que detecta mejor y no cabe en el tiempo de una ventana no queda primero solo por el AUC. GRETEL ya publica costo de cómputo para su red; aquí el costo se mide para las cinco familias.
4. **El ganador se declara con una regla escrita antes de ver los números** (ponderación o ranking medio) y con Friedman y Nemenyi, para no tomar por mejora una diferencia que cabe en el ruido de las semillas (sección 10).
5. **El banco es una captura real de Wi-Fi más un barrido controlado** (WIRID-LAB y, como segundo banco, WASD; sección 6). El benchmark OFDMA, que es el planteo más cercano, es una simulación de otro sistema y no publica la tabla de energía y One-Class SVM. Este experimento sí publica la tabla completa, en la banda y con los ataques de la sección 6.

La expectativa de la sección 10 sigue en pie y no es una conclusión: a SNR bajo el umbral de energía debería caer, los modelos clásicos deberían ser más rápidos, y los modelos profundos deberían detectar mejor a costa de latencia. Lo que la literatura todavía no fija es si ese orden se mantiene cuando el umbral, el barrido y el presupuesto son los mismos para todos, y sobre una captura de Wi-Fi real.

## 6. Estado del arte de los conjuntos de datos

Revisión hecha en diciembre de 2026 sobre Zenodo, Mendeley Data, IEEE DataPort, Kaggle, GitHub, Hugging Face y arXiv. El criterio es el del protocolo de la sección 8, más la banda: un conjunto solo entra como principal si se puede descargar gratis, separar lo normal (H0) de los ataques (H1), barrer el SNR de −10 a +20 dB o remezclar las muestras crudas, leer banda, frecuencia de muestreo, ventana, formato y licencia, y sacar de las mismas ventanas un vector estadístico y un espectrograma 64×64.

Ningún conjunto publicado cumple las seis condiciones y, además, cae en una banda del cuadro cubano. La decisión de este informe es armar el experimento en tres capas, todas citadas abajo.

### 6.1. Decisión de datos

1. **H0 real, escenario B.** Capturas Wi-Fi de 2.4 GHz del laboratorio WIRID, en Bogotá: carpetas `NORMAL` y `JAMMER`, 15 Msps, un segundo por punto, SigMF, CC BY 4.0 [5]. El corte de entrenamiento y test se hace por archivo, sin partir ventanas vecinas de la misma captura. Dos o tres canales bastan (cerca de 0,7 GB por canal comprimido; el paquete completo son 13,5 GB).
2. **H1 y el barrido de SNR.** Sobre ese IQ normal se superponen tono, chirp, ruido de banda ancha, banda parcial y pulso, de −10 a +20 dB en pasos de 5 dB. El generador es TorchSig, con licencia MIT, o un script propio equivalente [6]. Un tipo, el chirp, queda solo en el test. El umbral se fija con validación normal.
3. **Segundo banco, ya etiquetado.** WASD separa carpetas `Normal` y `Abnormal`, con tono, chirp y pulso a una relación interferencia-señal de −10 a +10 dB [7]. Cubre la zona difícil (≤ 0 dB) y permite reservar un ataque. Es LTE y 5G urbano medido en Corea (61,44 Msps), así que no sustituye al Wi-Fi. Se usa una banda, en espectrogramas `.npy`.

De cada IQ salen las dos entradas de los modelos: el vector de energía, entropía y curtosis, y el espectrograma por STFT.

### 6.2. Comparación

| Conjunto | Origen | Banda y muestreo | H0 / H1 | SNR | Formato, tamaño, licencia | Papel en este proyecto |
| --- | --- | --- | --- | --- | --- | --- |
| WIRID-LAB P2 [5] | Real, Bogotá | Wi-Fi, canales 1–11, 15 Msps, 1 s | 165 capturas sin jammer / un jammer *Legacy Short Training Field* | No etiquetado. El IQ admite AWGN y jammers de −10 a +20 dB | SigMF, 13,5 GB. CC BY 4.0 | Principal del escenario B. Los demás ataques se sintetizan sobre el IQ normal |
| WASD [7] | Fondo medido y anomalías simuladas, Corea | 19 bandas LTE (862–2700 MHz) y 5G (3,4–3,7 GHz), 61,44 Msps, 21 ms | Carpeta normal / tono, chirp y pulso | ISR de −10 a +10 dB. Faltan +15 y +20 dB | `.npy` 400×400, IQ `.bin`, CSV. Una banda de espectrogramas pesa varios GB. CC BY | Segundo banco. La banda no es ISM ni DTMB |
| TorchSig [6] | Simulado | Frecuencia y muestreo configurables. OFDM y FM. Sin forma de onda DTMB | La clase legítima la fija el experimento / tono, chirp, ruido u otra modulación | Control de −10 a +20 dB en pasos de 5 dB | IQ o espectrograma, tamaño a elección. Software MIT | Capa del barrido de SNR. No reemplaza la captura |
| CIPSEC [8] | Real | 2,4 GHz, 5 Msps | Cada archivo empieza y termina sin jammer / pulsado, banda ancha, tono y LMF | No etiquetado. Muestras crudas | 496 MB. Zenodo no declara licencia. Una toma por tipo | Respaldo de formas reales. No da 5–10 repeticiones independientes |
| Indoor Jamming [9] | Real, oficina | 900 MHz, 1 Msps. Enlace BPSK | Matriz sin jammer / tono y ruido gaussiano. Potencia relativa 0,1–0,8 | No es una grilla en dB. El IQ se puede remezclar | `.mat`, 118,5 GB; cada archivo 3,5–4,5 GB y 600 s. CC BY 4.0 | Respaldo de un archivo. La portadora está cerca del GSM-900; la señal no es GSM |
| FedJam [10] | Real, Wi-Fi y 5G | USRP, ventana de 500 ms. La frecuencia de muestreo no está publicada como un solo valor | Clase benigna (unos 9 000 por estándar) / tono, pulsado y ruido de 1–8 MHz | Ganancia de transmisión 10, 20 y 30 dB. Sin IQ | PNG 224×224 y CSV. MIT | Respaldo para el autoencoder. El PNG en color no conserva la potencia |
| Mendeley `y3nv3ycdcv` [11] | Espectrogramas reales; el IQ se reconstruye | 2,438 GHz, 56 Msps (también 30 y 40) | Wi-Fi, casi siempre en la misma imagen que otras clases / Bluetooth y dron | Solo cualitativo: interior alto, exterior bajo | 6 000 PNG y `.npy`. La licencia está en `License.txt` | Respaldo de un intruso tipo dron. No aísla un H0 limpio |
| FIOT [12] | Real, GNSS controlado | E1/E6, 62,5 Msps, 20 ms | Clase 0 (404 capturas) / ruido, chirp, saltos, modulada, multitono, pulsado, CW y tono | La potencia figura como desconocida en gran parte de las etiquetas | `.npy`, unos 700 MB. El conjunto hermano es CC BY-NC-SA 4.0 | Respaldo de diversidad. La banda es GNSS, fuera de los escenarios A y B |
| ElectroSense PSD [13] | Real, 47 sensores en Europa | Barrido 24 MHz–1,7 GHz en saltos de 2 MHz, 6 h por sitio | Ocupación y piso de ruido, incluida FM / sin ataques | No. Es PSD, no IQ | `.npy`, 1,7 GB. Copyright con atribución, no es CC | Respaldo de deriva real. El plan de bandas es europeo |
| Ghent [14] | Real, Bélgica | Wi-Fi 5 GHz, LTE en 806 MHz, DVB-T en 482 MHz. Muchas tomas a 1 Msps | Tres tecnologías por separado / sin ataques | Ganancia del receptor, no SNR de interferencia | `.bin`, 666 MB. CC BY | Respaldo de tráfico real. El DVB-T es de 8 MHz y, a 1 Msps, no cubre el canal |
| CRAWDAD OWL-InIT [15] | Cable de laboratorio y ruido añadido | 2 426,5 MHz, 10 Msps. Ventanas de 128 muestras | 802.11b/g como H0 / Bluetooth y 802.15.4 grabados solos | −20 a +20 dB, paso de 2 dB | Pickle. CC BY | La grilla de SNR es la mejor publicada. 128 muestras no alcanzan para un STFT de 64×64 |
| WiFiSpectralJam [16] | Real | 2,4 y 5 GHz. Barrido de una NIC, no IQ | Fondo benigno / ruido gaussiano y tono, a potencias fijas del transmisor | Potencia del HackRF. Sin muestras para remezclar | 96 090 CSV, 14,5 GB. El preprint no declara licencia | Queda fuera de los seis modelos: cada fila son ocho resúmenes, no el vector FFT |
| Ali et al. [17] | Real | 2,4 y 5 GHz. 0, 5 y 10 dBm | Tres entornos sin jammer / un jammer de banda ancha | Potencia transmitida, no SNR | CSV y binarios, 4,47 GB. CC BY | Misma limitación que WiFiSpectralJam |
| DVB-T sensing [18] | Generador OFDM y USRP | 2 GHz, canal de 8 MHz | Ruido / la propia señal OFDM | Ganancia del amplificador, sin grilla | Seis CSV, 5,3 MB. CC0 | Es ocupación de canal, no detección de interferencia |
| AERPAW nodos fijos [19] | Real | Barrido de potencia, unos 87 MHz–6 GHz | Ocupación / sin ataques | No | SigMF, 52 GB | No entra en el presupuesto y no hay H1 |

DeepWiFi describe IQ simulado de 802.11ac (canal libre, Wi-Fi o jammer) y no publica el archivo [16]. LOG-a-TEC sigue sirviendo para espacios en blanco, en 868 MHz europeos, y queda fuera de este problema [20]. RadioML etiqueta modulaciones, no interferencias [21].

### 6.3. DTMB y América Latina

No hay un conjunto abierto, estable y con licencia de IQ, PSD o espectrogramas DTMB de 6 u 8 MHz, ni uno con anomalías etiquetadas.

- El catálogo [22] lista dos canales de Camagüey, ambos de 6 MHz: 593,0 MHz con SNR −3,7 dB y 605,0 MHz con SNR 12,6 dB (un reporte cada uno, 9 de octubre de 2026). Es CC0 y no contiene la señal. Esas dos frecuencias fijan la simulación del escenario A.
- Una captura cubana de DTMB a 6 MHz circuló en diciembre de 2026 por un enlace temporal (8 Msps, 8 bit, 617 MHz y 479 MHz) [23]. El enlace caduca, no tiene licencia ni etiquetas, y no es un repositorio.
- El IQ de televisión abierto más cercano es DVB-T europeo de 8 MHz, en 482 MHz [14].
- El analizador de Quito en 470–698 MHz es ISDB-Tb, no DTMB, y los datos quedan a solicitud del autor [24]. LACETEL describe un monitor de televisión digital para Cuba y no publica las series [25].
- Las campañas de ocupación de Bogotá y de México publican resultados, no las mediciones crudas.
- La única captura abierta verificada hecha en América Latina y útil para separar H0 de H1 es WIRID-LAB, en Wi-Fi de 2,4 GHz [5].

Para el escenario A, este informe simula un canal de 6 MHz en 593 y 605 MHz, le inyecta los mismos jammers del escenario B y usa ElectroSense solo como referencia de piso de ruido, dejando escrito que ese piso es europeo [13].

## 7. Los cinco modelos a comparar y cómo usarlos

La idea es cubrir familias distintas para que la comparación aporte conclusiones:

| # | Modelo | Familia | Idea |
| --- | --- | --- | --- |
| 1 | Detector de energía con umbral adaptativo | Clásico, sin ML | Línea base: lo que se hacía antes |
| 2 | PCA (error de reconstrucción) | Lineal | Línea base de ML simple y rápida |
| 3 | Isolation Forest o One-Class SVM | ML clásico | Detección de outliers sobre características |
| 4 | Autoencoder convolucional (CAE) | Deep learning | Error de reconstrucción sobre el espectrograma |
| 5 | VAE o autoencoder adversarial (estilo SAIFE) | Deep generativo | Espacio latente probabilístico |

Alternativa para el quinto: una CNN de características más un detector de una clase, al estilo MARSS.

### 7.1 Detector de energía

- **Entrada**: potencia media por banda o por ventana.
- **Cómo usarlo**: estimar el piso de ruido con datos normales y fijar un umbral (adaptativo) para el nivel de falsas alarmas deseado. Puntuación = energía medida.
- **Fortaleza**: simple y muy rápido. **Debilidad**: falla con interferencias débiles y con incertidumbre en el ruido.

### 7.2 PCA

- **Entrada**: espectrograma aplanado o características estadísticas.
- **Cómo usarlo**: ajustar PCA con datos normales; puntuación = error de reconstrucción (distancia al subespacio normal).
- **Librería**: scikit-learn (`PCA`).

### 7.3 Isolation Forest / One-Class SVM

- **Entrada**: vector de características por ventana (media y varianza por banda, entropía espectral, curtosis, etc.), con o sin reducción previa.
- **Cómo usarlo**: entrenar con datos normales; la puntuación es el *anomaly score* del modelo. En One-Class SVM se ajusta el parámetro ν y el kernel; en Isolation Forest, la contaminación esperada.
- **Librería**: scikit-learn (`IsolationForest`, `OneClassSVM`).

```python
from sklearn.ensemble import IsolationForest
model = IsolationForest(n_estimators=200, contamination="auto", random_state=0)
model.fit(X_normal)
score = -model.score_samples(X_test)   # mayor = más anómalo
```

### 7.4 Autoencoder convolucional (CAE)

- **Entrada**: espectrograma normalizado (por ejemplo 64×64, en dB).
- **Cómo usarlo**: entrenar solo con normales minimizando el error cuadrático medio de reconstrucción; puntuación = error por ventana. Probar con y sin supresión de ruido de fondo.
- **Librería**: PyTorch o TensorFlow.

```python
# esquema (PyTorch)
# encoder: Conv2d -> ReLU -> ... -> latente
# decoder: ConvTranspose2d -> ... -> reconstrucción
# pérdida: MSE(x, x_hat); score = MSE por muestra
```

### 7.5 VAE o autoencoder adversarial (estilo SAIFE)

- **Entrada**: PSD o espectrograma.
- **Cómo usarlo**: igual que el CAE, pero regularizando el espacio latente (VAE: término KL; AAE: discriminador sobre el latente). La puntuación combina error de reconstrucción y, opcionalmente, la probabilidad en el latente.
- **Referencia**: SAIFE logra detección y localización de anomalías sin supervisión sobre datos PSD.

## 8. Protocolo experimental

1. **Mismos datos para todos.** Un único dataset con particiones fijas:
   - Entrenamiento: solo señal normal más ruido.
   - Validación: solo normal, para fijar el umbral.
   - Test: normal más ataques de varios tipos.
2. **Barrido de condiciones.** Variar el SNR (por ejemplo, de −10 a +20 dB) y la relación interferencia-señal. El peso del análisis debe estar en el SNR bajo.
3. **Ataques no vistos.** Usar en test jammers de tipos distintos (tono, barrido, banda ancha, pulsado, baja potencia) para medir la generalización.
4. **Umbral equitativo.** Fijar el umbral de cada modelo con la misma tasa de falsas alarmas sobre validación (por ejemplo, 1 % o 5 %).
5. **Mismo presupuesto de tuning y repeticiones.** Misma búsqueda de hiperparámetros para todos y al menos 5 semillas, reportando media y desviación.
6. **Sin fuga de datos.** Ningún ataque se usa en entrenamiento ni para elegir el umbral.

## 9. Métricas

| Métrica | Para qué sirve |
| --- | --- |
| AUC-ROC y AUC-PR | Calidad de la puntuación sin depender del umbral (la PR es más informativa con desbalance) |
| P\_d vs. SNR a P\_fa fija | Gráfica principal: resiliencia a bajo SNR |
| Tasa de falsas alarmas | Costo operativo de los falsos positivos |
| Latencia de inferencia y memoria | Viabilidad en tiempo real |
| Tiempo de entrenamiento y n.º de parámetros | Costo de desarrollo y despliegue |
| Robustez a ataques no vistos y a cambio de condiciones | Generalización |

## 10. Cómo decidir cuál es el mejor modelo

"Mejor" depende del criterio, así que se define antes de correr los experimentos. Dos opciones:

- **Tabla de decisión ponderada**, por ejemplo: 50 % detección a bajo SNR, 20 % falsas alarmas, 20 % latencia, 10 % generalización. Se normaliza cada métrica y se calcula una puntuación total.
- **Ranking promedio** de cada modelo en todas las condiciones.

Para respaldarlo estadísticamente se puede usar una **prueba de Friedman con post-hoc de Nemenyi** o intervalos de confianza sobre las repeticiones, de modo que no se declare ganador por una diferencia que es ruido.

Expectativa razonable (no una conclusión): el detector de energía debería fallar a bajo SNR; PCA e Isolation Forest serán rápidos pero más limitados; los modelos profundos probablemente ganen en detección a costa de latencia. El resultado interesante es el compromiso entre rendimiento y costo, y puede haber ganadores distintos según el criterio elegido.

## 11. Riesgos y precauciones

- **Sesgo del simulador**: si todo es sintético, los modelos pueden parecer demasiado buenos. Conviene añadir aunque sea un conjunto de capturas reales.
- **Fuga de datos**: nunca usar ataques en entrenamiento ni en la elección del umbral.
- **Umbral sensible**: un modelo puede parecer mejor solo por un umbral mejor ajustado; por eso se iguala la tasa de falsas alarmas.
- **Deriva del espectro**: lo normal cambia con el tiempo; hay que planificar reentrenamiento o evaluar con datos de otros días.
- **Reproducibilidad**: fijar semillas, versiones y particiones, y documentar la generación de datos.

## 12. Plan por fases

| Fase | Actividades | Entregable |
| --- | --- | --- |
| 1. Revisión | Leer MARSS, SAIFE, WANDA, Xu et al. y el benchmark OFDMA; el mapa ya está en la sección 5 | Marco teórico y objetivos |
| 2. Datos | Partir el IQ normal de WIRID-LAB, sintetizar los jammers de la sección 6 y reservar WASD como segundo banco | Dataset reproducible |
| 3. Preprocesamiento | STFT, espectrogramas, normalización, supresión de ruido | Pipeline de datos |
| 4. Modelos | Implementar los 5 modelos con interfaz común | Código y modelos entrenados |
| 5. Evaluación | Barrido de SNR, ataques no vistos, métricas, pruebas estadísticas | Tablas y gráficas |
| 6. Decisión | Aplicar el criterio ponderado y analizar compromisos | Modelo recomendado y justificación |
| 7. Informe | Redacción, limitaciones y trabajo futuro | Documento final |

## 13. Referencias

[1] MARSS: *Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept* (IEEE, ISSN 2831-316X). Tesis relacionada: E. Garlick, *An unsupervised machine learning approach to real-time spectrum sensing*, University of British Columbia, 2024. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512

[2] S. Rajendran, W. Meert, V. Lenders y S. Pollin, *Unsupervised Wireless Spectrum Anomaly Detection with Interpretable Features* (SAIFE). https://arxiv.org/abs/1807.08316

[3] K. Gusain, Z. Hassan, D. Couto et al., *Automated and Blind Detection of Low Probability of Intercept RF Anomaly Signals* (WANDA), 2024. https://dspace.mit.edu/handle/1721.1/158078

[4] J. Xu et al., *Noise Attention based Spectrum Anomaly Detection Method for Unauthorized Bands*. https://arxiv.org/abs/2104.08517

[5] J. Rugeles, E. Guillen y L. Sampaio Cardoso (2024). *WiFi 2.4 GHz Jamming attack scenario P2 measurements using ADALM Pluto and Maia SDR* (versión 1.0) [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.10456777

[6] TorchDSP. *TorchSig* [software]. Licencia MIT. https://github.com/TorchDSP/torchsig

[7] B. Kim, J. Kim y H. Kim (2024). Wireless Anomaly Signal Dataset (WASD): An open dataset for wireless cellular spectrum monitoring and anomaly detection. *IEEE Access*. https://doi.org/10.1109/ACCESS.2024.3521946. Datos: https://github.com/bk-squared/WASD

[8] A. Lampropulos (2019). *Jammer data sets* [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.3461578

[9] S. Alhazbi, S. Sciancalepore y G. Oligeri (2023). A dataset of physical-layer measurements in indoor wireless jamming scenarios. *Data in Brief*, 46, 108773. https://doi.org/10.1016/j.dib.2022.108773. Datos: https://doi.org/10.5281/zenodo.7119040

[10] I. Panitsas, I. Ofeidis y L. Tassiulas. *FedJam: A multi-modal federated learning framework for jamming detection*. arXiv:2508.09369. https://arxiv.org/abs/2508.09369. Datos: https://huggingface.co/datasets/panitsasi/FedJam

[11] R. Aloui, C. Ghouil et al. (2026). *Synthetic RF Spectrograms and IQ Signals for UAV Detection (2.4 GHz band)* [conjunto de datos]. Mendeley Data, V1. https://doi.org/10.17632/y3nv3ycdcv.1

[12] T. Brieger y colaboradores. *Spectrum & Low-Cost (LC) Laboratory Dataset for Interference Classification in GNSS Data*. Repositorio: https://github.com/FelixOtt94/FIOT_LC_laboratory

[13] A. Scalingi (2023). *ElectroSense PSD Spectrum Dataset* [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.7521246

[14] J. Fontaine y A. Shahid (2023). *IQ signals captured from LTE, WiFi, and DVB-T* [conjunto de datos]. IEEE DataPort. https://doi.org/10.21227/5g7m-gf53

[15] M. Schmidt, D. Block y U. Meier. *CRAWDAD dataset owl/init* [conjunto de datos]. IEEE DataPort. https://doi.org/10.15783/c7-zn22-9y94

[16] *WiFiSpectralJam: A large-scale open Wi-Fi spectral scan dataset with controlled RF jamming*. arXiv:2608.15728. https://arxiv.org/html/2608.15728. Datos: https://www.kaggle.com/datasets/daniaherzalla/radio-frequency-jamming. El mismo preprint indica que el IQ de DeepWiFi no fue publicado.

[17] A. S. Ali. *RF Jamming Dataset Using CM4 and JamRF enabled HackRF* [conjunto de datos]. IEEE DataPort. https://doi.org/10.21227/mekj-vw56

[18] Ł. Kułacz (2024). *DVB-T Spectrum Sensing for Federated Learning* [conjunto de datos]. Zenodo. https://doi.org/10.5281/zenodo.13771228

[19] A. H. Raouf, S. J. Maeng, O. Ozdemir, I. Guvenc y M. Sichitiu (2026). *AERPAW sub-6 GHz spectrum monitoring dataset: Fixed nodes CC1, CC2, LW1 (February 2022)* [conjunto de datos]. Dryad. https://doi.org/10.5061/dryad.hmgqnk9zn

[20] SensorLab / LOG-a-TEC. *LPWAN Trace Sets: ws_traffic_20170606*. https://log-a-tec.eu/datasets.html

[21] DeepSig. *Datasets: colecciones históricas RadioML*. https://www.deepsig.ai/datasets/

[22] OnAir channels. *dtmb/CU.csv* (Camagüey, DTMB 6 MHz). CC0. https://github.com/adswill/OnAir-channels/blob/main/dtmb/CU.csv

[23] OnAir, issue 719 (2026). Captura temporal de IQ DTMB 6 MHz compartida por enlace caducable. https://github.com/adswill/OnAir/issues/719

[24] K. Andrade, F. Patiño y T. Sánchez-Almeida (2023). A spectrum analyzer in the 470 to 698 MHz band using software defined radio for the analysis of digital terrestrial television signals. *Engineering Proceedings*, 47, 22. https://doi.org/10.3390/engproc2023047022

[25] A. I. Mena Valdés, D. Morejón Betancourt, R. R. Cabrera Alvarez y Y. Hernández Sánchez (2020). Monitorización de la señal de televisión digital mediante el escaneo de canales utilizando la caja decodificadora SDP160. *Ingeniería Electrónica, Automática y Comunicaciones*, 41(2). http://scielo.sld.cu/pdf/eac/v41n2/1815-5928-eac-41-02-30.pdf

[26] A. Schösser, M. Salehi, S. Ma, P. Schulz y G. Fettweis (2026). *Spectrum Anomaly Detection in OFDMA Systems: Simulation Framework and Benchmark Dataset*. arXiv:2606.02102. https://arxiv.org/abs/2606.02102

[27] M. Varotto, S. Valentin y S. Tomasin (2024). *Detecting 5G Signal Jammers Using Spectrograms with Supervised and Unsupervised Learning*. arXiv:2405.10331. https://arxiv.org/abs/2405.10331

[28] A. Hussain et al. (2026). *GRETEL: A Graph Attention Network for Low-SNR Spectrum Anomaly Detection in IoT Communications*. *IEEE Internet of Things Journal*. https://doi.org/10.1109/jiot.2026.3702837
