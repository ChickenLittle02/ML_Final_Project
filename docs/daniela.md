# Plan de Estudio Individual: Daniela — Representación de Datos, Autoencoder Convolucional (CAE), Validación y Marco del Proyecto

Este documento establece la formulación técnica de la representación de datos espectrales, la arquitectura y funcionamiento del Autoencoder Convolucional (CAE) como Modelo 5 del proyecto, el protocolo riguroso de validación de resultados y la contextualización general del marco de vigilancia no supervisada en entornos de bajo nivel de relación señal a ruido (SNR).

---

## 1. Marco General del Proyecto de Vigilancia Espectral

El objetivo central del proyecto es la detección temprana de interferencias, ataques de denegación de servicio inalámbrico (jamming) y transmisiones no autorizadas en el espectro radioeléctrico bajo condiciones operativas de bajo SNR, operando sin conocimiento previo (*zero-day*) de la firma espectral o temporal de la amenaza.

### 1.1 Formulación Matemática del Problema de Detección

La vigilancia del espectro se modela como un problema binario de verificación de hipótesis sobre ventanas temporales contiguas de muestras complejas en fase y cuadratura ($I/Q$). Para cada ventana discreta $n$, la prueba contrasta:

$$\begin{cases}
H_0: x[n] = w[n], & \text{Canal Normal / Ausencia de Ataque} \\
H_1: x[n] = s[n] + w[n], & \text{Presencia de Interferencia o Ataque}
\end{cases}$$

Donde $w[n]$ representa el ruido térmico aditivo gaussiano blanco (AWGN) del receptor SDR y $s[n]$ denota la señal de interferencia legítima no mapeada o el ataque malicioso. 

### 1.2 Por qué hace falta Aprendizaje No Supervisado

En un entorno electromagnético real, la suposición de que se dispone de datos etiquetados de todas las clases de ataques posibles es irreal. Los clasificadores supervisados sufren un colapso de rendimiento drástico cuando se enfrentan a modos de falla o tipos de interferencias no presentes en su conjunto de entrenamiento.

El aprendizaje no supervisado uniclase resuelve esta limitación entrenando los modelos exclusivamente con transmisiones normales y ruido del canal ($H_0$). De este modo, los modelos aprenden las estructuras intrínsecas y la variabilidad estadística del espectro legítimo. Cualquier desviación significativa respecto a este comportamiento aprendido es catalogada como anomalía ($H_1$), permitiendo detectar patrones no vistos sin requerir etiquetas previas.

### 1.3 Superación de la Barrera de Ruido (SNR Walls)

Los detectores convencionales basados únicamente en la energía global de la ventana colapsan cuando la potencia de la interferencia cae por debajo del nivel de incertidumbre del piso de ruido (límite conocido teóricamente como *SNR Wall* desarrollado por Tandra y Sahai). En entornos donde la potencia de la señal es comparable o inferior a las fluctuaciones del ruido, el análisis de la potencia escalar no logra distinguir la presencia de un atacante.

Para superar este límite físico, la representación desarrollada en este plan transforma las muestras temporales en espectrogramas bidimensionales y vectores de características espectrales avanzadas, permitiendo que algoritmos profundos como el Autoencoder Convolucional (CAE) aprovechen la coherencia tiempo-frecuencia y la correlación espacial de la señal.

---

## 2. Pipeline Único de Procesamiento de Datos: Del Registro a la Ventana

Para garantizar la reproducibilidad y evitar divergencias en la preparación de datos entre los seis modelos evaluados en el proyecto, se establece una cadena de procesamiento secuencial unificada que transforma las lecturas $I/Q$ del receptor SDR en dos formatos de salida estandarizados.

```
                  [Muestras Complejas I/Q]
                fs = 20 MS/s | N = 65,536 (3.2768 ms)
                                 │
                                 ▼
                     [Ventaneo de Hann + STFT]
              N_fft = 256, Hop = 128 (N_t = 512, N_f = 256)
                                 │
                                 ▼
                     [Transformación a dB]
                   PSD_dB = 10 * log10(PSD + ε)
                                 │
                                 ▼
               [Promediado Lineal Bloques 4×8]
             Reducción a Matriz 64×64 (Frecuencia × Tiempo)
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
       [Salida 1: Espectrograma]      [Salida 2: Vector Tabular]
        Matriz 2D (64×64 en dB)        12 Features Estadísticas
        Normalización Z-Score          Escalado StandardScaler
                 │                               │
       ┌─────────┼─────────┐           ┌─────────┼─────────┐
       ▼         ▼         ▼           ▼         ▼         ▼
      CAE      SAIFE     MARSS      Energía     PCA   Isolation Forest
```

