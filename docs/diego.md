# Modelo generativo, validación estadística y elección del modelo

Autor: Diego. Parte del informe de propuesta sobre detección de anomalías y ataques en el espectro (tema 3). Va en el puesto 6 del orden de lectura (ver `plan.md`, «Cómo se lee el informe completo»).

> **Estado del archivo.** Borrador. La elección del modelo, la ficha y el marco estadístico están redactados. Cada bloque `PENDIENTE` dice qué falta y de qué archivo depende. Lo marcado como **decisión de este informe** lo fija el equipo, no lo publicó otro trabajo. Lo marcado como **propuesta** está por confirmar con el equipo.

**Supuesto de trabajo mientras `docs/ruben.md` no esté cerrado** (tomado de `plan.md`): ventanas de espectrograma obtenidas por STFT, entrenamiento solo con espectro normal, ataques sintéticos o de laboratorio reservados al test, y barrido de SNR de −10 dB a +20 dB.

## Qué deficiencia cubre este archivo

1. La propuesta deja el quinto modelo de su lista (el sexto de este informe, que agrega la réplica de MARSS) como «VAE o autoencoder adversarial» sin elegir uno y sin describirlo. Una comparación no puede incluir un modelo que sigue siendo una opción abierta. Este archivo elige el **VAE** y descarta el autoencoder adversarial (estilo SAIFE) con una razón escrita.
2. La propuesta dice que el ganador no se elige con una sola corrida y nombra Friedman y Nemenyi. No fija el nivel de significación, los intervalos, los bloques de la prueba ni los pesos de la decisión. Este archivo deja escrita la regla **antes** de que exista ningún resultado.

---

# Parte I. Modelo 6: autoencoder variacional (VAE)

## Elección del modelo titular y descarte del autoencoder adversarial

**Titular: VAE** (Kingma y Welling, 2014). **Propuesta**, por confirmar con el equipo.

Razones:

- **Comparación limpia con el CAE.** El VAE usa el mismo codificador y el mismo decodificador que el CAE de `docs/kendry.md`. Solo se cambia el centro de la red: en vez de un vector latente fijo, el codificador entrega una media y una varianza, y a la pérdida se le suma un término KL. Si el VAE y el CAE dan resultados distintos, la diferencia sale de regularizar el latente y no de otra arquitectura.
- **Entrenamiento estable y barato.** Se entrena una sola red con una sola pérdida. El autoencoder adversarial (Makhzani et al., 2016) entrena dos redes que compiten, y eso trae inestabilidad y más hiperparámetros. Con el mismo presupuesto de búsqueda que los demás modelos (`docs/fabian.md`), al AAE le quedarían menos intentos efectivos.

**Qué queda fuera de SAIFE** (Rajendran et al., 2018) por elegir el VAE. SAIFE es un autoencoder adversarial que trabaja sobre la PSD. Unos discriminadores feed-forward con activación ReLU vigilan que el latente siga las distribuciones previas impuestas: una gaussiana para las características continuas y una categórica para la banda. Además, una rama categórica semisupervisada usa unas pocas etiquetas para que ese código categórico tenga significado. La anomalía se decide con un umbral de *n* sigmas sobre una combinación de error de reconstrucción, pérdida de los discriminadores y error de clasificación. Al quedarse con el VAE, este informe deja fuera cinco piezas. La primera son los discriminadores adversariales: el KL cumple su papel de regularizar el latente, con una sola red y una sola pérdida. La segunda es la rama categórica semisupervisada, que necesita etiquetas y por eso choca con la regla de entrenar solo con lo normal y sin etiquetas (`plan.md`, «Reglas para que los seis archivos encajen»). La tercera son las características interpretables del latente que salen de esa rama, como la banda o el ancho de la señal. La cuarta es la localización de la anomalía. La quinta es el umbral de *n* sigmas, que se cambia por el umbral común calibrado a una P_fa fija (`docs/fabian.md`), para que los seis modelos se comparen con la misma regla. La entrada en PSD tampoco se conserva: aquí se usa el mismo espectrograma que el CAE, para no cambiar de representación solo en este modelo. El informe pierde así la capacidad de decir *qué* banda o *qué* tipo de señal es la anomalía. Eso no forma parte de la pregunta del tema 3, que es detectar por ventana sin conocer el ataque.

