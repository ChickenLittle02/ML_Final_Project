# Representación de datos y modelo 5: autoencoder convolucional (CAE)

**Responsable:** Daniela

En este archivo se cierran dos cosas. La primera es la representación que leen los seis modelos: el espectrograma 64 \times 64, el vector de 12 características y la regla de normalización. La segunda es la ficha del modelo 5, el autoencoder convolucional. El banco lo cierra `docs/ruben.md`. El umbral, las semillas y el barrido los cierra `docs/fabian.md`. La prueba estadística y la regla para elegir el modelo las cierra `docs/diego.md`. Lo que comparten los seis modelos está en `docs/contrato.md`, y aquí se cita por número de cláusula.

La receta del banco es el generador `1.2` (`docs/contrato.md`, cláusulas 1 a 3). El banco que está en disco sigue siendo el `1.1`. Esta ficha se escribe contra la receta `1.2`. El espectrograma ya viene guardado: aquí se lee, no se vuelve a calcular.

Lo marcado como **decisión de este informe** lo fija el equipo.

---



## 1. Qué problema se mira

El proyecto vigila un canal Wi-Fi cubano de 2,4 GHz y avisa cuando aparece una interferencia. La decisión es por ventana. El modelo no conoce de antemano la forma del ataque. La interferencia puede quedar al nivel del ruido o por debajo.

### 1.1 Qué cuenta como normal

La definición de lo normal la cierra `docs/ruben.md`, sección 4. En cada ventana hay dos casos:

- **H_0**: tráfico legal más ruido, o silencio.
- **H_1**: aparece una interferencia o una anomalía.

El tráfico legal es Wi-Fi, corto alcance autorizado o control legal de drones. El silencio también es normal. Si lo normal fuera solo ruido, cualquier Wi-Fi del día dispararía una alarma.

### 1.2 Por qué se entrena solo con lo normal

El argumento completo lo escribe Kendry, en `docs/kendry.md`, sección 2. Aquí basta esto: el entrenamiento usa solo ventanas normales. Los ataques no entran al ajuste. Una ventana se marca rara cuando se aleja de lo que el modelo aprendió como normal.

### 1.3 Por qué no basta mirar la energía de toda la ventana

Tandra y Sahai (2008) mostraron que, si el nivel de ruido no se conoce con exactitud, el detector de energía deja de ser fiable por debajo de cierto nivel. En este banco la fuerza del ataque se mide con el INR: potencia del ataque frente al ruido en la banda que el ataque ocupa (`docs/ruben.md`, sección 6). Por eso esta ficha entrega dos entradas: la imagen del espectro, y un vector de 12 números que resume esa imagen. Así los modelos pueden mirar la forma, no solo la potencia total.

---



## 2. De la ventana al modelo

Los seis modelos parten de la misma ventana. El espectrograma se calcula una vez, al generar el banco, y se guarda. Este archivo lo lee.

```
I/Q de 65 536 muestras, 20 millones por segundo, sin solape
                    │
                    ▼
     Espectrograma ya guardado, 64 × 64
     receta de docs/ruben.md, secciones 7.3 y 8
     dB menos el piso de train de esa semilla
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
 imagen 64 × 64            12 características
 z-score de las            potencia lineal
 ventanas de ajuste        z-score de las
        │                  ventanas de ajuste
        │                       │
   CAE, VAE, MARSS     PCA, Isolation Forest
                                │
                    detector de energía:
                    potencia total y 4 subbandas,
                    en dB sobre el piso, sin z-score
```



### 2.1 Qué se lee

1. **Ventana.** Cada ventana tiene 65 536 muestras I/Q, a 20 millones de muestras por segundo, y dura 3,2768 ms. Una ventana no se monta sobre la siguiente (`docs/ruben.md`, sección 3).
2. **Espectrograma guardado.** El generador ya aplicó la receta de `docs/ruben.md`, secciones 7.3 y 8. Un espectrograma es una tabla: en un eje va el tiempo y en el otro la frecuencia, y cada celda dice cuánta potencia hay. El archivo `<partición>_spec.npy` tiene forma (N, 64, 64). El primer eje es el tiempo: 64 columnas de 51,2 µs. El segundo es la frecuencia: 64 franjas de 312,5 kHz, de menor a mayor (`docs/contrato.md`, cláusula 5).
3. **Unidades.** El archivo queda en dB sobre el piso de cada franja. En la receta `1.2`, 0 dB es ese piso. Un valor positivo es una señal por encima del ruido. Un valor negativo es una celda por debajo del piso. En el banco `1.1` el piso se midió de otra forma: el silencio de la semilla 0 quedó con mediana 2,69 dB (`docs/ruben.md`, sección 13.2). Esa cifra se vuelve a medir cuando exista el `1.2`. Hasta entonces se escribe con la etiqueta `1.1` (`docs/contrato.md`, cláusula 1).
4. **Dos salidas.** De ese mismo espectrograma salen la imagen y el vector. Nadie vuelve a calcular el espectrograma en cada intento.

Xu et al. (2021) detectan anomalías en 2,4 GHz con espectrogramas de 64 \times 64. De ese trabajo se toma el tamaño. Cómo se baja la tabla hasta 64 \times 64 lo cierra `docs/ruben.md`, sección 8.2: se suma en frecuencia y se toma el máximo en tiempo.

Una imagen de 128 \times 128 tendría 16 384 celdas, cuatro veces más. El CAE, el VAE y MARSS tendrían que guardar y pasar por la red cuatro veces más valores por ventana. Con 64 \times 64 un tono sigue cabiendo en una franja y un pulso en una a cuatro columnas (`docs/contrato.md`, cláusulas 3.3 y 5), y el costo de esas tres redes queda más bajo. **Decisión de este informe.**

### 2.2 Por qué se lee el archivo guardado

Si cada modelo armara su propio espectrograma, podría cambiar el paso, el solape o la forma de reducir. Entonces el CAE, el VAE y MARSS verían una imagen distinta de la que usa el detector de energía. El proyecto pide una sola entrada.

La propuesta anterior promediaba 8 tramas de tiempo. Ese promedio reparte un pulso corto y lo baja varios dB (`docs/ruben.md`, sección 8.1). El máximo de 4 tiempos conserva el pico del pulso. El piso se mide en esa misma tabla, para que en la receta `1.2` el silencio quede cerca de 0 dB.

Pasar a dB antes de sumar también cambia la cuenta: la media de dos potencias en dB no es la potencia media. Por eso la reducción se hace en potencia lineal, y el dB entra después.

### 2.3 Normalización

El z-score resta una media y divide por una desviación. Esa media y esa desviación **son parte del modelo**: se calculan con las mismas ventanas con las que se ajusta el modelo, y se guardan con él (`docs/contrato.md`, cláusula 6).