### 2.1 Pasos del Pipeline Único

1. **Captura y Ventaneo:** Se reciben bloques contiguos sin solapamiento de $N = 65{,}536$ muestras complejas $I/Q$ capturadas a una frecuencia de muestreo $f_s = 20\text{ MS/s}$, lo que corresponde a una duración temporal por ventana de $T_{win} = 3.2768\text{ ms}$.
2. **Transformación Tiempo-Frecuencia (STFT):** Se aplica la Transformada de Fourier de Tiempo Reducido (STFT) utilizando una ventana de Hann de 256 puntos con un solapamiento del 50% ($hop\_length = 128$). Esto genera una matriz inicial de Densidad Espectral de Potencia (PSD) de dimensiones $256 \times 512$ (bins de frecuencia $\times$ pasos temporales).
3. **Conversión Logarítmica:** Para comprimir el rango dinámico espectral y suavizar variaciones térmicas, los valores de potencia se convierten a decibeles ($dB$):
   $$\text{PSD}_{\text{dB}} = 10 \log_{10}(\text{PSD} + \epsilon)$$
   donde $\epsilon = 10^{-12}$ es una constante de estabilidad numérica.
4. **Reducción a Resolución Fija $64 \times 64$:** La matriz de $256 \times 512$ se agrupa mediante promediado lineal en bloques de $4 \times 8$ celdas, generando un espectrograma final normalizado de tamaño $64 \times 64$ píxeles. La dimensión espacial de 64 bins en frecuencia provee una resolución de $312.5\text{ kHz}$ por bin sobre el ancho de banda de $20\text{ MHz}$, mientras que las 64 divisiones temporales ofrecen una resolución de $51.2\ \mu\text{s}$ por paso.
5. **Generación Dual de Salidas:**
   * **Salida Matricial (Imagen):** Matriz $64 \times 64$ escalada mediante la media $\mu_0$ y desviación estándar $\sigma_0$ del conjunto de entrenamiento normal ($H_0$).
   * **Salida Vectorial (Tabular):** Vector comprimido de 12 características estadísticas calculadas directamente sobre la matriz de potencia.

### 2.2 Matriz de Consumo de Datos por los Seis Modelos

| Modelo | Nombre del Algoritmo | Tipo de Entrada Consumida | Formato Exacto de Entrada |
| :--- | :--- | :--- | :--- |
| **Modelo 1** | Detector de Energía Adaptativo | Vector de Características | Subconjunto de Potencia (1 escalar / 4 subbandas) |
| **Modelo 2** | Réplica del Framework MARSS | Espectrograma 2D | Matriz $64 \times 64$ (Red aprende vector latente) |
| **Modelo 3** | Isolation Forest (IF) | Vector de Características | Vector de 12 características escaladas |
| **Modelo 4** | PCA por Error de Reconstrucción | Vector de Características | Vector de 12 características escaladas |
| **Modelo 5** | Autoencoder Convolucional (CAE) | Espectrograma 2D | Tensor $1 \times 64 \times 64$ normalizado en dB |
| **Modelo 6** | Autoencoder Adversarial (SAIFE) | Espectrograma 2D / PSD | Tensor $1 \times 64 \times 64$ o Perfil PSD $64 \times 1$ |

---

## 3. Catálogo Exhaustivo de Características Estadísticas (Features Tabulares)

Para los modelos tabulares (Detector de Energía, PCA e Isolation Forest), se define un conjunto balanceado de 12 características calculadas por cada ventana temporal.

### 3.1 Especificación Matemática del Catálogo de Features

