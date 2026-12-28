# Modelo 6: autoencoder variacional (VAE), validación estadística y elección del modelo

Autor: Diego. Parte del informe de propuesta sobre detección de anomalías y ataques en el espectro (tema 3). Va en el puesto 6 del orden de lectura (ver `plan.md`, «Cómo se lee el informe completo»).

Lo marcado como **decisión de este informe** lo fija el equipo. Lo que sale de un artículo lleva la cita en esa frase.

**Banco de trabajo, ya cerrado en `docs/ruben.md`:** simulación del canal Wi-Fi cubano, canal 6 a 2437 MHz, 20 MHz, 20 millones de muestras por segundo, ventanas de 65 536 muestras (3,2768 ms) sin solape. \(H_0\) es tráfico legal más ruido, o silencio. Cada semilla tiene 6 000 ventanas de entrenamiento solo normal, 2 000 de validación solo normal, 6 000 de prueba (3 060 normales y 2 940 con ataque) y 300 de `dev_ataques`. Hay 11 semillas: la 0 elige hiperparámetros y las 1 a 10 dan el resultado. El barrido de interferencia va de −10 dB a +20 dB y, en ese banco, se etiqueta como INR (`docs/ruben.md`, sección 6). WIRID queda como prueba de realismo, con reentrenamiento propio. La receta cerrada es el generador `1.2`. El banco que está en disco sigue siendo el `1.1`.

## Qué deficiencia cubre este archivo

1. La propuesta deja el quinto modelo de su lista (el sexto de este informe, que agrega la réplica de MARSS) como «VAE o autoencoder adversarial» sin elegir uno y sin describirlo. Una comparación no puede incluir un modelo que sigue siendo una opción abierta. Este archivo cierra el **modelo 6 como VAE** y descarta el autoencoder adversarial (estilo SAIFE) con una razón escrita, comprobada contra el artículo.
2. La propuesta dice que el ganador no se elige con una sola corrida y nombra Friedman y Nemenyi. No fija el nivel de significación, los intervalos, los bloques de la prueba ni los pesos de la decisión. Este archivo deja escrita la regla **antes** de que exista ningún resultado.

---

# Parte I. Modelo 6: autoencoder variacional (VAE)

## Elección del modelo 6 y descarte del autoencoder adversarial

**Modelo 6: VAE** (Kingma y Welling, 2014). **Decisión de este informe**, ya cerrada en `plan.md`.

Razones:

- **Comparación limpia con el CAE.** El VAE usa el mismo codificador y el mismo decodificador que el CAE de `docs/daniela.md`, incluida la salida lineal. Solo cambia el centro de la red: el mapa \(C \times 8 \times 8\) pasa a una media y una varianza de esa misma forma, y a la pérdida se le suma un término KL. Si el VAE y el CAE dan resultados distintos, la diferencia sale de regularizar el latente. Regularizar el latente, aquí, es obligar a que el resumen de lo normal se parezca a una gaussiana estándar (Kingma y Welling, 2014, sección 2.3 y apéndice B). Esa regla de comparación se cumple solo si el resto de la red, la entrada y la búsqueda de \(C\) y de la tasa de aprendizaje quedan iguales.
- **Entrenamiento estable y barato.** Se entrena una sola red con una sola pérdida. El autoencoder adversarial (Makhzani et al., 2016) entrena dos redes que compiten, y eso trae inestabilidad y más hiperparámetros. Con el mismo presupuesto de búsqueda que los demás modelos (`docs/fabian.md`), al AAE le quedarían menos intentos efectivos. SAIFE, además, prefiere el AAE al VAE (Rajendran et al., 2018, sección III.B). Este informe elige el VAE por la comparación limpia con el CAE, no porque el artículo de SAIFE lo recomiende.

**Qué queda fuera de SAIFE** (Rajendran et al., 2018) por elegir el VAE. El párrafo siguiente se comprobó contra el texto de arXiv:1807.08316.

SAIFE es un autoencoder adversarial sobre PSD (resumen y sección III.C). El codificador es un LSTM de 512 celdas y el decodificador una CNN. Dos discriminadores feed-forward de 256 celdas, con activación ReLU, imponen una gaussiana de media cero y varianza uno al latente continuo y una categórica a la banda: \(p(\mathbf{z})=\mathcal{N}(\mathbf{z}\mid 0,\mathbf{I})\) y \(p(\mathbf{y})=\mathrm{Cat}(\mathbf{y})\), con tantas categorías como bandas (sección III.C). El entrenamiento tiene tres fases: reconstrucción, regularización adversarial y fase semisupervisada (sección III.E). Con el 20 % de muestras etiquetadas, esa última fase aprende clase, posición y ancho de banda (resumen y sección III.E).

La anomalía se declara si se cumple al menos una de estas cuatro condiciones (sección IV.A, ecuación (4)): el error de reconstrucción supera \(\mu_R + n\sigma_R\); la pérdida del discriminador continuo se sale de \(\mu \pm n\sigma\); la del discriminador categórico se sale de \(\mu \pm n\sigma\); o la clase predicha no coincide con la banda de entrada. El artículo elige \(n\) de forma empírica según la detección y las falsas alarmas esperadas. En la prueba larga de Electrosense usa \(n=3\) (sección IV.D). El mapa \(\lvert\hat{\mathbf{x}}-\mathbf{x}\rvert\) localiza la zona anómala (sección IV.C). El propio artículo avisa que, si cambia la clase estimada, ese mapa puede señalar la región equivocada.

