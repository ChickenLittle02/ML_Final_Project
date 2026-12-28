# Representación de datos y autoencoder convolucional (CAE), modelo 5

Este archivo cierra la representación que leen los seis modelos: el espectrograma \(64 \times 64\), el vector de 12 características y la regla de normalización. También cierra la ficha del modelo 5, el autoencoder convolucional. El dataset lo cierra `docs/ruben.md`. El umbral, las semillas y el barrido los cierra `docs/fabian.md`. La prueba estadística y la regla para elegir el modelo las cierra `docs/diego.md`.

La receta del espectrograma es la del generador `1.2`, secciones 7.3 y 8 de `docs/ruben.md`. El banco que está en disco sigue siendo el `1.1`. Este pipeline lee los espectrogramas ya guardados. Cuando se regenere el banco `1.2`, se leen los archivos nuevos, con la misma receta.

---

## 1. Marco general

El proyecto vigila un canal Wi-Fi cubano de 2,4 GHz y avisa cuando aparece una interferencia. La decisión es por ventana. El modelo no conoce de antemano la forma del ataque. La interferencia puede quedar al nivel del ruido o por debajo.

### 1.1 Hipótesis

La definición de lo normal la cierra `docs/ruben.md`, sección 4. Para cada ventana \(x[n]\):

\[
\begin{cases}
H_0: x[n] = s_{\text{leg}}[n] + w[n], & \text{tráfico legal más ruido, o silencio} \\
H_1: x[n] = s_{\text{leg}}[n] + s_{\text{anóm}}[n] + w[n], & \text{aparece una interferencia o anomalía}
\end{cases}
\]

\(w[n]\) es el ruido del receptor. \(s_{\text{leg}}[n]\) es el tráfico legal del canal: Wi-Fi, corto alcance autorizado o control legal de drones. En una ventana de silencio vale cero. El silencio forma parte de \(H_0\). El tráfico legal también forma parte de \(H_0\): si lo normal fuera solo ruido, cualquier Wi-Fi cotidiano dispararía una alarma.

### 1.2 Por qué hace falta aprendizaje no supervisado

El argumento completo lo escribe Kendry, en `docs/kendry.md`, sección 2. Aquí basta esto: el entrenamiento usa solo ventanas normales. Los ataques no entran al ajuste. Una ventana se marca anómala cuando se aleja de lo que el modelo aprendió como normal.

### 1.3 Por qué no basta la energía de toda la ventana

Tandra y Sahai (2008) mostraron que, si el nivel de ruido no se conoce con exactitud, el detector de energía deja de ser fiable por debajo de cierto nivel. En este banco la magnitud del barrido es el INR del ataque, no el SNR de todo el canal (`docs/ruben.md`, sección 6). La representación de este archivo entrega el espectrograma y un vector de características, para que los modelos puedan mirar la forma del espectro y no solo la potencia total.

---

## 2. Pipeline único: de la ventana al modelo

Los seis modelos parten de la misma ventana. El espectrograma se calcula una vez, al generar el banco, y se guarda. Este pipeline lo lee. No vuelve a calcular otra STFT, otro solape ni otra reducción.

```
I/Q de 65 536 muestras, 20 MS/s, sin solape entre ventanas
                    │
                    ▼
     Espectrograma ya guardado, 64 × 64
     STFT 256, Hann, sin solape
     suma de 4 franjas, máximo de 4 tiempos
     dB − piso de Train H0 de esa semilla
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
 imagen 64 × 64            12 características
 z-score de Train H0       potencia lineal
        │                  z-score de Train H0
        │                       │
   CAE, VAE, MARSS     PCA, Isolation Forest
                                │
                    detector de energía:
                    potencia total y 4 subbandas,
                    en dB sobre el piso, sin z-score
```

### 2.1 Qué se lee y de dónde sale

