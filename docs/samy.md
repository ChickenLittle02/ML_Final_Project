# Modelo 2: réplica de MARSS

**Responsable:** Samy

**Deficiencia que cubre** (`plan.md`, punto 2). El tema pide un framework de vigilancia al estilo
MARSS, y la propuesta solo lo resume. Este archivo baja el método de la tesis a una ficha con
entrada, entrenamiento solo con lo normal, puntuación por ventana, hiperparámetros y validación
dentro del protocolo común (`docs/fabian.md`).

**Fuente principal.** E. Garlick, *An Unsupervised Machine Learning Approach to Real-Time
Spectrum Sensing*, tesis de maestría, University of British Columbia (Okanagan), diciembre de
2024 [1]. Las páginas citadas son las numeradas en la tesis. El artículo IEEE de MARSS no se
revisó para esta ficha. Donde haya diferencias con él, manda la tesis hasta que alguien lo lea.

---

## 0. Qué es MARSS según la tesis

MARSS tiene **tres componentes en serie: una CNN, una capa PCA y un Isolation Forest** [1, §4.1,
p. 20].

1. **Extracción de características.** Una CNN solo convolucional, sin capas densas, se entrena
   **solo con espectrogramas de canal sin interferencia** usando la pérdida **Soft-HGR** [1, §2.6,
   pp. 9–11; §4.4.1, p. 23]. No hay etiquetas: la pérdida usa **pares de espectrogramas
   normales**, y se entrenan **dos CNN en paralelo**, una para cada miembro del par. Al terminar
   se puede usar cualquiera de las dos, porque sus parámetros «convergen a valores casi
   idénticos» [1, p. 10; Algoritmo 1, p. 11; Listados 6.2 y 6.3, pp. 52–53].
2. **Selección de características.** Los mapas de la CNN se aplanan y se reducen con PCA. En la
   tesis quedan 89 componentes, elegidos con Optuna [1, §4.4.2, p. 25]. Sin PCA el desempeño cae
   mucho: la exactitud pasa de 85,74 % a 65,45 % [1, Tabla 5.2, p. 35].
3. **Clasificación.** Un Isolation Forest (`contamination="auto"`) se ajusta sobre las
   componentes y la ventana se declara interferida si su puntuación pasa un umbral γ [1, §4.4.3,
   p. 25].

La «supresión de ruido y de fondo» que menciona el resumen [1, p. iii] **no es un
preprocesamiento aparte**. Es el efecto que la tesis atribuye a la pérdida Soft-HGR: la CNN
aprende a quedarse con los patrones del canal vacío y a filtrar el ruido irrelevante [1, p. 10].
El único filtrado explícito por umbral de píxel está en la extensión de niveles de potencia
[1, §4.5, pp. 26–28], que esta réplica deja fuera (§11).

### 0.1 La pérdida Soft-HGR, en sencillo

La correlación de Pearson mide si dos variables se mueven juntas **en línea recta**. La
correlación máxima HGR busca las transformaciones f(X) y g(Y) que hacen a las dos variables
**lo más dependientes posible**, aunque la relación no sea lineal [1, Def. 2.7, p. 9]. Resolverla
de forma exacta es caro. Soft-HGR relaja las restricciones y queda un objetivo que se puede
entrenar por lotes [2, eq. 17; 1, Def. 2.8, p. 10]:

  maximizar  E[f(X)ᵀ g(Y)] − ½ · tr( cov(f(X)) · cov(g(Y)) ),   con E[f] = E[g] = 0

- El **primer término** premia que los dos resúmenes coincidan.
- El **segundo término** castiga que los resúmenes tengan varianza grande en todas las
  direcciones, y así evita la solución trivial de inflar las salidas.

Analogía: dos personas describen dos fotos del mismo paisaje y se les premia cuando sus
descripciones coinciden. Solo coincidirán en lo que de verdad tienen en común las dos fotos, no
en los detalles al azar de cada una. Aquí las «fotos» son dos ventanas normales y lo común es
cómo se ve el espectro normal.

**Consecuencia para elegir los pares (decisión de este informe).** Si X e Y fueran
independientes, la correlación HGR sería 0 y el primer término no daría señal: solo quedaría el
castigo de covarianza, que empuja a la red a colapsar. El par tiene que compartir información.
En la tesis los pares son archivos consecutivos de la carpeta de normales [1, Listado 6.3, p. 52].
Allí H0 es solo ruido térmico [1, §4.3, p. 22], y lo que comparten es el canal y el receptor.
**En esta réplica, el par es (ventana t, ventana t+1) del mismo archivo de captura normal**, sin
solape. Comparten el estado del tráfico Wi-Fi y el piso del receptor, que es justo lo que tiene
que aprender un modelo de lo normal.

