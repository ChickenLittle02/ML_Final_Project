# Protocolo experimental común y Modelo 4: PCA por error de reconstrucción

**Responsable:** Fabián

Este archivo cierra el protocolo que miden los seis modelos y la ficha del modelo 4, PCA. El dataset lo cierra `docs/ruben.md`. La representación la cierra `docs/daniela.md`. El intervalo, Friedman, Nemenyi y la regla para declarar un ganador los cierra `docs/diego.md`.

La receta cerrada del banco es el generador `1.2` (`docs/ruben.md`, sección 10.7). El banco que está en disco sigue siendo el `1.1`. Este protocolo lee los archivos ya guardados. Cuando se regenere el banco `1.2`, se leen los archivos nuevos, con la misma receta.

Lo marcado como **decisión de este informe** lo fija el equipo. Cada una de esas decisiones lleva el criterio: qué se quería proteger o medir, qué opciones había, y por qué se eligió esa.

---

## 1. Protocolo experimental común

Comparamos seis modelos:

1. Detector de energía
2. Réplica de MARSS
3. Isolation Forest
4. PCA
5. CAE
6. Autoencoder variacional (VAE)

Para que la comparación sea válida, todos tienen que medirse en las mismas condiciones. Si un modelo se afina más que otro, ve datos que otro no ve o usa un umbral más permisivo, la diferencia de resultados ya no dice nada sobre los modelos.

Este protocolo es la receta común. Las fichas de los demás modelos lo aplican tal cual, sin redefinirlo.

### Paso 1. Datos y particiones

Todos usan el mismo dataset y los mismos cortes temporales, definidos por Rubén en `docs/ruben.md`. El banco es la simulación del canal Wi-Fi cubano: canal 6, 20 MHz, 20 millones de muestras por segundo, ventanas de 65 536 muestras (3,2768 ms) sin solape. \(H_0\) es tráfico legal más ruido, o silencio. Los cortes son temporales: primero entrenamiento, después validación, después prueba.

| Partición | Contenido | Ventanas por semilla | Uso permitido |
|-----------|-----------|----------------------|---------------|
| Entrenamiento | Solo normal | 6 000 | Ajuste del modelo y de la normalización; cribado y confirmación de hiperparámetros |
| Validación | Solo normal, tramo posterior | 2 000 | Solo calibrar el umbral \(\tau\) |
| Test | Normal + ataques | 6 000 (3 060 normales y 2 940 con ataque) | Una evaluación final por semilla |
| `dev_ataques` | Tono y banda ancha sobre copias de entrenamiento | 300 | Elegir hiperparámetros. No entra al umbral ni a la prueba |

Hay 11 semillas. La 0 elige hiperparámetros. Las 1 a 10 dan el resultado. WIRID, si se usa, es una prueba de realismo con reentrenamiento propio y no entra a este banco (`docs/ruben.md`, sección 9).

Los seis modelos leen el espectrograma ya guardado y, según la ficha, la imagen \(64 \times 64\) o el vector de 12 características (`docs/daniela.md`, secciones 2 y 3). Nadie recalcula la STFT en cada intento.

**Por qué no hay ataques en entrenamiento ni en validación.** En la realidad, un detector no conoce de antemano los ataques que va a recibir. Por eso los modelos aprenden solo cómo es lo normal y marcan como anomalía lo que se aparta de eso.

**Catálogo de ataques de Kendry.** Cada tipo de ataque se clasifica de una de dos formas:

- **De desarrollo.** En este banco ya están en `dev_ataques`: tono y banda ancha, a −10, −5 y 0 dB. Se miran durante el cribado y la confirmación para elegir hiperparámetros. No entrenan al modelo y no fijan el umbral. El catálogo lo cierra `docs/kendry.md`, sección 3.
- **No visto.** Barrido, banda parcial, pulso y señal débil de aspecto ruidoso. No se tocan hasta el test. Así medimos si el modelo detecta ataques que nunca influyeron en ninguna decisión, que es la situación real.

### Paso 2. Validación cruzada (\(k = 5\))

Sirve para elegir los hiperparámetros de cada modelo usando solo los datos de entrenamiento de la semilla 0.

**Bloques.**

- Los datos de entrenamiento se dividen en 5 bloques temporales contiguos.
- Cada tramo continuo de entrenamiento va entero a un bloque. Nunca se reparten ventanas sueltas. En este banco las ventanas no se solapan ni comparten muestras, pero las vecinas sí comparten el estado del tráfico Wi-Fi y el piso del receptor. Si una quedara en ajuste y su vecina en evaluación, el modelo estaría evaluándose con un tramo casi igual al que ya vio.
- Por la misma razón, un par de ventanas vecinas que cruce la frontera entre dos bloques se deja en un solo bloque, o se descarta de ese pliegue.
- La normalización (media y desviación) se recalcula en cada pliegue usando solo los bloques de ajuste.