Al quedarse con el VAE, este informe deja fuera: los discriminadores adversariales; la rama semisupervisada, que necesita etiquetas y choca con la regla de entrenar solo con lo normal (`docs/kendry.md`, sección 2); las características interpretables de esa rama (clase, posición y ancho); el uso de la clase de banda en la decisión; el umbral de \(n\) sigmas, que se cambia por el umbral común calibrado a una \(P_{fa}\) fija (`docs/fabian.md`); y la entrada en PSD. La entrada es el mismo espectrograma \(64 \times 64\) del CAE. El KL cumple el papel de regularizar el latente, con una sola red y una sola pérdida (Kingma y Welling, 2014).

El mapa de error se conserva como lectura auxiliar por ventana, igual que en el CAE (`docs/daniela.md`, sección 4.5). La decisión sigue siendo por ventana. El informe deja de decir qué banda o qué tipo de señal es la anomalía. Esa pregunta no es la del tema 3.

## Diferencia frente al CAE y frente a MARSS

Para que la comparación no tenga dos modelos que en el fondo son el mismo:

- **Entrada compartida.** El VAE usa exactamente la misma imagen normalizada que el CAE de `docs/daniela.md` y que la réplica de MARSS de `docs/samy.md`. No se cambia de formato solo para este modelo.
- **Término extra frente al CAE.** El CAE minimiza solo el error de reconstrucción. El VAE le suma \(\beta \cdot \mathrm{KL}(q(z\mid x) \parallel N(0, I))\), el término que regulariza el latente (Kingma y Welling, 2014; Higgins et al., 2017). En la semilla 0, el CAE elige \(C\) y la tasa de aprendizaje. El VAE congela esos dos valores y busca solo \(\beta\) y \(\lambda\). Con \(\lambda = 0\) y \(\beta \to 0\) el VAE se acerca al CAE. Por eso la comparación VAE frente a CAE mide lo que aporta regularizar el latente.
- **Separación frente a MARSS.** Los dos aprenden un resumen interno de lo normal, pero de forma distinta. El VAE **reconstruye la entrada y regulariza su latente**, y puntúa con esas dos cosas. MARSS **no reconstruye la imagen**: entrena su CNN con la pérdida Soft-HGR de la tesis y delega la decisión a un detector de una clase en una segunda etapa (Garlick, 2024; `docs/samy.md`). En la comparación entran como dos modelos distintos.

## 1. Por qué sirve para este problema y qué se espera que permita

**Por qué sirve.** Reconstruir bien no alcanza. Una interferencia débil, parecida al ruido, puede quedar casi igual de bien reconstruida que el espectro normal, porque el decodificador también sabe rehacer el ruido. El VAE además obliga a que el resumen interno de lo normal se parezca a una distribución conocida (una gaussiana estándar). Una ventana con interferencia puede reconstruirse bien y aun así caer en una zona poco probable de ese resumen. Ningún otro modelo de la lista da esa segunda señal: el CAE solo mide la reconstrucción y MARSS puntúa con un detector de una clase puesto encima.

**Qué se espera que permita** (hipótesis para el experimento, no un resultado):

- Una puntuación por ventana que junte «qué tan mal reconstruye» y «qué tan raro es el resumen», entrenada solo con espectro normal.
- Comprobar si esa puntuación sostiene la detección a INR \(\le 0\) dB, también en los ataques que `docs/kendry.md` reserva como no vistos: barrido, banda parcial, pulso y señal débil de aspecto ruidoso.
- **Dónde se espera que sirva:** ataques que cambian la forma del espectrograma aunque suban poco la potencia (barrido, pulsado, banda parcial). Esas tres familias son no vistas.
- **Dónde no se espera que sirva:** nombrar el tipo de ataque, e igualar la latencia de PCA o de Isolation Forest.

**Entrenamiento solo con lo normal.** El VAE se ajusta únicamente con ventanas normales. Ninguna interferencia entra a ese ajuste. Los ataques de desarrollo, tono y banda ancha, solo se miran en la semilla 0 para elegir \(\beta\) y \(\lambda\). El umbral sale de la validación normal. Esa frase coincide con `docs/kendry.md`, sección 2.

## 2. Cómo funciona, en sencillo

**Analogía.** Hay que dibujar de memoria muchas fotos del mismo paisaje, pero antes de cada dibujo se escriben unas pocas notas con una regla: las notas tienen que parecerse a las de un cuaderno «típico». Con fotos normales, las notas salen típicas y el dibujo sale bien. Con una foto que tiene algo extraño, o el dibujo sale mal, o las notas salen raras para poder describirla. Cualquiera de las dos cosas delata la foto.

**Mecanismo real** (Kingma y Welling, 2014).

1. **Codificador.** Recibe el espectrograma y entrega, en cada celda del mapa latente, una media \(\mu_j(x)\) y un logaritmo de varianza \(\log\sigma_j^2(x)\). El resumen de una ventana no es un punto: es una nube gaussiana \(q(z\mid x)=N(\mu(x),\mathrm{diag}\,\sigma^2(x))\).
2. **Muestreo con reparametrización.** Durante el entrenamiento se toma \(z=\mu(x)+\sigma(x)\odot\varepsilon\), con \(\varepsilon\sim N(0,I)\). Escrito así, el azar queda en \(\varepsilon\) y el gradiente puede pasar por \(\mu\) y \(\sigma\). Es el truco de reparametrización (Kingma y Welling, 2014, sección 2.4).
3. **Decodificador.** Reconstruye \(\hat x\) a partir de \(z\). La última capa es lineal, igual que en el CAE, porque la entrada z-score puede ser negativa (`docs/daniela.md`, sección 4.3).
4. **Pérdida por ventana.** \(L(x)=\lVert x-\hat x\rVert^2 + \beta\cdot\mathrm{KL}(q(z\mid x)\parallel N(0,I))\). El primer término pide reconstruir bien. El segundo mide cuánto se aparta la nube de esa ventana de la gaussiana estándar. Kingma y Welling (2014, sección 2.3) interpretan ese KL como el regularizador que acerca el posterior aproximado al prior. Con prior gaussiano tiene forma cerrada (apéndice B):

   \[
   \mathrm{KL}=\tfrac12\sum_j\bigl(\mu_j^2+\sigma_j^2-\log\sigma_j^2-1\bigr).
   \]

   Vale 0 solo si \(\mu_j=0\) y \(\sigma_j=1\) en todas las celdas, y crece cuando la media se aleja del origen o cuando la varianza se encoge o se infla. En este VAE la suma recorre las \(C\times 8\times 8\) celdas del mapa.