> PENDIENTE: leer el artículo de SAIFE (arXiv:1807.08316) y comprobar cada pieza del párrafo anterior contra el texto, anotando la sección del artículo de donde sale. Si alguna cabe sin costo extra (por ejemplo, el mapa de error por zonas que Kendry deja como opción del CAE), decir si se conserva.

## Diferencia frente al CAE y frente a MARSS

Para que la comparación no tenga dos modelos que en el fondo son el mismo:

- **Entrada compartida.** El VAE usa exactamente la misma imagen normalizada que el CAE de `docs/kendry.md` y que la réplica de MARSS de `docs/samy.md`. No se cambia de formato solo para este modelo (ficha, punto 4).
- **Término extra frente al CAE.** El CAE minimiza solo el error de reconstrucción. El VAE le suma β · KL(q(z|x) ‖ N(0, I)), el término que regulariza el latente (Kingma y Welling, 2014; Higgins et al., 2017). El peso β entra a la búsqueda de hiperparámetros con tres valores, y el peso λ del KL dentro de la puntuación entra con dos. Los dos cuentan dentro del mismo presupuesto de combinaciones que el CAE y MARSS (ficha, punto 6). Con λ = 0 y β → 0 el VAE se acerca al CAE. Por eso la comparación VAE frente a CAE mide justamente lo que aporta regularizar el latente.
- **Separación frente a MARSS.** Los dos aprenden un resumen interno de lo normal, pero de forma distinta. El VAE **reconstruye la entrada y regulariza su latente**, y puntúa con esas dos cosas. MARSS **no reconstruye la imagen**: entrena su CNN con la pérdida Soft-HGR de la tesis y delega la decisión a un detector de una clase en una segunda etapa (Garlick, 2024; `docs/samy.md`). En la comparación entran como dos modelos distintos.

## 1. Por qué sirve para este problema y qué se espera que permita

**Por qué sirve.** Reconstruir bien no alcanza. Una interferencia débil, parecida al ruido, puede quedar casi igual de bien reconstruida que el espectro normal, porque el decodificador también sabe rehacer el ruido. El VAE además obliga a que el resumen interno de lo normal se parezca a una distribución conocida (una gaussiana estándar). Una ventana con interferencia puede reconstruirse bien y aun así caer en una zona poco probable de ese resumen. Ningún otro modelo de la lista da esa segunda señal: el CAE solo mide la reconstrucción y MARSS puntúa con un detector de una clase puesto encima.

**Qué se espera que permita** (hipótesis para el experimento, no un resultado):

- Una puntuación por ventana que junte «qué tan mal reconstruye» y «qué tan raro es el resumen», entrenada solo con espectro normal.
- Comprobar si esa puntuación sostiene la detección a SNR ≤ 0 dB, también en los ataques que `docs/daniela.md` reserva como no vistos.
- **Dónde se espera que sirva:** ataques que cambian la forma del espectrograma aunque suban poco la potencia (barrido, pulsado, banda parcial).
- **Dónde no se espera que sirva:** nombrar el tipo de ataque, e igualar la latencia de PCA o de Isolation Forest.

**Entrenamiento solo con lo normal.** El VAE se ajusta únicamente con ventanas normales. La etiqueta de ataque se usa solo para medir en el test.

> PENDIENTE: ajustar esta frase a la redacción final de la sección «Por qué importa el aprendizaje no supervisado aquí» de `docs/daniela.md`, y entregarle a Daniela la fila de este modelo para su tabla.

## 2. Cómo funciona, en sencillo

**Analogía.** Hay que dibujar de memoria muchas fotos del mismo paisaje, pero antes de cada dibujo se escriben unas pocas notas con una regla: las notas tienen que parecerse a las de un cuaderno «típico». Con fotos normales, las notas salen típicas y el dibujo sale bien. Con una foto que tiene algo extraño, o el dibujo sale mal, o las notas salen raras para poder describirla. Cualquiera de las dos cosas delata la foto.

**Mecanismo real** (Kingma y Welling, 2014).