---

## 1. Por qué sirve para este problema y qué se espera que permita

**Por qué sirve.** El enunciado pide exactamente lo que MARSS hace: aprender una representación
de lo normal **sin catálogo de ataques** y puntuar una interferencia aunque sea débil o
desconocida. La tesis lo motiva con la imposibilidad de etiquetar todas las interferencias
posibles [1, §3.2.1, pp. 18–19]. Frente a los otros modelos de la lista, es el único que separa
la **representación aprendida** (CNN con Soft-HGR) del **detector** (PCA + Isolation Forest). Eso
permite medir si aprender la representación aporta algo frente a las features hechas a mano del
modelo 3.

**Qué se espera que permita** (hipótesis, no resultado):
- Marcar una ventana anómala a INR bajo, también en ataques no vistos. La tesis informa la ventaja
  más clara cuando la interferencia está por debajo del piso de ruido [1, §5.2, pp. 32–34], pero
  con una sola forma de interferencia y con H0 de solo ruido (§10).
- Medir si la detección cabe en el tiempo de una ventana. La tesis reporta 0,97 ms por muestra
  sin contar la generación de la imagen [1, Tabla 5.7, p. 42].
- **No se espera** que nombre el ataque. Tampoco que funcione bien con interferencia de banda
  ancha: la propia tesis anticipa que puede confundirla con ruido [1, §6.2, p. 44]. Nuestro
  catálogo la incluye, así que el experimento pone a prueba esa limitación declarada.

**Entrenamiento solo con lo normal.** La CNN, la PCA y el Isolation Forest se ajustan
exclusivamente con ventanas normales de entrenamiento. Es la misma condición de novedad que
justifica el no supervisado en `docs/kendry.md` §2.

## 2. Cómo funciona, en sencillo

Dos redes gemelas miran pares de ventanas normales vecinas y aprenden a describirlas de forma
que las descripciones coincidan. Después, una ventana nueva se describe con una de esas redes. Si
la descripción cae en una zona donde casi nunca caen las ventanas normales, el Isolation Forest
la aísla en pocos cortes y la puntuación sube.

Mecanismo: CNN → vector de 525 valores → PCA → Isolation Forest → puntuación s(x) → s(x) > τ_α.

## 3. Qué hay que hacer con él en este proyecto

1. **Ajuste de la CNN.** Con los pares (t, t+1) de ventanas normales de entrenamiento, se entrenan
   f_θ y g_φ minimizando **−Soft-HGR** (§5). Se guarda f_θ.
2. **Ajuste de la PCA.** Se aplica f_θ a todas las ventanas normales de entrenamiento, se aplanan
   los mapas, se estandarizan y se ajusta la PCA.
3. **Ajuste del Isolation Forest** sobre las componentes de la PCA.
4. **Umbral.** τ_α es el cuantil (1−α) de s sobre la validación normal, con α = 1 % (principal) y
   5 % (`docs/fabian.md`, paso 3).
5. **Ventana nueva:** espectrograma → f_θ → escalado → PCA → s = −`score_samples` → anomalía si
   s > τ_α.

Se guardan los pesos de f_θ, el escalador, la PCA, el bosque, τ_1% y τ_5%, la semilla y el hash
del modelo (paso 7 de Fabián).

## 4. Entradas

- **Forma:** imagen de 1 × 64 × 64 (un canal), es decir, 64 filas de tiempo × 64 bins de
  frecuencia. Es el mismo espectrograma que usan el CAE y el VAE (regla de `plan.md`).
- **Unidades:** potencia en dB relativa al piso por bin estimado en el entrenamiento normal.
  Después se estandariza con media y desviación del entrenamiento normal.
- **Origen:** STFT de la ventana IQ del pipeline común (representación pendiente de cerrar en la
  ficha del CAE). Mientras tanto se usa el supuesto de `plan.md`: nfft = 64, sin solape, 273 µs a
  15 Msps.