- En la validación cruzada: con los 4 bloques de ajuste de ese pliegue.
- En las semillas 1 a 10: con el 90 % de `train` de esa corrida, leído de `subset_seed_XX.npy` y sorteado por tramos (`docs/contrato.md`, cláusulas 2 y 6).
- `val`, `dev_ataques` y la prueba usan esos mismos números. No entran al cálculo.
- Cada ventana usa la media y la desviación de la corrida. No se recalculan dentro de la ventana.

**Imagen, para CAE, VAE y MARSS.** Hay una sola media \mu_0 y una sola desviación \sigma_0 para las 4 096 celdas:

z = \frac{S - \mu_0}{\sigma_0}

Si cada ventana se reescalara sola, un cambio de potencia desaparecería. Un ataque de banda ancha sube el nivel. El detector tiene que ver ese aumento.

**Vector, para PCA e Isolation Forest.** Las 12 características se calculan primero en su unidad. Después cada una recibe su propia media y su propia desviación, con las mismas ventanas de ajuste.

**Detector de energía.** Usa potencia total y cuatro subbandas, en dB sobre el piso. Restar el piso ya deja la escala. No lleva z-score (`docs/ruben.md`, sección 15.4).

El z-score no reemplaza restar el piso. Primero el espectrograma queda en dB sobre el piso. Después, si el modelo lo pide, se aplica el z-score.

Si una característica queda igual en todas las ventanas de ajuste, se declara el fallo: no se puede dividir por cero. Si una ventana trae un valor que no es un número finito, se declara el fallo y no se rellena en silencio.

### 2.4 Qué recibe cada modelo


| Modelo | Nombre              | Entrada  | Formato                                                         |
| ------ | ------------------- | -------- | --------------------------------------------------------------- |
| 1      | Detector de energía | Potencia | Total, 4 subbandas, o las dos juntas, en dB sobre el piso       |
| 2      | Réplica de MARSS    | Imagen   | 1 \times 64 \times 64, con el z-score de las ventanas de ajuste |
| 3      | Isolation Forest    | Vector   | 12 características, con el mismo tipo de z-score                |
| 4      | PCA                 | Vector   | Las mismas 12 características, con el mismo z-score             |
| 5      | CAE                 | Imagen   | La misma imagen que MARSS y el VAE                              |
| 6      | VAE                 | Imagen   | La misma imagen que el CAE                                      |


El modelo 6 es el VAE de Diego (Kingma y Welling, 2014; `docs/diego.md`). El detector de energía no recibe la imagen entera: recibe el recorte de potencia de la sección 3.3. MARSS lee la misma imagen que el CAE y el VAE. El camino de datos de esa réplica lo cierra `docs/ruben.md`, sección 14.

### 2.5 Qué queda en disco

El banco guarda el espectrograma y, cuando exista el script, el vector sin z-score (`docs/contrato.md`, cláusulas 3.5, 6 y 7):

- `*_spec.npy`: espectrograma 64 \times 64 en dB sobre el piso;
- `*_feat.npy`: las 12 características, sin z-score.

La normalización no forma parte del banco. \mu_0, \sigma_0 y las medias y desviaciones del vector se guardan con el modelo de esa corrida.

Hasta regenerar, el banco `1.1` ya trae `*_spec.npy`. El vector lo calcula `scripts/build_features.py`, leyendo esos espectrogramas. Ese script se corre aparte del generador `1.2`. Daniela lo escribe. Isolation Forest, PCA y el detector de energía leen `*_feat.npy`. Nadie vuelve a calcular una característica dentro de su modelo.

### 2.6 Limpieza

No se tira una ventana porque “se vea rara”. Una anomalía tiene que poder llegar al modelo. El banco generado no simula saturación del conversor (`docs/ruben.md`, sección 13.4). Si una ventana trae un valor que no es finito, se declara el fallo.

---



## 3. Vector de 12 características

PCA e Isolation Forest leen este vector. El detector de energía lee solo el recorte de potencia de la sección 3.3. Las 12 características se calculan sobre el espectrograma guardado. Ninguna se diseña mirando un ataque no visto (`docs/kendry.md`, sección 3).

### 3.1 De dB a potencia lineal

El archivo está en dB sobre el piso. S[t, f] es la celda de la columna de tiempo t y la franja f. Las cuentas de energía, entropía, centro y ancho se hacen en potencia lineal:

P[t, f] = 10^{S[t, f]/10}

En la receta `1.2`, P[t, f] = 1 es el piso de esa franja. El espectro de la ventana es la media en el tiempo:

P[f] = \frac{1}{64} \sum_{t=0}^{63} P[t, f]

La potencia de cada columna es la media en frecuencia:

P[t] = \frac{1}{64} \sum_{f=0}^{63} P[t, f]

### 3.2 Las 12 características

Cada fila es una decisión de este informe, salvo donde se cita otra fuente. El costo es el de recorrer las 4 096 celdas o las 64 franjas.


| ID  | Nombre                       | Cuenta                                                                          | Qué ayuda a ver                                       | Costo |
| --- | ---------------------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------- | ----- |
| F1  | Energía total                | media de las 4 096 celdas P[t, f], pasada a dB: 10\log_{10}(\overline{P})       | subida de potencia de banda ancha                     | bajo  |
| F2  | Elevación sobre el piso      | media de S[t, f], en dB                                                         | cuánto se levanta la ventana sobre el piso ya restado | bajo  |
| F3  | Entropía espectral           | H = -\sum_f p[f]\log_2 p[f], con p[f] = P[f]/\sum P[f]                          | un tono concentra la potencia; el ruido la reparte    | bajo  |
| F4  | Asimetría de P[f]            | \gamma_1 = \frac{1}{F}\sum (P[f]-\mu)^3 / \sigma^3                              | un lado de la banda más cargado que el otro           | bajo  |
| F5  | Curtosis de P[f]             | \gamma_2 = \frac{1}{F}\sum (P[f]-\mu)^4 / \sigma^4 - 3                          | un pico estrecho frente al resto                      | bajo  |
| F6  | Centroide espectral          | f_c = \sum f P[f] / \sum P[f], con f el índice de franja                        | hacia dónde se corre la potencia en frecuencia        | bajo  |
| F7  | Ancho efectivo               | \sqrt{\sum (f-f_c)^2 P[f] / \sum P[f]}                                          | si la ocupación es ancha o estrecha                   | bajo  |
| F8  | Pico a promedio              | \max_{t,f} P[t, f] / \overline{P}                                               | un tono o un pulso frente a la media                  | bajo  |
| F9  | Número de picos              | franjas con P[f] > \mu + 3\sigma, con \mu y \sigma de P[f] de esa misma ventana | varias rayas en la banda                              | bajo  |
| F10 | Fracción de franjas ocupadas | fracción de franjas con 10\log_{10} P[f] > 6                                    | ocupación parcial de la banda                         | bajo  |
| F11 | Movimiento del pico          | varianza, a lo largo del tiempo, de \arg\max_f P[t, f]                          | un barrido mueve el pico; un tono lo deja quieto      | medio |
| F12 | Factor de ráfaga             | \max_t P[t] / \overline{P[t]}                                                   | ráfagas cortas frente a una ocupación estable         | bajo  |