1. **Ventana.** Cada ventana tiene \(N = 65\,536\) muestras I/Q, a \(f_s = 20\) millones de muestras por segundo, y dura 3,2768 ms. No hay solape entre ventanas (`docs/ruben.md`, sección 3).
2. **Espectrograma guardado.** El generador ya aplicó la receta de `docs/ruben.md`, sección 8:
   - STFT de 256 muestras, ventana de Hann, sin solape. Salen 256 espectros de 12,8 µs.
   - En frecuencia se suma la potencia lineal de grupos de 4 franjas. Quedan 64 franjas de 312,5 kHz.
   - En tiempo se conserva el máximo de cada grupo de 4 espectros. Quedan 64 columnas de 51,2 µs.
   - Se pasa a dB y se resta el piso de cada franja. Ese piso se estima solo con Train \(H_0\), en la misma rejilla de 51,2 µs, como cierra `docs/ruben.md`, sección 7.3.
3. **Unidades de la imagen.** El archivo `*_spec.npy` queda en dB sobre el piso. 0 dB es el piso. Un valor positivo es una señal por encima del ruido. Un valor negativo es una celda por debajo del piso de esa franja.
4. **Dos salidas.** De ese mismo espectrograma salen la imagen y el vector. Nadie recalcula la STFT en cada intento (`docs/fabian.md`).

Xu et al. (2021) detectan anomalías en 2,4 GHz con espectrogramas de \(64 \times 64\) y STFT sin solape. De ese trabajo se toma el tamaño y el no solape. El operador de reducción lo cierra este informe: suma en frecuencia y máximo en tiempo (`docs/ruben.md`, sección 8.2).

### 2.2 Por qué se lee el espectrograma guardado

Si cada modelo recalculara la STFT, podría cambiar el hop, el solape o el operador de reducción. Entonces el CAE, el VAE y MARSS verían una imagen distinta de la que usa el detector de energía. El plan pide un solo pipeline.

La propuesta anterior usaba hop 128 y promediaba bloques \(4 \times 8\). Con hop 128 y 65 536 muestras salen 511 espectros, no 512. El promedio de 8 tramas reparte un pulso corto y lo baja varios dB (`docs/ruben.md`, sección 8.1). El máximo de 4 tiempos conserva el pico del pulso. El piso se estima en esa misma rejilla, para que el silencio quede cerca de 0 dB.

Pasar a dB antes de sumar o promediar también cambia la cuenta: la media de dos potencias en dB no es la potencia media. Por eso la reducción se hace en potencia lineal, y el dB entra después.

### 2.3 Normalización

Hay dos escalas, y no se mezclan.

**Imagen, para CAE, VAE y MARSS.** El espectrograma en dB sobre el piso se estandariza con z-score:

\[
z = \frac{S - \mu_0}{\sigma_0}
\]

\(\mu_0\) y \(\sigma_0\) se calculan con todas las celdas de Train \(H_0\) de esa semilla. Se congelan. Validación, `dev_ataques` y prueba usan los mismos \(\mu_0\) y \(\sigma_0\). No se normaliza cada ventana por su cuenta: eso borraría un cambio de potencia que el detector tiene que ver.

**Vector, para PCA e Isolation Forest.** Las 12 características se calculan primero en su unidad natural. Después se aplica el mismo tipo de z-score, con media y desviación de Train \(H_0\).

**Detector de energía.** Usa potencia total y cuatro subbandas, en dB sobre el piso. No se estandariza con media y desviación: restar el piso ya deja la escala (`docs/ruben.md`, sección 15.4).

El z-score no sustituye restar el piso. Primero el espectrograma queda en dB sobre el piso. Después, si el modelo lo pide, se aplica el z-score de Train \(H_0\).

### 2.4 Qué consume cada modelo

