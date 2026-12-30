# Modelo 6: autoencoder variacional (VAE), validación estadística y elección del modelo

Autor: Diego. Parte del informe de propuesta sobre detección de anomalías y ataques en el espectro (tema 3). Va en el puesto 6 del orden de lectura (ver `plan.md`, «Cómo se lee el informe completo»).

Lo marcado como **decisión de este informe** lo fija el equipo. Lo que sale de un artículo lleva la cita en esa frase.

**Lo común a los seis modelos no se repite aquí.** El banco, la entrada, la normalización, el umbral, la búsqueda, las semillas y la latencia están en `docs/contrato.md`. Este archivo solo cita la cláusula cuando hace falta.

## Qué deficiencia cubre este archivo

1. La propuesta dejaba este modelo como «VAE o autoencoder adversarial», sin elegir uno ni describirlo. No se puede comparar un modelo que todavía no está decidido. Este archivo cierra el **modelo 6 como VAE** y explica por qué se descarta el autoencoder adversarial (el de SAIFE), comprobado contra el artículo.
2. La propuesta dice que el ganador no se elige con una sola corrida y nombra dos pruebas estadísticas, Friedman y Nemenyi. No dice cómo se usan ni cuánto pesa cada criterio. Este archivo deja escrita la regla **antes** de que exista ningún resultado, para que nadie pueda acomodarla después.

## Palabras que se repiten en este archivo

| Palabra | Qué quiere decir aquí |
| --- | --- |
| Codificador y decodificador | Las dos mitades de la red: una resume la imagen y la otra la rehace a partir del resumen |
| Latente | El resumen interno que la red hace de una ventana |
| Error de reconstrucción, \(R(x)\) | Cuánto se diferencia la imagen rehecha de la original |
| KL, \(K(x)\) | Cuánto se aparta el resumen de una ventana de un resumen «típico» |
| \(\beta\) | Cuánta importancia se le da al KL al entrenar |
| \(\lambda\) | Cuánto cuenta el KL en la puntuación final |
| \(P_d\) | De cada 100 ataques, cuántos se detectan |
| \(P_{fa}\) | De cada 100 ventanas normales, cuántas dan una falsa alarma |

Estos otros están en `docs/contrato.md`: espectrograma (cláusula 5), qué es una ventana normal o \(H_0\) (3.2), INR y familias de ataque (3.3), particiones y semillas (3.4 y 13) y umbral \(\tau\) (8).

---

# Parte I. Modelo 6: autoencoder variacional (VAE)

## Elección del modelo 6 y descarte del autoencoder adversarial

**Modelo 6: VAE** (Kingma y Welling, 2014). **Decisión de este informe**, ya cerrada en `plan.md`.

Razones:

- **Comparación limpia con el CAE.** El VAE usa la misma red que el CAE de `docs/daniela.md`: el mismo codificador, el mismo decodificador y la misma salida lineal. Solo cambia el centro. El CAE guarda un resumen de cada ventana. El VAE guarda una media y una varianza, y al entrenar suma un término, el KL, que empuja esos resúmenes a parecerse a una gaussiana estándar (Kingma y Welling, 2014, sección 2.3 y apéndice B). A eso se le llama regularizar el latente. Los dos leen la misma entrada y tienen el mismo número de intentos. Cada uno busca su propio \(C\) y su propia tasa, así que se compara el mejor VAE contra el mejor CAE.
- **Entrenamiento más estable y barato.** El VAE entrena una sola red con una sola pérdida. El autoencoder adversarial, o AAE (Makhzani et al., 2016), entrena redes que compiten entre sí. Eso es más inestable y añade hiperparámetros, así que con el mismo número de intentos (`docs/fabian.md`) se exploraría peor. Hay que decir también lo contrario: SAIFE prefiere el AAE al VAE (Rajendran et al., 2018, sección III.B). Aquí se elige el VAE por la comparación con el CAE, no porque ese artículo lo recomiende.

**Qué queda fuera de SAIFE** (Rajendran et al., 2018) por elegir el VAE. Esta parte se comprobó contra el texto de arXiv:1807.08316.

**Cómo funciona SAIFE.** También resume y reconstruye, pero no lee espectrogramas: lee la PSD, la potencia en cada frecuencia (resumen y sección III.C). El codificador es una red LSTM de 512 celdas y el decodificador, una CNN. Otras dos redes pequeñas, los discriminadores, obligan al resumen a tener una forma conocida: una parte sigue una gaussiana estándar y la otra indica a qué banda pertenece la señal. Se entrena en tres fases: reconstruir, dar forma al resumen y aprender con algunas etiquetas (sección III.E). Con el 20 % de las muestras etiquetadas, esa última fase aprende la clase, la posición y el ancho de banda de la señal.