5. **Peso \(\beta\).** \(\beta=1\) es el VAE original. Con \(\beta\neq 1\) se tiene la variante \(\beta\)-VAE (Higgins et al., 2017): un \(\beta\) mayor aprieta más el latente contra la gaussiana a costa de reconstruir peor, y un \(\beta\) menor hace lo contrario. Aquí \(\beta\) es un hiperparámetro.
6. **Error cuadrático como reconstrucción.** Usar \(\lVert x-\hat x\rVert^2\) equivale a suponer un decodificador gaussiano de varianza fija. Es la misma pérdida de reconstrucción que el CAE, y por eso la diferencia entre los dos modelos queda en el término KL. Esta es una **decisión de este informe**.

## 3. Qué hay que hacer con él en este proyecto

1. **Ajuste.** Se entrena con las ventanas normales del entrenamiento de Rubén, con la arquitectura de la sección 4 y el centro cambiado por \((\mu,\log\sigma^2)\).
2. **Qué se guarda.** Los pesos de la red; \(\mu_0\) y \(\sigma_0\) de la imagen; la media y la desviación de \(R\) y de \(K\) medidas en Train \(H_0\); \(\beta\) y \(\lambda\) elegidos en la semilla 0; y los umbrales \(\tau_1\) y \(\tau_5\).
3. **Qué se calcula en una ventana nueva.** Una pasada por la red, con \(z=\mu(x)\). Salen \(R(x)\) y \(K(x)\), y con ellos \(s(x)\).
4. **Calibración del umbral.** \(\tau\) se fija en la validación normal como el cuantil de \(s(x)\) que deja una \(P_{fa}\) del 1 % (\(\tau_1\)) y, para el informe repetido, del 5 % (\(\tau_5\)), con el protocolo de `docs/fabian.md`. No se mira ninguna ventana de ataque.
5. **Qué decisión sale.** Anomalía si \(s(x)>\tau\).
6. **Evaluación.** Con pesos, estadísticos y \(\tau\) congelados, una sola pasada por el test por semilla. Se reportan las métricas de la Parte II, punto 3.

## 4. Entradas y arquitectura

### 4.1 Entrada

- **Forma:** imagen de 1 canal, el espectrograma \(64\times 64\) de `docs/daniela.md`, sección 2.
- **Unidades de partida:** dB sobre el piso. Después se aplica el z-score de Train \(H_0\). Tras ese z-score hay valores positivos y negativos.
- **Origen:** se lee el `*_spec.npy` ya guardado. No se recalcula la STFT. No hay otra supresión de fondo: restar el piso y aplicar el z-score ya es el pipeline común (`docs/ruben.md`, sección 14.2).
- **Restricción:** la misma entrada que el CAE y que la réplica de MARSS.

**Ejemplos del banco `1.1`, semilla 0** (`docs/ruben.md`, sección 13). Cuando exista el banco `1.2`, estas figuras se vuelven a medir.

- *Ventana normal:* `train_spec.npy`, ventana 0, tipo Wi-Fi. Hay ráfagas de unos 20 a 25 dB sobre el piso y huecos entre ráfagas (`docs/ruben.md`, figura 2). El VAE tiene que reconstruirla como normal: el Wi-Fi forma parte de \(H_0\).
- *Ventana con ataque débil:* `test_attack_spec.npy`, ventana 2591, familia `weak`, INR nominal 0 dB, sobre silencio (`docs/ruben.md`, figura 3). Se ve una banda un poco más clara cerca de +2 MHz. La hipótesis del punto 1 es que, si la reconstrucción sube poco, \(K(x)\) todavía puede delatar la ventana.

### 4.2 Arquitectura

El CAE de Daniela deja el resumen como un mapa \(C\times 8\times 8\), no como un vector denso (`docs/daniela.md`, sección 4.4). El VAE conserva ese mapa. Aplanar 4 096 valores y proyectar a un vector cambiaría la red, y la comparación con el CAE dejaría de aislar el KL.

| Bloque | Qué hace | Forma de salida |
| :--- | :--- | :--- |
| Entrada | espectrograma con z-score de Train \(H_0\) | \(B\times 1\times 64\times 64\) |
| Codificador | el mismo del CAE: tres convoluciones, BatchNorm, ReLU, max-pool | \(B\times C\times 8\times 8\) |
| Cabeza \(\mu\) | convolución \(1\times 1\) | \(B\times C\times 8\times 8\) |
| Cabeza \(\log\sigma^2\) | convolución \(1\times 1\) | \(B\times C\times 8\times 8\) |
| Latente de partida | \(C=64\), el mismo valor de partida del CAE | 4 096 celdas |
| Decodificador | el mismo del CAE: tres convoluciones transpuestas, salida lineal | \(B\times 1\times 64\times 64\) |

Las dos convoluciones \(1\times 1\) son la forma habitual de sacar \(\mu\) y \(\log\sigma^2\) cuando el latente sigue siendo un mapa (Cisotto et al., 2024, sección 3.3). Conservar el mapa, y no un vector aplanado, deja el decodificador idéntico al del CAE. Esa elección de arquitectura es **decisión de este informe**.