**Por qué \(k = 5\).** **Decisión de este informe.** Con 6 000 ventanas, cada bloque tiene 1 200. El bloque de evaluación se parte en dos mitades de 600. El umbral provisional al 1 % se apoya entonces en unas 6 alarmas. Con \(k = 10\) cada bloque bajaría a 600, y el umbral provisional se apoyaría en unas 3 alarmas. Con \(k = 3\) cada bloque sube, y quedan menos pliegues para ver si la configuración es estable. Cinco pliegues es el punto medio entre estabilidad del umbral provisional y número de repeticiones.

**Qué se hace en cada pliegue.**

1. Se ajusta el modelo con 4 bloques.
2. El bloque restante se divide en dos mitades.
3. Con la primera mitad se fija un umbral provisional a \(\alpha = 1\,\%\).
4. Con la segunda mitad se mide:
   - si la tasa de falsas alarmas realmente queda cerca del 1 %;
   - cuántos ataques de desarrollo detecta (\(P_d\)), a INR de −10, −5 y 0 dB.

Se usan dos mitades para no medir el umbral sobre los mismos datos con los que se calculó. La validación de 2 000 queda intacta hasta el umbral final.

**Criterio de selección.** Se aplica en este orden:

1. Se descartan las configuraciones cuya tasa media de falsas alarmas supere \(2\alpha\), porque su umbral es inestable. **Decisión de este informe.** El umbral provisional se apoya en pocas alarmas. Pedir que la falsa alarma quede exactamente en \(\alpha\) descartaría configuraciones por el ruido de esa cola. El doble de \(\alpha\) deja pasar un umbral usable y corta el que dispara el doble de alarmas de las pedidas. Al 1 %, el corte queda en 2 %.
2. Entre las que quedan, se elige la de mayor \(P_d\) media en desarrollo a −10, −5 y 0 dB.
3. Si varias quedan a menos de 1 error estándar de la mejor, se elige la más simple. Esa regla es la de un error estándar de la validación cruzada (Breiman, Friedman, Olshen y Stone, 1984; Hastie, Tibshirani y Friedman, 2009, sección 7.10). Si dos configuraciones no se separan más que esa incertidumbre, se deja la más simple.

Si no hubiera ataques de desarrollo, se elige por estabilidad del umbral y simplicidad. En ese caso el informe lo declara como limitación, porque ese criterio no mide la capacidad de detección. Este banco sí tiene `dev_ataques`.

**Semilla de búsqueda.** La búsqueda usa la semilla 0, que queda fuera de las semillas de evaluación. En la semilla 0 el ajuste usa las 6 000 ventanas de entrenamiento, sin el submuestreo del 90 %. El submuestreo entra en las semillas 1 a 10, para medir variabilidad. Los hiperparámetros se eligen una sola vez y luego quedan congelados.

### Paso 3. Cómo se elige la configuración

Cada modelo llega a la comparación en una versión fuerte. La configuración que entra al test no se toma al azar ni se copia sin más de un paper. Sale de una búsqueda corta, igual para todos, hecha solo en la semilla 0.

**Por qué no se busca en las semillas de evaluación.** Las semillas 1 a 10 dan el resultado. Si en cada una se volviera a buscar, el modelo quedaría afinado a ese banco y la comparación mediría la búsqueda, no el detector.

**Procedimiento, en este orden.**

1. **Una sola preparación de datos.** Los espectrogramas y el vector de cada semilla ya están guardados. Los seis modelos leen esos archivos.
2. **Receta de partida seria.** Cada ficha declara un valor de partida tomado de lo que ese método ya demostró, adaptado a este banco. No se empieza de cero ni se sortea la configuración.
3. **Corrida de humo.** En la semilla 0 se entrena esa receta. Si la pérdida no baja, o el modelo marca casi todo como anomalía, se corrige el código antes de buscar. Buscar sobre un modelo roto gasta tiempo y no mejora el resultado.
4. **Cribado barato.** Se prueban las combinaciones declaradas, hasta 20. El cribado ordena. Todavía no elige la ganadora y no mira el test.
5. **Confirmación.** Solo las 4 mejores del cribado pasan a los 5 pliegues completos. De esas 4 sale la ganadora, con el criterio de selección del paso 2.
6. **Congelar y evaluar.** La configuración ganadora queda fija. Las semillas 1 a 10 solo reentrenan esa configuración, sacan el umbral de validación normal y miran el test una vez.

**Qué es el cribado barato.** Es la primera pasada de la búsqueda. Cada combinación declarada se entrena una vez, se mide una vez, y con eso se arma el ranking. Las 4 mejores pasan a la confirmación.

El cribado usa **un solo pliegue**: el último bloque temporal queda de evaluación y los cuatro primeros de ajuste. **Decisión de este informe.** Un pliegue basta para ver cuáles combinaciones van claramente peor. El último bloque es el más cercano en el tiempo a la validación. Hacer los 5 pliegues en el cribado pagaría cinco entrenamientos por cada combinación, también por las que después se descartan.