**Cómo decide SAIFE.** Da la alarma si ocurre al menos una de cuatro cosas (sección IV.A, ecuación (4)): la reconstrucción falla mucho más de lo normal; uno de los dos discriminadores, el de la gaussiana, da un valor fuera de lo habitual; lo da el otro, el de la banda; o la banda predicha no es la de entrada. «Fuera de lo habitual» quiere decir a más de \(n\) desviaciones estándar de la media. El artículo ajusta \(n\) probando, y en la prueba larga de Electrosense usa \(n=3\) (sección IV.D). Además, un mapa del error \(\lvert\hat{\mathbf{x}}-\mathbf{x}\rvert\) señala dónde está la anomalía (sección IV.C). El propio artículo avisa que ese mapa puede señalar una región equivocada si la clase estimada cambia.

**Qué no se toma de SAIFE:**

- Los discriminadores. El KL cumple ese papel con una sola red y una sola pérdida (Kingma y Welling, 2014).
- La fase con etiquetas, y con ella la clase, la posición y el ancho de la señal. Choca con la regla de entrenar solo con lo normal (`docs/kendry.md`, sección 2).
- La banda predicha como parte de la decisión.
- El umbral de \(n\) desviaciones. Se usa el umbral común, calibrado a una \(P_{fa}\) fija (`docs/fabian.md`).
- La PSD como entrada. Se usa el mismo espectrograma \(64 \times 64\) del CAE.

El mapa de error se conserva como ayuda visual, igual que en el CAE (`docs/daniela.md`, sección 4.5). La decisión es una por ventana: hay anomalía o no la hay. Este modelo no dice qué banda ni qué tipo de señal la causa, porque el tema 3 no lo pregunta.

## Diferencia frente al CAE y frente a MARSS

Para que la comparación no tenga dos modelos que en el fondo son el mismo:

- **Misma entrada.** El VAE lee exactamente la misma imagen normalizada que el CAE de `docs/daniela.md` y que la réplica de MARSS de `docs/samy.md`.
- **Qué añade frente al CAE.** El CAE solo aprende a reconstruir. El VAE aprende a reconstruir y, a la vez, a que sus resúmenes sean «típicos». Eso último es el término \(\beta \cdot \mathrm{KL}(q(z\mid x) \parallel N(0, I))\) de su pérdida (Kingma y Welling, 2014; Higgins et al., 2017). La comparación principal es el mejor VAE contra el mejor CAE. No aísla el KL por sí solo, porque los dos pueden terminar con distinto \(C\) y distinta tasa. Para ver si \(K(x)\) ayuda a puntuar, se comparan aparte los intentos con \(\lambda=0\) y con \(\lambda>0\) de la semilla 0. Esa lectura solo describe: no entra a la decisión.
- **En qué se separa de MARSS.** Los dos aprenden un resumen de lo normal, pero de forma distinta. El VAE **rehace la imagen** y puntúa con dos cosas: qué tan mal la rehízo y qué tan raro fue el resumen. MARSS **no rehace la imagen**: entrena su CNN con otra pérdida, Soft-HGR, y deja la decisión a un segundo modelo, un detector de una clase (Garlick, 2024; `docs/samy.md`).

## 1. Por qué sirve para este problema y qué se espera que permita

**Por qué sirve.** Reconstruir bien no alcanza. Una interferencia débil se parece al ruido, y el decodificador también puede rehacerla casi igual de bien que una ventana normal. Entonces el error no la delata. El VAE tiene una segunda pista: como aprendió a que los resúmenes de lo normal sean parecidos entre sí, una ventana con interferencia puede reconstruirse bien y aun así tener un resumen raro. Ningún otro modelo de la lista junta esas dos pistas: el CAE solo mide la reconstrucción y MARSS puntúa con un detector de una clase puesto encima.

**Qué se espera que permita** (hipótesis para el experimento, no un resultado):

- Una puntuación por ventana que junte «qué tan mal reconstruye» y «qué tan raro es el resumen», entrenada solo con espectro normal.
- Comprobar si esa puntuación sostiene la detección a INR \(\le 0\) dB, también en los ataques no vistos (`docs/contrato.md`, cláusula 3.3).
- **Dónde se espera que sirva:** ataques que cambian la forma del espectrograma aunque suban poco la potencia (barrido, pulsado, banda parcial). Esas tres familias son no vistas.
- **Dónde no se espera que sirva:** nombrar el tipo de ataque, e igualar la latencia de PCA o de Isolation Forest.

**Entrenamiento solo con lo normal.** Vale lo que fijan `docs/contrato.md`, cláusula 3.4, y `docs/kendry.md`, sección 2. En este modelo, los ataques de desarrollo solo sirven para elegir hiperparámetros en la semilla 0.

## 2. Cómo funciona, en sencillo

**Analogía.** Hay que dibujar de memoria muchas fotos del mismo paisaje, pero antes de cada dibujo se escriben unas pocas notas con una regla: las notas tienen que parecerse a las de un cuaderno «típico». Con fotos normales, las notas salen típicas y el dibujo sale bien. Con una foto que tiene algo extraño, o el dibujo sale mal, o las notas salen raras para poder describirla. Cualquiera de las dos cosas delata la foto.

**Mecanismo real** (Kingma y Welling, 2014).

