# Protocolo experimental común y Modelo 4: PCA por error de reconstrucción

**Responsable:** Fabián

---

## 1. Protocolo experimental común

Comparamos seis modelos:

1. Detector de energía
2. Réplica de MARSS
3. Isolation Forest
4. PCA
5. CAE
6. Modelo generativo

Para que la comparación sea válida, todos tienen que medirse en las mismas condiciones. Si un modelo se afina más que otro, ve datos que otro no ve o usa un umbral más permisivo, la diferencia de resultados ya no dice nada sobre los modelos.

Este protocolo es la receta común. Las fichas de los demás modelos lo aplican tal cual, sin redefinirlo.

### Paso 1. Datos y particiones

Todos usan el mismo dataset y los mismos cortes temporales, definidos por Rubén. Los cortes son temporales, y no aleatorios, para no entrenar con ventanas casi idénticas a las de test.

| Partición | Contenido | Uso permitido |
|-----------|-----------|---------------|
| Entrenamiento | Solo normal | Ajuste del modelo y de la normalización; validación cruzada de hiperparámetros |
| Validación | Solo normal | Solo calibrar el umbral $\tau$ |
| Test | Normal + ataques | Una evaluación final por semilla |

**Por qué no hay ataques en entrenamiento ni en validación.** En la realidad, un detector no conoce de antemano los ataques que va a recibir. Por eso los modelos aprenden solo cómo es lo normal y marcan como anomalía lo que se aparta de eso.

**Catálogo de ataques de Kendry.** Cada tipo de ataque se clasifica de una de dos formas:

- **De desarrollo.** Se puede inyectar artificialmente durante la validación cruzada para elegir hiperparámetros.
- **No visto.** No se toca hasta el test. Así medimos si el modelo detecta ataques que nunca influyeron en ninguna decisión, que es la situación real.

### Paso 2. Validación cruzada (k = 5)

Sirve para elegir los hiperparámetros de cada modelo usando solo los datos de entrenamiento.

**Bloques.**

- Los datos de entrenamiento se dividen en 5 bloques temporales contiguos.
- Cada tramo continuo de grabación va entero a un bloque. Nunca se reparten ventanas sueltas, porque las ventanas vecinas se solapan y comparten muestras. Si una quedara en ajuste y su vecina en evaluación, el modelo estaría evaluándose con datos que ya vio.
- Por la misma razón, se descartan las ventanas que cruzan la frontera entre dos bloques.
- La normalización (media y desviación) se recalcula en cada pliegue usando solo los bloques de ajuste.

**Qué se hace en cada pliegue.**

1. Se ajusta el modelo con 4 bloques.
2. El bloque restante se divide en dos mitades.
3. Con la primera mitad se fija un umbral provisional a $\alpha = 1\,\%$.
4. Con la segunda mitad se mide:
   - si la tasa de falsas alarmas realmente queda cerca del 1 %;
   - cuántos ataques de desarrollo detecta ($P_d$), inyectados a SNR de −10, −5 y 0 dB.

Se usan dos mitades para no medir el umbral sobre los mismos datos con los que se calculó.

**Criterio de selección [Decisión].** Se aplica en este orden:

1. Se descartan las configuraciones cuya tasa media de falsas alarmas supere $2\alpha$, porque su umbral es inestable.
2. Entre las que quedan, se elige la de mayor $P_d$ media.
3. Si varias quedan a menos de 1 error estándar de la mejor, la diferencia no es significativa y se elige la más simple.

Si no hubiera ataques de desarrollo, se elige por estabilidad del umbral y simplicidad. En ese caso el informe lo declara como limitación, porque ese criterio no mide la capacidad de detección.

**Semilla de búsqueda.** La búsqueda usa la semilla 0, que queda fuera de las semillas de evaluación. Los hiperparámetros se eligen una sola vez y luego quedan congelados.

### Paso 3. Umbral sin fuga

Cada modelo produce una puntuación de anomalía. El umbral $\tau$ decide a partir de qué puntuación se da la alarma.

**Cómo se calcula.** Con las $N$ puntuaciones de las ventanas normales de validación, se toma el valor que deja por encima exactamente una fracción $\alpha$ de ellas:

$$\tau_\alpha = s_{(\lceil(1-\alpha)N\rceil)}$$

La ventana es anómala si $s > \tau_\alpha$.

**Por qué así.** Los seis modelos quedan con la misma tasa de falsas alarmas. Entonces la comparación se reduce a una pregunta justa: con el mismo número de falsas alarmas, ¿cuál detecta más ataques? Además, el umbral se fija sin ver ningún ataque.

- **Tasas:** $\alpha = 1\,\%$ es la principal. Se repite con $\alpha = 5\,\%$ para ver si el orden entre modelos cambia al ser más permisivos.
- **Orientación:** todos los modelos entregan "mayor = más anómalo". Por ejemplo, en Isolation Forest se usa $-$`score_samples`, porque scikit-learn lo da al revés.
- **Tamaño [Decisión]:** se recomiendan al menos 2000 ventanas normales en validación. Así, a $\alpha = 1\,\%$, el umbral se apoya en unas 20 ventanas por encima, no en dos o tres.
- **Control:** en test se reporta también la tasa de falsas alarmas obtenida. Si se aleja mucho de $\alpha$, la señal normal cambió entre validación y test, y eso se discute.

### Paso 4. Semillas

Un solo entrenamiento puede salir mejor o peor por azar. Repetir con varias semillas permite separar lo que es del modelo de lo que es suerte.

- **Número:** 10 semillas, con un mínimo de 5.
- **Regla de equidad:** si el costo obliga a reducir, se reduce para los seis modelos por igual. La decisión se toma antes de correr ningún test y se documenta, para que no se pueda reducir "a conveniencia" después de ver resultados.
- **Qué fija cada semilla.** Cada una reentrena desde cero y controla tres cosas:
  - la aleatoriedad interna del modelo (inicialización de pesos, orden de los lotes, muestreo de los árboles…);
  - un submuestreo del 90 % de los tramos de entrenamiento, igual para todos los modelos [Decisión];
  - el ruido y las posiciones de los ataques en test.
- **Qué se reporta:** media, desviación estándar e intervalo de confianza al 95 % con $t$ de Student.
- **Cómo se compara:** como todos los modelos ven los mismos datos con cada semilla, se comparan por diferencias pareadas semilla a semilla. Es más preciso que comparar promedios sueltos.

### Paso 5. Presupuesto de búsqueda

Si un modelo prueba 200 combinaciones de hiperparámetros y otro solo 5, el primero gana por haber buscado más, no por ser mejor. Por eso todos tienen el mismo presupuesto.

- **Máximo por modelo [Decisión]:** 20 combinaciones evaluadas en los 5 pliegues, y además un tiempo máximo común $T_{max}$.
- **Cómo se fija $T_{max}$:** se mide primero cuánto tarda una configuración de cada modelo profundo, y con eso se fija un límite igual para todos.
- **MARSS [Decisión]:** tiene dos etapas, pero cuenta como un solo modelo. Las dos suman dentro de las mismas 20 combinaciones: 12 para la CNN y 8 para la segunda etapa.
- **Rangos:** cada modelo declara su rango antes de buscar. Si caben en 20 combinaciones, se prueban todas; si no, se eligen 20 al azar.
- **Prohibido afinar a mano después de ver el test.** Si después del test se descubre un error de código, se corrige y se repite el protocolo para todos los modelos afectados.

### Paso 6. Barrido de SNR

El SNR mide cuán fuerte es el ataque comparado con el ruido. A SNR alto cualquier modelo detecta; la diferencia real entre modelos aparece cuando el ataque es débil.

- **Niveles:** de −10 a +20 dB, en pasos de 5 dB.
- **Métrica resumen:** la $P_d$ media en −10, −5 y 0 dB, porque es donde el problema es difícil.
- **Si el dataset no trae SNR etiquetado.** El ataque se mezcla con la grabación normal en IQ, antes de extraer características, para que todos los modelos reciban la señal por el mismo camino:
  $$\mathbf{y} = \mathbf{x}_{normal} + g\,\mathbf{a}, \qquad g = \sqrt{10^{\text{SNR}/10} P_n/P_a}$$
  La ganancia $g$ escala el ataque hasta el SNR buscado. $P_a$ es la potencia del ataque y $P_n$ la del ruido, ambas medidas en la banda que ocupa el ataque.