En inferencia se usa \(z=\mu(x)\), sin muestrear, para que la latencia sea de una sola pasada. En entrenamiento se muestrea con la reparametrización de Kingma y Welling (2014).

## 5. Qué hace el modelo con esas entradas

- **Qué aprende de lo normal.** Un decodificador que rehace bien los espectrogramas normales, y un latente donde las ventanas normales quedan cerca de una gaussiana estándar.
- **Componentes de la puntuación:**
  - \(R(x)\): error cuadrático medio entre \(x\) y la reconstrucción desde \(\mu(x)\).
  - \(K(x)\): \(\mathrm{KL}(q(z\mid x)\parallel N(0,I))\) de esa ventana, sumado sobre las celdas del mapa.
- **Puntuación combinada.** \(s(x)=\hat z_R(x)+\lambda\cdot\hat z_K(x)\). \(\hat z\) es el valor estandarizado con la media y la desviación de cada componente, medidas sobre Train \(H_0\) de esa semilla. Sin estandarizar, el término de mayor escala domina la suma. La validación normal queda para el umbral. Esta puntuación es **decisión de este informe**.
- **Mapa auxiliar.** \(\lvert x-\hat x\rvert\) muestra en qué celdas falló la reconstrucción. No entra a la regla de decisión.
- **Variante fuera de esta etapa.** An y Cho (2015) puntúan con la probabilidad de reconstrucción, promediando \(L\) muestras de \(z\). Eso multiplica la latencia por \(L\). El protocolo mide una pasada por ventana (`docs/fabian.md`). Queda como trabajo futuro.
- **Decisión.** \(s(x)\) se compara con \(\tau\), fijado en la validación normal para la tasa de falsas alarmas común (1 %, y 5 % en el informe repetido; `docs/fabian.md`). Mayor \(s\) significa más anómalo.

## 6. Hiperparámetros a comparar

El presupuesto de Fabián deja como máximo 20 combinaciones. Si el VAE volviera a buscar \(C\) y la tasa de aprendizaje, saldrían \(3\times 2\times 3\times 2=36\) intentos. Por eso esos dos valores se congelan con el ganador del CAE en la semilla 0. El VAE busca solo lo que él agrega.

| Hiperparámetro | Valor de partida | Rango | ¿Se elige en la semilla 0? |
| --- | --- | --- | --- |
| Canales del latente \(C\) | el ganador del CAE | el CAE ya comparó 32, 64 y 128 | No: queda congelado |
| Tasa de aprendizaje | la ganadora del CAE | el CAE ya comparó \(10^{-4}\) y \(10^{-3}\) | No: queda congelada |
| \(\beta\) | 1 | \(\{0{,}5;\,1;\,4\}\) | Sí |
| \(\lambda\) | 1 | \(\{0;\,1\}\) (\(0\) = solo reconstrucción) | Sí |
| Épocas | parada temprana, paciencia 5 | mira solo la pérdida en validación normal | Fijo |
| Codificador, decodificador y salida lineal | los del CAE | — | Fijo |

Eso da \(3\times 2=6\) combinaciones. Caben en el presupuesto. \(\beta=1\) es el VAE de Kingma y Welling (2014). \(\beta=4\) aprieta más el latente, en la línea de Higgins et al. (2017), que usan \(\beta>1\). \(\beta=0{,}5\) deja más peso a la reconstrucción. Los tres valores son **decisión de este informe**.

**Por qué \(\beta \in \{0{,}5;\,1;\,4\}\).** Hace falta un valor por debajo de 1, el valor del artículo y un valor por encima. Así se ve si conviene reconstruir más, dejar el VAE clásico, o apretar el latente. Un \(\beta\) mucho mayor, como 10, puede aplastar la reconstrucción en este espectrograma. Un abanico más fino no cabe: con \(C\) y la tasa ya congeladas, 6 combinaciones cubren lo que el VAE agrega.

**Por qué \(\lambda \in \{0, 1\}\).** **Decisión de este informe.** \(\lambda = 0\) deja solo la reconstrucción, y el VAE se acerca al CAE. \(\lambda = 1\) suma la rareza latente con el mismo peso, después de pasar las dos partes a la misma escala. Esos dos valores responden la pregunta de este modelo: si juntar \(K(x)\) ayuda o no. Un \(\lambda\) intermedio, como \(0{,}5\), no entra: primero hay que ver si el término latente aporta algo.

La semilla 0 elige \(\beta\) y \(\lambda\) con el cribado y la confirmación de Fabián y con `dev_ataques`. El cribado usa un pliegue y tope de 10 épocas. Las 4 mejores pasan a los 5 pliegues, con parada temprana. Las semillas 1 a 10 usan esos valores congelados.

## 6.1 Desarrollo del modelo

1. Kingma, D. P. y Welling, M. (2014). Auto-encoding variational Bayes. *International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1312.6114
2. Higgins, I., Matthey, L., Pal, A., Burgess, C., Glorot, X., Botvinick, M., Mohamed, S. y Lerchner, A. (2017). \(\beta\)-VAE: Learning basic visual concepts with a constrained variational framework. *International Conference on Learning Representations (ICLR)*. https://openreview.net/forum?id=Sy2fzU9gl
3. An, J. y Cho, S. (2015). *Variational Autoencoder based Anomaly Detection using Reconstruction Probability*. Special Lecture on IE, SNU Data Mining Center. http://dm.snu.ac.kr/static/docs/TR/SNUDM-TR-2015-03.pdf
4. Xu, J., Tian, Y., Yuan, S. y Liu, N. (2021). Noise attention based spectrum anomaly detection method for unauthorized bands. arXiv:2104.08517. https://arxiv.org/abs/2104.08517
5. Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016
6. Gheban, B. G., Nelega, R., Kovacs, G., Zamfirescu, C. y Pușchiță, E. (2026). Unsupervised anomaly detection in RF spectrograms using a hybrid \(\beta\)-VAE framework. *International Conference on Advanced Scientific Computing (ICASC)*. https://doi.org/10.1109/ICASC71360.2026.11815723
7. Takács, S. L. y Kajdy, K. (2026). Convolutional and variational autoencoders with supervised classifiers for RF spectrum anomaly detection. *Infocommunications Journal*, 18(2), 55–60. https://doi.org/10.36244/ICJ.2026.2.7