1. **Codificador: resume.** Recibe el espectrograma y, en cada celda del resumen, entrega dos números: una media \(\mu_j(x)\) y el logaritmo de una varianza, \(\log\sigma_j^2(x)\). El resumen no es un punto exacto, sino una zona de valores probables: una gaussiana \(q(z\mid x)=N(\mu(x),\mathrm{diag}\,\sigma^2(x))\).
2. **Muestreo: elige un punto de esa zona.** Al entrenar se toma \(z=\mu(x)+\sigma(x)\odot\varepsilon\), donde \(\varepsilon\sim N(0,I)\) es puro azar. Se escribe así para que el azar quede separado de lo que la red aprende: \(\mu\) y \(\sigma\) se pueden seguir ajustando aunque haya un sorteo en medio. Se llama truco de reparametrización (Kingma y Welling, 2014, sección 2.4).
3. **Decodificador: rehace la imagen.** A partir de \(z\) produce \(\hat x\). La última capa es lineal, igual que en el CAE, para que pueda dar valores negativos: la imagen normalizada los tiene (`docs/daniela.md`, sección 4.3).
4. **Pérdida: lo que la red intenta reducir.** Por ventana es \(L(x)=\lVert x-\hat x\rVert^2 + \beta\cdot\mathrm{KL}(q(z\mid x)\parallel N(0,I))\). La primera parte castiga reconstruir mal. La segunda castiga que el resumen se aparte de la gaussiana estándar (Kingma y Welling, 2014, sección 2.3). Esa segunda parte se calcula con una fórmula directa (apéndice B):

   \[
   \mathrm{KL}=\tfrac12\sum_j\bigl(\mu_j^2+\sigma_j^2-\log\sigma_j^2-1\bigr).
   \]

   Vale 0 solo si \(\mu_j=0\) y \(\sigma_j=1\) en todas las celdas, es decir, si el resumen es del todo típico. Crece cuando la media se aleja de 0 o cuando la varianza se hace muy pequeña o muy grande. La suma recorre las \(C\times 8\times 8\) celdas del resumen.
5. **Peso \(\beta\): el equilibrio entre las dos partes.** \(\beta=1\) es el VAE original. Con otro valor se llama \(\beta\)-VAE (Higgins et al., 2017). Si \(\beta\) sube, los resúmenes salen más típicos y la imagen se rehace peor. Si baja, ocurre lo contrario. Aquí \(\beta\) se busca, no se fija a mano.
6. **Por qué error cuadrático.** Es la misma pérdida de reconstrucción que usa el CAE, y lo que el VAE añade a esa pérdida es el KL. En términos del VAE, equivale a suponer que el decodificador se equivoca con un ruido gaussiano de varianza fija. Esta es una **decisión de este informe**.

## 3. Qué hay que hacer con él en este proyecto

1. **Ajuste.** Se entrena con `train`, con la arquitectura de la sección 4 y el centro cambiado por \((\mu,\log\sigma^2)\).
2. **Qué se guarda.** Los pesos de la red, la normalización de la imagen (`docs/contrato.md`, cláusula 6), la media y la desviación de \(R\) y de \(K\) medidas en Train \(H_0\), los hiperparámetros elegidos y los umbrales al 1 % y al 5 %.
3. **Qué se calcula en una ventana nueva.** Una pasada por la red, con \(z=\mu(x)\). Salen \(R(x)\) y \(K(x)\), y con ellos \(s(x)\).
4. **Umbral y decisión.** Se aplican a \(s(x)\) como fija `docs/contrato.md`, cláusula 8.
5. **Evaluación.** Una sola pasada por la prueba en cada semilla, con todo congelado (`docs/contrato.md`, cláusula 3.4). Se reportan las métricas de la Parte II, punto 3.

## 4. Entradas y arquitectura

### 4.1 Entrada

La entrada es la imagen de `docs/contrato.md`, cláusula 5, con el z-score de la cláusula 6. Es la misma que leen el CAE y la réplica de MARSS. No se le aplica ninguna otra supresión de fondo (`docs/ruben.md`, sección 14.2). Lo que importa para esta red es que, tras el z-score, hay valores positivos y negativos: por eso la salida es lineal.

**Ejemplos del banco `1.1`, semilla 0** (`docs/ruben.md`, sección 13). Cuando exista el banco `1.2`, estas figuras se vuelven a medir.

- *Ventana normal:* `train_spec.npy`, ventana 0, tipo Wi-Fi. Hay ráfagas de unos 20 a 25 dB sobre el piso y huecos entre ráfagas (`docs/ruben.md`, figura 2). El VAE tiene que reconstruirla como normal: el Wi-Fi forma parte de \(H_0\).
- *Ventana con ataque débil:* `test_attack_spec.npy`, ventana 2591, familia `weak`, INR nominal 0 dB, sobre silencio (`docs/ruben.md`, figura 3). Se ve una banda un poco más clara cerca de +2 MHz. La hipótesis del punto 1 es que, si la reconstrucción sube poco, \(K(x)\) todavía puede delatar la ventana.

