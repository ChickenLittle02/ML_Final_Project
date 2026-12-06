# Propuesta del proyecto: monitoreo del espectro radioeléctrico

Versión 2 (1 dic 2026). Reescrita con el feedback de las profesoras del 30 nov (`detalles.md`):
más características, más modelos, exploración de datos, diseño experimental con repeticiones y
validación estadística, y vuelta al problema original. Todo está dimensionado para correr en
Kaggle con la cuota gratuita (sección 7).

## 1. El problema

El tema es «monitoreo y gestión del espectro radioeléctrico: identificar interferencias,
identificar espacios en blanco». Un sistema de monitoreo real hace tres cosas, en este orden:

1. **Detectar.** El sensor mide cuánta potencia llega en cada franja de frecuencia. Para cada
   canal y cada instante tiene que decir: libre u ocupado. Un canal libre es un espacio en
   blanco. → **Línea A, parte A1.**
2. **Predecir.** Saber que el canal está libre ahora no alcanza. Quien quiera transmitir
   necesita saber si va a seguir libre durante los próximos instantes, para no pisar al dueño
   legal del canal cuando vuelva. → **Línea A, parte A2.**
3. **Diagnosticar.** Cuando aparece una señal que no debería estar, hay que decir qué tipo de
   interferencia es, porque la respuesta no es la misma para un tono fijo que para un barrido.
   → **Línea B.**

Esto responde la pregunta que dejamos en `Preguntas.txt`: sí, el primer problema es, dada una
medición, decir si hay un espacio en blanco o no (A1). La predicción (A2) es el paso siguiente y
usa lo que sale de A1.

## 2. Datos

Usamos dos conjuntos reales y livianos. Los dos caben en Kaggle y se pueden abrir en una
computadora normal.

- **LOG-a-TEC `ws_traffic_20170606`** (Línea A). 24 horas continuas de densidad espectral de
  potencia en la banda de 868 MHz, 1024 franjas de frecuencia, en JSON. Lo valioso: dos
  ingenieros anotaron a mano dónde empieza y termina cada transmisión real. Esa anotación es
  nuestra etiqueta de verdad, no un umbral.
- **Fraunhofer FIOT** (Línea B). Grabaciones de laboratorio de señales de navegación por
  satélite, en archivos `.npy`, con 9 clases etiquetadas a mano: una señal limpia y ocho tipos
  de interferencia (tono, barrido *chirp*, pulso, ruido, saltos de frecuencia y otras).
  Pesa unos 700 MB.

Descartamos los conjuntos grandes que aparecen en el estado del arte (Indoor Jamming, 118 GB;
AERPAW nodos fijos, 52 GB; espectrogramas extendidos, 19,6 GB) porque no entran en el
presupuesto. AERPAW Packapalooza (438 MB) queda de reserva para la Línea A si LOG-a-TEC no
sirve.

### 2.1 Exploración de los datos

Antes de entrenar nada, un cuaderno por conjunto que responda, con gráficas:

**LOG-a-TEC**
- Cómo viene el archivo: cada cuántos segundos hay una medición, cuántos barridos hay, cómo se
  relacionan las 1024 franjas con los canales.
- Las anotaciones: cuántas transmisiones hay, cuánto duran (histograma), en qué canales caen,
  y en cuánto coinciden los dos anotadores.
- El piso de ruido por franja y cómo cambia a lo largo de las 24 horas.
- Si la potencia de «libre» y la de «ocupado» se solapan o no. Si no se solapan, un umbral
  basta y hay que decirlo honestamente.
- Ocupación por hora del día (mapa de calor hora × canal) y cuánto se parece cada instante al
  anterior (autocorrelación). Esto fija el horizonte de predicción h y dice cuánto va a rendir
  el baseline de persistencia.
- Cuánto hay de cada clase: seguro hay mucho más «libre» que «ocupado», y eso decide las
  métricas y los pesos de clase.

**FIOT**
- Cuántas muestras hay por clase, qué tamaño tiene cada grabación, frecuencia de muestreo,
  bandas. Si el conjunto descomprimido pasa de unos 2 GB, trabajamos con un subconjunto
  balanceado de hasta 1.000 grabaciones por clase.
- Un espectrograma de ejemplo por clase, y varios de la misma clase a distintas potencias.
- El rango de potencia de la interferencia respecto al ruido: ¿hay muestras donde la
  interferencia queda por debajo del ruido? Esas son las difíciles, las que justifican usar
  aprendizaje automático.