## 7. Cómo se valida

Se aplica el protocolo de `docs/fabian.md`:

- Cribado y confirmación de `docs/fabian.md`, paso 3, sobre el entrenamiento normal, para elegir \(\beta\) y \(\lambda\). La confirmación usa \(k=5\) bloques.
- Umbral al 1 % de falsas alarmas, con el informe repetido al 5 %.
- 11 semillas: la 0 elige y las 1 a 10 dan el resultado. Si el costo obliga a bajar, se baja a 5 semillas de evaluación para los seis modelos.
- Una sola pasada por el test por semilla. No se elige nada (\(\beta\), \(\lambda\), \(\tau\) ni época) mirando el test.

**Qué saldría mal con una sola corrida.**

- En los VAE, la inicialización y el muestreo de \(z\) durante el entrenamiento hacen variar el resultado entre semillas.
- Con una sola corrida no se sabe si una ventaja frente al CAE es real o es la varianza de esa semilla.
- La comparación VAE frente a CAE es justamente la pregunta que este modelo agrega (Parte II, punto 2).

## 8. Costo

- **Parámetros.** Los del CAE, más dos convoluciones \(1\times 1\) de \(C\) canales a \(C\) canales. Con \(C=64\), cada cabeza suma \(64\times 64+64=4\,160\) pesos, y las dos suman 8 320. El CAE de partida queda del orden de 58 000 parámetros (`docs/daniela.md`, sección 4.6). El VAE queda del orden de 66 000. Esa cifra se vuelve a contar cuando exista el código.
- **Latencia.** Una pasada por la red, casi la misma que el CAE, si la puntuación usa \(\mu\) sin muestrear. Todavía no está medida. Se medirá en la corrida, con lote de 1, en la misma máquina que los demás modelos.
- **Memoria y tiempo de ajuste.** Se miden por corrida, con el registro que define `docs/fabian.md`.
- **Hipótesis que se comprueba.** El VAE pierde en latencia frente a los modelos tabulares (detector de energía, PCA e Isolation Forest). Se comprueba con la latencia mediana por ventana. Si la diferencia no aparece, el informe lo dice.
- **¿Cabe en una decisión por ventana?** Sí, si la latencia de una pasada queda por debajo de los 3,2768 ms de la ventana (`docs/ruben.md`, sección 3). Se reporta el cociente latencia / duración de ventana.

## 9. Cómo responde al problema original

El VAE se entrena solo con espectrogramas normales, sin ninguna etiqueta de ataque. Por cada ventana da una puntuación \(s(x)\), que junta el error de reconstrucción \(R(x)\) y la rareza latente \(K(x)\), y la compara con un umbral fijado a \(P_{fa}\) del 1 % (y del 5 %). Eso responde a las tres exigencias del tema 3: decisión por ventana, sin conocer el ataque de antemano y con una señal adicional para cuando el INR baja.

- **Fortaleza.** Si la hipótesis se cumple, una interferencia débil que el decodificador alcanza a reconstruir como si fuera ruido todavía se delata por \(K(x)\), porque cae fuera de la gaussiana que describe lo normal. Esa segunda señal no la da el CAE.
- **Límite.** Cuesta más latencia que los modelos tabulares, no dice qué tipo de ataque es, y puede que no supere a la réplica de MARSS. Si empata o pierde contra MARSS (o contra el CAE), el informe lo reporta así, con la regla de la Parte II, punto 4.

## 10. Referencias de lo definido y de lo obtenido

| Definición | Origen |
| --- | --- |
| VAE, reparametrización y KL en forma cerrada; el KL como regularizador del latente | Kingma y Welling (2014), secciones 2.3 y 2.4, apéndice B |
| Peso \(\beta\) sobre el KL | Higgins et al. (2017) |
| Cabezas \(1\times 1\) para \(\mu\) y \(\log\sigma^2\) sobre un mapa | Cisotto et al. (2024), sección 3.3 |
| Latente espacial \(C\times 8\times 8\), misma red que el CAE, salida lineal | `docs/daniela.md`, secciones 4.3 y 4.4; **decisión de este informe** |
| Probabilidad de reconstrucción (trabajo futuro) | An y Cho (2015) |
| Lo que se deja fuera de SAIFE | Rajendran et al. (2018), resumen y secciones III.B, III.C, III.E, IV.A y IV.C |
| Diferencia frente a MARSS | Garlick (2024); `docs/samy.md` |
| Entrada, z-score y espectrograma guardado | `docs/daniela.md`, sección 2 |
| Particiones, INR y ejemplos del banco | `docs/ruben.md`, secciones 5, 6 y 13 |
| Umbral, \(k=5\), semillas, presupuesto | `docs/fabian.md` |
| \(C\) y tasa congeladas del CAE; rangos de \(\beta\) y \(\lambda\); \(s(x)=\hat z_R+\lambda\cdot\hat z_K\); \(\mu\) sin muestrear | **Decisión de este informe** |

**Resultados.** Todavía no hay corridas. Cuando existan, cada cifra de este modelo apunta a la corrida: modelo, semilla, partición y métrica, tal como las define `docs/fabian.md`.

**Fila para la tabla de no supervisado de `docs/kendry.md`.**