- **Diferencia con la tesis (simplificación de este informe):** la tesis usa imágenes RGB de
  400 × 400 guardadas como PNG y divididas entre 255 [1, §4.3, p. 22; §4.4.4, p. 25]. Aquí se
  usa un canal en dB. El color de un mapa de colores codifica la potencia de forma no lineal y en
  tres canales redundantes. El dB conserva la magnitud física y cuesta 64 veces menos píxeles que
  400 × 400 × 3. Además, la tesis mide 180 ms solo en generar la imagen pasando por disco [1,
  Tabla 5.7, p. 42]; aquí la STFT se calcula en memoria.
- **Aumentación:** la tesis cambia el brillo entre 0 y 20 % para simular variaciones del piso de
  ruido [1, p. 22]. El equivalente en dB es sumar a toda la ventana un desplazamiento uniforme en
  [−1, +1] dB durante el entrenamiento (decisión de este informe). Con WIRID hay que mirar si hace
  falta, porque la captura real ya trae deriva del piso (lo dirá la exploración de `docs/ruben.md`).
- **Ejemplo normal:** ráfagas de Wi-Fi como franjas anchas que se encienden y se apagan a lo largo
  del tiempo, separadas por huecos con el piso cerca de 0 dB relativos.
- **Ejemplo con ataque:** el mismo fondo, más una línea vertical estrecha (tono) o una diagonal
  (chirp) unos pocos dB por encima del piso del bin.

## 5. Qué hace el modelo con esas entradas

**Arquitectura** [1, Tabla 4.1, p. 24], adaptada a la entrada de 64 × 64 × 1:

| Capa | Filtros | Kernel | Stride | Padding | Salida |
|---|---|---|---|---|---|
| Conv1 + ReLU + MaxPool 2×2 | 53 | 3×3 | 1 | 2 | 53 × 33 × 33 |
| Conv2 + ReLU + MaxPool 2×2 | 21 | 3×3 | 1 | 2 | 21 × 17 × 17 |
| Conv3 + ReLU + MaxPool 2×2 | 40 | 3×3 | 1 | 2 | 40 × 9 × 9 |
| Conv4 + ReLU + MaxPool 2×2 | 21 | 3×3 | 1 | 2 | 21 × 5 × 5 = **525** |

Unos 26 mil parámetros y unos 18 millones de multiplicaciones-sumas por ventana (cálculo propio
a partir de la tabla). Sin capas densas, como en la tesis [1, p. 23].

**Pérdida.** Por lote de m pares, con f_i = f_θ(x_i) y g_i = g_φ(y_i) aplanados a 525 valores
[2, Algoritmo 2; 1, Algoritmo 1, p. 11]:

1. Centrar por componente: f_i ← f_i − (1/m)Σ_j f_j, y lo mismo con g.
2. Covarianzas: C_f = (1/(m−1)) Σ_i f_i f_iᵀ y C_g igual.
3. Objetivo: H = (1/(m−1)) Σ_i f_iᵀ g_i − ½ · tr(C_f · C_g).
4. **Pérdida = −H**, para maximizar H con un optimizador que minimiza.

**Decisión de este informe: se implementa la fórmula del artículo [2], no el listado de la
tesis.** El Listado 6.1 [1, p. 51] se aparta de la definición:
- usa `torch.max` del producto en lugar de la suma de los productos internos;
- su `trace3d` suma solo los tres primeros elementos de la diagonal;
- centra con la media de todo el tensor, no la media por componente;
- el Algoritmo 1 (paso 5) y el Listado 6.2 minimizan el objetivo que la ecuación (2.2) maximiza.

Con la fórmula del artículo la réplica es reproducible y cada término tiene el significado
descrito en §0.1. La diferencia con el código de la tesis se declara como desviación.

**Puntuación.** z = PCA(escalado(f_θ(x))), s(x) = −`IsolationForest.score_samples(z)`. Mayor
significa más anómalo, como en los demás modelos. La anomalía se declara si s(x) > τ_α. El
parámetro `contamination` no interviene, porque el umbral es el del protocolo.

## 6. Hiperparámetros a comparar

Presupuesto de Fabián: 12 combinaciones para la CNN y 8 para la segunda etapa, que cuentan como
un solo modelo. La tesis buscó con Optuna 50 combinaciones de CNN, PCA y tamaño de imagen a la
vez [1, Tabla 4.2, p. 26]. Aquí se reduce a una rejilla del mismo tamaño que la de los demás
modelos.