**F10.** El corte de 6 dB es el mismo de la ocupación en `docs/ruben.md`, sección 15.5: queda por encima del ruido y por debajo del corto alcance a 10 dB y del Wi-Fi más flojo de la receta `1.2`, a 15 dB. Hasta regenerar, el banco en disco sigue siendo el `1.1`, y una cifra leída sobre ese banco se escribe con esa etiqueta (`docs/contrato.md`, cláusula 1). El 6 dB de F10 se vuelve a mirar cuando exista el `1.2`. El informe UIT-R SM.1880 pide un umbral por encima del ruido para medir ocupación. No fija estos 6 dB.

**F9.** Usa la media y la desviación de esa misma ventana, solo para contar picos dentro del espectro. Eso no es el z-score de las ventanas de ajuste. El z-score se aplica después, al vector ya calculado.

**F4 y F5.** Las dos cuentas dividen por la desviación. Si en una ventana esa desviación es 0, el espectro es plano: F4 vale 0 y F5 vale 0. Un espectro plano no tiene un lado más cargado ni un pico. **Decisión de este informe** (`docs/contrato.md`, cláusula 7).

**F11.** Ayuda a ver un barrido. El máximo se toma sobre el eje de frecuencia. Si los ejes se leyeran al revés, F11 daría otro número (`docs/contrato.md`, cláusula 5). F11 no es un detector de barrido: no se ajusta con ataques de esa familia, y el barrido sigue siendo no visto.

### 3.3 Lo que lee el detector de energía

El detector de energía no lee las 12 características. Lee una de estas tres formas, y la titular se elige en la semilla 0 (`docs/ruben.md`, sección 15.4):


| Forma                    | Tamaño | Cuenta                                                                                |
| ------------------------ | ------ | ------------------------------------------------------------------------------------- |
| Potencia total           | 1      | F1                                                                                    |
| Cuatro subbandas         | 4      | la misma cuenta de F1 en las franjas 0–15, 16–31, 32–47 y 48–63 del eje de frecuencia |
| Total y cuatro subbandas | 5      | las dos anteriores juntas                                                             |


Cada subbanda mide 5 MHz. Esa partición es de `docs/ruben.md`, sección 15.4. Las franjas 0–15 son las del eje 2 de la cláusula 5.

### 3.4 Fuga de datos

- Las 12 características se calculan igual en cualquier ventana. Ningún umbral interno se ajusta con ataques.
- El z-score del vector y el de la imagen salen solo de las ventanas de ajuste de esa corrida (`docs/contrato.md`, cláusula 6).
- Mirar `dev_ataques` para elegir un hiperparámetro no mete ataques en el ajuste.
- El umbral de alarma no se elige aquí. Lo cierra `docs/fabian.md`.

---



## 4. Modelo 5. Autoencoder convolucional

El CAE aprende a reconstruir espectrogramas normales. La puntuación de una ventana es el error de esa reconstrucción. Si la ventana no se parece a lo normal, el error sube.

### 4.1 Por qué sirve y qué se espera

**Por qué sirve.** Un tono, un pulso o un barrido dejan una forma en el espectrograma. El vector de 12 números aplana esa forma. El CAE mira la imagen completa y mide qué tan mal puede rehacerla, habiendo visto solo espectrogramas normales.

**Qué se espera.** Se espera que marque una ventana cuya forma en tiempo y frecuencia se aleja de lo normal, también cuando el INR es bajo, si esa forma sigue visible después de restar el piso. El mapa de error puede mostrar en qué celdas falló la reconstrucción. No se espera que sea el más rápido, ni que diga el tipo de ataque. Eso es una hipótesis para el experimento.

**Entrenamiento.** Solo espectrogramas normales, igual que el resto de modelos no supervisados (`docs/kendry.md`, sección 2).

### 4.2 Cómo funciona, en sencillo

Una red mira una imagen normal, la resume y trata de volver a dibujarla. Si llega una imagen del mismo tipo, el dibujo sale parecido. Si llega una imagen con una forma que la red no vio, el dibujo se parece a lo normal y la diferencia se nota.

El codificador baja la imagen a un resumen. El decodificador reconstruye la imagen a partir de ese resumen. La red se entrena para reconstruir solo lo normal. La puntuación es el error cuadrático medio entre la entrada y la reconstrucción: se mira, celda a celda, cuánto se alejó el dibujo de la imagen original, y se promedia.

### 4.3 Entrada

La entrada es el espectrograma 64 \times 64 de la sección 2, un canal, con el z-score de las ventanas de ajuste. El primer eje de la imagen es el tiempo y el segundo es la frecuencia (`docs/contrato.md`, cláusula 5). Las unidades de partida son dB sobre el piso. Tras el z-score, la mayor parte de las celdas de ajuste queda cerca de 0, con valores positivos y negativos.

Por eso la última capa del decodificador es lineal: puede entregar cualquier número real. Una sigmoide deja la salida entre 0 y 1, y no puede copiar un z-score negativo.

**Ejemplos del banco `1.1`, semilla 0** (`docs/ruben.md`, sección 13). Cuando exista el banco `1.2`, estas figuras se vuelven a medir.

- **Ventana normal:** `train_spec.npy`, ventana 0, tipo Wi-Fi. Hay ráfagas de unos 20 a 25 dB sobre el piso y huecos entre ráfagas (`docs/ruben.md`, figura 2). El CAE tiene que reconstruirla como normal: el Wi-Fi forma parte de \(H_0\).
- **Ventana con ataque débil:** `test_attack_spec.npy`, ventana 2591, familia `weak`, INR nominal 0 dB, sobre silencio (`docs/ruben.md`, figura 3). Se ve una banda un poco más clara cerca de +2 MHz. La energía total casi no cambia respecto de una ventana de silencio. La hipótesis del punto 4.1 es que el CAE puede marcarla si esa forma sigue visible después de restar el piso.

### 4.4 Arquitectura de partida

Punto de partida, **decisión de este informe**. El VAE de Diego usa este mismo codificador y este mismo decodificador. Solo cambia el centro de la red (`docs/diego.md`). Por eso los filtros 16-32-C, el kernel, el BatchNorm y el max-pool quedan fijos: si el CAE cambiara de red, la comparación con el VAE mezclaría el método con la arquitectura.