| Modelo | Qué aprende de lo normal | Qué se espera que permita (hipótesis) | Qué no se espera que permita |
| --- | --- | --- | --- |
| 6. VAE | A reconstruir espectrogramas normales y a codificarlos en un latente cercano a \(N(0,I)\) | Puntuación por ventana que junta reconstrucción y rareza latente; sostener la detección a INR \(\le 0\) dB, también en ataques no vistos | Nombrar el tipo de ataque; igualar la latencia de PCA o Isolation Forest |

---

# Parte II. Cómo se valida y cómo se elige el modelo

Este plan de análisis se aplica a las repeticiones que produce el protocolo de `docs/fabian.md`. Se escribe antes de tener resultados y no se cambia después de ver el test. En este banco la magnitud del barrido es el INR (`docs/ruben.md`, sección 6; `docs/fabian.md`, paso 6).

## 1. Dentro de cada modelo

- **Qué se reporta.** Para cada modelo, métrica, INR y tipo de ataque: media, desviación estándar e intervalo de confianza al 95 % sobre las semillas 1 a 10.
- **Cómo se calcula el intervalo.** Bootstrap percentil con 10 000 remuestreos (Efron y Tibshirani, 1993). Con 10 semillas no se puede suponer normalidad. Demšar (2006, sección 3.1) desaconseja el \(t\) pareado cuando la muestra es pequeña y no hay garantía de normalidad. El intervalo describe la incertidumbre de cada modelo. La separación entre modelos la deciden las pruebas del punto 2.
- **Semillas que discrepan.** Si una semilla se aparta mucho del resto, se muestra en el informe. No se descarta.
- **Qué no se hace.** Publicar la semilla que salió mejor.

## 2. Entre modelos

- **Prueba global.** Test de Friedman (Friedman, 1937) sobre los rangos de los seis modelos, con la métrica principal (punto 3). Nivel de significación \(\alpha=0{,}05\), **decisión de este informe**. Friedman es el equivalente no paramétrico del ANOVA de medidas repetidas: en cada bloque ordena los modelos y compara los rangos medios (Demšar, 2006, sección 3.2.2). Demšar indica que la aproximación \(\chi^2\) pide, como regla práctica, \(N>10\) y \(k>5\). Aquí \(k=6\) y \(N=18\).
- **Post-hoc.** Si Friedman rechaza, se aplica Nemenyi (Nemenyi, 1963) con el diagrama de diferencias críticas (Demšar, 2006). Dos modelos difieren si sus rangos medios se separan más que

  \[
  \mathrm{CD}=q_\alpha\cdot\sqrt{\frac{k(k+1)}{6N}},
  \]

  con \(k=6\) modelos, \(N=\) número de bloques y \(q_{0{,}05}=2{,}850\) para \(k=6\) (Demšar, 2006, tabla 5a).

- **Qué es un bloque.** Demšar (2006) usa un conjunto de datos como bloque. Aquí hay un solo banco, así que el bloque es **cada condición de INR bajo \(\times\) tipo de ataque**, con la \(P_d\) promediada sobre las semillas 1 a 10. Las semillas no sirven como bloques: cada semilla es otra realización del mismo canal, y las diez no son diez conjuntos independientes. Esta definición de bloque es **decisión de este informe**.
  - INR \(\in\{-10,-5,0\}\) dB \(\times\) 6 familias da \(N=18\) bloques, y entonces \(\mathrm{CD}\approx 2{,}850\cdot\sqrt{42/108}\approx 1{,}78\) rangos. Las familias no vistas son barrido, banda parcial, pulso y señal débil. Las de desarrollo, tono y banda ancha, también entran a la prueba, con muestras nuevas.
- **Comparación por pares que este modelo agrega.** VAE frente a CAE, y VAE frente a MARSS, con Wilcoxon de rangos con signo pareado por bloque (Wilcoxon, 1945; Demšar, 2006, sección 3.1, lo recomienda para comparar dos clasificadores sobre varios conjuntos). Como son dos pruebas, se corrige con Holm (Holm, 1979).

## 3. Métrica principal y métricas de apoyo

| Métrica | Papel | Definición en este informe |
| --- | --- | --- |
| \(P_d\) a INR bajo con \(P_{fa}=1\,\%\) | **Principal** (entra a Friedman y a la tabla ponderada) | \(P_d\) media sobre INR \(\le 0\) dB y todos los tipos de ataque, con el umbral fijado en la validación normal. Coincide con la métrica resumen de `docs/fabian.md`, paso 6 |
| \(P_d\) a INR bajo con \(P_{fa}=5\,\%\) | Principal, informe repetido | La misma definición con el umbral del 5 %. Se repiten Friedman y Nemenyi. Si la conclusión cambia respecto del 1 %, el informe lo dice; la decisión sigue tomándose al 1 % |
| Curva \(P_d\) vs INR (\(P_{fa}=1\,\%\) y \(5\,\%\)) | Gráfica principal | Una curva por modelo, con la banda del intervalo de confianza; una figura por tipo de ataque y por \(P_{fa}\) |
| AUC-ROC y AUC-PR | Apoyo | Calidad de la puntuación sin depender del umbral. AUC-PR por el desbalance (Davis y Goadrich, 2006). Las dos entran al registro de `docs/fabian.md`, paso 9 |
| \(P_{fa}\) medida en el test | Apoyo y criterio | Comprueba que el umbral del 1 % se cumple fuera de la validación |
| Latencia por ventana, memoria, tiempo de ajuste, n.º de parámetros | Apoyo y criterio | Se miden en la misma máquina para todos los modelos |
| Caída a ataques no vistos | Criterio de generalización | \(P_d\) a INR bajo en ataques no vistos dividida entre \(P_d\) a INR bajo en ataques de desarrollo, según `docs/kendry.md` |

## 4. Regla de decisión, escrita antes de los resultados