En el CAE, el VAE y la CNN de MARSS, el cribado tiene además un **tope de 10 épocas**. **Decisión de este informe.** Una época es una pasada completa de la red por las ventanas de ajuste. En el entrenamiento de verdad las épocas no se buscan: se cortan cuando la validación normal deja de mejorar, con paciencia 5 (`docs/daniela.md`, sección 4.6; `docs/diego.md`). MARSS deja hasta 50 épocas, también con parada temprana (`docs/samy.md`). El tope de 10 vale solo en el cribado. Diez épocas son el doble de la paciencia 5, así que la pérdida de validación tiene tiempo de moverse. Diez épocas son también una quinta parte del tope de 50 de MARSS. Un tope de 5 coincidiría con la paciencia y cortaría antes de ver si la red aprende. Un tope de 20 se acercaría al entrenamiento completo y ahorraría poco. El tope es el mismo para todas las combinaciones de esa red.

El detector de energía, PCA, Isolation Forest y la segunda etapa de MARSS no recorren épocas. En esos modelos el cribado barato es el de un solo pliegue.

**Límite del tope de 10 épocas.** Una tasa de aprendizaje pequeña, como \(10^{-4}\) en el CAE, aprende más despacio. Con 10 épocas esa combinación puede verse peor de lo que sería al terminar. Por eso la ganadora no sale del cribado: sale de la confirmación, con parada temprana y los 5 pliegues.

**Confirmación.** Las 4 mejores del cribado se reentrenan desde cero y corren los 5 pliegues, con parada temprana en las redes. De esas 4 sale la ganadora. Si en el cribado quedan menos de 4 configuraciones con falsa alarma media \(\le 2\alpha\), pasan a confirmación las que sí cumplen. Si ninguna cumple, pasan las 4 cuya falsa alarma media queda más cerca de \(\alpha\), y el informe declara esa limitación. Si un modelo declara 4 combinaciones o menos, el cribado se omite y esas combinaciones van directo a confirmación.

**Qué se guarda para justificar la elección.** Por cada modelo: la receta de partida, las combinaciones del cribado, las 4 que pasaron a confirmación, la ganadora, la falsa alarma y la detección de desarrollo de esa ganadora, y la semilla 0. Sin ese registro, la configuración final no entra al informe.

**Qué no se hace.** No se usa Optuna con más intentos solo para un modelo. No se busca el tamaño de imagen. No se reajusta después de ver el test. No se pagan 5 pliegues completos para cada combinación que el cribado ya descartó. No se recalculan los espectrogramas en cada corrida. Si una red no supera al detector de energía en `dev_ataques`, no se le da más búsqueda a escondidas: se deja el resultado y se informa.

**Orden de corrida.** Primero energía, PCA e Isolation Forest, que caben en CPU. Después, en GPU, CAE y VAE con la misma red. MARSS al final, porque entrena dos CNN.

### Paso 4. Umbral sin fuga

Cada modelo produce una puntuación de anomalía. El umbral \(\tau\) decide a partir de qué puntuación se da la alarma.

**Cómo se calcula.** Con las \(N\) puntuaciones de las ventanas normales de validación, se toma el valor que deja por encima exactamente una fracción \(\alpha\) de ellas:

\[
\tau_\alpha = s_{(\lceil(1-\alpha)N\rceil)}
\]

La ventana es anómala si \(s > \tau_\alpha\).

**Por qué así.** Los seis modelos quedan con la misma tasa de falsas alarmas. Entonces la comparación se reduce a una pregunta justa: con el mismo número de falsas alarmas, ¿cuál detecta más ataques? Además, el umbral se fija sin ver ningún ataque.

- **Tasas:** \(\alpha = 1\,\%\) es la principal. Se repite con \(\alpha = 5\,\%\) para ver si el orden entre modelos cambia al ser más permisivos. **Decisión de este informe.** Con 2 000 ventanas, el umbral al 1 % se apoya en unas 20 alarmas. Un 0,1 % se apoyaría en unas 2 y sería inestable. Un 5 % es más permisivo y sirve de contraste. La decisión sigue tomándose al 1 %, como ya escribe `docs/diego.md`.
- **Orientación:** todos los modelos entregan "mayor = más anómalo". Por ejemplo, en Isolation Forest se usa \(-\)`score_samples`, porque scikit-learn lo da al revés.
- **Tamaño:** la validación tiene 2 000 ventanas normales (`docs/ruben.md`, sección 5). Así, a \(\alpha = 1\,\%\), el umbral se apoya en unas 20 ventanas por encima.
- **Control:** en test se reporta también la tasa de falsas alarmas obtenida. Si se aleja mucho de \(\alpha\), la señal normal cambió entre validación y test, y eso se discute. Diego comprueba esa tasa con el intervalo de Clopper–Pearson (`docs/diego.md`).

### Paso 5. Semillas

Un solo entrenamiento puede salir mejor o peor por azar. Repetir con varias semillas permite separar lo que es del modelo de lo que es suerte.

- **Número:** 10 semillas de evaluación, con un mínimo de 5. **Decisión de este informe.** Rubén ya dimensionó el banco para repetir el experimento (`docs/ruben.md`, sección 5). Diez repeticiones permiten el intervalo bootstrap de Diego. Cinco es el suelo si la cuota de GPU no alcanza.
- **Regla de equidad:** si el costo obliga a reducir, se reduce para los seis modelos por igual. La decisión se toma antes de correr ningún test y se documenta.
- **Qué fija cada semilla de evaluación.** Cada una reentrena desde cero y controla tres cosas:
  - la aleatoriedad interna del modelo (inicialización de pesos, orden de los lotes, muestreo de los árboles);
  - un submuestreo del 90 % de los tramos de entrenamiento, igual para todos los modelos;
  - el ruido y las posiciones de los ataques, porque cada semilla regenera el banco (`docs/ruben.md`, sección 5).