### 4.2 Arquitectura

El CAE de Daniela no convierte el resumen en una lista de números: lo deja como un mapa \(C\times 8\times 8\), que conserva qué parte de la imagen es cada celda (`docs/daniela.md`, sección 4.4). El VAE hace lo mismo. Pasarlo a una lista obligaría a cambiar la red y añadiría otra diferencia con el CAE, además del KL.

| Bloque | Qué hace | Forma de salida |
| :--- | :--- | :--- |
| Entrada | espectrograma con z-score de Train \(H_0\) | \(B\times 1\times 64\times 64\) |
| Codificador | el mismo del CAE: tres convoluciones, BatchNorm, ReLU, max-pool | \(B\times C\times 8\times 8\) |
| Cabeza \(\mu\) | convolución \(1\times 1\) | \(B\times C\times 8\times 8\) |
| Cabeza \(\log\sigma^2\) | convolución \(1\times 1\) | \(B\times C\times 8\times 8\) |
| Latente de partida | \(C=64\), el mismo valor de partida del CAE | 4 096 celdas |
| Decodificador | el mismo del CAE: tres convoluciones transpuestas, salida lineal | \(B\times 1\times 64\times 64\) |

Las dos «cabezas» son las capas que producen la media y la varianza. Son convoluciones \(1\times 1\), que trabajan celda por celda y no mezclan vecinas. Es la forma habitual cuando el resumen es un mapa (Cisotto et al., 2024, sección 3.3), y permite dejar el decodificador idéntico al del CAE. Esa elección es **decisión de este informe**.

Al entrenar, \(z\) se sortea como en el punto 2 de la sección anterior. Al puntuar una ventana nueva no hay sorteo: se usa \(z=\mu(x)\). Así la misma ventana da siempre la misma puntuación y basta una pasada por la red.

## 5. Qué hace el modelo con esas entradas

- **Qué aprende de lo normal.** A rehacer bien los espectrogramas normales y a darles resúmenes parecidos a una gaussiana estándar.
- **Componentes de la puntuación:**
  - \(R(x)\): error cuadrático medio entre \(x\) y la reconstrucción desde \(\mu(x)\).
  - \(K(x)\): \(\mathrm{KL}(q(z\mid x)\parallel N(0,I))\) de esa ventana, sumado sobre las celdas del mapa.
- **Puntuación combinada.** \(s(x)=\hat z_R(x)+\lambda\cdot\hat z_K(x)\). Es la suma de las dos pistas. Antes de sumarlas se llevan a la misma escala, porque si no la de números más grandes taparía a la otra. Para eso, a cada una se le resta su media y se divide entre su desviación, medidas sobre Train \(H_0\) de esa semilla; el resultado es \(\hat z\). La validación normal no se usa aquí: queda para el umbral. Esta puntuación es **decisión de este informe**.
- **Mapa auxiliar.** \(\lvert x-\hat x\rvert\) muestra en qué celdas falló la reconstrucción. No entra a la regla de decisión.
- **Variante fuera de esta etapa.** An y Cho (2015) sortean \(z\) varias veces por ventana y promedian. Con \(L\) sorteos, el decodificador trabaja \(L\) veces y la decisión tarda más. Queda como trabajo futuro.
- **Decisión.** \(s(x)\) se compara con el umbral de `docs/contrato.md`, cláusula 8.

## 6. Hiperparámetros a comparar

El procedimiento y el número de intentos son los de `docs/contrato.md`, cláusula 9. Aquí va lo propio del VAE: qué se busca, en qué rango y por qué. El VAE busca su propio ancho y su propia tasa. Los que gana el CAE se eligen para otra pérdida, sin KL, y no tienen por qué servir aquí.

| Hiperparámetro | Receta de partida | Rango | Origen (cláusula 17) |
| :--- | :--- | :--- | :--- |
| Canales del latente \(C\) | 64 | 8, 16, 32, 64, 128 | Buscado |
| Tasa de aprendizaje (Adam) | \(10^{-3}\) | \(10^{-4}\) a \(3\cdot 10^{-3}\), en escala logarítmica | Buscado |
| \(\beta\) | 1 | \(10^{-3}\) a 4, en escala logarítmica | Buscado |
| \(\lambda\) | 1 | 0; 0,5; 1; 2 | Buscado |
| Codificador, decodificador y salida lineal | los del CAE | — | Heredado con argumento: `docs/daniela.md`, sección 4.4, y sección 4.2 de este archivo |
| Lote, paciencia y tope de épocas | por acordar con Daniela | — | **Pendiente.** Tienen que ser iguales en el CAE y el VAE |

Los rangos son **decisión de este informe**.