| Bloque             | Qué hace                                                    | Forma de salida                 |
| ------------------ | ----------------------------------------------------------- | ------------------------------- |
| Entrada            | espectrograma normalizado                                   | B \times 1 \times 64 \times 64  |
| Conv 1             | 16 filtros 3 \times 3, BatchNorm, ReLU, max-pool 2 \times 2 | B \times 16 \times 32 \times 32 |
| Conv 2             | 32 filtros 3 \times 3, BatchNorm, ReLU, max-pool 2 \times 2 | B \times 32 \times 16 \times 16 |
| Conv 3             | C filtros 3 \times 3, BatchNorm, ReLU, max-pool 2 \times 2  | B \times C \times 8 \times 8    |
| Latente de partida | C = 64                                                      | 4 096 valores                   |
| Decodificador      | tres convoluciones transpuestas 2 \times 2, paso 2; BatchNorm y ReLU en las dos primeras | B \times 1 \times 64 \times 64  |
| Salida             | lineal, sin sigmoide                                        | misma forma que la entrada      |


El latente es el resumen interno de la red. Aquí ese resumen sigue siendo una tabla pequeña, de forma C \times 8 \times 8.

**Por qué tres bloques 16-32-C.** Estos valores no se copian de un artículo. Se eligen porque esta entrada es un espectrograma de un canal, 64 \times 64, en dB sobre el piso, y porque el VAE tiene que usar la misma red (`docs/diego.md`).

Masci et al. (2011) muestran la familia: un autoencoder convolucional reutiliza los mismos filtros en toda la imagen y usa max-pool para bajar el tamaño. Takács y Kajdy (2026, *Sensors*) usan, en una imagen FM de 128 \times 128, convoluciones 3 \times 3 y max-pool, con 16 filtros al inicio y el doble en el bloque siguiente. De esos trabajos se toma la familia. Las cifras de esta ficha se justifican con nuestra imagen, que es la mitad de lado.

Cada bloque es una convolución 3 \times 3 y un max-pool 2 \times 2. El tamaño de la tabla baja a la mitad, pero cada celda de salida mira un trozo más grande de la entrada, porque las convoluciones se solapan. Ese trozo se llama campo receptivo:


| Bloques | Tabla de salida | Lo que ve una celda | En frecuencia | En tiempo   |
| ------- | --------------- | ------------------- | ------------- | ----------- |
| 2       | 16 \times 16    | 10 celdas           | 3,1 MHz       | 0,51 ms     |
| **3**   | **8 \times 8**  | **22 celdas**       | **6,9 MHz**   | **1,13 ms** |
| 4       | 4 \times 4      | 46 celdas           | 14,4 MHz      | 2,36 ms     |


Con 2 bloques una celda ve 3,1 MHz, menos que los 4 MHz del ataque de banda parcial (`docs/contrato.md`, cláusula 3.3). Con 4 bloques la tabla queda en 4 \times 4: un pulso de una a cuatro columnas de 51,2 µs (`docs/contrato.md`, cláusula 3.3) cabe casi entero en una sola columna del latente, y se pierde el detalle de tiempo. Quedan 3 bloques. Con 3, una celda ve 6,9 MHz y 1,13 ms: alcanza a ver un tono de una franja, un pulso corto y un ataque de banda parcial, y todavía deja 8 columnas de tiempo.

Los filtros empiezan en 16 y pasan a 32, igual que en Takács y Kajdy (2026, *Sensors*). El tercer bloque deja C canales, y C se busca (sección 4.6.1). No se empieza en 32 ni en 53: nuestra imagen tiene 4 096 celdas, no 16 384 ni una foto de 400 \times 400. Con 16 filtros el primer bloque ya puede separar bordes simples de tiempo y de frecuencia.

**Por qué kernel 3 \times 3, padding 1, ReLU, BatchNorm y max-pool 2 \times 2.** Lo más fino que hay que ver mide una celda: un tono ocupa una franja de 312,5 kHz y un pulso ocupa entre una y cuatro columnas (`docs/contrato.md`, cláusulas 3.3 y 5). El kernel 3 \times 3 es el más pequeño que tiene centro, así que puede mirar una celda y sus vecinas. El padding 1 deja la tabla del mismo tamaño antes del max-pool. ReLU deja pasar lo positivo y corta lo negativo; después del z-score eso basta, y es la activación que usan Takács y Kajdy (2026, *Sensors* y *Infocommunications Journal*) en su CAE. BatchNorm centra y escala cada mapa dentro de la red (Ioffe y Szegedy, 2015). Encaja aquí porque la entrada, tras el z-score, ya tiene media cerca de 0 y valores de los dos signos, y porque el lote es pequeño. El max-pool 2 \times 2 es el de Masci et al. (2011): se queda con el valor más alto de cada bloque y baja la tabla a la mitad. En este banco eso importa, porque un pulso corto es un pico: el máximo lo conserva mejor que un promedio.

**Por qué el latente sigue siendo una tabla.** Si se aplana y se pasa a un vector, cambia el decodificador. Varotto, Valentin y Tomasin (2024) sí usan un vector de 8 valores, y Takács y Kajdy (2026, *Sensors*) usan un vector de 32. Esas cifras no se copian: su entrada es otra, y aquí el VAE tiene que conservar la tabla C \times 8 \times 8 para que la comparación mida solo el término extra del VAE (`docs/diego.md`).

**Por qué la red no aprende a copiar si el latente mide lo mismo que la entrada.** Con C = 64 el latente tiene 64 \times 8 \times 8 = 4096 valores, igual que la imagen. Con C = 128 tiene 8 192, más que la entrada. El número de valores del latente, solo, no obliga a comprimir. Lo que limita la copia es otra cosa:

1. Cada max-pool 2 \times 2 se queda con el valor más alto de cuatro celdas y deja fuera las otras tres. El mapa espacial baja de 64 \times 64 a 8 \times 8: quedan 64 posiciones. Con \(C\) canales, el latente tiene \(C \times 64\) valores. Lo que limita la copia es esa bajada espacial, no el número de valores cuando \(C = 64\).
2. Cada filtro se reutiliza en toda la imagen. La red no tiene un peso por píxel (Masci et al., 2011).
3. El entrenamiento ve solo espectrogramas normales. El decodificador aprende a rehacer esa forma.
4. Takács y Kajdy (2026, *Sensors*) miden, en otra banda, que subir la capacidad de la red no mejora siempre la detección. Un latente grande puede reconstruir también lo que no es normal.

Si aun así copiara, el error de un ataque quedaría parecido al de una ventana normal, y la detección bajaría. Por eso C entra a la búsqueda, incluido C = 16, donde el latente sí es más corto que la entrada. La corrida de humo mira esa diferencia de errores.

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

PyTorch espera la forma B \times 1 \times 64 \times 64. Después del canal, el primer eje de 64 es el tiempo y el siguiente es la frecuencia, igual que en la cláusula 5.

### 4.5 Puntuación

La puntuación de una ventana es

s(x) = \frac{1}{64 \times 64} \sum_{t=0}^{63} \sum_{f=0}^{63} \bigl(x[t, f] - \hat{x}[t, f]\bigr)^2