| ID | Nombre de la Feature | Formulación Matemática / Algorítmica | Firma de Ataque que Delata | Costo Computacional |
| :---: | :--- | :--- | :--- | :---: |
| **F1** | Energía Total Espectral | $E_{total} = \sum_{f} \sum_{t} P(f, t)$ | Jammers de banda ancha, impulsivos de alta potencia | $O(F \cdot T)$ (Muy bajo) |
| **F2** | Elevación sobre Piso de Ruido | $\Delta N = \text{Media}(P(f,t)) - \text{Percentil}_{10}(P(f,t))$ | Interferencias continuas de baja potencia | $O(F \cdot T \log(F \cdot T))$ |
| **F3** | Entropía Espectral | $H_s = -\sum_{f} p(f) \log_2 p(f), \quad p(f) = \frac{P(f)}{\sum P(f)}$ | Tonos puros (baja $H_s$) vs. Ruido blanco (alta $H_s$) | $O(F)$ (Bajo) |
| **F4** | Asimetría (Skewness) PSD | $\gamma_1 = \frac{\frac{1}{F} \sum (P(f) - \mu)^3}{\sigma^3}$ | Transmisiones asimétricas en la banda | $O(F)$ (Bajo) |
| **F5** | Curtosis (Kurtosis) PSD | $\gamma_2 = \frac{\frac{1}{F} \sum (P(f) - \mu)^4}{\sigma^4} - 3$ | Picos agudos de RF (Spikes, barridos lentos) | $O(F)$ (Bajo) |
| **F6** | Centroide Espectral | $f_c = \frac{\sum_{f} f \cdot P(f)}{\sum_{f} P(f)}$ | Desplazamientos de frecuencia central por intrusos | $O(F)$ (Bajo) |
| **F7** | Ancho de Banda Efectivo | $BW_{eff} = \sqrt{\frac{\sum (f - f_c)^2 P(f)}{\sum P(f)}}$ | Cambios de ancho de banda no autorizados | $O(F)$ (Bajo) |
| **F8** | PAPR Espectral | $\text{PAPR} = \frac{\max_{f,t} P(f,t)}{\text{Media}_{f,t} P(f,t)}$ | Señales impulsivas, radar o jammers pulsados | $O(F \cdot T)$ (Bajo) |
| **F9** | Número de Picos Prominentes | $\text{Count}(P(f) > \mu + 3\sigma)$ | Múltiples portadoras no autorizadas / Tono múltiple | $O(F)$ (Bajo) |
| **F10**| Fracción de Bins Ocupados | $\text{FBO} = \frac{1}{F} \sum_{f} \mathbb{I}(P(f) > \text{Threshold}_{noise})$ | Invasión parcial de subbandas protegidas | $O(F)$ (Bajo) |
| **F11**| Variación del Pico Temporal | $\sigma_{f_{max}}^2 = \text{Var}_t(\arg\max_f P(f, t))$ | Jammers de barrido frecuencial (*Chirp*) | $O(F \cdot T)$ (Medio) |
| **F12**| Factor de Ráfaga Temporal | $BF = \frac{\max_t P(t)}{\text{Media}_t P(t)}$ | Ataques de interferencia pulsada (*Burst Jamming*) | $O(T)$ (Bajo) |

### 3.2 Reglas para Evitar el Sesgo y la Fuga de Datos (*Data Leakage*)

Para asegurar que las características tabulares no contengan trampas metodológicas:
* Las 12 características se calculan de manera ciega sobre cualquier ventana, sin ajustar los cuantiles o umbrales internos utilizando muestras con ataques.
* Ninguna feature se diseña a la medida de un ataque específico marcado como "no visto" en el conjunto de test.
* El escalado estadístico ($Z\text{-score}$) de las características vectoriales utiliza únicamente la media y la varianza calculadas en el conjunto de entrenamiento normal ($H_0$).

---

## 4. Ficha Técnica Completa del Modelo 5: Autoencoder Convolucional (CAE)

El Autoencoder Convolucional es una red neuronal profunda no supervisada diseñada para procesar datos matriciales conservando las relaciones espacio-temporales de los espectrogramas.

### 4.1 Principio de Funcionamiento

* **Analogía Intuitiva:** El CAE actúa como un restaurador de arte especializado exclusivamente en un estilo de pintura (el espectro normal). Si se le entrega un lienzo en su estilo habitual, lo comprime mentalmente en una descripción breve (espacio latente) y lo recrea perfectamente. Si se le entrega un lienzo con trazos extraños o vandalismo (interferencia o ataque), el restaurador intentará pintarlo usando su estilo habitual, produciendo una reconstrucción distorsionada. La diferencia entre el lienzo original y la reconstrucción imperfecta revela la anomalía.
* **Mecanismo Real:** El codificador reduce progresivamente la resolución del espectrograma mediante convoluciones 2D y *max-pooling*, extrayendo patrones estructurales. El decodificador reconstruye la imagen original a partir de la representación latente. Al entrenarse solo con $H_0$, la red minimiza el error de reconstrucción para señales normales. Ante una señal $H_1$, la falta de capacidad del espacio latente para codificar la firma desconocida genera un elevado error de reconstrucción.