**Por qué \(C\) va de 8 a 128.** \(C\) decide cuánto cabe en el resumen. La imagen tiene 4 096 celdas. Con \(C=8\) el resumen tiene 512 números, 8 veces menos que la imagen, y la red está obligada a quedarse con lo importante. Con \(C=64\) mide lo mismo que la imagen, y con \(C=128\), el doble. En el VAE, un resumen grande no significa que la red pueda copiar sin costo, porque el KL cobra por cada celda que se usa. Por eso tiene sentido probar también los anchos grandes. Los valores van de doble en doble porque pasar de 64 a 65 canales casi no cambia nada.

**Por qué la tasa va de \(10^{-4}\) a \(3\cdot 10^{-3}\).** La tasa decide el tamaño de cada paso del entrenamiento. El rango incluye las dos que prueba el CAE, \(10^{-4}\) y \(10^{-3}\), y deja algo de margen por arriba. Una tasa mucho mayor puede hacer que la pérdida salte en vez de bajar.

**Por qué \(\beta\) va de \(10^{-3}\) a 4.** Un mismo \(\beta\) aprieta más o menos según el tamaño del resumen y de la imagen. Para comparar redes distintas, Higgins et al. (2017, sección A.6) usan \(\beta_{norm}=\beta M/N\), donde \(M\) es el tamaño del resumen y \(N\) el de la entrada.

- En sus formas 2D, con \(\beta=4\), \(M=10\) y \(N=4\,096\), sale \(\beta_{norm}\approx 0{,}01\).
- Con nuestra receta de partida, \(M=N=4\,096\), así que \(\beta_{norm}=\beta\). Copiar su \(\beta=4\) apretaría unas 400 veces más que en su trabajo.

El valor equivalente al suyo, aquí, es \(\beta\approx 0{,}01\). El rango lo incluye, deja un factor 10 por debajo y llega hasta 4, pasando por \(\beta=1\), el VAE original. La escala es logarítmica para que los valores pequeños se prueben tanto como los grandes. De ese artículo se toma la forma de comparar, no el valor: sus autores buscaban separar los factores que forman una imagen, no detectar anomalías. El cálculo supone que el error y el KL se suman dentro de cada ventana, como en la sección 2, punto 4.

**Por qué \(\lambda\) puede valer 0; 0,5; 1 o 2.** Con \(\lambda=0\) la puntuación usa solo la reconstrucción. Los otros tres dan a la rareza del resumen la mitad del peso, el mismo o el doble. Así se responde si \(K(x)\) ayuda y, si ayuda, cuánto conviene que pese. Cambiar \(\lambda\) no exige reentrenar, porque solo afecta a la puntuación. Aun así, cada intento prueba un solo valor: probar los cuatro daría al VAE más opciones que a los demás modelos.

**Qué es «más simple» en este modelo.** Lo pide `docs/contrato.md`, cláusula 10, para elegir entre configuraciones casi iguales. Primero va la que tiene \(\lambda=0\), porque puntúa con una sola pista. Después, la de menor \(C\), porque tiene menos parámetros.

## 6.1 Desarrollo del modelo

1. Kingma, D. P. y Welling, M. (2014). Auto-encoding variational Bayes. *International Conference on Learning Representations (ICLR)*. https://arxiv.org/abs/1312.6114
2. Higgins, I., Matthey, L., Pal, A., Burgess, C., Glorot, X., Botvinick, M., Mohamed, S. y Lerchner, A. (2017). \(\beta\)-VAE: Learning basic visual concepts with a constrained variational framework. *International Conference on Learning Representations (ICLR)*. https://openreview.net/forum?id=Sy2fzU9gl
3. An, J. y Cho, S. (2015). *Variational Autoencoder based Anomaly Detection using Reconstruction Probability*. Special Lecture on IE, SNU Data Mining Center. http://dm.snu.ac.kr/static/docs/TR/SNUDM-TR-2015-03.pdf
4. Xu, J., Tian, Y., Yuan, S. y Liu, N. (2021). Noise attention based spectrum anomaly detection method for unauthorized bands. arXiv:2104.08517. https://arxiv.org/abs/2104.08517
5. Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S. y Liu, N. (2022). Unsupervised spectrum anomaly detection method for unauthorized bands. *Space: Science & Technology*, 2022, 9865016. https://doi.org/10.34133/2022/9865016
6. Gheban, B. G., Nelega, R., Kovacs, G., Zamfirescu, C. y Pușchiță, E. (2026). Unsupervised anomaly detection in RF spectrograms using a hybrid \(\beta\)-VAE framework. *International Conference on Advanced Scientific Computing (ICASC)*. https://doi.org/10.1109/ICASC71360.2026.11815723
7. Takács, S. L. y Kajdy, K. (2026). Convolutional and variational autoencoders with supervised classifiers for RF spectrum anomaly detection. *Infocommunications Journal*, 18(2), 55–60. https://doi.org/10.36244/ICJ.2026.2.7

## 7. Cómo se valida

El umbral, el procedimiento de búsqueda, las semillas y el uso de la prueba son los comunes: `docs/contrato.md`, cláusulas 3.4, 8, 9, 10 y 13, y `docs/fabian.md`. En este modelo, lo que no se puede elegir mirando la prueba es \(C\), la tasa, \(\beta\), \(\lambda\), \(\tau\) y la época.