Una puntuación más alta significa peor reconstrucción. En este protocolo, eso es más raro. El mapa |x - \hat{x}| queda como lectura extra: muestra en qué celdas falló la reconstrucción. La decisión por ventana usa s(x). Toda puntuación va orientada como “mayor = más anómalo” (`docs/contrato.md`, cláusula 8).

La pérdida de entrenamiento es el mismo error, solo con ventanas normales. El optimizador de partida es Adam (Kingma y Ba, 2015). La tasa de aprendizaje entra a la búsqueda.

### 4.6 Hiperparámetros: espacio de búsqueda

La versión anterior de esta ficha buscaba 6 combinaciones: C en 32, 64, 128 y dos tasas. Ese recorte cabía en el tope de 20, y el tope se había fijado después de ver las rejillas. Ahora se separan tres cosas (`docs/contrato.md`, cláusula 9):

- **El espacio** lo fija este modelo, con razones que salen de nuestra entrada.
- **El presupuesto** es el común: N = 50 intentos para cada uno de los seis modelos, o menos para todos si no caben en la GPU.
- **El método** es Optuna con poda (Akiba et al., 2019): se prueba un pliegue, y los intentos que van peor que la mediana se cortan antes. Las 4 mejores van a los 5 pliegues.

La receta de partida entra como intento 0.

#### 4.6.1 Qué se busca


| Hiperparámetro             | Intento 0 | Espacio                                                | Origen  |
| -------------------------- | --------- | ------------------------------------------------------ | ------- |
| Canales del latente C      | 64        | 16, 32, 64, 128                                        | Buscado |
| Tasa de aprendizaje (Adam) | 10^{-3}   | Entre 10^{-4} y 3 \cdot 10^{-3}, en escala logarítmica | Buscado |
| Tamaño de lote             | 32        | 32, 64, 128                                            | Buscado |


**Por qué C en 16, 32, 64, 128.** **Decisión de este informe.** C es el número de canales del latente. Con la tabla de 8 \times 8, el resumen mide C \times 64 valores:


| C   | Tamaño del latente | Frente a las 4 096 celdas de la entrada |
| --- | ------------------ | --------------------------------------- |
| 16  | 1 024              | cuatro veces más corto                  |
| 32  | 2 048              | dos veces más corto                     |
| 64  | 4 096              | igual de largo                          |
| 128 | 8 192              | dos veces más largo                     |


C = 64 es la receta de partida: deja un canal de latente por cada celda de la tabla 8 \times 8, y es el doble de 32, el mismo paso con el que los filtros suben de 16 a 32. 16 y 32 preguntan si un resumen más corto basta para el silencio, el Wi-Fi y el corto alcance, y deja peor reconstruido un ataque. 128 pregunta si hace falta un resumen más ancho. Por debajo de 16 la tabla de 8 \times 8 queda con muy pocos canales para tres tipos de ventana normal. Por encima de 128 la red gana facilidad para copiar, y el error de un ataque puede subir poco.

Esos cuatro valores no salen de multiplicar por 0,5, 1 y 2 el latente de un artículo (`docs/contrato.md`, cláusula 9). Varotto, Valentin y Tomasin (2024) dejan un vector de 8. Takács y Kajdy (2026, *Sensors*) dejan un vector de 32, y en su mejor red de desarrollo. Takács y Kajdy (2026, *Infocommunications Journal*) dejan un vector de 128. Esas cifras son de otra imagen y de un latente aplanado. Aquí el latente sigue siendo una tabla, y el valor que entra a la comparación sale de la búsqueda con nuestros datos. Lo que sí se toma de Takács y Kajdy (2026, *Sensors*) es el aviso: en su prueba, subir la capacidad no mejoró siempre la detección.

**Por qué esa tasa de aprendizaje.** 10^{-3} es el valor por defecto de Adam (Kingma y Ba, 2015). Takács y Kajdy (2026, *Infocommunications Journal*) entrenan su CAE con esa misma tasa. El rango va de 10^{-4} a 3 \cdot 10^{-3}, en escala logarítmica: deja ir diez veces más lento y tres veces más rápido que el valor de partida. Una tasa más alta que 3 \cdot 10^{-3} puede saltarse un mínimo en una red pequeña. Una tasa de 10^{-4} aprende más despacio: por eso la ganadora sale de la confirmación con parada temprana, no de un cribado corto (`docs/contrato.md`, cláusula 9). El rango no es “el valor del artículo por 0,5, 1 y 2”: el artículo da el punto de partida, y el rango cubre un orden de magnitud alrededor de ese punto, que es lo habitual cuando se busca una tasa de Adam.

**Por qué se busca el lote.** El lote es cuántas ventanas mira la red antes de actualizar los pesos. En un pliegue de la semilla 0, el ajuste usa 4 bloques: 4 800 ventanas. Después de apartar el 10 % para la parada temprana, quedan unas 4 320. Con lote 32 hay unas 135 actualizaciones por época. Con lote 64, unas 68. Con lote 128, unas 34. Un lote mayor que 128 dejaría pocas actualizaciones en una época. Un lote menor que 32 haría el entrenamiento más ruidoso y más lento, y BatchNorm estimaría la media con muy pocas ventanas (Ioffe y Szegedy, 2015).

32 es el punto de partida. Takács y Kajdy (2026, *Infocommunications Journal*) usan lote 64, pero su imagen mide 128 \times 128: 16 384 celdas, cuatro veces las nuestras. Nuestra imagen es más pequeña, así que un lote de 32 cabe mejor en memoria y da más actualizaciones por época. El 64 de ese artículo queda dentro del rango, para que la búsqueda pueda recuperarlo. El lote cambia el ruido del entrenamiento y puede cambiar qué tasa funciona. No hay una razón para fijarlo, así que se mide.

#### 4.6.2 Qué no se busca


| Hiperparámetro                                          | Valor                         | Origen                         |
| ------------------------------------------------------- | ----------------------------- | ------------------------------ |
| Filtros 16-32-C, kernel 3 \times 3, BatchNorm, max-pool | sección 4.4                   | Fijado por criterio            |
| Salida lineal                                           | sección 4.3                   | Fijado por criterio            |
| Pérdida: error cuadrático medio                         | sección 4.5                   | Heredado con argumento         |
| Optimizador Adam                                        | sección 4.6.2                 | Heredado con argumento         |
| Épocas                                                  | Hasta 50, con parada temprana | Heredado con argumento         |
| Paciencia de la parada temprana                         | 5 épocas                      | Fijado por criterio            |
| Imagen                                                  | 64 \times 64, un canal        | `docs/contrato.md`, cláusula 5 |


**Épocas.** Una época es una pasada completa por las ventanas de ajuste. Takács y Kajdy (2026, *Infocommunications Journal*) entrenan su CAE 50 épocas, con Adam y tasa 10^{-3}. Aquí el tope de 50 deja, con lote 32 y unas 4 320 ventanas, unos 6 750 pasos en un pliegue de la semilla 0. Es más que suficiente para una red de unos 34 000 parámetros sobre imágenes de 4 096 celdas. La parada temprana corta antes si el error del 10 % apartado deja de bajar. El 50 no se busca: es un techo, no el número de épocas que se van a correr.