**Tabla ponderada.** Los pesos son **decisión de este informe** y vienen del documento de apoyo:

| Criterio | Peso | Métrica | Sentido |
| --- | --- | --- | --- |
| Detección a INR bajo | 50 % | Métrica principal | Mayor es mejor |
| Falsas alarmas | 20 % | \(P_{fa}\) medida en el test | Menor es mejor |
| Latencia | 20 % | Mediana de ms por ventana, en escala \(\log_{10}\) | Menor es mejor |
| Generalización | 10 % | Cociente no vistos / desarrollo | Mayor es mejor |

**Normalización.**

- Cada criterio se lleva a \([0,1]\) con min-max entre los seis modelos.
- Los criterios donde «menor es mejor» se invierten (\(1-\) valor normalizado).
- La latencia se pasa a \(\log_{10}\) porque los modelos pueden diferir en órdenes de magnitud.
- Total = suma ponderada.

**Ranking promedio.** Para cada condición (INR \(\times\) ataque) se ordenan los modelos por la métrica principal y se promedia el rango. Sirve para ver si el ganador de la tabla ponderada pierde en un escenario concreto. Si pierde, el informe lo dice.

**Sensibilidad.** Se recalcula el total moviendo cada peso \(\pm 10\) puntos. Solo se informa si el ganador cambia. No sirve para elegir otros pesos.

**Regla final.**

1. Gana el modelo con mayor total, **solo si** en la métrica principal Nemenyi lo separa del segundo. En los pares VAE–CAE y VAE–MARSS, la separación la dice Wilcoxon con Holm.
2. Si esa prueba no separa al primero del segundo, el informe reporta **empate** y recomienda el más barato en latencia y memoria.

Los intervalos bootstrap de cada modelo se muestran siempre. El solape de esos intervalos no declara el empate por sí solo. Los seis modelos ven las mismas semillas, así que la comparación es pareada. En datos pareados, los intervalos de cada media no sirven para inferir la diferencia: hace falta la prueba sobre las diferencias (Cumming y Finch, 2005, regla 5; Demšar, 2006, sección 3.1). Un solape puede aparecer aunque la prueba pareada separe a los modelos, y al revés.

## 5. Qué queda fuera de la decisión

- Elegir el modelo por su mejor corrida o su mejor semilla.
- Cambiar pesos, umbral, \(\alpha\) o bloques después de ver el test.
- Declarar ganador cuando la prueba no separa a los modelos.
- Usar ataques no vistos para elegir hiperparámetros, umbral o pesos.

## 6. Riesgos y la comprobación que hace el experimento

| Riesgo (del documento de apoyo) | Comprobación concreta |
| --- | --- |
| Sesgo de simular todos los ataques: con todo sintético, los modelos parecen demasiado buenos | El banco principal es la simulación cubana de `docs/ruben.md`. WIRID, si hay tiempo, es la prueba de realismo: se reentrenan los seis modelos aparte, a 15 millones de muestras por segundo, y la métrica se reporta por separado. El modelo cubano no lee esas ventanas. Si WIRID no se corre, el informe declara que todos los resultados salen del simulador y no generaliza las cifras más allá de él |
| Fuga de una ventana de ataque, o de ventanas vecinas, hacia el entrenamiento | Auditoría temporal de los cortes de `docs/ruben.md` antes de la primera corrida: (a) comprobar por código que ningún identificador de ventana del test aparece en el entrenamiento ni en la validación; (b) comprobar que las ventanas no se solapan y que el corte es temporal: primero entrenamiento, después validación, después prueba, sin muestras compartidas entre particiones; (c) comprobar que el entrenamiento y la validación no contienen ninguna ventana con ataque, y que `dev_ataques` no entra al umbral ni a la prueba. Si alguna falla, se corrigen los cortes y no se corre nada |
| Umbral distinto entre modelos | Para cada modelo, semilla y objetivo (1 % y 5 %), se calcula la \(P_{fa}\) medida sobre las ventanas normales del test con su intervalo binomial exacto de Clopper–Pearson al 95 % (Clopper y Pearson, 1934). Si el objetivo queda fuera de ese intervalo, el modelo se marca en la tabla final como «umbral no cumplido», y su \(P_d\) se lee con esa advertencia |
| Deriva de lo normal entre tramos | El banco generado no trae días ni sesiones: cada semilla es una simulación cortada en orden temporal. Se parten las ventanas normales de validación y de test en bloques temporales consecutivos de igual duración, y se grafica la \(P_{fa}\) de cada modelo por bloque con su intervalo de Clopper–Pearson. Si la \(P_{fa}\) sube de forma sistemática en los bloques más alejados del entrenamiento, se informa como deriva. Si se usa WIRID, además se mide la \(P_{fa}\) en archivos que no se usaron para entrenar ese reentrenamiento |

---

## Decisiones de este informe que fija este archivo