1. **Codificador.** Recibe la ventana x y entrega, por cada una de las d dimensiones del latente, una media μ_j(x) y un logaritmo de varianza log σ_j²(x). Así, el resumen de una ventana no es un punto: es una pequeña nube gaussiana q(z|x) = N(μ(x), diag σ²(x)).
2. **Muestreo con reparametrización.** Durante el entrenamiento se toma z = μ(x) + σ(x) ⊙ ε, con ε ~ N(0, I). Escrito así, el azar queda en ε y el gradiente puede pasar por μ y σ. Por eso la red se entrena con descenso de gradiente común. Es el «truco de reparametrización» (Kingma y Welling, 2014, sección 2.4).
3. **Decodificador.** Reconstruye x̂ a partir de z.
4. **Pérdida por ventana.** L(x) = ‖x − x̂‖² + β · KL(q(z|x) ‖ N(0, I)). El primer término pide reconstruir bien. El segundo mide cuánto se aparta la nube de esa ventana de la gaussiana estándar, que hace de «catálogo de notas típicas». Con prior gaussiano tiene forma cerrada (Kingma y Welling, 2014, apéndice B):

   KL = ½ · Σ_j ( μ_j² + σ_j² − log σ_j² − 1 ).

   Vale 0 solo si μ_j = 0 y σ_j = 1 en todas las dimensiones, y crece cuando la media se aleja del origen o cuando la varianza se encoge o se infla.
5. **Peso β.** β = 1 es el VAE original. Con β ≠ 1 se tiene la variante β-VAE (Higgins et al., 2017): un β mayor aprieta más el latente contra la gaussiana a costa de reconstruir peor, y un β menor hace lo contrario. Aquí β es un hiperparámetro (punto 6).
6. **Error cuadrático como reconstrucción.** Usar ‖x − x̂‖² equivale a suponer un decodificador gaussiano de varianza fija. Es la misma pérdida de reconstrucción que el CAE, y por eso la diferencia entre los dos modelos queda solo en el término KL. Esta es una **decisión de este informe**.

## 3. Qué hay que hacer con él en este proyecto

1. **Ajuste.** Se entrena con las ventanas normales del entrenamiento de Rubén, con la arquitectura del CAE de Kendry y el centro cambiado por (μ, log σ²).
2. **Qué se guarda.** Los pesos de la red y, de la validación normal, la media y la desviación de cada componente de la puntuación (necesarias para combinarlos, ver punto 5). También se guarda el umbral τ.
3. **Qué se calcula en una ventana nueva.** Una pasada por la red. Salen el error de reconstrucción y el término KL de esa ventana, y con ellos la puntuación s(x).
4. **Calibración del umbral.** τ se fija en la validación normal como el cuantil de s(x) que deja una P_fa del 1 % (τ₁) y, para el informe repetido, del 5 % (τ₅), con el protocolo de `docs/fabian.md`. No se mira ninguna ventana de ataque.
5. **Qué decisión sale.** Anomalía si s(x) > τ.
6. **Evaluación.** Con pesos, estadísticos y τ congelados, una sola pasada por el test por semilla. Se reportan las métricas de la Parte II, punto 3.

## 4. Entradas

- **Forma:** imagen de 1 canal, el espectrograma normalizado de `docs/kendry.md`. Propuesta de partida: 64×64.
- **Unidades:** potencia en dB, normalizada con estadísticos calculados solo con el entrenamiento normal.
- **Origen:** salida «Imagen» del pipeline de Kendry (el paso 5 de «Del registro a la ventana»).
- **Restricción:** la misma entrada que el CAE y que la réplica de MARSS. No se cambia de representación para este modelo.

**Ejemplo (ilustrativo, a reemplazar por figuras reales).**

- *Ventana normal:* piso de ruido casi uniforme en el tiempo, con las bandas que el escenario ocupa de forma habitual. El VAE la reconstruye bien y su μ(x) queda cerca del origen del latente, así que R y K salen bajos.
- *Ventana con ataque débil:* el mismo fondo más, por ejemplo, un tono de barrido a SNR −5 dB, apenas visible sobre el piso. Parte del barrido puede quedar «absorbida» como ruido en x̂, y R sube poco. Pero el codificador tiene que mover μ(x) fuera de la zona habitual para describir la forma inclinada, y K sube. La hipótesis del punto 1 es que esa segunda señal aparece aunque la primera no alcance.