- **Por qué el 90 %.** **Decisión de este informe.** Cada semilla ya regenera ruido, ráfagas y ataques. El 90 % añade que todos los modelos, también PCA y el detector de energía, reentrenan sobre un subconjunto distinto de tramos. Así la variabilidad no queda solo en los modelos que tienen pesos al azar. El 90 % conserva 5 400 de las 6 000 ventanas. Un 80 % tiraría más ejemplos normales de los que hace falta para esa variación. Un 100 % dejaría a PCA y a energía variando solo con el banco regenerado, y los modelos con azar interno tendrían una fuente extra de dispersión. El sorteo se hace por tramos contiguos, para no partir un tramo de tráfico entre el subconjunto y el resto.
- **Qué se reporta:** media y desviación estándar sobre las semillas 1 a 10. El intervalo de confianza al 95 % es el bootstrap percentil de `docs/diego.md`, con 10 000 remuestreos (Efron y Tibshirani, 1993). Con 10 semillas no se puede suponer normalidad. Demšar (2006, sección 3.1) desaconseja el \(t\) pareado cuando la muestra es pequeña y no hay garantía de normalidad.
- **Cómo se compara:** todos los modelos ven el mismo banco de cada semilla, así que las repeticiones son pareadas. La separación entre modelos la deciden las pruebas de `docs/diego.md`: Friedman y Nemenyi sobre bloques INR \(\times\) familia, y Wilcoxon con Holm en VAE–CAE y VAE–MARSS. El solape de intervalos bootstrap no declara el empate por sí solo.

### Paso 6. Presupuesto de búsqueda

Si un modelo prueba 200 combinaciones de hiperparámetros y otro solo 5, el primero gana por haber buscado más, no por ser mejor. Por eso todos tienen el mismo presupuesto.

- **Máximo por modelo:** 20 combinaciones declaradas, y además un tiempo máximo común \(T_{max}\). **Decisión de este informe.** Las rejillas ya cerradas caben en 20: energía 12, Isolation Forest 9, PCA 6, CAE 6, VAE 6, MARSS 20. El tope de 20 deja espacio a esas rejillas y corta una búsqueda del tamaño de Optuna. La tesis de MARSS buscó 50 combinaciones (Garlick, 2024, tabla 4.2); aquí se baja a 20 para igualar a los demás modelos (`docs/samy.md`).
- **Cómo se fija \(T_{max}\):** después de la corrida de humo se mide cuánto tarda, en confirmación, la receta de partida de cada modelo profundo. \(T_{max}\) es el mayor de esos tiempos, igual para todos. El número se escribe cuando exista esa medición.
- **MARSS:** tiene dos etapas, pero cuenta como un solo modelo. Las dos suman dentro de las mismas 20 combinaciones: 12 para la CNN y 8 para la segunda etapa. Primero se criban y confirman las 12 de la CNN. Con la CNN ganadora congelada, se criban y confirman las 8 de la segunda etapa.
- **Rangos:** cada modelo declara su rango antes de buscar, y ese rango tiene a lo más 20 combinaciones. Si un rango pasa de 20, el dueño lo reduce antes de buscar. Nadie sortea 20 combinaciones: un sorteo puede dejar fuera la receta de partida.
- **Prohibido afinar a mano después de ver el test.** Si después del test se descubre un error de código, se corrige y se repite el protocolo para todos los modelos afectados.

### Paso 7. Barrido de interferencia

En el banco de Rubén la magnitud etiquetada es el INR: potencia del ataque frente al ruido, no el SNR de todo el canal (`docs/ruben.md`, sección 6). A INR alto cualquier modelo detecta; la diferencia real entre modelos aparece cuando el ataque es débil.

- **Niveles:** de −10 a +20 dB, en pasos de 5 dB. **Decisión de este informe**, ya cerrada en el banco (`docs/ruben.md`, sección 6). Son 7 niveles. Con 70 ventanas por familia y nivel, cada celda tiene el mismo tamaño. Un paso de 1 dB multiplicaría las celdas y dejaría pocas ventanas en cada una. Un paso de 10 dB saltaría el tramo débil, que es donde se separan los modelos.
- **Métrica resumen:** la \(P_d\) media en −10, −5 y 0 dB, porque es donde el problema es difícil. Esa media entra a Friedman (`docs/diego.md`).
- **El banco ya trae el barrido etiquetado.** El ataque ya está sumado sobre el tráfico normal, y la etiqueta es el INR nominal (`inr_db`). Todos los modelos leen esas mismas ventanas. No se vuelve a mezclar el ataque en el momento de extraer características.
- **Etiqueta de ventana:** una ventana cuenta como ataque si el ataque cubre al menos el 50 % de la ventana. El pulso es la excepción: la ventana cuenta como ataque si el pulso cae dentro, aunque no cubra el 50 % del tiempo (`docs/ruben.md`, sección 5). **Criterio.** La ventana se llama ataque cuando el ataque ocupa la mayor parte de ella. Un corte más bajo etiquetaría como ataque una ventana casi normal. Un corte más alto dejaría fuera ataques que sí cubren media ventana. El pulso dura de 1 a 4 columnas de 51,2 µs; si pidiera el 50 % del tiempo, desaparecería de la etiqueta.
- **Reporte:** una tabla por tipo de ataque \(\times\) INR, con los ataques de desarrollo separados de los no vistos.