| Modelo | Nombre | Entrada | Formato |
| :--- | :--- | :--- | :--- |
| 1 | Detector de energía | Potencia | Total, 4 subbandas, o las dos juntas, en dB sobre el piso |
| 2 | Réplica de MARSS | Imagen | Tensor \(1 \times 64 \times 64\), z-score de Train \(H_0\) |
| 3 | Isolation Forest | Vector | 12 características con z-score de Train \(H_0\) |
| 4 | PCA | Vector | Las mismas 12 características, con el mismo z-score |
| 5 | CAE | Imagen | El mismo tensor que MARSS y el VAE |
| 6 | VAE | Imagen | El mismo tensor que el CAE |

El modelo 6 es el VAE de Diego (Kingma y Welling, 2014; `docs/diego.md`). El detector de energía no recibe el espectrograma entero. Recibe el subconjunto de potencia de la sección 3.3. MARSS lee el mismo tensor que el CAE y el VAE. El camino de datos y la supresión de fondo de esa réplica los cierra `docs/ruben.md`, sección 14.

### 2.5 Archivos que se guardan por semilla

Cuando exista el banco `1.2`, cada semilla deja, además del I/Q y del espectrograma:

- `*_spec.npy`: espectrograma \(64 \times 64\) en dB sobre el piso;
- `*_feat.npy`: las 12 características, sin z-score;
- `*_feat_z.npy`: las 12 características con el z-score de Train \(H_0\);
- `norm_imagen.json`: \(\mu_0\) y \(\sigma_0\) de la imagen;
- `norm_vector.json`: media y desviación de cada característica.

Hasta regenerar, el banco `1.1` ya trae `*_spec.npy`. El pipeline de representación se escribe contra la receta `1.2`. Los vectores y la normalización se calculan cuando se armen los archivos de entrenamiento, leyendo esos espectrogramas.

### 2.6 Limpieza

No se borran ventanas porque “se vean raras”. Una anomalía tiene que poder llegar al modelo. El banco generado no simula saturación de conversor (`docs/ruben.md`, sección 13.4). Si una ventana trajera un valor no finito, se declara el fallo y no se imputa en silencio.

---

## 3. Vector de 12 características

PCA e Isolation Forest leen este vector. El detector de energía lee solo el subconjunto de potencia de la sección 3.3. Las 12 características se calculan sobre el espectrograma guardado. Ninguna se diseña mirando un ataque no visto (`docs/kendry.md`, sección 3).

### 3.1 De dB a potencia lineal

El archivo está en dB sobre el piso. Las cuentas de energía, entropía, centroide y ancho se hacen en potencia lineal relativa:

\[
P(f,t) = 10^{S(f,t)/10}
\]

\(S(f,t)\) es la celda en dB. \(P(f,t) = 1\) es el piso de esa franja. El espectro de la ventana es la media en el tiempo:

\[
P(f) = \frac{1}{64} \sum_{t=1}^{64} P(f,t)
\]

La potencia de cada columna es la media en frecuencia:

\[
P(t) = \frac{1}{64} \sum_{f=1}^{64} P(f,t)
\]

### 3.2 Catálogo

Cada fila es una decisión de este informe, salvo donde se cita otra fuente. El costo es el de recorrer las 4 096 celdas o las 64 franjas.