**Qué saldría mal con una sola corrida.**

- En los VAE, la inicialización y el muestreo de \(z\) durante el entrenamiento hacen variar el resultado entre semillas.
- Con una sola corrida no se sabe si una ventaja frente al CAE es real o es la varianza de esa semilla.
- La comparación VAE frente a CAE es justamente la pregunta que este modelo agrega (Parte II, punto 2).

## 8. Costo

- **Parámetros.** Los del CAE, más dos convoluciones \(1\times 1\) de \(C\) canales a \(C\) canales. Con \(C=64\), cada cabeza suma \(64\times 64+64=4\,160\) pesos, y las dos suman 8 320. El CAE de partida tiene 33 969 parámetros, contados sobre la arquitectura de `docs/daniela.md`, sección 4.4. El VAE queda en 42 289. Se recuentan con el código (`docs/contrato.md`, cláusula 14).
- **Latencia.** Se mide como fija `docs/contrato.md`, cláusula 12. En el VAE se espera casi la misma que en el CAE, porque se usa \(\mu\) sin sortear y basta una pasada. Lo que añade es el cálculo de \(K(x)\) y la suma de las dos pistas. Todavía no está medida.
- **Memoria y tiempo de ajuste.** Se miden por corrida, con el registro que define `docs/fabian.md`.
- **Hipótesis que se comprueba.** El VAE pierde en latencia frente a los modelos tabulares (detector de energía, PCA e Isolation Forest). Se comprueba con la latencia mediana por ventana. Si la diferencia no aparece, el informe lo dice.
- **¿Cabe en una decisión por ventana?** Sí, si la latencia queda por debajo de lo que dura una ventana (`docs/contrato.md`, cláusula 3.1). Se reporta el cociente latencia / duración de ventana.

## 9. Cómo responde al problema original

El VAE se entrena sin ninguna etiqueta de ataque. Por cada ventana da una puntuación \(s(x)\), que junta el error de reconstrucción y la rareza del resumen, y la compara con el umbral común. Eso responde a las tres exigencias del tema 3: decisión por ventana, sin conocer el ataque de antemano y con una señal adicional para cuando el INR baja.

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
| Entrada y normalización | `docs/contrato.md`, cláusulas 5 y 6 |
| Particiones e INR | `docs/contrato.md`, cláusula 3 |
| Ejemplos del banco | `docs/ruben.md`, sección 13 |
| Umbral, búsqueda, selección y semillas | `docs/contrato.md`, cláusulas 8, 9, 10 y 13; `docs/fabian.md` |
| Forma de normalizar \(\beta\) por el tamaño del latente y de la entrada | Higgins et al. (2017), sección A.6 |
| Rangos de \(C\), tasa, \(\beta\) y \(\lambda\); \(s(x)=\hat z_R+\lambda\cdot\hat z_K\); \(\mu\) sin muestrear | **Decisión de este informe** |

**Resultados.** Todavía no hay corridas. Cuando existan, cada cifra de este modelo apunta a la corrida: modelo, semilla, partición y métrica, tal como las define `docs/fabian.md`.

**Fila del VAE en la tabla de los seis modelos.** Está en `docs/kendry.md`, sección 2, «Tabla de los seis modelos».

---

# Parte II. Cómo se valida y cómo se elige el modelo

Este plan de análisis se aplica a las repeticiones que produce el protocolo de `docs/fabian.md`. Se escribe antes de tener resultados y no se cambia después de ver el test. Los valores comunes (métrica principal y bloques) están en `docs/contrato.md`, cláusula 11; aquí se explica por qué son esos y cómo se usan.

## 1. Dentro de cada modelo

- **Qué se reporta.** Para cada modelo, métrica, INR y tipo de ataque: media, desviación estándar e intervalo de confianza al 95 % sobre las semillas 1 a 10.
- **Cómo se calcula el intervalo.** Con bootstrap percentil: se toman las 10 cifras, se vuelven a sortear 10 000 veces con repetición, y se mira entre qué valores cae el 95 % central de las medias (Efron y Tibshirani, 1993). Se usa porque con 10 semillas no se puede suponer que los datos sigan una gaussiana. Demšar (2006, sección 3.1) desaconseja el \(t\) pareado en esa situación. El intervalo dice cuánta incertidumbre tiene cada modelo; si dos modelos son distintos lo deciden las pruebas del punto 2.
- **Semillas que discrepan.** Si una semilla se aparta mucho del resto, se muestra en el informe. No se descarta.
- **Qué no se hace.** Publicar la semilla que salió mejor.

## 2. Entre modelos