> PENDIENTE (depende de Kendry y de Rubén):
> - Tamaño definitivo, normalización y si se usa supresión de fondo.
> - Cambiar el ejemplo ilustrativo por una ventana normal y una con ataque débil tomadas de las figuras de `docs/ruben.md`, con el ataque tomado del catálogo de `docs/daniela.md`.

## 5. Qué hace el modelo con esas entradas

- **Qué aprende de lo normal.** Un decodificador que rehace bien los espectrogramas normales, y un latente donde las ventanas normales quedan cerca de una gaussiana estándar.
- **Componentes de la puntuación:**
  - R(x) = error cuadrático medio entre x y la reconstrucción desde μ(x). Se usa la reconstrucción determinista, sin muestrear, para que la latencia sea de una sola pasada.
  - K(x) = KL(q(z|x) ‖ N(0, I)) de esa ventana.
- **Puntuación combinada (propuesta).** s(x) = ẑ_R(x) + λ · ẑ_K(x), donde ẑ es el valor estandarizado con la media y la desviación de cada componente medidas sobre la validación normal. Sin estandarizar, el término de mayor escala domina la suma.
- **Variante por considerar.** La «probabilidad de reconstrucción» de An y Cho (2015) promedia L muestras de z. Cuesta L pasadas por ventana.
  > PENDIENTE: decidir si esa variante entra o se deja como trabajo futuro, según el presupuesto de latencia.
- **Decisión.** s(x) se compara con τ, fijado en la validación normal para la tasa de falsas alarmas común (1 %, y 5 % en el informe repetido; `docs/fabian.md`). Mayor s significa más anómalo, igual que en los demás modelos.

## 6. Hiperparámetros a comparar

| Hiperparámetro | Valor de partida | Rango a probar | ¿Se elige en validación? |
| --- | --- | --- | --- |
| Tamaño del latente | igual que el CAE | el mismo rango que el CAE | Sí |
| β (peso del KL en la pérdida) | 1 | {0,5; 1; 4} | Sí |
| λ (peso del KL en la puntuación) | 1 | {0; 1} (0 = solo reconstrucción) | Sí |
| Tasa de aprendizaje | igual que el CAE | el mismo rango que el CAE | Sí |
| Épocas | máximo fijo | parada temprana con la pérdida en la validación normal | Fijo (la parada no mira ataques) |
| Arquitectura del codificador y del decodificador | la del CAE | — | Fijo |

**Regla de presupuesto.** El número de combinaciones no puede pasar del que tienen el CAE y la réplica de MARSS. Si la tabla de arriba lo supera, se fija primero β y después se busca el resto.

> PENDIENTE: cerrar los rangos con `docs/kendry.md` y el presupuesto con `docs/fabian.md`.

## 7. Cómo se valida

Se aplica el protocolo de `docs/fabian.md` sin cambios:

- Validación cruzada en k = 5 bloques sobre el entrenamiento normal para elegir hiperparámetros.
- Umbral al 1 % de falsas alarmas, con el informe repetido al 5 %.
- Entre 5 y 10 semillas independientes, las mismas para todos los modelos. El número exacto lo fija `docs/fabian.md`.
- Una sola pasada por el test por semilla. No se elige nada (hiperparámetros, β, λ, τ ni época) mirando el test.

**Qué saldría mal con una sola corrida.**

- En los VAE, la inicialización y el muestreo de z durante el entrenamiento hacen variar el resultado entre semillas.
- Con una sola corrida no se sabe si una ventaja frente al CAE es real o es la varianza de esa semilla.
- La comparación VAE frente a CAE es justamente la pregunta que este modelo agrega (ver Parte II, punto 2).

## 8. Costo

- **Parámetros.** Los del CAE más las dos cabezas del latente (μ y log σ²), que agregan unos 2 × (tamaño del aplanado × tamaño del latente) pesos.
  > PENDIENTE: poner la cifra cuando Kendry fije la arquitectura.