| ID | Nombre | Cuenta | Qué ayuda a ver | Costo |
| :---: | :--- | :--- | :--- | :---: |
| F1 | Energía total | media de las 4 096 celdas \(P(f,t)\), pasada a dB: \(10\log_{10}(\overline{P})\) | subida de potencia de banda ancha | bajo |
| F2 | Elevación sobre el piso | media de \(S(f,t)\), en dB | cuánto se levanta la ventana sobre el piso ya restado | bajo |
| F3 | Entropía espectral | \(H = -\sum_f p(f)\log_2 p(f)\), con \(p(f) = P(f)/\sum P(f)\) | un tono concentra la masa; el ruido la reparte | bajo |
| F4 | Asimetría de \(P(f)\) | \(\gamma_1 = \frac{1}{F}\sum (P(f)-\mu)^3 / \sigma^3\) | un lado de la banda más cargado que el otro | bajo |
| F5 | Curtosis de \(P(f)\) | \(\gamma_2 = \frac{1}{F}\sum (P(f)-\mu)^4 / \sigma^4 - 3\) | un pico estrecho frente al resto | bajo |
| F6 | Centroide espectral | \(f_c = \sum f\, P(f) / \sum P(f)\), con \(f\) el índice de franja | desplazamiento de la masa en frecuencia | bajo |
| F7 | Ancho efectivo | \(\sqrt{\sum (f-f_c)^2 P(f) / \sum P(f)}\) | ocupación ancha o estrecha | bajo |
| F8 | Pico a promedio | \(\max_{f,t} P(f,t) / \overline{P}\) | un tono o un pulso frente a la media | bajo |
| F9 | Número de picos | franjas con \(P(f) > \mu + 3\sigma\), con \(\mu\) y \(\sigma\) de \(P(f)\) de esa misma ventana | varias rayas en la banda | bajo |
| F10 | Fracción de franjas ocupadas | fracción de franjas con \(10\log_{10} P(f) > 6\) | ocupación parcial de la banda | bajo |
| F11 | Movimiento del pico | varianza, a lo largo del tiempo, de \(\arg\max_f P(f,t)\) | un barrido mueve el pico; un tono lo deja quieto | medio |
| F12 | Factor de ráfaga | \(\max_t P(t) / \overline{P(t)}\) | ráfagas cortas frente a una ocupación estable | bajo |

F10 usa 6 dB sobre el piso. Ese umbral es el de la exploración de `docs/ruben.md`, sección 13.2: queda por encima del ruido y por debajo del Wi-Fi, que la receta pone a 20 dB. Es una decisión de este informe. El informe UIT-R SM.1880 pide un umbral por encima del ruido para medir ocupación; no fija estos 6 dB.

F9 usa la media y la desviación de esa misma ventana, solo para contar picos dentro del espectro. No es el z-score de Train \(H_0\). El z-score de Train \(H_0\) se aplica después, al vector ya calculado.

F11 ayuda a ver un barrido. No es un detector de barrido: no se ajusta con ataques de esa familia, y el barrido sigue siendo no visto.

### 3.3 Subconjunto del detector de energía

El detector de energía no lee las 12 características. Lee una de estas tres formas, y la titular se elige en la semilla 0 (`docs/ruben.md`, sección 15.4):

| Forma | Tamaño | Cuenta |
| :--- | ---: | :--- |
| Potencia total | 1 | F1 |
| Cuatro subbandas | 4 | la misma cuenta de F1 en las franjas 0–15, 16–31, 32–47 y 48–63 |
| Total y cuatro subbandas | 5 | las dos anteriores juntas |

Cada subbanda mide 5 MHz. Esa partición es de `docs/ruben.md`, sección 15.4.

### 3.4 Fuga de datos

- Las 12 características se calculan igual en cualquier ventana. Ningún umbral interno se ajusta con ataques.
- El z-score del vector y el de la imagen salen solo de Train \(H_0\).
- Mirar `dev_ataques` para elegir un hiperparámetro no mete ataques en el ajuste.
- El umbral de alarma no se elige aquí. Lo cierra `docs/fabian.md`.

---

## 4. Modelo 5. Autoencoder convolucional

El CAE comprime el espectrograma normal y lo reconstruye. La puntuación de una ventana es el error de reconstrucción. Si la ventana no se parece a lo normal, ese error sube.

### 4.1 Por qué sirve y qué se espera que permita

**Por qué sirve.** Un tono, un pulso o un barrido dejan una forma en el espectrograma. El vector de 12 números aplana esa forma. El CAE mira la imagen completa y mide qué tan mal puede rehacerla habiendo visto solo espectrogramas normales.

**Qué se espera que permita.** Se espera que marque una ventana cuya forma en tiempo y frecuencia se aleja de lo normal, también cuando el INR es bajo, si esa forma sigue visible después de restar el piso. El mapa de error puede mostrar en qué celdas falló la reconstrucción. No se espera que sea el más rápido, ni que nombre el tipo de ataque. Eso es una hipótesis para el experimento, no un resultado.