- **Primera pregunta: ¿hay alguna diferencia entre los seis?** La responde el test de Friedman (Friedman, 1937). En cada condición ordena los modelos del mejor al peor y después mira si las posiciones medias se separan más de lo que daría el azar. Compara posiciones, no valores, así que no supone una gaussiana (Demšar, 2006, sección 3.2.2). Se aplica a la métrica principal (punto 3), con nivel de significación \(\alpha=0{,}05\), **decisión de este informe**. Como regla práctica, Demšar pide más de 10 condiciones y más de 5 modelos. Aquí hay \(N=18\) condiciones y \(k=6\) modelos.
- **Segunda pregunta: ¿cuáles se diferencian?** Solo se hace si Friedman encuentra diferencias. La responde Nemenyi (Nemenyi, 1963), con el diagrama de diferencias críticas (Demšar, 2006). Dos modelos son distintos si sus posiciones medias se separan más que

  \[
  \mathrm{CD}=q_\alpha\cdot\sqrt{\frac{k(k+1)}{6N}},
  \]

  con \(k=6\) modelos, \(N=\) número de bloques y \(q_{0{,}05}=2{,}850\) para \(k=6\) (Demšar, 2006, tabla 5a).

- **Por qué esos bloques.** Un bloque es cada una de las condiciones en las que se ordenan los modelos, y los 18 están en `docs/contrato.md`, cláusula 11. Demšar (2006) usa un conjunto de datos distinto como bloque. Aquí hay un solo banco, así que cada combinación de INR bajo y familia hace ese papel. Las semillas no sirven como bloques: cada una repite el mismo canal con otro azar, y no son diez problemas distintos. Esta definición es **decisión de este informe**.
  - Con \(N=18\), \(\mathrm{CD}\approx 2{,}850\cdot\sqrt{42/108}\approx 1{,}78\) rangos.
- **Dos comparaciones propias de este modelo.** VAE frente a CAE, y VAE frente a MARSS. Se usa Wilcoxon de rangos con signo, que compara dos modelos condición por condición (Wilcoxon, 1945; Demšar, 2006, sección 3.1). Hacer dos pruebas da dos oportunidades de equivocarse, y la corrección de Holm lo compensa (Holm, 1979).

## 3. Métrica principal y métricas de apoyo

| Métrica | Papel | Definición en este informe |
| --- | --- | --- |
| \(P_d\) a INR bajo con \(P_{fa}=1\,\%\) | **Principal** (entra a Friedman y a la tabla ponderada) | `docs/contrato.md`, cláusula 11 |
| \(P_d\) a INR bajo con \(P_{fa}=5\,\%\) | Principal, informe repetido | La misma definición con el umbral del 5 %. Se repiten Friedman y Nemenyi. Si la conclusión cambia respecto del 1 %, el informe lo dice; la decisión sigue tomándose al 1 % |
| Curva \(P_d\) vs INR (\(P_{fa}=1\,\%\) y \(5\,\%\)) | Gráfica principal | Una curva por modelo, con la banda del intervalo de confianza; una figura por tipo de ataque y por \(P_{fa}\) |
| AUC-ROC y AUC-PR | Apoyo | Calidad de la puntuación sin depender del umbral. AUC-PR por el desbalance (Davis y Goadrich, 2006). Las dos entran al registro de `docs/fabian.md`, paso 9 |
| \(P_{fa}\) medida en el test | Apoyo y criterio | Comprueba que el umbral del 1 % se cumple fuera de la validación |
| Latencia por ventana, memoria, tiempo de ajuste, n.º de parámetros | Apoyo y criterio | Latencia: `docs/contrato.md`, cláusula 12. Parámetros: cláusula 14. El resto, con el registro de `docs/fabian.md` |
| Caída a ataques no vistos | Criterio de generalización | `docs/contrato.md`, cláusula 11 |

## 4. Regla de decisión, escrita antes de los resultados

**Tabla ponderada.** Los pesos son **decisión de este informe** y vienen del documento de apoyo:

| Criterio | Peso | Métrica | Sentido |
| --- | --- | --- | --- |
| Detección a INR bajo | 50 % | Métrica principal | Mayor es mejor |
| Falsas alarmas | 20 % | \(P_{fa}\) medida en el test | Menor es mejor |
| Latencia | 20 % | Mediana de `docs/contrato.md`, cláusula 12, en escala \(\log_{10}\) | Menor es mejor |
| Generalización | 10 % | Cociente no vistos / desarrollo | Mayor es mejor |

**Normalización.**

- Los criterios vienen en unidades distintas, así que cada uno se lleva a una escala de 0 a 1 con min-max: el peor de los seis modelos vale 0 y el mejor vale 1.
- Donde «menor es mejor», la escala se invierte (\(1-\) valor normalizado).
- La latencia se pasa antes a \(\log_{10}\), porque un modelo puede tardar cientos de veces más que otro y aplastaría las diferencias entre los demás.
- Total = suma ponderada.

**Ranking promedio.** Para cada condición (INR \(\times\) ataque) se ordenan los modelos por la métrica principal y se promedia el rango. Sirve para ver si el ganador de la tabla ponderada pierde en un escenario concreto. Si pierde, el informe lo dice.

**Sensibilidad.** Se recalcula el total moviendo cada peso \(\pm 10\) puntos. Solo se informa si el ganador cambia. No sirve para elegir otros pesos.

**Regla final.**