| Hiperparámetro | Partida (tesis) | Rango | Se elige en |
|---|---|---|---|
| Capas convolucionales | 4 | {3, 4} | validación |
| Ancho (multiplica 53-21-40-21) | ×1 | {×0,5, ×1, ×2} | validación |
| Tasa de aprendizaje (Adam) | — | {1e-3, 3e-4} | validación |
| PCA | 89 componentes | varianza {0,90, 0,95, 0,99} o **sin PCA** | validación |
| Isolation Forest, `n_estimators` | por defecto | {100, 200} | validación |
| Kernel, padding, pooling | 3×3, 2, 2×2 | fijos | — |
| Lote, épocas | 32, 50 [1, p. 25] | 32; hasta 50 con parada temprana por −H en validación normal | fijos |
| IF `max_samples`, `max_features` | auto | 256; 1,0 (igual que `docs/kendry.md`) | fijos |
| Aumentación | brillo 0–20 % | ±1 dB | fija |

CNN: 2 × 3 × 2 = **12**. Segunda etapa: 4 × 2 = **8**. La opción «sin PCA» repite dentro del
presupuesto la ablación de la Tabla 5.2 de la tesis.

## 7. Cómo se valida

Se aplica el protocolo de `docs/fabian.md` sin cambios:
- k = 5 bloques temporales del entrenamiento normal. **Los dos miembros de un par están siempre
  en el mismo bloque**: un par que cruce una frontera se descarta, para que ninguna ventana de
  evaluación haya participado en el entrenamiento.
- Elección por P_d sobre los ataques de desarrollo a −10, −5 y 0 dB, con P_fa ≤ 2α.
- τ_α se fija en la validación normal.
- 10 semillas, con un mínimo de 5. Cada semilla controla los pesos iniciales de las dos redes, el
  orden de los lotes, la aumentación y el muestreo del bosque.
- Test una sola vez por semilla.

**Qué saldría mal con una sola corrida.** La CNN parte de pesos al azar y Soft-HGR no es convexa.
Dos inicializaciones pueden dar representaciones distintas, y el Isolation Forest añade su propio
azar. Una corrida podría poner a MARSS por encima o por debajo del CAE solo por la semilla.

**Corrección respecto de la tesis.** La tesis fija γ mirando las puntuaciones del **conjunto de
test**: el punto medio entre la peor normal y la mejor anómala [1, §4.4.3, p. 25]. En el banco
USRP elige γ = −0,05 barriendo umbrales sobre el test [1, §5.5, pp. 39–40]. Eso es fuga de
información y optimiza el resultado que se reporta. Esta réplica fija τ_α solo con normales de
validación, igual que los otros cinco modelos. **Hay que esperar cifras más bajas que las
publicadas**, y no por eso la réplica es peor.

## 8. Costo

- **Inferencia:** unos 18 M de multiplicaciones-sumas por ventana en la CNN, más una PCA de 525
  dimensiones y el bosque. La tesis mide 0,91 ms de CNN, 33 µs de PCA y 23 µs de bosque por
  muestra, en un equipo no especificado [1, Tabla 5.7, p. 42]. Una ventana dura 273 µs, así que
  **con lote de 1 en CPU probablemente no alcanza el tiempo real** (hipótesis que hay que medir).
  Se reportan la latencia con lote de 1 (protocolo) y el rendimiento en ventanas por segundo con
  lote de 64, para decir si se puede seguir el flujo procesando por lotes.
- **Entrenamiento:** dos CNN de unos 26 mil parámetros cada una, así que cada entrenamiento cuesta
  el doble que una sola red. Se recomienda limitar el entrenamiento a unos 50 mil pares
  muestreados de las ventanas normales: 115 s de captura a 3 660 ventanas por segundo dan unas
  420 mil ventanas. GPU de Kaggle. Entra en el presupuesto común que fije `docs/fabian.md`.
- **Memoria:** menos de 1 MB de pesos. La PCA y el bosque, unos pocos MB.

## 9. Cómo responde al problema original

MARSS aprende cómo se ve el espectro normal a partir de pares de ventanas vecinas, sin ninguna
etiqueta de ataque, y puntúa cada ventana por lo rara que es su representación aprendida. Eso es
detección de interferencias desconocidas, por ventana y con latencia medida.

- **Fortaleza:** es el método que el propio tema pone en el centro, y la única pieza de la
  comparación que aprende la representación por separado del detector.
- **Límite:** la evidencia publicada sale de un H0 de solo ruido térmico y de una única forma de
  interferencia, y el umbral se ajustó con el test (§10). Su ventaja con tráfico Wi-Fi real y
  ataques de banda ancha está por demostrar, y este experimento es el que la demuestra o la
  descarta.