**Entrenamiento.** Solo espectrogramas normales, con la misma condición que el no supervisado de `docs/kendry.md`, sección 2.

### 4.2 Cómo funciona, en sencillo

Un restaurador solo ha visto un estilo de pintura. Si le llega un cuadro de ese estilo, lo resume y lo vuelve a pintar parecido. Si le llega un cuadro con trazos que nunca vio, lo pinta con su estilo de siempre y la diferencia se nota.

El mecanismo real es ese. El codificador baja la imagen a un resumen corto. El decodificador reconstruye la imagen a partir de ese resumen. La red se entrena para reconstruir solo lo normal. La puntuación es el error cuadrático medio entre la entrada y la reconstrucción.

### 4.3 Entrada

La entrada es el espectrograma \(64 \times 64\) de la sección 2, un canal, con el z-score de Train \(H_0\). Las unidades de partida son dB sobre el piso. Tras el z-score, la mayor parte de las celdas de Train \(H_0\) queda cerca de 0, con valores positivos y negativos.

Por eso la última capa del decodificador es lineal: entrega cualquier número real. Una sigmoide aplasta la salida al intervalo \((0, 1)\) y no puede copiar un z-score negativo ni un dB por debajo del piso.

### 4.4 Arquitectura de partida

Punto de partida, decisión de este informe:

| Bloque | Qué hace | Forma de salida |
| :--- | :--- | :--- |
| Entrada | espectrograma normalizado | \(B \times 1 \times 64 \times 64\) |
| Conv 1 | 16 filtros \(3 \times 3\), BatchNorm, ReLU, max-pool \(2 \times 2\) | \(B \times 16 \times 32 \times 32\) |
| Conv 2 | 32 filtros \(3 \times 3\), BatchNorm, ReLU, max-pool \(2 \times 2\) | \(B \times 32 \times 16 \times 16\) |
| Conv 3 | \(C\) filtros \(3 \times 3\), BatchNorm, ReLU, max-pool \(2 \times 2\) | \(B \times C \times 8 \times 8\) |
| Latente de partida | \(C = 64\) | 4 096 valores |
| Decodificador | tres convoluciones transpuestas \(2 \times 2\), paso 2 | \(B \times 1 \times 64 \times 64\) |
| Salida | lineal, sin sigmoide | misma forma que la entrada |

El VAE de Diego usa este mismo codificador y este mismo decodificador. Solo cambia el centro de la red (`docs/diego.md`).

```python
import torch
import torch.nn as nn

class ConvAutoencoder(nn.Module):
    def __init__(self, latent_channels=64):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(True),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(True),
            nn.MaxPool2d(2, 2),
            nn.Conv2d(32, latent_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(latent_channels),
            nn.ReLU(True),
            nn.MaxPool2d(2, 2),
        )
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(latent_channels, 32, kernel_size=2, stride=2),
            nn.BatchNorm2d(32),
            nn.ReLU(True),
            nn.ConvTranspose2d(32, 16, kernel_size=2, stride=2),
            nn.BatchNorm2d(16),
            nn.ReLU(True),
            nn.ConvTranspose2d(16, 1, kernel_size=2, stride=2),
        )

    def forward(self, x):
        return self.decoder(self.encoder(x))


def anomaly_score(x, x_hat):
    return torch.mean((x - x_hat) ** 2, dim=[1, 2, 3])
```

### 4.5 Puntuación

La puntuación de una ventana es

\[
s(x) = \frac{1}{64 \times 64} \sum_{f=1}^{64} \sum_{t=1}^{64} \bigl(x(f,t) - \hat{x}(f,t)\bigr)^2
\]

Una puntuación más alta significa peor reconstrucción, y en este protocolo eso es más anómalo. El mapa \(|x - \hat{x}|\) queda como lectura auxiliar: muestra en qué celdas falló la reconstrucción. La decisión por ventana usa \(s(x)\).