- **Etiqueta de ventana [Decisión]:** una ventana cuenta como ataque si coincide al menos un 50 % con él.
- **Reporte:** una tabla por tipo de ataque × SNR, con los ataques de desarrollo separados de los no vistos.

### Paso 7. Test una sola vez

Si se mira el test, se ajusta algo y se vuelve a mirar, el test deja de medir el rendimiento real.

Para cada semilla:

1. Se entrena el modelo.
2. Se calibra el umbral.
3. Se congela todo y se guarda el *hash* del modelo como prueba de que no cambió.
4. Se ejecuta el test una única vez.

El script no permite repetir un test sin dejarlo registrado.

### Paso 8. Registro

Cada corrida deja constancia de todo, para poder reproducirla y verificarla:

- semilla y partición;
- hiperparámetros, incluido el $k$ resultante en PCA;
- umbrales a 1 % y 5 %;
- métricas por SNR y por tipo de ataque;
- latencia por ventana (mediana y percentil 95, con lote de 1);
- memoria pico;
- número de veces que se leyó el test.

**Métricas.**

- **Principales:** $P_d$ al umbral $\tau_\alpha$ y su media en SNR ≤ 0 dB.
- **Complementarias:** AUROC, que resume la detección para todos los umbrales posibles, y la tasa de falsas alarmas obtenida en test.
- **No se usan** F1 ni exactitud, porque cambian según cuántos ataques metamos en el test, no según lo bueno que sea el modelo.

### Requisitos de cómputo por modelo

Las latencias se miden en un mismo equipo y con lote de 1, porque un modelo medido en una GPU potente y otro en una laptop no son comparables. El entrenamiento sí puede hacerse en otro equipo.

| Modelo | ¿GPU o Kaggle? | Equipo mínimo esperado |
|--------|----------------|------------------------|
| Detector de energía | No | Cualquier laptop |
| PCA | No | Cualquier laptop, 8 GB de RAM |
| Isolation Forest | No | Laptop con 8 GB de RAM (16 GB si el dataset es grande) |
| MARSS (CNN) | Recomendada: Kaggle o Colab con GPU | GPU con memoria suficiente para la CNN |
| CAE | Recomendada: Kaggle o Colab con GPU | GPU con memoria suficiente para el autoencoder |
| Generativo | Recomendada: Kaggle o Colab con GPU | GPU con memoria suficiente para el modelo |

**Riesgo.** Cada modelo profundo puede necesitar unos 110 entrenamientos: 5 pliegues × hasta 20 configuraciones, más 10 semillas. Kaggle y Colab tienen cuotas de GPU limitadas. Si no alcanzan, se aplica la regla de equidad del Paso 4 y se baja a 5 semillas para todos.

---

## 2. Tabla maestra de hiperparámetros

Máximo: 20 combinaciones por modelo. Cada modelo declara su rango antes de buscar.

| Modelo | Se busca | Fijo | Combinaciones |
|--------|----------|------|---------------|
| Detector de energía | Rango declarado en su ficha | Según su ficha | ≤ 20 |
| MARSS: CNN + 2.ª etapa | Rango declarado en su ficha | Según su ficha | ≤ 12 + 8 |
| Isolation Forest | Rango declarado en su ficha | Según su ficha | ≤ 20 |
| **PCA** | Varianza explicada $v \in \{0.80, 0.85, 0.90, 0.95, 0.975, 0.99\}$ | Vector de características centrado y escalado; `svd_solver="full"`; puntuación $\lVert\mathbf{z}-\hat{\mathbf{z}}\rVert^2$ | **6** |
| CAE | Rango declarado en su ficha | Parada temprana común con el modelo generativo | ≤ 20 |
| Generativo | Rango declarado en su ficha | Parada temprana común con el CAE | ≤ 20 |