### Paso 8. Test una sola vez

Si se mira el test, se ajusta algo y se vuelve a mirar, el test deja de medir el rendimiento real.

Para cada semilla de evaluación:

1. Se entrena el modelo con la configuración congelada.
2. Se calibra el umbral con la validación normal.
3. Se congela todo y se guarda el *hash* del modelo como prueba de que no cambió.
4. Se ejecuta el test una única vez.

El script no permite repetir un test sin dejarlo registrado.

### Paso 9. Registro

Cada corrida deja constancia de todo, para poder reproducirla y verificarla:

- semilla y partición;
- receta de partida, combinaciones del cribado, las 4 de confirmación y la ganadora, en la semilla 0;
- hiperparámetros, incluido el \(k\) resultante en PCA;
- umbrales a 1 % y 5 %;
- métricas por INR y por tipo de ataque;
- latencia por ventana (mediana y percentil 95, con lote de 1);
- memoria pico;
- número de veces que se leyó el test.

**Métricas.**

- **Principales:** \(P_d\) al umbral \(\tau_\alpha\) y su media en INR \(\le 0\) dB.
- **Complementarias:** AUROC, que resume la detección para todos los umbrales posibles (Fawcett, 2006); AUC-PR, porque el test está desbalanceado (Davis y Goadrich, 2006); y la tasa de falsas alarmas obtenida en test.
- **Fuera de la decisión:** F1 y exactitud. Cambian según cuántos ataques hay en el test.

### Requisitos de cómputo por modelo

Las latencias se miden en un mismo equipo y con lote de 1. El entrenamiento sí puede hacerse en otro equipo. Ninguna latencia se escribe antes de esa medición.

| Modelo | ¿GPU o Kaggle? | Equipo mínimo esperado |
|--------|----------------|------------------------|
| Detector de energía | No | Cualquier laptop |
| PCA | No | Cualquier laptop, 8 GB de RAM |
| Isolation Forest | No | Laptop con 8 GB de RAM |
| MARSS (CNN) | Recomendada: Kaggle o Colab con GPU | GPU con memoria suficiente para la CNN |
| CAE | Recomendada: Kaggle o Colab con GPU | GPU con memoria suficiente para el autoencoder |
| VAE (modelo 6) | Recomendada: Kaggle o Colab con GPU | GPU con memoria suficiente para el VAE |

**Costo de la búsqueda, con el cribado.** En un modelo de 20 combinaciones, el cribado pide 20 entrenamientos cortos y la confirmación pide \(4 \times 5 = 20\) entrenamientos completos. Después vienen las 10 semillas. El protocolo anterior pagaba \(20 \times 5 = 100\) entrenamientos completos solo en la búsqueda. Kaggle y Colab tienen cuotas de GPU limitadas. Si no alcanzan las 10 semillas, se aplica la regla de equidad del paso 5 y se baja a 5 semillas para todos.

---

## 2. Tabla maestra de hiperparámetros

Máximo: 20 combinaciones por modelo. Cada modelo declara su rango antes de buscar. El cribado y la confirmación son los del paso 3.

| Modelo | Se busca | Fijo | Combinaciones |
|--------|----------|------|---------------|
| Detector de energía | Forma de la entrada; \(N_{\text{upd}}\); \(L\) (`docs/ruben.md`, sección 15.6) | Piso de partida, 4 subbandas, umbral del protocolo | 12 |
| MARSS: CNN + 2.ª etapa | Capas, ancho, tasa; varianza de PCA o sin PCA; `n_estimators` (`docs/samy.md`) | Kernel, padding, pooling, lote, épocas | 12 + 8 |
| Isolation Forest | `n_estimators` y `max_samples` (`docs/kendry.md`) | `contamination` en `auto`; `max_features` = 1; `bootstrap` = False | 9 |
| **PCA** | Varianza explicada \(v \in \{0{,}80, 0{,}85, 0{,}90, 0{,}95, 0{,}975, 0{,}99\}\) | Vector de 12 características centrado y escalado; `svd_solver="full"`; puntuación \(\lVert\mathbf{z}-\hat{\mathbf{z}}\rVert^2\) | **6** |
| CAE | Canales del latente \(C\); tasa de aprendizaje (`docs/daniela.md`, sección 4.6) | Parada temprana común con el VAE; imagen \(64 \times 64\) | 6 |
| VAE (modelo 6) | \(\beta\) y \(\lambda\) (`docs/diego.md`) | \(C\) y tasa congeladas del CAE; parada temprana común con el CAE | 6 |