La pérdida de entrenamiento es el mismo error cuadrático medio, solo con ventanas normales. El optimizador de partida es Adam. La tasa de aprendizaje entra a la búsqueda.

### 4.6 Hiperparámetros, costo y latencia

La búsqueda sigue el presupuesto de `docs/fabian.md`: 6 combinaciones, cribado de un pliegue con tope de 10 épocas, y confirmación de las 4 mejores en los 5 pliegues. Se comparan:

| Hiperparámetro | Valores |
| :--- | :--- |
| Canales del latente \(C\) | 32, 64, 128 |
| Tasa de aprendizaje | \(10^{-4}\), \(10^{-3}\) |
| Parada temprana | paciencia 5, mirando solo el error de validación normal |

**Por qué \(C \in \{32, 64, 128\}\).** **Decisión de este informe.** \(C = 64\) es la receta de partida: el latente queda en \(64 \times 8 \times 8 = 4096\) valores, el mismo tamaño que la imagen. 32 pregunta si un resumen más corto basta para lo normal y deja peor reconstruido un ataque. 128 pregunta si hace falta un resumen más ancho. Por debajo de 32 el cuello de botella puede borrar también lo normal. Por encima de 128 la red puede copiar demasiado, y el error de un ataque sube poco. Tres valores caben, con las dos tasas, en 6 combinaciones.

**Por qué las tasas \(10^{-4}\) y \(10^{-3}\).** **Decisión de este informe.** Son dos pasos de Adam separados por un factor 10. \(10^{-3}\) aprende más rápido. \(10^{-4}\) da pasos más cortos y puede reconstruir con más cuidado. Una tasa intermedia, como \(3\cdot 10^{-4}\), no entra: con dos tasas y tres anchos de latente la rejilla ya cabe en el presupuesto, y el cribado de 10 épocas ya declara el límite de una tasa lenta (`docs/fabian.md`, paso 3).

Las épocas no se buscan a ciegas: se cortan cuando la validación normal deja de mejorar. El tamaño de imagen no se busca: ya es \(64 \times 64\).

Con \(C = 64\), la red de partida tiene del orden de 58 000 parámetros. Esa cifra se vuelve a contar cuando exista el código. La latencia por ventana todavía no está medida. Se medirá en la corrida, incluyendo la lectura del espectrograma y el z-score. No se escribe un tiempo de CPU o de GPU antes de esa medición.

### 4.7 Qué se guarda

Pesos del CAE, \(\mu_0\) y \(\sigma_0\) de la imagen, hiperparámetros elegidos en la semilla 0, puntuaciones de validación, umbral al 1 % y al 5 %, y la decisión por ventana en la prueba.

---

## 5. Cómo entra el CAE al protocolo común

Las particiones las cierra `docs/ruben.md`, sección 5. El umbral, las semillas, `dev_ataques` y el barrido de INR los cierra `docs/fabian.md`. La media, el intervalo, Friedman, Nemenyi y la regla para declarar un ganador los cierra `docs/diego.md`.

Para este modelo, el flujo es este:

1. En la semilla 0, leer los espectrogramas de Train \(H_0\), ajustar \(\mu_0\) y \(\sigma_0\), y elegir \(C\) y la tasa de aprendizaje con el cribado y la confirmación de Fabián y `dev_ataques`. Las épocas se cortan con parada temprana.
2. En cada semilla de evaluación, del 1 al 10, ajustar el CAE y la normalización con su Train \(H_0\).
3. Puntuar su validación normal y fijar el umbral al 1 %, y al 5 % como contraste.
4. Correr la prueba una sola vez. El barrido se informa por INR y por familia, no por SNR de todo el canal.

La semilla 0 elige hiperparámetros. Las semillas 1 a 10 dan el resultado.

### 4.8 Desarrollo del modelo