- Si las nueve clases ya se separan con los cuatro estadísticos simples (media, varianza,
  máximo, curtosis). Si se separan, el problema es trivial y hay que ir a las muestras
  difíciles.

## 3. Línea A: espacios en blanco

### 3.1 Qué predecimos

- **A1 (detección).** Entrada: la medición de un canal en el instante t y su contexto. Salida:
  libre u ocupado en t. Etiqueta: la anotación humana.
- **A2 (predicción).** Entrada: lo que pasó en el canal en los últimos N instantes. Salida: si
  el canal estará libre dentro de h instantes. N y h se fijan con la exploración (sección 2.1).

### 3.2 Características

En vez de darle al modelo las N potencias crudas, calculamos por código, para cada canal e
instante:

- **De la ventana de los últimos N instantes:** media, desviación, mínimo, máximo, pendiente
  (si la potencia venía subiendo o bajando), cuántas veces cruzó el umbral, qué fracción del
  tiempo estuvo ocupado, cuánto hace del último cambio de estado y cuánto lleva en el estado
  actual.
- **Del espectro en ese instante:** potencia del canal respecto al piso de ruido estimado,
  potencia de los canales vecinos (uno y dos a cada lado), planitud espectral y ancho de banda
  ocupado.
- **De contexto:** hora del día (como seno y coseno, para que las 23:59 y las 0:00 queden
  juntas) e índice del canal.
- **Solo para A2:** el estado actual y los últimos k estados.

Las características se calculan una sola vez, se guardan en una tabla y se suben a Kaggle.

### 3.3 Modelos

Dos baselines que no aprenden y siete modelos que sí, de menor a mayor complejidad. Todos los
tabulares son de scikit-learn y corren en CPU; solo la red recurrente usa GPU.

| # | Modelo | Qué prueba |
|---|---|---|
| 0 | **Umbral de energía** (A1) y **persistencia**, «el siguiente instante = el actual» (A2) | Piso. Si nada le gana, el aprendizaje automático no aporta |
| 1 | Regresión logística | Si una frontera lineal sobre las características basta |
| 2 | Naive Bayes gaussiano | El modelo probabilístico más simple |
| 3 | Árbol de decisión | Reglas legibles; sirve para explicar qué característica manda |
| 4 | Random Forest | Muchos árboles votando; robusto, el candidato más probable |
| 5 | SVM con núcleo RBF | Fronteras curvas; si la tabla pasa de 50.000 filas, se submuestrea |
| 6 | k vecinos más cercanos | Sin suposiciones sobre la forma de los datos |
| 7 | Red neuronal densa pequeña (MLP) | Combinaciones no lineales de las características |
| 8 | LSTM / GRU de una capa, 32–64 unidades, sobre la secuencia cruda (solo A2) | Si el orden del tiempo aporta algo que la tabla no capta |

### 3.4 Cómo medimos

Precisión, F1, probabilidad de detección P_d (acertar cuando sí está ocupado) y probabilidad
de falsa alarma P_fa (decir ocupado cuando estaba libre). Las dos últimas no valen lo mismo:
una detección fallida significa transmitir encima del dueño del canal, que es el error grave.
Por eso el umbral de decisión de cada modelo se fija para que **P_d ≥ 0,90**, y con eso fijo se
compara la **P_fa** (la literatura pide P_fa ≤ 0,10 para operar). Se grafican las curvas ROC con
esa zona marcada.

## 4. Línea B: qué tipo de interferencia es

### 4.1 Qué predecimos

Dada una grabación, una de las **nueve clases de FIOT** (señal limpia y ocho interferencias).
Usamos las nueve, no cinco, porque con cuatro interferencias fáciles el problema se resuelve con
reglas y entonces no es aprendizaje automático.

### 4.2 Por qué esto sí es aprendizaje automático

Las profesoras advirtieron que un tono, un barrido, un pulso y un ruido se distinguen casi con
reglas. Tienen razón, y lo asumimos de frente: el primer «modelo» es un **clasificador de reglas
hecho a mano** (tres o cuatro umbrales sobre características simples). Todos los demás tienen
que ganarle, y el informe tiene que mostrar **dónde** le ganan: en las muestras donde la
interferencia queda por debajo del ruido, en las clases que se parecen entre sí (saltos de
frecuencia frente a barrido, pulso frente a ruido) y en las nueve clases a la vez. Si el ML no le
gana a las reglas en ningún lado, lo decimos.