- **Latencia.** Una pasada por la red, la misma que el CAE, si la puntuación usa μ sin muestrear. La variante de An y Cho la multiplica por L.
- **Memoria y tiempo de ajuste.** Se miden por corrida, con el registro que define `docs/fabian.md`. El ajuste debería costar lo mismo que el del CAE, porque la red es casi igual, multiplicado por el número de semillas y de combinaciones del presupuesto.
- **Hipótesis que se comprueba.** El VAE pierde en latencia frente a los modelos tabulares (detector de energía, PCA e Isolation Forest), porque una pasada por una red convolucional cuesta más que un producto por una matriz pequeña o un recorrido de árboles. Se comprueba con la latencia mediana por ventana medida en la misma máquina para los seis modelos (Parte II, punto 3). Si la diferencia no aparece, el informe lo dice.
- **¿Cabe en una decisión por ventana?** Sí, si la latencia de una pasada queda por debajo de la duración de la ventana que fija `docs/kendry.md`. Se reporta el cociente latencia / duración de ventana.

## 9. Cómo responde al problema original

Con la entrada y la puntuación ya concretas: el VAE se entrena solo con espectrogramas normales, sin ninguna etiqueta de ataque. Por cada ventana da una puntuación s(x), que junta el error de reconstrucción R(x) y la rareza latente K(x), y la compara con un umbral fijado a P_fa del 1 % (y del 5 %). Eso responde a las tres exigencias del tema 3: decisión por ventana, sin conocer el ataque de antemano y con una señal adicional para cuando el SNR baja.

- **Fortaleza.** Si la hipótesis se cumple, una interferencia débil que el decodificador alcanza a reconstruir como si fuera ruido todavía se delata por K(x), porque cae fuera de la gaussiana que describe lo normal. Esa segunda señal no la da el CAE.
- **Límite.** Cuesta más latencia que los modelos tabulares, no dice qué tipo de ataque es, y puede que no supere a la réplica de MARSS. Si empata o pierde contra MARSS (o contra el CAE), el informe lo reporta así, con la regla de la Parte II, punto 4, sin cambiar la métrica ni los pesos.

## 10. Referencias de lo definido y de lo obtenido

**Origen de cada definición de esta ficha.**

| Definición | Origen |
| --- | --- |
| VAE, reparametrización y KL en forma cerrada | Kingma y Welling (2014) |
| Peso β sobre el KL | Higgins et al. (2017) |
| Probabilidad de reconstrucción (variante descartada o futura) | An y Cho (2015) |
| Lo que se deja fuera de SAIFE | Rajendran et al. (2018) |
| Diferencia frente a MARSS (Soft-HGR, detector de una clase) | Garlick (2024); `docs/samy.md` |
| Entrada (espectrograma normalizado) | `docs/kendry.md`, «Del registro a la ventana» |
| Particiones y ventanas normales de entrenamiento | `docs/ruben.md` |
| Umbral a P_fa 1 % y 5 %, k = 5, semillas, presupuesto | `docs/fabian.md` |
| Puntuación s(x) = ẑ_R + λ · ẑ_K, uso de μ sin muestrear, rangos de β y λ | **Decisión de este informe** (punto 5 y punto 6) |

**Resultados.** Todavía no hay corridas. Cuando existan, cada cifra de este modelo apunta a la corrida: modelo, semilla, partición y métrica, tal como las define `docs/fabian.md`. Este archivo no cita ninguna cifra publicada de SAIFE ni de MARSS. Si se agrega alguna, llevará la cita en la misma frase.

**Fila para la tabla de no supervisado de `docs/daniela.md`.** Usa solo la puntuación y las condiciones del VAE, nada del autoencoder adversarial descartado:

| Modelo | Qué aprende de lo normal | Qué se espera que permita (hipótesis) | Qué no se espera que permita |
| --- | --- | --- | --- |
| 6. VAE | A reconstruir espectrogramas normales y a codificarlos en un latente cercano a N(0, I) | Puntuación por ventana que junta reconstrucción y rareza latente; sostener la detección a SNR ≤ 0 dB, también en ataques no vistos | Nombrar el tipo de ataque; igualar la latencia de PCA o Isolation Forest |

---

# Parte II. Cómo se valida y cómo se elige el modelo