1. Masci, J., Meier, U., Cireşan, D. y Schmidhuber, J. (2011). Stacked convolutional auto-encoders for hierarchical feature extraction. *International Conference on Artificial Neural Networks (ICANN)*, LNCS 6791, 52–59. https://doi.org/10.1007/978-3-642-21735-7_7
2. Varotto, M., Valentin, S. y Tomasin, S. (2024). Detecting 5G signal jammers using spectrograms with supervised and unsupervised learning. *2024 IEEE International Conference on Communications Workshops (ICC Workshops)*. https://doi.org/10.1109/ICCWorkshops59551.2024.10615325. arXiv:2405.10331
3. Takács, S. L. y Kajdy, K. (2026). Autoencoder-based FM spectrum anomaly detection: A pipeline-level study of preprocessing, model capacity, and reconstruction scoring. *Sensors*, 26(18), 5979. https://doi.org/10.3390/s26185979
4. Takács, S. L. y Kajdy, K. (2026). Convolutional and variational autoencoders with supervised classifiers for RF spectrum anomaly detection. *Infocommunications Journal*, 18(2), 55–60. https://doi.org/10.36244/ICJ.2026.2.7
5. Tschimben, S. y Gifford, K. (2022). Anomaly detection with autoencoders for spectrum sharing and monitoring. *2022 IEEE International Workshop Technical Committee on Communications Quality and Reliability (CQR)*. https://doi.org/10.1109/CQR54764.2022.9918589

---

## 6. Referencias

1. **Garlick, E.** (2024). *Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks*. Tesis de Maestría, The University of British Columbia.
2. **Xu, J., et al.** (2021). *Noise Attention based Spectrum Anomaly Detection Method for Unauthorized Bands*. arXiv:2104.08517.
3. **Kingma, D. P., y Welling, M.** (2014). *Auto-Encoding Variational Bayes*. ICLR. https://arxiv.org/abs/1312.6114
4. **Tandra, R., y Sahai, A.** (2008). *SNR Walls for Signal Detection*. IEEE Journal of Selected Topics in Signal Processing, 2(1), 4–17.
5. **Unión Internacional de Telecomunicaciones.** *Informe UIT-R SM.1880*: medición de ocupación del espectro. El umbral de ocupación queda por encima del ruido; el informe no fija los 6 dB de F10.
6. Dataset, espectrograma, piso, bloque operativo de MARSS y detector de energía: `docs/ruben.md`, secciones 3, 4, 5, 6, 7.3, 8, 14 y 15.
7. Catálogo de ataques y no supervisado: `docs/kendry.md`, secciones 2 y 3.
8. Protocolo experimental: `docs/fabian.md`.
9. Validación estadística y modelo 6: `docs/diego.md`.
10. **Masci, J., Meier, U., Cireşan, D. y Schmidhuber, J.** (2011). Stacked convolutional auto-encoders for hierarchical feature extraction. *ICANN*, LNCS 6791, 52–59. https://doi.org/10.1007/978-3-642-21735-7_7
11. **Varotto, M., Valentin, S. y Tomasin, S.** (2024). Detecting 5G signal jammers using spectrograms with supervised and unsupervised learning. *IEEE ICC Workshops*. https://doi.org/10.1109/ICCWorkshops59551.2024.10615325
12. **Takács, S. L. y Kajdy, K.** (2026). Autoencoder-based FM spectrum anomaly detection: A pipeline-level study of preprocessing, model capacity, and reconstruction scoring. *Sensors*, 26(18), 5979. https://doi.org/10.3390/s26185979
13. **Takács, S. L. y Kajdy, K.** (2026). Convolutional and variational autoencoders with supervised classifiers for RF spectrum anomaly detection. *Infocommunications Journal*, 18(2), 55–60. https://doi.org/10.36244/ICJ.2026.2.7
14. **Tschimben, S. y Gifford, K.** (2022). Anomaly detection with autoencoders for spectrum sharing and monitoring. *IEEE CQR*. https://doi.org/10.1109/CQR54764.2022.9918589