PCA usa 6 combinaciones porque su único hiperparámetro relevante es cuántos componentes conservar, y 6 valores cubren el rango útil. Isolation Forest declara 9: `n_estimators` \(\in \{100, 200, 300\}\) y `max_samples` \(\in \{128, 256, 512\}\). `contamination` no se busca, porque el umbral es el de este protocolo. Cada ficha escribe por qué eligió esos valores de su rejilla, y cuáles quedaron fuera. La búsqueda es una lista declarada: los seis modelos tienen el mismo tope y el mismo criterio (`docs/samy.md`, sección 6).

---

## 3. Ficha del Modelo 4: PCA

**1. Por qué sirve.**

- Es el modelo de aprendizaje automático más simple de la comparación. Hace de puente entre la regla de energía, que solo mira la potencia total, y los modelos no lineales, que aprenden patrones complejos.
- El espectro normal es bastante repetitivo: las mismas bandas ocupadas y un piso de ruido estable. Por eso se puede describir con pocas combinaciones de características.
- Un ataque puede romper ese patrón aunque casi no cambie la potencia total. En ese caso el detector de energía no lo ve, pero PCA sí.
- **Qué se espera:** que supere al detector de energía cuando el ataque cambia la forma del espectro, y que pierda frente a los modelos no lineales con ataques débiles de patrón complejo o que dependen del orden temporal. Eso es hipótesis, no resultado.

**2. Cómo funciona.**

- **Analogía.** Las rutinas normales de una oficina se pueden resumir en dos o tres movimientos básicos. Si reconstruyes una escena normal con esos movimientos, la copia sale casi perfecta. Si ocurre algo extraño que no pertenece a la rutina, la copia sale mal, y la diferencia entre la escena real y la copia es grande.
- **En el modelo.** PCA busca las \(k\) direcciones en las que más varían las ventanas normales: esos son los "movimientos básicos". Cada ventana nueva se resume en esas \(k\) direcciones y luego se reconstruye a partir de ese resumen. El error entre la ventana original y su reconstrucción es la puntuación de anomalía (Jolliffe, 2002; Bishop, 2006, capítulo 12).

**3. Qué hay que hacer.**

1. Recibir el vector de 12 características, centrado y escalado con Train \(H_0\).
2. Ajustar PCA en scikit-learn solo con ventanas normales de entrenamiento (Pedregosa et al., 2011).
3. Elegir \(v\) con el cribado y la confirmación del paso 3.
4. Calcular el error de reconstrucción de cada ventana.
5. Fijar el umbral a 1 % y 5 % con la validación normal.
6. Evaluar en test.

**4. Entradas.**

- **Entrada usada.** El vector de 12 características de `docs/daniela.md`, sección 3. Dimensión \(d = 12\). Se centra y se escala con la media y la desviación de Train \(H_0\), para que ninguna característica domine solo por tener valores más grandes. El z-score no se recalcula por ventana.
- **Por qué el espectrograma aplanado queda fuera de la comparación principal.** La receta cerrada es \(64 \times 64\), 4 096 celdas (`docs/ruben.md`, sección 8; `docs/daniela.md`, sección 2). Tres razones:
  - **Demasiadas dimensiones.** 4 096 valores frente a 6 000 ventanas de entrenamiento. PCA tendría que estimar las relaciones entre esas celdas con casi tantas dimensiones como ejemplos, y el subespacio sería poco fiable.
  - **Ruido por celda.** Cada celda del espectrograma tiene su propio ruido, y ese ruido pesaría en el error.
  - **Falsas alarmas por desplazamientos.** Si una señal legítima se corre un poco en frecuencia o en tiempo, PCA sobre la matriz aplanada lo vería como otra ventana.
- El CAE y el VAE ya leen el espectrograma. Si más adelante se prueba PCA sobre la matriz aplanada, queda como diagnóstico, fuera del ranking de los seis. No consume el presupuesto de este modelo y no cambia al ganador.

**5. Qué hace con ellas.**

- Reconstruye cada ventana con \(\hat{\mathbf{z}} = \mathbf{W}_k\mathbf{W}_k^\top\mathbf{z}\), donde \(\mathbf{W}_k\) contiene las \(k\) direcciones principales.
- Calcula la puntuación:
  \[
  s = \lVert\mathbf{z}-\hat{\mathbf{z}}\rVert_2^2 = \sum_{j>k}(\mathbf{w}_j^\top\mathbf{z})^2
  \]
- **Interpretación.** La puntuación es la energía que la ventana tiene en las direcciones que lo normal casi no usa. Una ventana normal tiene ahí casi nada; un ataque que rompe el patrón deja energía ahí. En control de procesos esta medida se llama SPE o estadístico \(Q\) (Jackson y Mudholkar, 1979).
- Si \(s > \tau\), la ventana es anómala.

**6. Hiperparámetros.**