**Parada temprana.** `val` sirve solo para el umbral (`docs/contrato.md`, cláusula 8). Se aparta un 10 % de las ventanas de ajuste, por tramos enteros (`docs/contrato.md`, cláusula 2). Ese 10 % no entra al entrenamiento. Si el error de reconstrucción de ese 10 % no mejora en 5 épocas, se para y se guardan los pesos de la mejor. Varotto, Valentin y Tomasin (2024) paran su CAE cuando la pérdida deja de bajar durante 6 épocas, y miran un conjunto de validación aparte. Aquí la paciencia es 5: queda al lado de ese 6, y es la misma del VAE, para que los dos modelos paren con la misma regla. Con paciencia 1, una época ruidosa cortaría el entrenamiento. Con paciencia 10, la red seguiría entrenando cuando el error ya no baja. El 10 % apartado, en un pliegue de unas 4 800 ventanas de ajuste, deja unas 480 ventanas para mirar si el error sigue bajando. Eso alcanza para una media estable del error de reconstrucción.

**Por qué la pérdida es el error cuadrático medio.** Masci et al. (2011) entrenan el CAE con error cuadrático. Varotto, Valentin y Tomasin (2024) y Takács y Kajdy (2026) usan la misma pérdida para reconstruir espectrogramas. En este banco esa pérdida encaja porque la puntuación de la ventana es exactamente ese error: lo que se minimiza al entrenar es lo que después se compara con el umbral.

**Por qué Adam.** Kingma y Ba (2015) proponen Adam para redes de este tipo. Takács y Kajdy (2026, *Infocommunications Journal*) y Tschimben y Gifford (2022) también entrenan sus autoencoders con Adam. Aquí se deja Adam fijo y se busca solo la tasa.

**Qué es “más simple” en el CAE,** para el desempate de la cláusula 10: menor C. Si dos configuraciones tienen el mismo C, gana la que para en menos épocas.

#### 4.6.3 Cómo corre un intento

1. Optuna propone C, la tasa y el lote.
2. Se calculan \mu_0 y \sigma_0 con las ventanas de ajuste de ese pliegue, y se entrena el CAE.
3. Se mide el objetivo: la P_d media en `dev_ataques` a -10, -5 y 0 dB, con el umbral provisional al 1 %. Si la falsa alarma pasa de 2\alpha, el objetivo vale 0.
4. Desde la época 10, un intento que va peor que la mediana de los anteriores en esa misma época se corta.
5. Los 4 mejores intentos pasan a los 5 pliegues completos, y de ahí sale la configuración ganadora con el criterio de `docs/contrato.md`, cláusula 10.



### 4.7 Qué se guarda

Pesos del CAE, \mu_0 y \sigma_0 de esa corrida, hiperparámetros elegidos en la semilla 0, puntuaciones de validación, umbral al 1 % y al 5 %, y la decisión por ventana en la prueba.

### 4.8 Desarrollo del modelo

**1. Cómo desarrollaron este modelo los trabajos citados.** Masci et al. (2011) entrenan autoencoders convolucionales con error cuadrático, sobre MNIST y CIFAR-10, para arrancar después una CNN. No buscan un detector de anomalías. Varotto, Valentin y Tomasin (2024) entrenan un CAE solo con espectrogramas 5G sin jammer: 6 000 matrices de entrenamiento, 800 de validación para parar si la pérdida no baja en 6 épocas, y un umbral sobre el error de reconstrucción. El resumen de su red es un vector de 8 valores, después de capas densas. Takács y Kajdy (2026, *Sensors*) comparan capacidad, profundidad y forma de puntuar sobre imágenes FM de 128 \times 128, con entrenamiento solo normal. En el mejor punto de desarrollo informan F_1 = 91{,}4, y en un conjunto apartado el orden de las configuraciones cambia. Takács y Kajdy (2026, *Infocommunications Journal*) entrenan un CAE 50 épocas, Adam, tasa 10^{-3} y lote 64, sobre recortes FM de 128 \times 128, y después usan el resumen interno como entrada de clasificadores supervisados. Tschimben y Gifford (2022) detectan LTE no autorizado sobre Wi-Fi con autoencoders densos y LSTM sobre I/Q y PSD. Su entrada no es un CAE sobre el espectrograma.

**2. Qué cambia en nuestro caso.**


|                           | Trabajos citados                                           | Este proyecto                                     |
| ------------------------- | ---------------------------------------------------------- | ------------------------------------------------- |
| Imagen                    | 100 \times 1024 en 5G; 128 \times 128 en FM; MNIST y CIFAR | Un canal, 64 \times 64, en dB sobre el piso       |
| Lo normal                 | Canal 5G, FM de Hungría, dígitos                           | Silencio, Wi-Fi y corto alcance                   |
| Ventanas de entrenamiento | 6 000 en Varotto; recortes FM                              | 6 000 por semilla                                 |
| Latente                   | Vector de 8 o de 32                                        | Tabla C \times 8 \times 8, compartida con el VAE  |
| Salida                    | A veces sigmoide, con entrada entre 0 y 1                  | Lineal, porque el z-score puede ser negativo      |
| Umbral                    | Propio de cada artículo                                    | Común, con `val` (`docs/contrato.md`, cláusula 8) |


Takács y Kajdy (2026, *Sensors*) reescalan cada imagen por separado. Aquí esa regla no entra: reescalar cada ventana borra un cambio de potencia que el detector tiene que ver.

**3. Receta de partida, y de dónde sale cada número.** Es el intento 0 de la sección 4.6.1. C = 64 deja la tabla de partida de la sección 4.4. La tasa 10^{-3} es el valor por defecto de Adam (Kingma y Ba, 2015) y la que usan Takács y Kajdy (2026, *Infocommunications Journal*). El lote 32 es el punto de partida: la imagen es de 4 096 celdas, y el lote 64 de ese artículo queda dentro del rango. Los filtros 16-32, el kernel 3, BatchNorm y el max-pool salen del argumento de la sección 4.4. El tope de 50 épocas sale de Takács y Kajdy (2026, *Infocommunications Journal*). La paciencia 5 queda al lado de las 6 épocas de Varotto, Valentin y Tomasin (2024). Masci et al. (2011) dan la familia de red y la pérdida. Las cifras de esta ficha se justifican con nuestra imagen de 64 \times 64, no copiando el latente de 8, 32 o 128 de los artículos.

**4. Qué se busca y en qué rango.** Secciones 4.6.1 y 4.6.2.

**5. Cómo se sabe que el modelo está roto antes de buscar.** La corrida de humo entrena la receta de partida en la semilla 0 y mira cuatro cosas:

1. **El error de reconstrucción baja** en el 10 % apartado. Si no baja, la tasa, el z-score o la red están mal.
2. **La salida no es constante.** La reconstrucción tiene que variar de una ventana a otra.
3. **Un ataque de desarrollo se reconstruye peor que una ventana normal.** Se compara el error medio de `dev_ataques` a 0 dB con el del 10 % apartado del ajuste. Si los dos errores quedan iguales, la red está copiando. `val` no entra: solo sirve para el umbral (`docs/contrato.md`, cláusula 8).
4. **La falsa alarma queda cerca del 1 %** en la mitad del bloque que no fijó el umbral. Si el modelo marca casi todo, falla el z-score o el sentido de la puntuación.

**6. Qué se espera ver si el modelo sirve** (hipótesis):

- Que marque tono, pulso y barrido a INR bajo, si la forma sigue visible después de restar el piso.
- Que gane al vector de 12 características en los ataques cuya forma el vector aplana.
- Que el C ganador no sea siempre 128: si gana el más ancho y el error de los ataques queda cerca del de lo normal, la red está copiando.
- Que quede cerca del detector de energía, o por debajo, en banda ancha a INR bajo, porque ahí la forma se parece a un aumento de ruido.

Si la tercera no se cumple, el argumento de la sección 4.4 no pesa en este banco, y el informe lo dice.

---



## 5. Cómo se valida

Se aplica `docs/contrato.md` y el protocolo de `docs/fabian.md`:

- **Semilla 0:** la búsqueda de la sección 4.6.3, y la confirmación de los 4 mejores intentos en 5 bloques.
- **Normalización:** en cada pliegue, \mu_0 y \sigma_0 se calculan con los bloques de ajuste de ese pliegue (cláusula 6).
- **Elección:** P_d media en `dev_ataques` a -10, -5 y 0 dB, con falsa alarma \le 2\alpha (cláusula 10).
- **Parada temprana:** con el 10 % apartado del ajuste. `val` no entra (cláusula 8).
- **Umbral:** con `val`, al 1 % y al 5 % (cláusula 8).
- **Semillas 1 a 10**, o 1 a 5 si la GPU no alcanza (cláusula 13). Submuestreo del 90 % por tramos, leído de `subset_seed_XX.npy` (cláusulas 2 y 6).
- **Prueba:** una sola vez por semilla, sobre `test_normal` y `test_attack` (cláusula 3). El barrido se informa por INR y por familia.
- **Métrica principal:** P_d media a INR \le 0 dB sobre las seis familias, al 1 % (cláusula 11).

La semilla 0 elige hiperparámetros. Las semillas 1 a 10 dan el resultado.

**Qué saldría mal con una sola corrida.** El CAE parte de pesos al azar. Una sola semilla puede salir mejor o peor por ese azar. Por eso el resultado se mide en varias semillas.

---



## 6. Costo

- **Parámetros.** Con C = 64, la arquitectura de la sección 4.4 da 33 969 parámetros. El primer bloque suma 160 + 32. El segundo, 4 640 + 64. El tercero, 18 496 + 128. El decodificador suma 8 224 + 64, 2 064 + 32 y 65. El BatchNorm cuenta peso y sesgo. Esa cifra se vuelve a contar con el código cuando exista (`docs/contrato.md`, cláusula 14).
- **Latencia.** Se mide como fija `docs/contrato.md`, cláusula 12: desde que el espectrograma 64 \times 64 está en memoria hasta la decisión. En el CAE eso incluye el z-score, una pasada por la red, el error de reconstrucción y la comparación con el umbral. Quedan fuera el cálculo del espectrograma y la lectura de disco. Se mide en CPU, con lote de 1. Todavía no está medida. No se escribe un tiempo antes de esa medición.
- **Entrenamiento.** En un pliegue de la semilla 0, después de apartar el 10 %, quedan unas 4 320 ventanas. En las semillas 1 a 10, con el 90 % y el 10 % apartado, quedan unas 4 860. GPU recomendada.
- **Búsqueda.** 50 intentos de un pliegue, con poda, más 4 configuraciones por 5 pliegues. El tiempo se escribe cuando se mida una época en la corrida de humo.

---



## 7. Cómo responde al problema original

El CAE aprende a reconstruir el espectrograma normal, sin etiqueta de ataque, y puntúa cada ventana por lo mal que puede rehacerla.

- **Fortaleza:** mira la imagen completa. Un tono, un pulso o un barrido dejan una forma que el vector de 12 números aplana.
- **Límite:** no dice qué tipo de ataque es, y puede copiar si el latente queda demasiado ancho. Esa duda se mide con la búsqueda de C y con la corrida de humo.

---



## 8. Diferencias con los otros modelos

- **Frente al VAE:** los dos reconstruyen la misma imagen, con la misma red. El VAE suma un término que obliga al resumen interno a parecerse a una gaussiana. Si los dos dan resultados distintos, la diferencia sale de ese término (`docs/diego.md`).
- **Frente a MARSS:** el CAE puntúa qué tan mal reconstruye. MARSS puntúa qué tan raro es el resumen que sacó de la imagen (`docs/samy.md`).
- **Frente a PCA e Isolation Forest:** esos dos leen el vector de 12 características. El CAE lee la imagen.

---



## 9. Decisiones y origen


| Decisión                                                          | Origen                                                                                                                                            |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| Espectrograma guardado 64 \times 64, ejes y unidades              | `docs/contrato.md`, cláusula 5; `docs/ruben.md`, secciones 7.3 y 8                                                                                |
| Tamaño 64 \times 64 y STFT sin solape                             | Xu et al. (2021); costo frente a 128 \times 128 en la sección 2.1; reducción en `docs/ruben.md`, sección 8.2                                      |
| z-score ajustado con las ventanas de ajuste                       | `docs/contrato.md`, cláusula 6                                                                                                                    |
| 12 características, F4 y F5 en 0 si la desviación es 0            | **Decisión de este informe.** Secciones 3.2; `docs/contrato.md`, cláusula 7                                                                       |
| Script `scripts/build_features.py`, aparte del generador          | Daniela; `docs/contrato.md`, cláusula 7                                                                                                           |
| Umbral de 6 dB de F10, provisional hasta el `1.2`                 | `docs/ruben.md`, sección 15.5; `docs/contrato.md`, cláusula 1                                                                                     |
| Arquitectura 16-32-C, tres bloques, kernel 3, BatchNorm, max-pool | **Decisión de este informe.** Sección 4.4; familia de Masci et al. (2011) y Takács y Kajdy (2026, *Sensors*); BatchNorm de Ioffe y Szegedy (2015) |
| Salida lineal                                                     | **Decisión de este informe.** Sección 4.3                                                                                                         |
| Pérdida: error cuadrático medio                                   | Masci et al. (2011); Varotto, Valentin y Tomasin (2024); Takács y Kajdy (2026)                                                                    |
| Adam, tasa de partida 10^{-3}                                     | Kingma y Ba (2015); Takács y Kajdy (2026, *Infocommunications Journal*)                                                                           |
| Espacio de búsqueda y sus rangos                                  | **Decisión de este informe.** Sección 4.6.1                                                                                                       |
| Optuna con poda, 50 intentos, receta de partida como intento 0    | `docs/contrato.md`, cláusula 9; Akiba et al. (2019)                                                                                               |
| Parada temprana fuera de `val`                                    | `docs/contrato.md`, cláusula 8                                                                                                                    |
| Tope de 50 épocas                                                 | Takács y Kajdy (2026, *Infocommunications Journal*); sección 4.6.2                                                                                |
| Paciencia 5                                                       | **Decisión de este informe.** Sección 4.6.2; al lado de las 6 épocas de Varotto, Valentin y Tomasin (2024)                                        |
| Umbral, semillas, criterio de selección                           | `docs/contrato.md`, cláusulas 8, 10 y 13; `docs/fabian.md`                                                                                        |
| Latencia                                                          | `docs/contrato.md`, cláusula 12                                                                                                                   |
| Receta `1.2`, disco `1.1`                                         | `docs/contrato.md`, cláusula 1                                                                                                                    |