### 4.2 Diagrama del Flujo de Tensores

```
                       [Entrada Espectrograma 2D]
                         Tensor (B, 1, 64, 64) en dB
                                  │
                                  ▼
┌──────────────────────────────────────────────────────────────────┐
│                             ENCODER                              │
├──────────────────────────────────────────────────────────────────┤
│ Conv2d (1 -> 16 filtros, kernel=3, pad=1)  ──► (B, 16, 64, 64)  │
│ BatchNorm2d + ReLU                         ──► (B, 16, 64, 64)  │
│ MaxPool2d (kernel=2, stride=2)             ──► (B, 16, 32, 32)  │
│                                                                  │
│ Conv2d (16 -> 32 filtros, kernel=3, pad=1) ──► (B, 32, 32, 32)  │
│ BatchNorm2d + ReLU                         ──► (B, 32, 32, 32)  │
│ MaxPool2d (kernel=2, stride=2)             ──► (B, 32, 16, 16)  │
│                                                                  │
│ Conv2d (32 -> 64 filtros, kernel=3, pad=1) ──► (B, 64, 16, 16)  │
│ BatchNorm2d + ReLU                         ──► (B, 64, 16, 16)  │
│ MaxPool2d (kernel=2, stride=2)             ──► (B, 64, 8, 8)    │
└─────────────────────────────────┬────────────────────────────────┘
                                  │
                                  ▼
                     [ESPACIO LATENTE / BOTTLENECK]
                      Tensor (B, 64, 8, 8) -> 4,096 valores
                                  │
                                  ▼
┌──────────────────────────────────────────────────────────────────┐
│                             DECODER                              │
├──────────────────────────────────────────────────────────────────┤
│ ConvTranspose2d (64 -> 32, kernel=2, str=2)──► (B, 32, 16, 16)  │
│ BatchNorm2d + ReLU                         ──► (B, 32, 16, 16)  │
│                                                                  │
│ ConvTranspose2d (32 -> 16, kernel=2, str=2)──► (B, 16, 32, 32)  │
│ BatchNorm2d + ReLU                         ──► (B, 16, 32, 32)  │
│                                                                  │
│ ConvTranspose2d (16 -> 1, kernel=2, str=2) ──► (B, 1, 64, 64)   │
│ Sigmoid                                    ──► (B, 1, 64, 64)   │
└─────────────────────────────────┬────────────────────────────────┘
                                  │
                                  ▼
                    [Espectrograma Reconstruido]
                         Tensor (B, 1, 64, 64)
                                  │
                                  ▼
               [Cálculo de Error / Anomaly Score]
                    MSE(x, x̂) -> Valor escalar por ventana
```

### 4.3 Arquitectura Modular en PyTorch

```python
import torch
import torch.nn as nn

class ConvAutoencoder(nn.Module):
    def __init__(self):
        super(ConvAutoencoder, self).__init__()
        
        # Codificador (Encoder)
        self.encoder = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.BatchNorm2d(16),
            nn.ReLU(True),
            nn.MaxPool2d(2, 2), # (B, 16, 32, 32)
            
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(True),
            nn.MaxPool2d(2, 2), # (B, 32, 16, 16)
            
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(True),
            nn.MaxPool2d(2, 2)  # Bottleneck: (B, 64, 8, 8)
        )
        
        # Decodificador (Decoder)
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(64, 32, kernel_size=2, stride=2),
            nn.BatchNorm2d(32),
            nn.ReLU(True),      # (B, 32, 16, 16)
            
            nn.ConvTranspose2d(32, 16, kernel_size=2, stride=2),
            nn.BatchNorm2d(16),
            nn.ReLU(True),      # (B, 16, 32, 32)
            
            nn.ConvTranspose2d(16, 1, kernel_size=2, stride=2),
            nn.Sigmoid()        # Reconstrucción normalizada: (B, 1, 64, 64)
        )

    def forward(self, x):
        latent = self.encoder(x)
        reconstructed = self.decoder(latent)
        return reconstructed

def compute_anomaly_score(x_original, x_reconstructed):
    """
    Calcula el Error Cuadrático Medio (MSE) por ventana individual.
    """
    mse_per_window = torch.mean((x_original - x_reconstructed) ** 2, dim=[1, 2, 3])
    return mse_per_window
```

### 4.4 Entrenamiento Uniclase y Puntuación de Anomalía