## 10. Lectura crítica de la tesis (qué se toma y qué no)

| Punto de la tesis | Dónde | Qué hace esta réplica |
|---|---|---|
| H0 = canal vacío, solo ruido a −101 dBm; 500 imágenes de entrenamiento | §4.3, p. 22 | H0 con tráfico Wi-Fi real (WIRID-LAB) |
| Una sola interferencia: audio WAV, 20 MHz, desplazada 0–2 MHz, de −150 a −20 dBm | §4.3, p. 22; §6.2, p. 43 | catálogo de varios ataques, con familias no vistas |
| «Generaliza a VHF e ISM sin reentrenar» | §5.4, pp. 35–37 | en todos esos bancos H0 vuelve a ser solo ruido; no se toma como evidencia de traslado |
| Umbral γ ajustado sobre el test | §4.4.3, p. 25; §5.5, p. 39 | τ_α solo con validación normal |
| Optuna maximiza «la exactitud en el entrenamiento», que solo tiene normales | §4.4.4, p. 26 | protocolo de Fabián |
| El Listado 6.4 calcula precision y recall con la clase positiva «No Interference» | p. 53 | no se usan las cifras de la Tabla 5.1 como referencia directa: no se sabe qué clase midió cada columna |
| El texto dice 50 épocas y lote 32; el código dice 10 y 16 | p. 25 / p. 54 | 32 y hasta 50, con parada temprana |
| No compara contra métodos de procesamiento de señales «por no ser justo» | cap. 5, p. 29 | el detector de energía entra en la comparación (`docs/ruben.md`) |
| PCA de 89 componentes | §4.4.2, p. 25 | el documento del repo dice 165 (quizá sale del artículo IEEE); aquí se elige por varianza en validación |

Cifras publicadas, solo como contexto (banco UHF simulado, umbral ajustado con test): exactitud
de MARSS 85,74 % frente a k-NN 76,38 %, ABOD 71,62 %, Isolation Forest 68,51 %, autoencoder
60,71 % y One-Class SVM 59,36 % (PyOD) [1, Tabla 5.1, p. 32].

## 11. Extensión de niveles de interferencia: fuera de la comparación

La tesis clasifica la potencia en niveles bajo, medio y alto con tres umbrales de brillo de
píxel calibrados con ruido gaussiano a −174, −90 y −10 dBm, y una regla lógica que combina tres
predicciones [1, §4.5, pp. 26–28; Algoritmo 3, p. 28]. **Se deja como trabajo futuro**, por tres
razones:
1. Necesita potencia calibrada en dBm, y WIRID viene en dBFS.
2. Los umbrales son reglas fijadas a mano, no algo que se aprenda.
3. Añadiría una salida que los otros cinco modelos no tienen.

Si se retomara, los niveles saldrían del INR del generador de ataques, y nunca de un ataque
reservado como no visto.

## 12. Diferencias con los otros modelos profundos

- **Frente al CAE:** el CAE puntúa qué tan mal **reconstruye** la imagen. MARSS no reconstruye
  nada: puntúa qué tan rara es la **representación** de la imagen, con un detector aparte.
- **Frente al VAE:** el VAE reconstruye y obliga al latente a parecerse a N(0, I). MARSS no impone
  ninguna distribución: aprende el resumen por correlación entre ventanas vecinas y deja la
  decisión a PCA + Isolation Forest.
- **Frente al Isolation Forest del modelo 3:** el detector final es el mismo tipo de bosque, con
  `max_samples` y `max_features` iguales. La diferencia es la entrada: features hechas a mano
  contra representación aprendida y reducida con PCA. Esa comparación mide cuánto aporta aprender
  la representación (pregunta P3 de la propuesta).

## Referencias

[1] E. Garlick (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*.
Tesis de maestría (MASc), University of British Columbia, Okanagan.
https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512

[2] L. Wang, J. Wu, S.-L. Huang, L. Zheng, X. Xu, L. Zhang y J. Huang (2019). *An Efficient
Approach to Informative Feature Extraction from Multimodal Data*. AAAI 2019. arXiv:1811.08979.
https://arxiv.org/abs/1811.08979

[3] F. T. Liu, K. M. Ting y Z.-H. Zhou (2008). *Isolation Forest*. 2008 Eighth IEEE International
Conference on Data Mining. (Método de la segunda etapa, citado en [1, p. 25].)

Lo que en este archivo dice **decisión de este informe** o **simplificación de este informe** lo
fija el equipo y no sale de [1].