- **Qué se busca.** El porcentaje de varianza explicada que se quiere conservar, \(v \in \{0{,}80, 0{,}85, 0{,}90, 0{,}95, 0{,}975, 0{,}99\}\). A partir de \(v\) se calcula \(k\), el número de componentes necesarios para alcanzarlo, y se registra por semilla.
- **Por qué \(v\) y no \(k\).** **Decisión de este informe.** Así \(k\) se adapta solo a cada pliegue y a cada submuestreo. Un \(k\) fijo podría dejar distinta varianza en cada pliegue.
- **Por qué esa rejilla.** **Decisión de este informe.** Por debajo del 80 % el subespacio de 12 características queda corto: se tira demasiada variación de lo normal. Por encima del 99 %, \(k\) puede llegar a \(d = 12\) y el error se anula. Los seis valores cubren el tramo útil, de un subespacio estrecho a uno casi completo. 0,80 y 0,85 preguntan si PCA detecta mejor cuando tira más variación. 0,90, 0,95 y 0,975 cubren el centro. 0,99 pregunta si hace falta casi toda la variación. Un paso más fino, como 0,925, no entra: con 6 valores el cribado ya ve el tramo, y \(k\) sale solo de \(v\). El cribado prueba los 6 en un pliegue; las 4 mejores pasan a confirmación.
- **El compromiso.**
  - Con \(v\) muy alto, el subespacio es tan amplio que también reconstruye bien los ataques, y no los detecta.
  - Con \(v\) muy bajo, ni siquiera lo normal se reconstruye bien, y aumentan las falsas alarmas.
  - El cribado y la confirmación encuentran el punto medio, siempre sin tocar el test.
- **Caso inválido.** Si \(k\) llega a \(d\), el error sería siempre cero y la configuración se descarta.
- **Fijos.** El centrado y escalado de Train \(H_0\), `whiten=False` y `svd_solver="full"`.

**7. Validación.**

- Sigue el protocolo común: cribado, confirmación, umbral en validación y las mismas semillas.
- **Por qué necesita semillas aunque sea determinista.** PCA da siempre el mismo resultado con los mismos datos. Cada semilla regenera el banco y, en las semillas 1 a 10, cambia el submuestreo del 90 %. Su variabilidad se mide igual que la de los demás.

**8. Costo.**

- **Ajuste:** una descomposición en valores singulares (SVD) en CPU.
- **Memoria:** guarda \(\mathbf{W}_k\), la media y la desviación. Con \(d = 12\) eso ocupa poco. En este banco el entrenamiento tiene 6 000 ventanas de 12 características.
- **Latencia:** todavía no está medida. Se medirá en la corrida, con lote de 1, incluyendo la lectura del vector ya calculado. No se escribe un tiempo antes de esa medición.
- **Software:** Python 3.9 o superior, `numpy` y `scikit-learn`.
- **RAM:** 8 GB alcanzan. El cuello de botella esperado es leer el banco y extraer las 12 características, no PCA en sí. Esa expectativa se comprueba cuando se mida.

**9. Respuesta al problema.**

- **Qué aporta.** Aprende cómo es lo normal sin necesitar ejemplos de ataques, con un costo mínimo. Muestra cuánto se gana al pasar de una regla de energía a un modelo que entiende la estructura del espectro, sin la complejidad de una red neuronal.
- **Límites.**
  - **Es lineal.** No captura patrones curvos o complejos.
  - **No ve el orden temporal.** Solo ve lo que el vector de características resume de la ventana.
  - **Punto ciego.** Si un ataque solo aumenta la potencia en una banda que ya estaba ocupada, el cambio queda dentro del patrón normal y el error apenas sube.
- **Hipótesis a comprobar.**
  - PCA supera al detector de energía en ataques que cambian la forma del espectro, a INR \(\le 0\) dB.
  - PCA pierde frente al CAE en ataques no lineales o con estructura temporal.

**Fila para la tabla de no supervisado de `docs/kendry.md`.**

| Modelo | Qué aprende de lo normal | Qué se espera que permita (hipótesis) | Qué no se espera que permita |
| --- | --- | --- | --- |
| 4. PCA | Un subespacio lineal de las 12 características | Detectar un ataque que cambia la forma del espectro, también si la potencia total casi no cambia | Capturar un patrón no lineal; ver el orden temporal; igualar al CAE en ataques débiles de patrón complejo |

**10. Desarrollo del modelo.**

1. Jolliffe, I. T. (2002). *Principal Component Analysis* (2.ª ed.). Springer.
2. Jackson, J. E. y Mudholkar, G. S. (1979). Control procedures for residuals associated with principal component analysis. *Technometrics*, 21(3), 341–349. https://doi.org/10.1080/00401706.1979.10489779
3. Kresta, J. V., MacGregor, J. F. y Marlin, T. E. (1991). Multivariate statistical monitoring of process operating performance. *The Canadian Journal of Chemical Engineering*, 69(1), 35–47. https://doi.org/10.1002/cjce.5450690105
4. Bishop, C. M. (2006). *Pattern Recognition and Machine Learning*. Springer. Capítulo 12.
5. Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016

---

## 4. Decisiones y origen