---



## 10. Cinco preguntas de defensa

**1. ¿Por qué un autoencoder entrenado solo con lo normal reconstruye mal un ataque?**
Porque la red solo vio espectrogramas de silencio, Wi-Fi y corto alcance. Un tono, un pulso o un barrido dejan una forma que esa red no aprendió a rehacer. El error de reconstrucción sube, y esa subida es la puntuación.

**2. Si el latente mide lo mismo que la entrada, ¿por qué no aprende a copiar?**
Con C = 64 el latente tiene 4 096 valores, igual que la imagen, así que el número de valores no obliga a comprimir. Lo que limita la copia es el max-pool, que deja una de cada cuatro celdas, los filtros que se reutilizan en toda la imagen, y el entrenamiento solo con lo normal. Si aun así copiara, el error de un ataque quedaría parecido al de una ventana normal. Por eso C se busca, y la corrida de humo compara esos dos errores.

**3. ¿Por qué no se normaliza cada ventana por separado?**
Porque restar la media de esa ventana y dividir por su desviación borra un cambio de potencia. Un ataque de banda ancha sube el nivel de las celdas que ocupa. Si cada ventana se reescala sola, ese aumento desaparece. El z-score usa una sola media y una sola desviación, calculadas con las ventanas de ajuste de esa corrida.

**4. ¿Por qué se suma en frecuencia y se toma el máximo en tiempo al reducir el espectrograma?**
Sumar 4 franjas conserva la potencia de un tono: si el tono cae en una de las 4, la suma no lo borra. El máximo de 4 tiempos conserva el pico de un pulso. El promedio de 8 tramas de la propuesta anterior repartía ese pulso y lo bajaba varios dB (`docs/ruben.md`, secciones 8.1 y 8.2).

**5. ¿Qué ve cada una de las 12 características que no vea la energía total?**
F1 mira la potencia media. Las demás miran otra cosa: F2 el nivel en dB, F3 si la potencia se concentra, F4 y F5 la forma del espectro, F6 y F7 dónde está y qué tan ancha es, F8 y F9 picos, F10 cuántas franjas se ocupan, F11 si el pico se mueve en el tiempo, y F12 si hay ráfagas. Un tono débil puede mover F3, F8 o F11 sin subir mucho F1.

---



## Referencias

1. Xu, J. et al. (2021). *Noise Attention based Spectrum Anomaly Detection Method for Unauthorized Bands*. arXiv:2104.08517.
2. Kingma, D. P. y Welling, M. (2014). *Auto-Encoding Variational Bayes*. ICLR. [https://arxiv.org/abs/1312.6114](https://arxiv.org/abs/1312.6114)
3. Kingma, D. P. y Ba, J. (2015). Adam: A method for stochastic optimization. *International Conference on Learning Representations (ICLR)*. [https://arxiv.org/abs/1412.6980](https://arxiv.org/abs/1412.6980)
4. Tandra, R. y Sahai, A. (2008). *SNR Walls for Signal Detection*. IEEE Journal of Selected Topics in Signal Processing, 2(1), 4–17.
5. Unión Internacional de Telecomunicaciones. *Informe UIT-R SM.1880*: medición de ocupación del espectro. El umbral de ocupación queda por encima del ruido; el informe no fija los 6 dB de F10.
6. Masci, J., Meier, U., Cireşan, D. y Schmidhuber, J. (2011). Stacked convolutional auto-encoders for hierarchical feature extraction. *ICANN*, LNCS 6791, 52–59. [https://doi.org/10.1007/978-3-642-21735-7_7](https://doi.org/10.1007/978-3-642-21735-7_7)
7. Varotto, M., Valentin, S. y Tomasin, S. (2024). Detecting 5G signal jammers using spectrograms with supervised and unsupervised learning. *IEEE ICC Workshops*. [https://doi.org/10.1109/ICCWorkshops59551.2024.10615325](https://doi.org/10.1109/ICCWorkshops59551.2024.10615325)
8. Takács, S. L. y Kajdy, K. (2026). Autoencoder-based FM spectrum anomaly detection: A pipeline-level study of preprocessing, model capacity, and reconstruction scoring. *Sensors*, 26(18), 5979. [https://doi.org/10.3390/s26185979](https://doi.org/10.3390/s26185979)
9. Takács, S. L. y Kajdy, K. (2026). Convolutional and variational autoencoders with supervised classifiers for RF spectrum anomaly detection. *Infocommunications Journal*, 18(2), 55–60. [https://doi.org/10.36244/ICJ.2026.2.7](https://doi.org/10.36244/ICJ.2026.2.7)
10. Tschimben, S. y Gifford, K. (2022). Anomaly detection with autoencoders for spectrum sharing and monitoring. *IEEE CQR*. [https://doi.org/10.1109/CQR54764.2022.9918589](https://doi.org/10.1109/CQR54764.2022.9918589)
11. Akiba, T., Sano, S., Yanase, T., Ohta, T. y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *KDD*, 2623–2631. [https://doi.org/10.1145/3292500.3330701](https://doi.org/10.1145/3292500.3330701)
12. Ioffe, S. y Szegedy, C. (2015). Batch normalization: Accelerating deep network training by reducing internal covariate shift. *ICML*, 448–456. [https://arxiv.org/abs/1502.03167](https://arxiv.org/abs/1502.03167)
13. Lo común a los seis modelos: `docs/contrato.md`.
14. Dataset, espectrograma, piso, bloque operativo de MARSS y detector de energía: `docs/ruben.md`.
15. Catálogo de ataques y no supervisado: `docs/kendry.md`.
16. Protocolo: `docs/fabian.md`.
17. VAE y estadística: `docs/diego.md`.
18. Réplica de MARSS: `docs/samy.md`.