| Decisión | Valor | Por qué |
| --- | --- | --- |
| Modelo 6 | VAE | Comparación limpia con el CAE y entrenamiento estable (Parte I) |
| Latente del VAE | Mapa \(C\times 8\times 8\), cabezas \(1\times 1\), salida lineal | Misma red que el CAE; el KL queda como único cambio |
| Búsqueda del VAE | \(C\) y tasa congeladas del CAE; \(\beta\in\{0{,}5;1;4\}\), \(\lambda\in\{0;1\}\) | 6 combinaciones; aísla lo que el VAE agrega |
| Estandarización de \(R\) y \(K\) | Train \(H_0\) | La validación queda para el umbral |
| An y Cho | Trabajo futuro | Multiplica la latencia por \(L\) |
| Nivel de significación | \(\alpha=0{,}05\) | Valor convencional, fijado antes de correr |
| Bloques de Friedman | Condición INR bajo \(\times\) ataque | Un solo banco; las semillas no son conjuntos independientes |
| Intervalos | Bootstrap percentil al 95 % | Pocas semillas, sin suponer normalidad |
| Pesos de la tabla | 50 / 20 / 20 / 10 | Tomados del documento de apoyo y marcados como decisión |
| Normalización | Min-max; latencia en \(\log_{10}\) | Parte II, punto 4 |
| Regla de empate | Si Nemenyi no separa al primero del segundo: empate, se recomienda el de menor costo | Parte II, punto 4. El solape de intervalos se muestra y no veta solo |
| \(P_{fa}\) de decisión | 1 %, con informe repetido al 5 % | Alineado con `docs/fabian.md` |
| Comprobación del umbral | Intervalo de Clopper–Pearson al 95 % sobre la \(P_{fa}\) del test | Parte II, punto 6 |
| Puntuación del VAE | \(s(x)=\hat z_R+\lambda\cdot\hat z_K\), con \(\mu\) sin muestrear | Parte I, punto 5 |
| Magnitud del barrido | INR | `docs/ruben.md`, sección 6 |

## Lista de verificación antes de entregar

| Comprobación | Estado |
| --- | --- |
| El modelo 6 quedó cerrado como VAE y SAIFE quedó descartado, con el párrafo comprobado contra el artículo | Hecho (Parte I) |
| La diferencia frente al CAE y frente a MARSS está explícita, con la misma red | Hecho (Parte I, secciones 4 y «Diferencia frente al CAE») |
| \(\alpha=0{,}05\), pesos 50 / 20 / 20 / 10 y regla de empate fijados antes de existir resultados | Hecho (Parte II) |
| Cada riesgo metodológico tiene una comprobación concreta | Hecho (Parte II, punto 6) |
| Entrada, ejemplos y cifra de parámetros | Hecho con el CAE cerrado y las figuras del banco `1.1`. Las figuras se rehacen con el banco `1.2` |
| Protocolo citado: semillas, presupuesto, INR, bootstrap y AUC-PR | Hecho. `docs/fabian.md` reporta el intervalo bootstrap y registra AUC-PR |

## Referencias

- An, J. y Cho, S. (2015). *Variational Autoencoder based Anomaly Detection using Reconstruction Probability*. Special Lecture on IE, SNU Data Mining Center. http://dm.snu.ac.kr/static/docs/TR/SNUDM-TR-2015-03.pdf
- Cisotto, G., Zancanaro, A., Zoppis, I. F. y Manzoni, S. L. (2024). hvEEGNet: a novel deep learning model for high-fidelity EEG reconstruction. *Frontiers in Neuroinformatics*, 18, 1459970. https://doi.org/10.3389/fninf.2024.1459970
- Clopper, C. J. y Pearson, E. S. (1934). The use of confidence or fiducial limits illustrated in the case of the binomial. *Biometrika*, 26(4), 404–413. https://doi.org/10.1093/biomet/26.4.404
- Cumming, G. y Finch, S. (2005). Inference by eye: confidence intervals and how to read pictures of data. *American Psychologist*, 60(2), 170–180. https://doi.org/10.1037/0003-066X.60.2.170
- Davis, J. y Goadrich, M. (2006). The relationship between Precision-Recall and ROC curves. *Proceedings of the 23rd International Conference on Machine Learning (ICML)*, 233–240. https://doi.org/10.1145/1143844.1143874
- Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research*, 7, 1–30. https://jmlr.org/papers/v7/demsar06a.html
- Efron, B. y Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall/CRC.
- Friedman, M. (1937). The use of ranks to avoid the assumption of normality implicit in the analysis of variance. *Journal of the American Statistical Association*, 32(200), 675–701. https://doi.org/10.1080/01621459.1937.10503522
- Garlick, E. (2024). *An unsupervised machine learning approach to real-time spectrum sensing*. Tesis de maestría, University of British Columbia. https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
- Gheban, B. G., Nelega, R., Kovacs, G., Zamfirescu, C. y Pușchiță, E. (2026). Unsupervised anomaly detection in RF spectrograms using a hybrid \(\beta\)-VAE framework. *International Conference on Advanced Scientific Computing (ICASC)*. https://doi.org/10.1109/ICASC71360.2026.11815723
- Higgins, I., Matthey, L., Pal, A., Burgess, C., Glorot, X., Botvinick, M., Mohamed, S. y Lerchner, A. (2017). \(\beta\)-VAE: Learning basic visual concepts with a constrained variational framework. *International Conference on Learning Representations (ICLR)*. https://openreview.net/forum?id=Sy2fzU9gl
- Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
- Kingma, D. P. y Welling, M. (2014). Auto-encoding variational Bayes. *International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1312.6114
- Makhzani, A., Shlens, J., Jaitly, N., Goodfellow, I. y Frey, B. (2016). Adversarial autoencoders. *ICLR Workshop*. https://arxiv.org/abs/1511.05644
- Nemenyi, P. B. (1963). *Distribution-free multiple comparisons*. Tesis doctoral, Princeton University.
- Rajendran, S., Meert, W., Lenders, V. y Pollin, S. (2018). SAIFE: Unsupervised wireless spectrum anomaly detection with interpretable features. https://arxiv.org/abs/1807.08316
- Takács, S. L. y Kajdy, K. (2026). Convolutional and variational autoencoders with supervised classifiers for RF spectrum anomaly detection. *Infocommunications Journal*, 18(2), 55–60. https://doi.org/10.36244/ICJ.2026.2.7
- Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016
- Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin*, 1(6), 80–83. https://doi.org/10.2307/3001968
- Xu, J., Tian, Y., Yuan, S. y Liu, N. (2021). Noise attention based spectrum anomaly detection method for unauthorized bands. arXiv:2104.08517. https://arxiv.org/abs/2104.08517