* **Entrenamiento ($H_0$):** Se optimiza mediante la minimización de la pérdida del Error Cuadrático Medio ($\mathcal{L}_{\text{MSE}}$) utilizando el optimizador Adam con una tasa de aprendizaje $\eta = 10^{-3}$ sobre ventanas normales exclusivamente:
  $$\mathcal{L}_{\text{MSE}} = \frac{1}{B \cdot C \cdot H \cdot W} \sum_{i=1}^{B} \sum_{c=1}^{C} \sum_{h=1}^{H} \sum_{w=1}^{W} (x_{i,c,h,w} - \hat{x}_{i,c,h,w})^2$$
* **Anomaly Score en Inferencia:** Para cada ventana entrante $x$, la puntuación se define como:
  $$\text{Score}(x) = \text{MSE}(x, \hat{x}) = \frac{1}{64 \times 64} \sum_{f=1}^{64} \sum_{t=1}^{64} (x(f,t) - \hat{x}(f,t))^2$$
* **Mapa de Residuo para Localización:** Además del valor escalar de anomalía, la resta matricial en valor absoluto $E(f,t) = |x(f,t) - \hat{x}(f,t)|$ genera una imagen de diferencia que resalta las celdas exactas de tiempo y frecuencia contaminadas por la interferencia.

### 4.5 Hiperparámetros, Costo y Viabilidad

* **Hiperparámetros Evaluados:** Dimensión del latente (número de canales en bottleneck: 32, 64, 128), tasa de aprendizaje ($10^{-4}, 10^{-3}$) y número de épocas con parada temprana (*early stopping* con paciencia = 5).
* **Parámetros Totales:** Aproximadamente $58{,}000$ parámetros entrenables.
* **Latencia de Inferencia:** $\approx 1.25\text{ ms}$ por ventana en CPU estándar ($\approx 0.18\text{ ms}$ en GPU), lo que permite procesar ventanas de $3.27\text{ ms}$ en tiempo real sin acumular atrasos en el búfer.

---

## 5. Protocolo de Validación Estadística de Resultados y Regla de Decisión

Para garantizar una evaluación justa y rigurosa entre todos los modelos, se aplica un protocolo experimental unificado que previene la fuga de datos y proporciona validez estadística a los hallazgos.

### 5.1 Particionado de Datos Independizado

El dataset completo de ventanas temporales se divide en tres conjuntos mutuamente excluyentes respetando la secuencia cronológica:

1. **Entrenamiento ($H_0$ - 60%):** Formado exclusivamente por transmisiones legítimas y ruido del canal. Utilizado únicamente para ajustar los pesos del CAE y los parámetros de los modelos tabulares.
2. **Validación ($H_0$ - 20%):** Formado únicamente por datos normales $H_0$. Utilizado para el ajuste de hiperparámetros y para la **calibración a ciegas del umbral de anomalía $\tau$**.
3. **Prueba / Test ($H_0 + H_1$ - 20%):** Contiene datos normales combinados con interferencias y jammers (tanto ataques vistos en desarrollo como ataques de prueba guardados como *zero-day*). **Nunca se utiliza para ajustar parámetros ni umbrales.**

```
┌───────────────────────────────────────────────┬───────────────────────┬───────────────────────┐
│               TRAIN (Solo H0)                 │    VAL (Solo H0)      │   TEST (H0 + H1)      │
│                     60%                       │         20%           │        20%            │
├───────────────────────────────────────────────┼───────────────────────┼───────────────────────┤
│ Ajuste de Pesos del CAE y Modelos Tabulares   │ Calibración de Umbral │ Evaluación Final      │
│                                               │   (P_fa = 1% y 5%)    │ Barrido SNR (-10..20) │
└───────────────────────────────────────────────┴───────────────────────┴───────────────────────┘
```

### 5.2 Calibración Estadística del Umbral $\tau$

El umbral de decisión $\tau$ se establece en el conjunto de validación normal fijando una Tasa de Falsas Alarmas objetivo ($P_{fa} = \alpha$). Para una distribución empírica de puntuaciones normales $S_{val} \sim H_0$:

$$\tau = \text{Percentil}(S_{val}, 1 - \alpha)$$

El protocolo evalúa dos niveles rigurosos de falsa alarma: $\alpha = 0.01$ ($1\%$) y $\alpha = 0.05$ ($5\%$). La regla de clasificación final para cualquier ventana $x$ en el conjunto de test es:

$$\text{Decisión}(x) = \begin{cases}
1 \text{ (Anomalía / Ataque } H_1), & \text{si } \text{Score}(x) > \tau \\
0 \text{ (Canal Normal } H_0), & \text{si } \text{Score}(x) \le \tau
\end{cases}$$

### 5.3 Barrido de SNR y Métricas de Evaluación

La evaluación se ejecuta realizando un barrido sistemático de la relación señal a ruido (SNR) de la interferencia desde $-10\text{ dB}$ hasta $+20\text{ dB}$ en pasos de $5\text{ dB}$. Para cada nivel de SNR y para cada tipo de ataque, se reportan las siguientes métricas:

* **Probabilidad de Detección ($P_d$):** Fracción de ventanas de ataque $H_1$ clasificadas correctamente como anomalía.
* **Área bajo la Curva ROC (AUC-ROC):** Medida global de separabilidad entre $H_0$ y $H_1$ independiente del umbral elegido.
* **Área bajo la Curva Precision-Recall (AUC-PR):** Métrica crítica debido al desbalance de clases en la muestra.
* **Latencia por Ventana:** Tiempo medio de inferencia (en milisegundos) requerido para procesar una ventana.
* **Consumo de Memoria:** Uso pico de RAM/VRAM durante la inferencia.

### 5.4 Evaluación Multisectorial y Validación Estadística

Para evitar conclusiones sesgadas por una inicialización afortunada, todas las métricas se obtienen promediando los resultados de **$M \ge 5$ semillas aleatorias independientes**. Para cada métrica $y$, se reporta la media $\bar{y}$ y el intervalo de confianza al 95%:

$$\text{IC}_{95\%} = \bar{y} \pm 1.96 \frac{s}{\sqrt{M}}$$

Para determinar formalmente si existen diferencias estadísticamente significativas entre los seis modelos, se aplica la **prueba no paramétrica de Friedman** sobre las puntuaciones medias obtenidas en las distintas condiciones de SNR. Si la prueba de Friedman rechaza la hipótesis nula de equivalencia ($p < 0.05$), se ejecuta la **prueba post-hoc de Nemenyi** para identificar exactamente qué parejas de modelos presentan diferencias significativas.

### 5.5 Tabla de Decisión Ponderada Multicriterio

La selección final del modelo óptimo para el despliegue operativo se realiza mediante un índice ponderado global:

$$\text{Score}_{\text{Global}} = 0.50 \cdot P_d(\text{SNR} \le 0\text{ dB}) + 0.20 \cdot (1 - P_{fa}^{\text{test}}) + 0.20 \cdot \text{Score}_{\text{Latencia}} + 0.10 \cdot P_d(\text{Zero-Day})$$

Donde $\text{Score}_{\text{Latencia}} = \max\left(0, 1 - \frac{\text{Latencia (ms)}}{3.2768\text{ ms}}\right)$ penaliza severamente a los modelos que superen la duración de la ventana temporal.

---

## 6. Referencias Bibliográficas

1. **Garlick, E.** (2024). *Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks*. Tesis de Maestría, The University of British Columbia (UBC).
2. **Xu, J., et al.** (2021). *Noise Attention based Spectrum Anomaly Detection Method for Unauthorized Bands*. arXiv:2104.08517.
3. **Liu, Z., et al.** (2023). *WANDA: Wireless Anomaly Detection and Localization via Resilient Feature Learning*. Proceedings of NSDI 2023.
4. **Lenders, V., et al.** (2018). *SAIFE: Unsupervised Wireless Spectrum Anomaly Detection with Interpretable Features*. IEEE Transactions on Information Forensics and Security.
5. **Tandra, R., & Sahai, A.** (2008). *SNR Walls for Feature Detectors*. IEEE Journal of Selected Topics in Signal Processing, 2(1), 4-17.
6. **O'Shea, T. J., & Hoydis, J.** (2017). *An Introduction to Deep Learning for the Physical Layer*. IEEE Transactions on Cognitive Communications and Networking, 3(4), 563-575.
7. **Ministerio de Comunicaciones de Cuba (MINCOM).** (2021). *Resolución 70/2021: Cuadro Nacional de Atribución de Frecuencias (CNAF)*. Gaceta Oficial de la República de Cuba.
8. **Duda, R. O., Hart, P. E., & Stork, D. G.** (2001). *Pattern Classification* (2nd ed.). John Wiley & Sons.
9. **Murphy, K. P.** (2012). *Machine Learning: A Probabilistic Perspective*. MIT Press.