### 4.3 Características

Tres representaciones de la misma grabación, para ver cuál le resulta más fácil al modelo:

- **Tabla de unas 25–30 características**, calculadas por código:
  - En el tiempo: media, varianza, curtosis y asimetría de la envolvente; factor de cresta
    (pico entre RMS); fracción del tiempo con envolvente alta (separa pulso de tono); periodo de
    los pulsos (autocorrelación de la envolvente).
  - En la frecuencia: centroide, ancho de banda a −3 dB y a −20 dB, planitud espectral, entropía
    espectral, número de picos, relación pico/piso (separa tono de ruido), curtosis del espectro.
  - En tiempo-frecuencia (sobre la transformada de Fourier de tiempo corto, sin red neuronal):
    cuánto se mueve el centroide a lo largo del tiempo y la pendiente de la cresta (separa
    barrido de tono), cuántas franjas cambian de un cuadro al siguiente.
  - Cumulantes de orden superior C20, C21, C40, C41, C42, clásicos en clasificación de señales.
- **Compresión del espectrograma**: las 20 primeras componentes principales (PCA) del
  espectrograma aplanado, como columnas extra de la tabla.
- **El espectrograma como imagen**: 64×64 píxeles en escala de grises (128×128 solo si la cuota
  alcanza), para la red convolucional.

Con el Random Forest mostramos qué características importan más, y quitamos las redundantes
(correlación alta o información mutua baja).

### 4.4 Modelos

| # | Modelo | Qué prueba |
|---|---|---|
| 0 | **Reglas a mano** | Piso. Qué parte del problema se resuelve sin aprender |
| 1 | Naive Bayes | El probabilístico más simple |
| 2 | Regresión logística multiclase | Frontera lineal sobre la tabla |
| 3 | Árbol de decisión | Reglas aprendidas, comparables con las de la fila 0 |
| 4 | Random Forest | El candidato más probable sobre la tabla |
| 5 | SVM con núcleo RBF | Fronteras curvas |
| 6 | k vecinos más cercanos | Sin suposiciones |
| 7 | Red neuronal densa pequeña (MLP) sobre la tabla | Combinaciones no lineales |
| 8 | **CNN pequeña** (3 capas convolucionales) sobre el espectrograma | Si las formas de la imagen separan lo que la tabla aplasta |

### 4.5 Cómo medimos

Matriz de confusión completa de nueve por nueve (qué clase se confunde con cuál), F1 macro (las
nueve clases pesan igual), F1 por clase, y milisegundos por muestra en la inferencia, porque un
clasificador que no cabe en un sensor barato no sirve para monitoreo.

## 5. Diseño experimental

Tres etapas separadas. El error típico es hacer bien la primera y olvidarse de las otras dos.

### 5.1 Etapa 1: elegir el modelo (validación)

- **Cómo partimos los datos.**
  - Línea A: por tiempo, nunca al azar. El último 15 % del día se aparta como prueba final y no
    se toca. Con el 85 % restante, **validación con origen móvil**: cinco cortes donde se entrena
    con el pasado y se valida con el tramo siguiente. Barajar mezclaría el futuro con el pasado
    y los números saldrían inflados.
  - Línea B: por **grabación**, no por ventana. Si de una grabación salen varias ventanas, todas
    van al mismo lado. Se aparta un 20 % de las grabaciones como prueba final, estratificado
    por clase. Con el resto, **validación cruzada de 5 particiones por grupo**, repetida 2 veces
    con semillas distintas.
- **Hiperparámetros.** Para cada modelo una grilla chica y declarada, buscada solo en la
  validación: Random Forest (número de árboles 100 o 300; profundidad libre o 10; variables por
  división raíz o mitad), SVM (C 1 o 10; gamma «scale» o 0,01), k-NN (k 3, 7 o 15), regresión
  logística (C 0,1, 1 o 10), MLP (una o dos capas de 64). Para la LSTM y la CNN, **como máximo
  tres configuraciones** (tamaño de ventana o de imagen × unidades o filtros), hasta 20 épocas
  con parada temprana, y la búsqueda con una sola semilla.
- **Repeticiones.** La mejor configuración de cada modelo se corre con **5 semillas** (10 en los
  tabulares, que cuestan segundos). Se reporta media, desviación e intervalo de confianza al
  95 %, en boxplots por modelo.