Este plan de análisis se aplica a las repeticiones que produce el protocolo de `docs/fabian.md`. Se escribe antes de tener resultados y no se cambia después de ver el test.

## 1. Dentro de cada modelo

- **Qué se reporta.** Para cada modelo, métrica, SNR y tipo de ataque: media, desviación estándar e intervalo de confianza al 95 % sobre las semillas.
- **Cómo se calcula el intervalo (propuesta).** Bootstrap percentil con 10 000 remuestreos (Efron y Tibshirani, 1993). Con 5 a 10 semillas no se puede suponer normalidad.
- **Semillas que discrepan.** Si una semilla se aparta mucho del resto, se muestra en el informe (por ejemplo con un boxplot por modelo). No se descarta.
- **Qué no se hace.** Publicar la semilla que salió mejor.

## 2. Entre modelos

- **Prueba global.** Test de Friedman (Friedman, 1937) sobre los rangos de los seis modelos, con la métrica principal (punto 3). Nivel de significación α = 0,05, fijado ahora como **decisión de este informe**.
- **Post-hoc.** Si Friedman rechaza, se aplica Nemenyi (Nemenyi, 1963) con el diagrama de diferencias críticas (Demšar, 2006). Dos modelos difieren si sus rangos medios se separan más que

  CD = q_α · √( k(k+1) / (6N) ),

  con k = 6 modelos, N = número de bloques y q_0,05 = 2,850 para k = 6 (tabla de Demšar, 2006).

- **Qué es un bloque (propuesta, hay que fijarla).** Demšar (2006) usa un conjunto de datos como bloque. Aquí hay un solo conjunto, así que se propone usar como bloque **cada condición de SNR bajo × tipo de ataque**, con la métrica promediada sobre las semillas. Las semillas no sirven como bloques: comparten datos y no son observaciones independientes.
  - **Ejemplo** (si el barrido de Fabián y el catálogo de Daniela quedan así): SNR ∈ {−10, −5, 0} dB × 6 ataques da N = 18 bloques, y entonces CD ≈ 2,850 · √(42/108) ≈ 1,78 rangos.
  > PENDIENTE: recalcular con el barrido y el catálogo definitivos.
- **Comparación por pares que este modelo agrega.** VAE frente a CAE, y VAE frente a MARSS, con Wilcoxon de rangos con signo pareado por bloque (Demšar, 2006, lo recomienda para comparar dos métodos). Como son varias pruebas, se corrige con Holm (Holm, 1979).

## 3. Métrica principal y métricas de apoyo

| Métrica | Papel | Definición en este informe |
| --- | --- | --- |
| P_d a SNR bajo con P_fa = 1 % | **Principal** (entra a Friedman y a la tabla ponderada) | P_d media sobre SNR ≤ 0 dB y todos los tipos de ataque, con el umbral fijado en la validación normal |
| P_d a SNR bajo con P_fa = 5 % | Principal, informe repetido | La misma definición con el umbral del 5 %. Se repiten Friedman y Nemenyi. Si la conclusión cambia respecto del 1 %, el informe lo dice; la decisión sigue tomándose al 1 % |
| Curva P_d vs SNR (P_fa = 1 % y 5 %) | Gráfica principal | Una curva por modelo, con la banda del intervalo de confianza; una figura por tipo de ataque y por P_fa |
| AUC-ROC y AUC-PR | Apoyo | Calidad de la puntuación sin depender del umbral. AUC-PR por el desbalance (Davis y Goadrich, 2006) |
| P_fa medida en el test | Apoyo y criterio | Comprueba que el umbral del 1 % se cumple fuera de la validación |
| Latencia por ventana, memoria, tiempo de ajuste, n.º de parámetros | Apoyo y criterio | Se miden en la misma máquina para todos los modelos |
| Caída a ataques no vistos | Criterio de generalización | P_d a SNR bajo en ataques no vistos dividido entre P_d a SNR bajo en ataques de diseño |

> PENDIENTE: alinear los nombres y las definiciones exactas con las métricas que define `docs/fabian.md`.

## 4. Regla de decisión, escrita antes de los resultados

**Tabla ponderada.** Los pesos son **decisión de este informe** y vienen del documento de apoyo:

| Criterio | Peso | Métrica | Sentido |
| --- | --- | --- | --- |
| Detección a bajo SNR | 50 % | Métrica principal | Mayor es mejor |
| Falsas alarmas | 20 % | P_fa medida en el test | Menor es mejor |
| Latencia | 20 % | Mediana de ms por ventana, en escala log10 | Menor es mejor |
| Generalización | 10 % | Cociente no vistos / diseño | Mayor es mejor |

**Normalización.**

- Cada criterio se lleva a [0, 1] con min-max entre los seis modelos.
- Los criterios donde «menor es mejor» se invierten (1 − valor normalizado).
- La latencia se pasa a log10 porque los modelos difieren en órdenes de magnitud. Si no, el detector de energía comprimiría a todos los demás cerca de 0.
- Total = suma ponderada.

**Ranking promedio.** Para cada condición (SNR × ataque) se ordenan los modelos por la métrica principal y se promedia el rango. Sirve para ver si el ganador de la tabla ponderada pierde en un escenario concreto. Si pierde, el informe lo dice.

**Sensibilidad.** Se recalcula el total moviendo cada peso ±10 puntos. Solo se informa si el ganador cambia. No sirve para elegir otros pesos.

**Regla final.**

1. Gana el modelo con mayor total, **solo si** en la métrica principal Nemenyi lo separa del segundo (o Wilcoxon con Holm, si se comparan esos dos).
2. Si la prueba no los separa, o los intervalos se solapan, el informe reporta **empate** y recomienda el más barato en latencia y memoria.

## 5. Qué queda fuera de la decisión

- Elegir el modelo por su mejor corrida o su mejor semilla.
- Cambiar pesos, umbral, α o bloques después de ver el test.
- Declarar ganador cuando la prueba no separa a los modelos.
- Usar ataques no vistos para elegir hiperparámetros, umbral o pesos.

## 6. Riesgos y la comprobación que hace el experimento

| Riesgo (del documento de apoyo) | Comprobación concreta |
| --- | --- |
| Sesgo de simular todos los ataques: con todo sintético, los modelos parecen demasiado buenos | Si el respaldo de `docs/ruben.md` trae capturas reales (Electrosense o SDR propio), se evalúan los seis modelos también sobre ellas y la métrica principal se reporta por separado en reales y en sintéticas. Si no hay capturas reales, el informe lo declara como límite de validez externa y no generaliza las cifras más allá del simulador |
| Fuga de una ventana de ataque, o de ventanas vecinas solapadas, hacia el entrenamiento | Auditoría temporal de los cortes de `docs/ruben.md` antes de la primera corrida: (a) comprobar por código que ningún identificador de ventana del test aparece en el entrenamiento ni en la validación; (b) comprobar que los intervalos de tiempo [inicio, fin] de las ventanas de particiones distintas no se tocan, dejando entre particiones un margen de al menos una ventana completa; (c) comprobar que el entrenamiento y la validación no contienen ninguna ventana con ataque. Si alguna falla, se corrigen los cortes y no se corre nada |
| Umbral distinto entre modelos | Para cada modelo, semilla y objetivo (1 % y 5 %), se calcula la P_fa medida sobre las ventanas normales del test con su intervalo binomial exacto de Clopper–Pearson al 95 % (Clopper y Pearson, 1934). Si el objetivo queda fuera de ese intervalo, el modelo se marca en la tabla final como «umbral no cumplido», y su P_d se lee con esa advertencia |
| Deriva de lo normal entre días o sesiones | Se parten las ventanas normales de validación y de test en bloques temporales consecutivos (por día o sesión si el dataset los tiene, o si no por tramos de igual duración), y se grafica la P_fa de cada modelo por bloque con su intervalo de Clopper–Pearson. Si la P_fa sube de forma sistemática en los bloques más alejados del entrenamiento, se informa como deriva. Si el dataset tiene varios días, además se mide la P_fa en un día que no se usó para entrenar |

> PENDIENTE (Rubén): confirmar si hay capturas reales, cuántos días o sesiones hay, y la duración de la ventana para fijar el margen entre particiones.

---

## Decisiones de este informe que fija este archivo