| Decisión | Origen |
| --- | --- |
| Particiones, 11 semillas, INR, etiqueta al 50 % y excepción del pulso | `docs/ruben.md`, secciones 5 y 6 |
| Espectrograma \(64 \times 64\) y vector de 12 características | `docs/daniela.md`, secciones 2 y 3; `docs/ruben.md`, secciones 7.3 y 8 |
| Catálogo de desarrollo y no vistos | `docs/kendry.md`, sección 3 |
| Intervalo bootstrap; Friedman, Nemenyi, Wilcoxon | `docs/diego.md`; Efron y Tibshirani (1993); Demšar (2006) |
| \(k = 5\) bloques temporales | **Decisión de este informe.** Criterio del paso 2 |
| Dos mitades del bloque de evaluación | **Decisión de este informe.** El umbral provisional no se mide sobre las mismas ventanas con las que se calculó |
| Corte de falsa alarma en \(2\alpha\) | **Decisión de este informe.** Criterio del paso 2 |
| Empate a un error estándar | Breiman et al. (1984); Hastie et al. (2009, sección 7.10) |
| \(\alpha = 1\,\%\) principal y \(5\,\%\) de contraste | **Decisión de este informe.** Criterio del paso 4 |
| 10 semillas de evaluación, mínimo 5 | **Decisión de este informe.** Criterio del paso 5; `docs/ruben.md`, sección 5 |
| Submuestreo del 90 % por tramos | **Decisión de este informe.** Criterio del paso 5 |
| 20 combinaciones; MARSS 12 + 8 | **Decisión de este informe.** Criterio del paso 6; `docs/samy.md` |
| Cribado de un pliegue; tope de 10 épocas; confirmación de las 4 mejores | **Decisión de este informe.** Criterio del paso 3; `plan.md` |
| Paso de 5 dB | **Decisión de este informe.** Criterio del paso 7; `docs/ruben.md`, sección 6 |
| AUC-ROC y AUC-PR | Fawcett (2006); Davis y Goadrich (2006) |
| Puntuación \(Q\) / SPE | Jackson y Mudholkar (1979) |
| Buscar \(v\) y no \(k\); rejilla de 80 % a 99 % | **Decisión de este informe.** Criterio de la ficha, punto 6 |
| PCA sobre el vector de 12, no sobre la matriz aplanada | **Decisión de este informe.** Criterio de la ficha, punto 4 |

**Resultados.** Todavía no hay corridas. Cuando existan, cada cifra apunta a la corrida: modelo, semilla, partición y métrica, tal como las define este archivo.

---

## 5. Verificación

- [x] El test y los ataques no vistos nunca se usan para el umbral ni para los hiperparámetros.
- [x] La regla de equidad está definida para las semillas (10 o 5, igual para todos) y para el presupuesto (20 combinaciones + \(T_{max}\)).
- [x] La búsqueda declara receta de partida, cribado, confirmación y ganadora de la semilla 0. Nadie elige al azar.
- [x] El intervalo es el bootstrap de Diego. AUC-PR entra al registro.
- [x] La ficha de PCA usa el vector de 12 características, nombra el espectrograma \(64 \times 64\) y explica cómo se elige \(v\).
- [x] Cada decisión de este archivo tiene paper o criterio escrito.

---

## 6. Referencias

- Bishop, C. M. (2006). *Pattern Recognition and Machine Learning*. Springer. Capítulo 12.
- Breiman, L., Friedman, J., Olshen, R. y Stone, C. (1984). *Classification and Regression Trees*. Wadsworth.
- Davis, J. y Goadrich, M. (2006). The relationship between Precision-Recall and ROC curves. *Proceedings of the 23rd International Conference on Machine Learning (ICML)*, 233–240. https://doi.org/10.1145/1143844.1143874
- Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research*, 7, 1–30. https://jmlr.org/papers/v7/demsar06a.html
- Efron, B. y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
- Fawcett, T. (2006). An introduction to ROC analysis. *Pattern Recognition Letters*, 27(8), 861–874. https://doi.org/10.1016/j.patrec.2005.10.010
- Garlick, E. (2024). *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing*. Tesis de maestría, University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
- Hastie, T., Tibshirani, R. y Friedman, J. (2009). *The Elements of Statistical Learning* (2.ª ed.). Springer. Sección 7.10. https://hastie.su.domains/ElemStatLearn/
- Jackson, J. E. y Mudholkar, G. S. (1979). Control procedures for residuals associated with principal component analysis. *Technometrics*, 21(3), 341–349. https://doi.org/10.1080/00401706.1979.10489779
- Jolliffe, I. T. (2002). *Principal Component Analysis* (2.ª ed.). Springer.
- Kresta, J. V., MacGregor, J. F. y Marlin, T. E. (1991). Multivariate statistical monitoring of process operating performance. *The Canadian Journal of Chemical Engineering*, 69(1), 35–47. https://doi.org/10.1002/cjce.5450690105
- Pedregosa, F. et al. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830. https://jmlr.org/papers/v12/pedregosa11a.html
- Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016
- Dataset, particiones, INR y detector de energía: `docs/ruben.md`.
- Representación, vector de 12 y CAE: `docs/daniela.md`.
- Catálogo de ataques e Isolation Forest: `docs/kendry.md`.
- Réplica de MARSS: `docs/samy.md`.
- VAE, intervalo y pruebas: `docs/diego.md`.