- **Estadística.** Con todos los modelos sobre las mismas particiones, **test de Friedman** y
  post-hoc de **Nemenyi**, con el diagrama de diferencias críticas. Para comparar dos modelos,
  **Wilcoxon** pareado. Un modelo gana solo si la diferencia es significativa al 5 %; si no hay
  diferencia significativa, gana el más simple o el más rápido.
- **Qué comparamos, explícitamente.** (a) Los modelos entre sí. (b) La representación: potencias
  crudas, tabla de características, espectrograma. (c) En A, el tamaño de ventana N y el
  horizonte h. (d) Con y sin pesos de clase. (e) En B, el rendimiento por nivel de potencia de
  la interferencia. Las comparaciones (c), (d) y (e) se hacen solo con los modelos tabulares;
  con la CNN y la LSTM solo (a) y (b).

### 5.2 Etapa 2: el modelo final

El ganador de cada línea se reentrena con todo lo que no es prueba y se evalúa **una sola vez**
en la prueba final apartada. Ese es el número que se reporta como resultado del proyecto.

### 5.3 Etapa 3: volver al problema

Con el modelo final:
- **Línea A:** cuántos minutos libres por hora permite aprovechar el modelo sin colisiones, y
  cuántas colisiones por hora provocaría. Es el número que entiende un gestor del espectro. Y si
  cumple o no P_d ≥ 0,90 con P_fa ≤ 0,10.
- **Línea B:** qué interferencias quedan sin diagnosticar bien (F1 por clase) y si el modelo cabe
  en un sensor (milisegundos por muestra). Y dónde, concretamente, el ML le ganó a las reglas.

## 6. Cómo responde esto al problema original

Al final del proyecto tenemos la cadena completa de un sistema de monitoreo sobre datos
reales: un detector que dice qué canales están libres ahora (A1), un predictor que dice cuáles
van a seguir libres (A2) y un clasificador que, cuando algo interfiere, dice qué es (B). Cada
uno viene con su baseline sin aprendizaje, para saber cuánto aporta de verdad el aprendizaje
automático, y con las métricas que usa el dominio (P_d, P_fa, tiempo por muestra), no solo las
de la asignatura.

## 7. Presupuesto de cómputo: todo en Kaggle gratis

Cuota de Kaggle: unas 30 horas de GPU por semana, sesiones de hasta 12 horas, unos 20 GB de
disco por sesión. Todo el proyecto está dimensionado para eso.

Cuadernos, en orden; cada uno corre solo y guarda su salida como dataset de Kaggle:

| Cuaderno | Dónde corre | Tiempo estimado |
|---|---|---|
| `01-eda-logatec`, `01-eda-fiot` | CPU | minutos |
| `02-features` (tablas y espectrogramas, una sola vez) | CPU | menos de 1 h |
| `03-tabular-A`, `03-tabular-B` (7 modelos, grilla, repeticiones) | CPU | menos de 1 h cada uno |
| `04-deep-A` (LSTM), `04-deep-B` (CNN) | GPU | 3 configs × 5 particiones + 5 semillas finales: alrededor de 1 h cada uno con imágenes 64×64 |
| `05-estadistica` (Friedman, Nemenyi, gráficas, tablas) | CPU | minutos |

Total de GPU estimado: menos de 5 de las 30 horas semanales. Reglas: ningún cuaderno pasa de
2 horas (si pasa, se recorta la grilla o se submuestrea); `random_state` fijo en todo; los
resultados por partición se guardan en CSV para que cualquiera reproduzca las tablas sin
reentrenar. FIOT se descarga con Git LFS; si desde Kaggle falla, uno del equipo lo baja y lo
sube como dataset privado.

## 8. Reparto del trabajo

Seis paquetes, uno por integrante; el equipo asigna nombres:

1. Exploración de LOG-a-TEC y características de la Línea A.
2. Exploración de FIOT y características de la Línea B (incluye las reglas a mano).
3. Modelos tabulares de las dos líneas (cuadernos `03`).
4. LSTM y CNN (cuadernos `04`).
5. Diseño experimental y estadística (cuaderno `05`, gráficas, tablas).
6. Redacción del informe y de este documento, y enlace con la profesora Suilan y con el
   encargado del dominio (David Wong).

## 9. Trabajo futuro (fuera del presupuesto)

Se mencionan porque están en el estado del arte, pero no forman parte del experimento:
transfer learning con una red preentrenada, autoencoder para interferencias desconocidas,
espectrogramas de 128×128 con muchas semillas, y los conjuntos de datos grandes descartados en
la sección 2.