| Decisión | Valor | Por qué |
| --- | --- | --- |
| Modelo generativo titular | VAE | Comparación limpia con el CAE y entrenamiento estable (Parte I) |
| Nivel de significación | α = 0,05 | Valor convencional, fijado antes de correr |
| Bloques de Friedman | Condición SNR bajo × ataque | Un solo dataset; las semillas no son independientes (Parte II, punto 2) |
| Intervalos | Bootstrap percentil al 95 % | Pocas semillas, sin suponer normalidad |
| Pesos de la tabla | 50 / 20 / 20 / 10 | Tomados del documento de apoyo y marcados como decisión |
| Normalización | Min-max; latencia en log10 | Parte II, punto 4 |
| Regla de empate | Si la prueba no separa al primero del segundo, o sus intervalos se solapan: empate, se recomienda el de menor costo | Parte II, punto 4 |
| P_fa de decisión | 1 %, con informe repetido al 5 % | Alineado con `docs/fabian.md` |
| Comprobación del umbral | Intervalo de Clopper–Pearson al 95 % sobre la P_fa del test | Parte II, punto 6 |
| Puntuación del VAE | s(x) = ẑ_R + λ · ẑ_K, con μ sin muestrear | Parte I, punto 5 |

## Lista de verificación antes de entregar

| Comprobación | Estado |
| --- | --- |
| Se eligió un único modelo generativo (VAE) y el autoencoder adversarial quedó descartado con justificación escrita | Hecho (Parte I, «Elección del modelo titular»). Falta verificar el párrafo de SAIFE contra el artículo |
| La diferencia frente al CAE y frente a MARSS está explícita | Hecho (Parte I, «Diferencia frente al CAE y frente a MARSS») |
| α = 0,05, pesos 50 / 20 / 20 / 10 y regla de empate fijados antes de existir resultados | Hecho (Parte II, puntos 2 y 4; tabla de decisiones) |
| Cada riesgo metodológico tiene una comprobación concreta en el protocolo | Hecho (Parte II, punto 6). Depende de datos que confirma Rubén |
| Entrada definitiva, ejemplo real y cifra de parámetros | Pendiente de `docs/kendry.md` y `docs/ruben.md` |
| Protocolo exacto (semillas, presupuesto, nombres de métricas) citado | Pendiente de `docs/fabian.md` |

## Referencias

> PENDIENTE: verificar cada entrada contra la fuente original antes de cerrar el archivo, y borrar las que al final no se citen en el texto.

- An, J. y Cho, S. (2015). *Variational Autoencoder based Anomaly Detection using Reconstruction Probability*. Special Lecture on IE, 2(1), SNU Data Mining Center.
- Clopper, C. J. y Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika*, 26(4), 404–413. https://doi.org/10.1093/biomet/26.4.404
- Davis, J. y Goadrich, M. (2006). The relationship between Precision-Recall and ROC curves. *Proceedings of the 23rd International Conference on Machine Learning (ICML)*, 233–240. https://doi.org/10.1145/1143844.1143874
- Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research*, 7, 1–30. https://jmlr.org/papers/v7/demsar06a.html
- Efron, B. y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
- Friedman, M. (1937). The use of ranks to avoid the assumption of normality implicit in the analysis of variance. *Journal of the American Statistical Association*, 32(200), 675–701. https://doi.org/10.1080/01621459.1937.10503522
- Garlick, E. (2024). *An unsupervised machine learning approach to real-time spectrum sensing*. Tesis de maestría, University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
- Higgins, I. et al. (2017). β-VAE: Learning basic visual concepts with a constrained variational framework. *International Conference on Learning Representations (ICLR)*.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
- Kingma, D. P. y Welling, M. (2014). Auto-encoding variational Bayes. *International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1312.6114
- Makhzani, A., Shlens, J., Jaitly, N., Goodfellow, I. y Frey, B. (2016). Adversarial autoencoders. *ICLR Workshop*. https://arxiv.org/abs/1511.05644
- Nemenyi, P. B. (1963). *Distribution-free multiple comparisons*. Tesis doctoral, Princeton University.
- Rajendran, S., Meert, W., Lenders, V. y Pollin, S. (2018). Unsupervised wireless spectrum anomaly detection with interpretable features. https://arxiv.org/abs/1807.08316