PCA usa solo 6 combinaciones porque su único hiperparámetro relevante es cuántos componentes conservar, y 6 valores cubren el rango útil. No es una desventaja: con más presupuesto no habría nada más que probar.

---

## 3. Ficha del Modelo 4: PCA

**1. Por qué sirve.**

- Es el modelo de aprendizaje automático más simple de la comparación. Hace de puente entre la regla de energía, que solo mira la potencia total, y los modelos no lineales, que aprenden patrones complejos.
- El espectro normal es bastante repetitivo: las mismas bandas ocupadas y un piso de ruido estable. Por eso se puede describir con pocas combinaciones de características.
- Un ataque puede romper ese patrón aunque casi no cambie la potencia total. En ese caso el detector de energía no lo ve, pero PCA sí.
- **Qué se espera:** que supere al detector de energía cuando el ataque cambia la forma del espectro, y que pierda frente a los modelos no lineales con ataques débiles de patrón complejo o que dependen del orden temporal.

**2. Cómo funciona.**

- **Analogía.** Las rutinas normales de una oficina se pueden resumir en dos o tres movimientos básicos. Si reconstruyes una escena normal con esos movimientos, la copia sale casi perfecta. Si ocurre algo extraño que no pertenece a la rutina, la copia sale mal, y la diferencia entre la escena real y la copia es grande.
- **En el modelo.** PCA busca las $k$ direcciones en las que más varían las ventanas normales: esos son los "movimientos básicos". Cada ventana nueva se resume en esas $k$ direcciones y luego se reconstruye a partir de ese resumen. El error entre la ventana original y su reconstrucción es la puntuación de anomalía.

**3. Qué hay que hacer.**

1. Recibir el vector de características escalado.
2. Ajustar PCA en scikit-learn solo con ventanas normales de entrenamiento.
3. Elegir cuántos componentes conservar con la validación cruzada del Paso 2.
4. Calcular el error de reconstrucción de cada ventana.
5. Fijar el umbral a 1 % y 5 % con la validación normal.
6. Evaluar en test.

**4. Entradas.**

- **Entrada usada.** El vector tabular de características definido por Daniela, de dimensión $d$. Se normaliza con la media y la desviación del entrenamiento para que ninguna característica domine solo por tener valores más grandes.
- **Por qué no el espectrograma aplanado.** Queda fuera de la comparación principal por tres razones:
  - **Demasiadas dimensiones.** Un espectrograma de 128 × 32 son 4096 valores. PCA tendría que estimar millones de relaciones entre ellos, a menudo con menos ventanas que dimensiones, y el resultado sería poco fiable.
  - **Ruido por píxel.** Cada celda del espectrograma tiene su propio ruido, y ese ruido dominaría el error.
  - **Falsas alarmas por desplazamientos.** Si una señal legítima se corre ligeramente en frecuencia o en tiempo, PCA lo vería como algo totalmente distinto.
- El CAE sí está diseñado para trabajar con el espectrograma. El espectrograma solo podría entrar en PCA como variante controlada, dentro del mismo presupuesto.

**5. Qué hace con ellas.**

- Reconstruye cada ventana con $\hat{\mathbf{z}} = \mathbf{W}_k\mathbf{W}_k^\top\mathbf{z}$, donde $\mathbf{W}_k$ contiene las $k$ direcciones principales.
- Calcula la puntuación:
  $$s = \lVert\mathbf{z}-\hat{\mathbf{z}}\rVert_2^2 = \sum_{j>k}(\mathbf{w}_j^\top\mathbf{z})^2$$
- **Interpretación.** La puntuación es la energía que la ventana tiene en las direcciones que lo normal casi no usa. Una ventana normal tiene ahí casi nada; un ataque que rompe el patrón deja energía ahí. En control de procesos esta medida se llama SPE o estadístico $Q$.
- Si $s > \tau$, la ventana es anómala.

**6. Hiperparámetros.**