1. Gana el modelo con mayor total, **solo si** en la métrica principal Nemenyi lo separa del segundo. En los pares VAE–CAE y VAE–MARSS, la separación la dice Wilcoxon con Holm.
2. Si esa prueba no separa al primero del segundo, el informe reporta **empate** y recomienda el más barato en latencia y memoria.

Los intervalos bootstrap de cada modelo se muestran siempre, pero que dos se solapen no significa empate. Los seis modelos ven las mismas ventanas, así que hay que mirar la diferencia entre ellos en cada condición, no cada media por separado (Cumming y Finch, 2005, regla 5; Demšar, 2006, sección 3.1). Dos intervalos pueden solaparse aunque un modelo gane casi siempre al otro.

## 5. Qué queda fuera de la decisión

- Elegir el modelo por su mejor corrida o su mejor semilla.
- Cambiar pesos, umbral, \(\alpha\) o bloques después de ver el test.
- Declarar ganador cuando la prueba no separa a los modelos.
- Usar ataques no vistos para elegir hiperparámetros, umbral o pesos.

## 6. Riesgos y la comprobación que hace el experimento

| Riesgo (del documento de apoyo) | Comprobación concreta |
| --- | --- |
| Sesgo de simular todos los ataques: con todo sintético, los modelos parecen demasiado buenos | **Límite declarado: el experimento no lo comprueba.** No hay prueba con señal real (`docs/contrato.md`, cláusula 3.7), y el informe no generaliza las cifras más allá del simulador. La comparación entre los seis modelos es a igual banco, pero el orden entre ellos también podría cambiar con señal real |
| Fuga de una ventana de ataque, o de ventanas vecinas, hacia el entrenamiento | Antes de la primera corrida se comprueba por código que el banco cumple `docs/contrato.md`, cláusulas 2 y 3.4: (a) ningún identificador de ventana de la prueba aparece en `train` ni en `val`; (b) las ventanas no comparten muestras y las particiones normales siguen el orden fijado; (c) `train` y `val` no contienen ataques, y `dev_ataques` no entra al umbral ni a la prueba. Si algo falla, se corrige y no se corre nada |
| Umbral distinto entre modelos | Para cada modelo, semilla y objetivo (1 % y 5 %), se calcula la \(P_{fa}\) medida sobre las ventanas normales del test con su intervalo binomial exacto de Clopper–Pearson al 95 % (Clopper y Pearson, 1934). Si el objetivo queda fuera de ese intervalo, el modelo se marca en la tabla final como «umbral no cumplido», y su \(P_d\) se lee con esa advertencia |
| Deriva de lo normal entre tramos | El orden temporal de las ventanas es el de `docs/contrato.md`, cláusula 2. Se parten `val` y `test_normal` en bloques consecutivos de igual número de ventanas, y se grafica la \(P_{fa}\) de cada modelo por bloque con su intervalo de Clopper–Pearson. Como las ventanas vecinas se parecen, ese intervalo queda más estrecho de lo real y sirve de guía, no de prueba. Si la \(P_{fa}\) sube de forma sistemática en los bloques más alejados del entrenamiento, se informa como deriva |

---

## Decisiones de este informe que fija este archivo

| Decisión | Valor | Por qué |
| --- | --- | --- |
| Modelo 6 | VAE | Comparación limpia con el CAE y entrenamiento estable (Parte I) |
| Latente del VAE | Mapa \(C\times 8\times 8\), cabezas \(1\times 1\), salida lineal | Mismo codificador y decodificador que el CAE; en la arquitectura solo cambia el centro |
| Búsqueda del VAE | \(C\), tasa, \(\beta\) y \(\lambda\) propios, con los rangos de la Parte I, sección 6 | Los valores del CAE se eligen para otra pérdida |
| Estandarización de \(R\) y \(K\) | Train \(H_0\) | La validación queda para el umbral |
| An y Cho | Trabajo futuro | Multiplica la latencia por \(L\) |
| Nivel de significación | \(\alpha=0{,}05\) | Valor convencional, fijado antes de correr |
| Bloques de Friedman | `docs/contrato.md`, cláusula 11 | Un solo banco; las semillas no son conjuntos independientes |
| Intervalos | Bootstrap percentil al 95 % | Pocas semillas, sin suponer normalidad |
| Pesos de la tabla | 50 / 20 / 20 / 10 | Tomados del documento de apoyo y marcados como decisión |
| Normalización | Min-max; latencia en \(\log_{10}\) | Parte II, punto 4 |
| Regla de empate | Si Nemenyi no separa al primero del segundo: empate, se recomienda el de menor costo | Parte II, punto 4. El solape de intervalos se muestra y no veta solo |
| Comprobación del umbral | Intervalo de Clopper–Pearson al 95 % sobre la \(P_{fa}\) del test | Parte II, punto 6 |
| Puntuación del VAE | \(s(x)=\hat z_R+\lambda\cdot\hat z_K\), con \(\mu\) sin muestrear | Parte I, punto 5 |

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