- **Qué se busca.** El porcentaje de varianza explicada que se quiere conservar, $v$ (6 valores, del 80 % al 99 %). A partir de $v$ se calcula $k$, el número de componentes necesarios para alcanzarlo, y se registra por semilla.
- **Por qué $v$ y no $k$.** Así $k$ se adapta solo a cada pliegue y a cada submuestreo.
- **El compromiso.**
  - Con $v$ muy alto, el subespacio es tan amplio que también reconstruye bien los ataques, y no los detecta.
  - Con $v$ muy bajo, ni siquiera lo normal se reconstruye bien, y aumentan las falsas alarmas.
  - La validación cruzada encuentra el punto medio, siempre sin tocar el test.
- **Caso inválido.** Si $k$ llega a $d$, el error sería siempre cero y la configuración se descarta.
- **Fijos.** El centrado y escalado, y `whiten=False`.

**7. Validación.**

- Sigue el protocolo común: 5 bloques, umbral en validación y las mismas semillas.
- **Por qué necesita semillas aunque sea determinista.** PCA da siempre el mismo resultado con los mismos datos. Pero cada semilla cambia el submuestreo de entrenamiento y el test, así que su variabilidad se mide igual que la de los demás y las comparaciones son justas.

**8. Costo.**

- **Ajuste:** una descomposición en valores singulares (SVD) en CPU, que tarda segundos.
- **Memoria:** solo guarda $\mathbf{W}_k$, la media y la desviación; ocupa kilobytes.
- **Latencia:** de microsegundos a pocos milisegundos por ventana. Es apto para tiempo real.

**Requisitos para ejecutarlo.**

- **No necesita Kaggle, Colab ni GPU.** Corre en cualquier laptop con CPU normal.
- **Software:** Python 3.9 o superior, `numpy` y `scikit-learn`, más `pandas` o `h5py` según el formato del dataset.
- **RAM:** con 8 GB alcanza de sobra. Por ejemplo, 1 millón de ventanas con 64 características ocupa unos 0,5 GB.
- **Tiempo:** las 6 configuraciones × 5 pliegues y las 10 semillas se completan en minutos.
- **Cuello de botella:** probablemente sea extraer las características y leer el dataset, no PCA en sí.

**9. Respuesta al problema.**

- **Qué aporta.** Aprende cómo es lo normal sin necesitar ejemplos de ataques, con un costo mínimo. Muestra cuánto se gana al pasar de una regla de energía a un modelo que entiende la estructura del espectro, sin la complejidad de una red neuronal.
- **Límites.**
  - **Es lineal.** No captura patrones curvos o complejos.
  - **No ve el orden temporal.** Solo ve lo que el vector de características resume de la ventana.
  - **Punto ciego.** Si un ataque solo aumenta la potencia en una banda que ya estaba ocupada, el cambio queda dentro del patrón normal y el error apenas sube.
- **Hipótesis a comprobar.**
  - PCA supera al detector de energía en ataques que cambian la forma del espectro, a SNR ≤ 0 dB.
  - PCA pierde frente al CAE en ataques no lineales o con estructura temporal.

**10. Referencias.**

- **Teoría:**
  - *12 PCA y SOM.pdf*.
  - Bishop (2006), *Pattern Recognition and Machine Learning*, cap. 12.
  - Jolliffe (2002), *Principal Component Analysis*.
  - Jackson y Mudholkar (1979), *Technometrics* 21(3), sobre el error residual como puntuación.
  - Pedregosa et al. (2011), *JMLR* 12, sobre scikit-learn.
- **Criterio de componentes:** varianza explicada acumulada, eligiendo $v$ por su capacidad de detección en validación, no por un valor convencional.
- **Decisiones del informe:** $k = 5$ bloques; $\alpha$ de 1 % y 5 %; 10 semillas (mínimo 5); 20 combinaciones; submuestreo del 90 %; paso de 5 dB; etiqueta de ventana al 50 %.

---

## 4. Verificación

- [x] El test y los ataques no vistos nunca se usan para el umbral ni para los hiperparámetros.
- [x] La regla de equidad está definida para las semillas (10 o 5, igual para todos) y para el presupuesto (20 combinaciones + $T_{max}$).
- [x] La ficha de PCA usa el vector de características tabular y explica cómo se eligen los componentes en validación.
