# Contrato común de los seis modelos

**Versión del 28 de diciembre de 2026.** Lo propone Samy. Cada cláusula vale cuando su dueño la firma en la tabla del final. Cómo se trabaja con este archivo está en `docs/plan_trabajo.md`.

Este archivo fija una sola vez lo que los seis modelos comparten. Hoy cada ficha lo describe por su cuenta y las descripciones no coinciden. La regla es: **una ficha no vuelve a explicar nada de lo que está aquí; lo cita** (`docs/contrato.md`, cláusula N). Si una ficha necesita algo distinto, se cambia este archivo primero, no la ficha.

Cada cláusula dice la regla, qué contradicción cierra (con archivo y línea, sobre el commit `d3cdf11`) y quién tiene que cambiar su texto. El estado es uno de tres:

- **Cerrada**: ya se deduce del banco o del código que existe. Solo falta alinear el texto.
- **Propuesta**: hay una opción recomendada y falta el sí del equipo.
- **Abierta**: hay dos caminos con consecuencias distintas y hay que elegir. Hoy no queda ninguna.

Hecho de fondo: en el repo todavía no hay código de ningún modelo ni ninguna corrida. Todo valor de hiperparámetro es, hoy, una rejilla declarada.

| # | Tema | Estado | Decide |
| ---: | :--- | :--- | :--- |
| 1 | Versión del banco y cambios del generador `1.2` | Decidida el 29 dic (Rubén), salvo el sí de la memoria ya dado el 28 dic | Rubén la escribe en `ruben.md` §10.7 |
| 2 | Estructura temporal del banco | Decidida el 28 dic (Rubén): se añade memoria | Rubén la escribe en `ruben.md` §10.7 |
| 3 | Qué genera el banco (y WIRID fuera) | Cerrada | — |
| 4 | De dónde salen las ventanas de `dev_ataques` | Decidida el 29 dic (Rubén): ventanas nuevas | Rubén la escribe en `ruben.md` §10.7 |
| 5 | Forma, ejes y unidades de la entrada | Cerrada | — |
| 6 | Normalización | Propuesta | Daniela y Fabián |
| 7 | Vector de 12 características | Propuesta | Daniela |
| 8 | Para qué sirve la validación | Propuesta | Fabián |
| 9 | Presupuesto y método de búsqueda | Propuesta, con el criterio de Rubén del 28 dic | Todos |
| 10 | Criterio de selección | Cerrada | — |
| 11 | Métrica principal y bloques de Friedman | Cerrada | — |
| 12 | Qué mide la latencia | Propuesta | Diego |
| 13 | Semillas | Cerrada | — |
| 14 | Convenciones menores | Cerrada | — |
| 15 | Constantes que todavía no tienen criterio | Pendiente | Cada dueño |
| 16 | Dónde vive cada tema | Propuesta | Todos |
| 17 | Origen de cada valor y «Desarrollo del modelo» | Propuesta | Todos |

---

## 1. Versión del banco

**Regla.** La receta de referencia es el generador `1.2` (`docs/ruben.md`, sección 10.7). En esta etapa, que es la propuesta, el `1.2` es texto: no se implementa ni se regenera ahora. Cuando llegue la experimentación, el banco se regenera **antes de la primera corrida de cualquier modelo**. Hasta entonces, una cifra medida sobre el banco `1.1` se escribe con esa etiqueta y no se usa para fijar un umbral.

**Qué cierra.** `plan.md:71` dice que la receta es la `1.2`, pero `config/generator_v1.1.json` y `scripts/generate_dataset.py:414` siguen en `1.1` y no existe código `1.2`. Las fichas describen una entrada que nadie ha generado: en el `1.1` el silencio queda a 2,69 dB (`ruben.md:825`) y `daniela.md:70` escribe «0 dB es el piso». El umbral de 6 dB de F10 (`daniela.md:175`) y el del detector de energía (`ruben.md:1012`) salen de la exploración del `1.1`.

**Por qué antes de la primera corrida.** `plan.md:71` dice que el banco se regenera «al final, cuando el resto de la propuesta ya esté unificado». Eso se mantiene. Lo que se añade es el límite por el otro lado: la búsqueda de la semilla 0 elige hiperparámetros sobre el banco, y si el banco cambia después, esa búsqueda ya no vale.

**Cambios de la receta `1.2`**, además de los ocho que ya están en `docs/ruben.md`, sección 10.7. El 28 de diciembre de 2026 Rubén decidió la memoria. El 29 de diciembre aceptó el 2, el 3, el 4 y el 5.

1. **Memoria** entre ventanas (cláusula 2).
2. **`dev_ataques` sobre ventanas nuevas** (cláusula 4). Decidido el 29 dic (Rubén). En la receta `1.2`, `dev_ataques` se arma sobre 300 ventanas normales nuevas, que no están en `train`. En el `1.1` cada ventana de desarrollo es una copia de una ventana de entrenamiento elegida al azar, con el ataque sumado. En la validación cruzada el modelo se ajusta con 4 de los 5 bloques, así que cerca del 80 % de esos fondos ya los vio. Un autoencoder reconstruye bien un fondo memorizado, el ataque resalta más, y la \(P_d\) de desarrollo sale inflada, más en CAE, VAE y MARSS. `test_attack` ya usa fondos nuevos: elegir hiperparámetros sobre copias y evaluar sobre fondos nuevos no mide lo mismo. Guardar `base_idx` y filtrar por pliegue deja unas 10 ventanas por celda, poco para una \(P_d\). Con ventanas nuevas, `train_noise.npy` deja de hacer falta.
3. **INR del barrido con el ancho de una franja.** Decidido el 29 dic (Rubén). En la receta `1.2`, \(B_a = 312{,}5\) kHz. En el `1.1` se escala con \(B_a = 5\) MHz (`ruben.md:319`), pero en cada instante el barrido es un tono que cabe en una franja. Con 5 MHz queda \(10\log_{10}(5\,\text{MHz} / 312{,}5\,\text{kHz}) \approx 12\) dB más fuerte por celda que un tono con la misma etiqueta, y `ruben.md:333` afirma que el nivel «significa lo mismo». El espectrograma se lee celda a celda: en cada instante el barrido ocupa una franja, igual que el tono. Etiquetarlo con 5 MHz le inyecta la potencia de 16 franjas y deja un barrido a 0 dB, por celda, como un tono de unos +12 dB. Con una franja, un barrido y un tono al mismo INR tienen la misma fuerza frente al ruido mientras cada uno está en su franja. El barrido sigue siendo más difícil por otra razón: se mueve, y cada franja lo ve poco tiempo. Es el mismo criterio con el que `ruben.md:317` ya mide el pulso mientras está encendido. La cifra de 12 dB sale de la fórmula, no de una medición. El banco en disco sigue siendo el `1.1`.
4. **Potencia del Wi-Fi sorteada por racha, entre 15 y 25 dB sobre el ruido.** Decidido el 29 dic (Rubén). En el `1.1` todas las ráfagas de todas las ventanas están a 20 dB exactos (`config/generator_v1.1.json`, `wifi_snr_db`). Lo normal casi no varía en potencia, y cualquier cambio de potencia delata al ataque. En la receta `1.2`, al empezar cada racha de Wi-Fi se sortea un valor entre 15 y 25 dB, y esa racha entera usa el mismo valor. 15 dB es el \(S/N\) mínimo que el informe UIT-R SM.2256, sección 3.2, asume para medir ocupación de sistemas digitales, excepto DSSS: el Wi-Fi sigue usable y por encima del umbral de 6 dB y del corto alcance a 10 dB. 25 dB deja el rango centrado en el valor actual, \((15+25)/2 = 20\). El ancho de 10 dB se parece a la variación temporal de un enlace fijo, no a la diferencia de decenas de dB entre un punto de acceso cercano y un cliente lejano. No hay medición cubana de 2,4 GHz que fije este rango: el 15 dB sale de la UIT; el 25 dB es decisión de este informe. Dentro de la racha la potencia no salta cada 3,3 ms. El canal vecino sigue 10 dB más débil que el Wi-Fi del canal 6 de esa racha.
5. **Se quita la regla del 50 %** para llamar ataque a una ventana. Decidido el 29 dic (Rubén). En la receta `1.2` una ventana es ataque si se le sumó un ataque. El generador nunca aplicó el corte del 50 % (`scripts/generate_dataset.py`: `dev_ataques` y `test_attack` llevan `is_attack = 1`). Tono, banda ancha, barrido, banda parcial y señal débil cubren toda la ventana. El pulso no: su ciclo de trabajo va de 12,5 % a 50 %, y la ventana cuenta como ataque si el pulso cae dentro. Con la regla y su excepción, ninguna etiqueta del banco actual cambiaría. El texto sí contradecía al código, y `ruben.md:213` y `fabian.md:167` se atribuían la regla el uno al otro. Fabián y Kendry quitan la mención de sus fichas.
6. **Metadatos nuevos por ventana:** índice temporal, tipo y ocupación de la racha, y desplazamiento del piso. Con eso se puede comprobar la memoria sin regenerar.

**Quién cambia.** Rubén añade estas seis decisiones a `docs/ruben.md`, sección 10.7, escritas como las ocho que ya tiene.

## 2. Estructura temporal del banco

**Decidido el 28 de diciembre de 2026 (Rubén): el generador `1.2` añade memoria.** En esta etapa queda como definición; se implementa cuando se regenere el banco.

**Hecho que lo motivó.** En el generador `1.1` cada ventana se sortea por separado: el tipo de tráfico (`scripts/generate_dataset.py:347-353`) y el desplazamiento del piso (`:365`) no dependen de la ventana anterior. Lo único común a una semilla es `capture_db` (`:604`). `ruben.md:839` confirma que no hay deriva. Cuatro fichas suponen lo contrario: los pares (\(t\), \(t+1\)) de MARSS (`samy.md:43`), los «tramos contiguos» de `fabian.md:57` y `fabian.md:146`, el «corte temporal» de `ruben.md:183`, `fabian.md:30` y `diego.md:296`, y el piso adaptativo del detector de energía (`ruben.md:960-961`).

**Regla.** Las ventanas siguen sin compartir muestras: ninguna ráfaga cruza de una ventana a la siguiente. Lo que pasa de una ventana a la otra son estas variables de estado.

1. **Tipo de tráfico.** Con probabilidad \(\rho\) la ventana repite el tipo de la anterior. Con probabilidad \(1-\rho\) se vuelve a sortear con la mezcla 20 / 70 / 10 (puede salir el mismo). La matriz de transición es \(P = \rho I + (1-\rho)\,\mathbf{1}\pi^{\top}\), y su distribución estacionaria es exactamente \(\pi = (0{,}20;\ 0{,}70;\ 0{,}10)\) para cualquier \(\rho\). La mezcla de `ruben.md` sección 4.1 no cambia.
2. **Ocupación del Wi-Fi.** Mientras el tipo se repite, se repite también la ocupación objetivo. Se vuelve a sortear entre 20 % y 60 % cuando se vuelve a sortear el tipo.
3. **Potencia del Wi-Fi.** Mientras dura la racha, se mantiene el valor sorteado entre 15 y 25 dB (cláusula 1, punto 4). Se vuelve a sortear cuando se vuelve a sortear el tipo.
4. **Piso.** El desplazamiento dentro de la captura es un paseo aleatorio con paso gaussiano de desviación \(\sigma_p\), reflejado en \(\pm 0{,}5\) dB. Un paseo reflejado tiene distribución estacionaria uniforme, así que el piso sigue repartido igual que en el `1.1`.

**Los dos números, y de dónde salen.** Son decisión de este informe. Se eligieron con una simulación de 200 semillas de la cadena y 300 000 pasos del paseo:

| \(\rho\) | Vecina del mismo tipo | Racha media de Wi-Fi | Desviación de la fracción de Wi-Fi en un bloque de 1 200 | En `val` (2 000) |
| ---: | ---: | ---: | ---: | ---: |
| 0 (banco `1.1`) | 54,0 % | 3,3 ventanas | 1,3 puntos | 1,0 |
| 0,8 | 90,8 % | 16,7 | 4,0 | 3,1 |
| **0,9** | **95,4 %** | **33,3 (109 ms)** | **5,8** | **4,5** |
| 0,95 | 97,7 % | 66,7 | 8,2 | 6,2 |
| 0,99 | 99,5 % | 333 | 17,4 | 13,6 |

- **\(\rho = 0{,}9\).** Se quería que la ventana vecina se pareciera de verdad, y que cada partición siguiera teniendo la mezcla de la receta. Con 0,9 la vecina repite tipo el 95 % de las veces, y un bloque de validación cruzada queda en \(70 \pm 6\) % de Wi-Fi. Con 0,99 `val` quedaría en \(70 \pm 14\) %: el umbral al 1 % dependería de cuánto Wi-Fi le tocó a esa semilla. Con 0,8 las rachas de silencio duran 6 ventanas, poco para llamarlas tramo.
- **\(\sigma_p = 0{,}02\) dB por ventana.** Se quería que el piso se moviera una cantidad medible dentro de la memoria del detector de energía, que es de 200 o 400 ventanas (`ruben.md` sección 15.6). Con 0,02 el piso cambia en media 0,19 dB en 200 ventanas y 0,24 dB en 400. Con 0,01 cambia 0,10 dB y el piso adaptativo casi no tendría qué seguir. Con 0,05 recorre todo el rango en 200 ventanas y deja de ser una deriva lenta.

**Qué ocurre en una medición real.** En un receptor, el piso no se sortea de nuevo cada 3,3 ms. Cambia poco de un instante al siguiente: la ganancia y la temperatura del receptor mueven el nivel de ruido, y el ruido del entorno también puede cambiar durante la medición. El informe UIT-R SM.2256, sección 3.4, lo trata así: medir el ruido una sola vez y usar ese valor para toda la ocupación solo vale si el ruido no cambia de forma apreciable; si no se puede suponer constante, hay que volver a medirlo, o usar un umbral dinámico que siga el ruido actual. Tandra y Sahai (2008) muestran que, si el nivel de ruido no se conoce con exactitud, el detector de energía deja de ser fiable por debajo de cierto nivel. El banco `1.1` hace lo contrario de esa deriva lenta: en cada ventana sortea `window_db` entre \(\pm 0{,}5\) dB, sin mirar la anterior.

Esa deriva lenta es el hecho real que la receta `1.2` quiere recoger. El número \(\sigma_p = 0{,}02\) dB no sale de una captura cubana de 2,4 GHz: no hay una medición que fije cuántos dB se mueve el piso en una ventana de 3,2768 ms. El rango \(\pm 0{,}5\) dB tampoco es una medición cubana; ya estaba en la receta `1.1`. Lo que sí queda declarado es la separación: la memoria del piso es realista; la velocidad concreta es decisión de este informe, elegida con la escala de tiempo del detector.

**Por qué el detector reestima el piso.** Si el ruido puede cambiar, un listón de potencia fijo deja de medir lo mismo: si el piso sube, suben las falsas alarmas; si baja, baja la detección. El UIT-R SM.2256, sección 3.4.2, pide un umbral dinámico que siga el ruido actual. En `ruben.md` sección 15 el umbral \(\tau_\alpha\) se fija una vez con `val` al 1 %; lo que se mueve es el piso. La puntuación queda en dB sobre ese piso, así que el mismo \(\tau_\alpha\) equivale a un listón que sigue al ruido. Lehtomäki, Juntti y Saarnisaari (2005) tratan el umbral de un radiómetro como CFAR, con celdas de referencia. Aquí esas celdas son ventanas recientes que el detector declaró normales.

**Qué particiones llevan la cadena.** `train`, `val` y `test_normal` se generan seguidas, con el estado corriendo de una a otra: son 11 060 ventanas consecutivas, unos 36 s de canal. Ahí «corte temporal» es literal. `dev_ataques` y `test_attack` van ordenadas por familia e INR, no en el tiempo: cada ventana base sortea su estado de la distribución estacionaria, sin memoria.

**Por qué no entra un ataque al entrenamiento.** La cadena solo tiene los tres estados normales. No existe un estado «ataque». El ataque se suma después, ventana por ventana, y solo en las dos particiones de ataque. `train`, `val` y `test_normal` salen de `build_normal_window`, que no llama a `apply_attack`.

**Costo.** El estado son un entero y dos números. No cambia la memoria ni el tiempo de generación.

**Qué cambia en las fichas.** Nada de diseño. Cada frase sobre vecinas, tramos o corte temporal cita esta cláusula. `fabian.md` define «tramo» como una racha de ventanas del mismo tipo. `ruben.md` sección 15 dice que, al puntuar `test_attack`, el piso del detector queda congelado en su valor al final de `test_normal`.

## 3. Qué genera el banco

Esta cláusula es la definición completa de lo que se genera. Lo que no está aquí no existe en el banco. Cada dato dice si ya está en el generador `1.1` o si es de la receta `1.2`.

### 3.1 Lo que no cambia de una semilla a otra

| Qué | Valor | Dónde está |
| :--- | :--- | :--- |
| Canal | Canal 6 de Wi-Fi, centro en 2 437 MHz, 20 MHz de ancho | `config/generator_v1.1.json` |
| Muestreo | 20 millones de muestras I/Q por segundo | config |
| Ventana | 65 536 muestras, 3,2768 ms, sin solape | config |
| Espectrograma | \(64 \times 64\): STFT de 256 con Hann y sin solape, suma de 4 franjas, máximo de 4 tiempos, en dB sobre el piso | cláusula 5 |
| Piso de partida | \(-98\) dBm, plano hasta \(\pm 8\) MHz del centro y 3 dB más bajo en los bordes | config |
| Semillas | 11: de la 0 a la 10 | config |
| Ventanas por semilla | 14 300 | suma de las particiones |

### 3.2 Tres tipos de ventana normal

| Tipo | Fracción | Qué lleva |
| :--- | ---: | :--- |
| Silencio | 20 % | Solo ruido |
| Wi-Fi | 70 % | Ráfagas 802.11g (QPSK 1/2, PSDU de 117 a 1 167 bytes), separadas entre 20 y 180 µs, hasta ocupar entre el 20 % y el 60 % de la ventana |
| Wi-Fi con corto alcance | 10 % | Lo anterior, más un emisor de 1 MHz que salta cada 625 µs por la banda de 2 402 a 2 480 MHz, a 10 dB sobre el ruido |

En el 10 % de las ventanas que llevan Wi-Fi hay además un **canal vecino**: otra señal Wi-Fi corrida 5 MHz hacia arriba o hacia abajo y 10 dB más débil. Es una condición dentro de los dos tipos con Wi-Fi, no un cuarto tipo. `ruben.md:656` suma 110 % por contarlo aparte.

El Wi-Fi del canal 6 queda a 20 dB sobre el ruido en el `1.1`. En la receta `1.2` se sortea por racha entre 15 y 25 dB (cláusula 1, decidido el 29 dic).

El tipo, la ocupación y el piso de una ventana dependen de la anterior, como fija la cláusula 2 (receta `1.2`).

### 3.3 Seis familias de ataque

El ataque se suma sobre una ventana normal. Dura toda la ventana, menos el pulso.

| Familia | Qué es | Ancho \(B_a\) | Dónde cae | Papel |
| :--- | :--- | ---: | :--- | :--- |
| `tone` | Tono fijo | 312,5 kHz | Entre \(-8\) y \(+8\) MHz | Desarrollo |
| `broadband` | Ruido de banda ancha | 16 MHz | Centrado | Desarrollo |
| `sweep` | Barrido lineal de 5 MHz a lo largo de la ventana | 5 MHz en el `1.1`; 312,5 kHz en la receta `1.2` (cláusula 1, 29 dic) | Empieza entre \(-8\) y \(+3\) MHz | No visto |
| `partial` | Ruido de banda parcial | 4 MHz | Centro entre \(-6\) y \(+6\) MHz | No visto |
| `pulse` | Tono encendido entre 51,2 y 204,8 µs cada 409,6 µs | 312,5 kHz | Entre \(-8\) y \(+8\) MHz | No visto |
| `weak` | Ruido estrecho con aspecto de fondo | 2 MHz | Centro entre \(-8\) y \(+8\) MHz | No visto |

**Nivel.** La etiqueta es el INR: potencia del ataque dividida entre la del ruido **en la banda que el ataque ocupa**, \(\text{INR} = P_a / (N_0 B_a)\). En el pulso, \(P_a\) es la potencia mientras está encendido (receta `1.2`). Los niveles de la prueba son siete: \(-10, -5, 0, +5, +10, +15, +20\) dB. Los de desarrollo son tres: \(-10, -5, 0\) dB.

### 3.4 Cinco particiones por semilla

| Partición | Ventanas | Contenido | Uso permitido |
| :--- | ---: | :--- | :--- |
| `train` | 6 000 | Solo normal | Ajustar modelo y normalización. Búsqueda en la semilla 0 |
| `val` | 2 000 | Solo normal | Solo fijar el umbral (cláusula 8) |
| `test_normal` | 3 060 | Solo normal | Una evaluación final por semilla |
| `dev_ataques` | 300 | 2 familias × 3 niveles × 50 | Elegir hiperparámetros en la semilla 0 |
| `test_attack` | 2 940 | 6 familias × 7 niveles × 70 | Una evaluación final por semilla |

- **Orden.** `train`, `val` y `test_normal` son ventanas consecutivas del mismo tramo de canal: 11 060 ventanas, unos 36 s (receta `1.2`). `dev_ataques` y `test_attack` van ordenadas por familia y por nivel, no en el tiempo (`scripts/generate_dataset.py:750-756`).
- **La prueba son dos archivos.** `fabian.md:36` habla de un «Test 6 000» único. `ruben.md:1005` supone un «orden temporal de prueba» que `test_attack` no tiene.
- **Ningún ataque** entra a `train`, `val` ni `test_normal`.
- **La semilla 0** se usa solo para buscar. Las semillas 1 a 10 evalúan.
- En todo el banco: \(11 \times 14\,300 = 157\,300\) ventanas. De ellas, \(10 \times 6\,000 = 60\,000\) son de prueba en las semillas de evaluación, con 700 ventanas por cada familia y nivel.

### 3.5 Archivos que quedan en disco, por semilla

En `data/banks/seed_XX/`, que no se sube al repositorio:

| Archivo | Forma y tipo | Qué es |
| :--- | :--- | :--- |
| `<partición>_iq.npy` | \((N, 65\,536)\), `complex64` | Las muestras I/Q |
| `<partición>_spec.npy` | \((N, 64, 64)\), `float32` | El espectrograma de la cláusula 5 |
| `<partición>_meta.npz` | Un arreglo por campo, de largo \(N\) | Los metadatos de la tabla de abajo |
| `<partición>_spec.npz` | — | Espectrograma y metadatos en un solo archivo |
| `floor.npy` | \((64,)\), `float64` | El piso por franja, estimado con `train` |
| `manifest.json` | — | Semilla, versión, cuentas, piso y el hash SHA-256 de cada archivo |

`<partición>` es `train`, `val`, `test_normal`, `dev_ataques` o `test_attack`. Una copia del manifiesto va al repositorio, en `manifests/seed_XX.json`. `ruben.md:560` dice que todo va en un `.npz`; el I/Q va aparte.

Cada semilla ocupa unos 7,5 GB y tarda entre 19 y 25 minutos en generarse (`building_dataset.md`, secciones 11 a 22). Las 11 semillas son unos 82 GB. Los modelos leen `*_spec.npy`; el I/Q solo hace falta para rehacer el espectrograma.

**Lo que el banco no guarda:** el vector de 12 características (cláusula 7), ninguna normalización (cláusula 6) y, desde la receta `1.2`, `train_noise.npy` (cláusula 4).

### 3.6 Metadatos de cada ventana

| Campo | Qué dice | Desde |
| :--- | :--- | :--- |
| `is_attack` | 0 normal, 1 ataque | `1.1` |
| `normal_type` | `silence`, `wifi` o `wifi_short`: el fondo de la ventana | `1.1` |
| `attack_type` | Una de las seis familias, o `none` | `1.1` |
| `inr_db` | El INR con el que se inyectó el ataque. Es la etiqueta de nivel | `1.1` |
| `inr_db_estimado` | El INR rehecho con el ruido estimado. Solo para auditar | `1.1`, corregido en `1.2` |
| `isr_db` | Ataque frente al Wi-Fi, cuando hay Wi-Fi. Dato secundario | `1.1`, corregido en `1.2` |
| `seed`, `generator_version` | De qué corrida salió | `1.1` |
| `adjacent`, `occupancy`, `n0`, `pa`, `ba_hz`, `center_hz`, `short_visible`, `pulse_duty` | Para rehacer ocupación, INR e ISR sin regenerar | `1.2` (`ruben.md` §5.1) |
| Índice temporal, ocupación de la racha, desplazamiento del piso | Para comprobar la memoria | `1.2`, propuesta de la cláusula 1 |

### 3.7 Lo que queda fuera: WIRID

**Decidido el 28 de diciembre de 2026 (Rubén): WIRID sale de la propuesta.** No da tiempo a hacer las dos cosas. El único banco es el generado.

Esto tiene una consecuencia que la propuesta tiene que decir: **ya no hay una prueba con señal real**. `diego.md:293` daba WIRID como respuesta al riesgo de que, con todo simulado, los modelos parezcan mejores de lo que son. Ese riesgo pasa a ser un límite declarado, en `ruben.md` sección 12, y WIRID queda como trabajo futuro en una frase.

Dónde hay que quitarlo:

| Archivo | Líneas | Qué hacer |
| :--- | :--- | :--- |
| `ruben.md` | Secciones 9.1 a 9.5 (`:452-530`) y 10.4 (`:625-636`) | Se quitan. La 9.6, «otros conjuntos», se queda como descarte por escrito |
| `ruben.md` | `:7`, `:9`, `:19`, `:75`, `:79`, `:101`, `:325`, `:367`, `:382`, `:546`, `:586-599`, `:641-650`, `:666`, `:717`, `:769`, `:915`, `:929` | Menciones sueltas. El título de la sección 10 habla de «los dos bancos» |
| `ruben.md` | `:28`, `:536` | Son filas de las tablas de conjuntos revisados. Se quedan, con WIRID como descartado por tiempo |
| `ruben.md` | Sección 12 | Añadir el límite: no hay prueba con captura real |
| `kendry.md` | `:15`, `:73`, `:159` | Quitar la «prueba de realismo» |
| `fabian.md` | `:39` | Quitar la frase |
| `diego.md` | `:7`, `:293` | Quitar la mención; el riesgo de `:293` pasa a límite declarado |
| `plan.md` | `:71` | Quitar la mención |
| `building_dataset.md` | `:13`, `:335`, `:647`, `:670` | Quitar las cuatro |

`state_of_art.md` sí conserva WIRID: allí es una revisión de lo que existe, no una promesa de usarlo.

## 4. De dónde salen las ventanas de `dev_ataques`

**Decidido el 29 de diciembre de 2026 (Rubén).** En el `1.2`, `dev_ataques` se arma sobre 300 ventanas normales **nuevas**, que no están en `train`. El tamaño, las dos familias, los tres niveles y el papel de elegir hiperparámetros en la semilla 0 no cambian. El banco en disco sigue siendo el `1.1`.

**Qué cierra.** En el `1.1` cada ventana de desarrollo es una copia de una ventana de entrenamiento elegida al azar, con el ataque sumado (`scripts/generate_dataset.py:709-718`). En la validación cruzada de `fabian.md:65-70` el modelo se ajusta con 4 de los 5 bloques, así que cerca del 80 % de los fondos de desarrollo ya los vio en el ajuste. Un autoencoder reconstruye bien un fondo que memorizó, y entonces el ataque resalta más de lo que resaltaría sobre un fondo nuevo. La detección de desarrollo sale inflada, y más en los modelos con más capacidad. Los metadatos no guardan el índice de la ventana base (`:405-415`), así que tampoco se puede filtrar por pliegue. `test_attack` ya suma el ataque sobre tráfico normal nuevo: la búsqueda y la prueba tienen que medir sobre fondos que el modelo no memorizó.

**Por qué no se deja el `1.1`.** Copiar `train` abarata la generación, pero premia al modelo que memoriza. La semilla 0 elige hiperparámetros con esa \(P_d\). Si esa cifra está inflada, la configuración ganadora puede no ser la que mejor detecta sobre un fondo nuevo.

**Efecto en la memoria.** `train_noise.npy` (unos 3 GB) solo se conserva para armar `dev_ataques` (`scripts/generate_dataset.py:640`). Con ventanas nuevas ese archivo deja de hacer falta: la generación mantiene abierto un mapa de 3 GB en vez de dos, que es justo lo que cortó la corrida del 24 de diciembre (`building_dataset.md`, sección 10).

**Alternativa descartada.** Guardar `base_idx` y, en cada pliegue, puntuar solo las ventanas cuya base cayó en el bloque de evaluación. Deja unas 60 ventanas por pliegue repartidas en 6 celdas: 10 por celda es poco para una \(P_d\).

## 5. Forma, ejes y unidades de la entrada

**Regla.** `<nombre>_spec.npy` tiene forma \((N, 64, 64)\), tipo `float32`, en **dB sobre el piso de cada franja**.

- **Eje 1 = tiempo**: 64 columnas de 51,2 µs.
- **Eje 2 = frecuencia**: 64 franjas de 312,5 kHz, de menor a mayor (índice 0 = \(-10\) MHz respecto del centro, por el `fftshift`).

Sale así del código: `scripts/generate_dataset.py:118-136`. Los modelos de imagen leen el tensor \((1, 64, 64)\) con ese mismo orden. Las cuatro subbandas del detector de energía son las franjas 0–15, 16–31, 32–47 y 48–63 **del eje 2**.

El piso lo calcula el generador con todo `train` y viene ya restado. Es parte del dato, como la calibración de un receptor: no se recalcula por pliegue ni con el submuestreo.

**Qué cierra.** Ninguna ficha fija el orden de los ejes (`daniela.md:144`, `daniela.md:188`, `samy.md:80`). Una característica como F11, «movimiento del pico en el tiempo», da otro número si los ejes se leen al revés. `ruben.md:1051` dice que el detector recalcula el piso con el submuestreo; no puede, porque ya viene restado.

## 6. Normalización

**Regla (propuesta).** La media y la desviación del z-score **son parte del modelo**: se ajustan con exactamente las mismas ventanas con las que se ajusta el modelo, y se guardan con él.

- En la validación cruzada: con los 4 bloques de ajuste de ese pliegue.
- En las semillas 1 a 10: con el subconjunto de `train` de esa corrida.
- Nunca con `val`, `dev_ataques` ni la prueba. Nunca por ventana.

Imagen: una sola \(\mu_0\) y una sola \(\sigma_0\) para las 4 096 celdas. Vector: una media y una desviación por característica. El detector de energía no lleva z-score.

**Qué cierra.** `daniela.md:93` congela \(\mu_0\) y \(\sigma_0\) con todo `train` y los guarda en disco (`daniela.md:118-122`). `fabian.md:59` los recalcula en cada pliegue. `kendry.md:241` dice que no se reajustan. Gana la regla de Fabián: si la media se calcula con todo `train`, el bloque de evaluación del pliegue ya influyó en el ajuste.

**Consecuencia.** No se guardan `*_feat_z.npy`, `norm_imagen.json` ni `norm_vector.json` como parte del banco. El banco guarda el dato sin estandarizar.

**Submuestreo del 90 %** (`fabian.md:144`). Un solo sorteo por semilla, hecho una vez y guardado en `subset_seed_XX.npy`. Los seis modelos leen ese archivo. Se sortea por tramos, que son las rachas de ventanas del mismo tipo de la cláusula 2. Hoy `ruben.md:274` lo da como opcional y `daniela.md` y `diego.md` no lo mencionan.

## 7. Vector de 12 características

**Regla (propuesta).** Un solo script, `scripts/build_features.py`, lee `<nombre>_spec.npy` y escribe `<nombre>_feat.npy`, de forma \((N, 12)\), en el orden F1 a F12 de `daniela.md` sección 3.2, **sin** z-score. Isolation Forest, PCA y la forma de entrada del detector de energía leen ese archivo. Nadie recalcula una característica dentro de su modelo.

**Qué cierra.** `fabian.md:92` dice que el vector «ya está guardado». Ningún manifiesto lo lista y ningún script lo produce (`daniela.md:124`). La tabla de las 12 características está copiada en `kendry.md:133-146`.

**Falta definir** (Daniela): qué valen F4 y F5 cuando la desviación es 0, y si el script entra al `1.2` o se corre aparte.

## 8. Para qué sirve la validación

**Regla (propuesta).** `val` sirve para **una sola cosa**: fijar el umbral \(\tau_\alpha\) (`docs/fabian.md`, paso 4). La parada temprana de las redes usa un **10 % apartado del conjunto de ajuste**, que no entra al descenso por gradiente.

**Qué cierra.** `fabian.md:35` y `fabian.md:72` dicen que `val` solo calibra el umbral. `fabian.md:103`, `daniela.md:301`, `diego.md:138` y `samy.md:155` paran el entrenamiento mirando `val`.

**Por qué importa.** Si la red se para en el punto donde mejor le va a `val`, las puntuaciones de `val` quedan más bajas que las de un dato nuevo. El umbral sale más bajo y la falsa alarma en la prueba sube por encima del 1 %. Eso solo les pasa a los tres modelos con épocas, así que la comparación a igual falsa alarma deja de ser igual.

**El umbral.** \(\tau_\alpha = s_{(\lceil (1-\alpha) N \rceil)}\) sobre las \(N = 2\,000\) puntuaciones de `val`. Alarma si \(s > \tau_\alpha\). \(\alpha = 1\,\%\) decide; \(5\,\%\) es contraste. Toda puntuación va orientada como «mayor = más anómalo».

## 9. Presupuesto y método de búsqueda

**Hecho.** Las rejillas declaradas son: MARSS 20, energía 12, Isolation Forest 9, PCA 6, CAE 6, VAE 6 (`fabian.md:154`). `plan.md:207` pide que ninguna pase del CAE ni del VAE. `fabian.md:152` lo llama «el mismo presupuesto» y es solo un tope común. Además el tope de 20 se fijó **después** de ver las rejillas («las rejillas ya cerradas caben en 20», `fabian.md:154`), y cada rejilla se recortó para caber. El espacio de búsqueda quedó definido por el presupuesto, y no por lo que cada modelo necesita.

**Criterio de Rubén (28 de diciembre de 2026).** La búsqueda no se queda con las opciones que se pensaron para caber en 20. El espacio se amplía donde haga falta, y los modelos 1, 2 y 3 usan otro método de búsqueda si desarrolla mejor el modelo.

**Regla (propuesta).** Se separan dos cosas que hoy están mezcladas.

**a) El espacio lo fija el modelo.** Cada ficha escribe el espacio completo de sus hiperparámetros, sin mirar el presupuesto: rangos continuos o en escala logarítmica donde corresponda, justificados con nuestra entrada (\(64 \times 64 \times 1\) en dB, 6 000 ventanas). Un rango no puede ser «el valor del paper por 0,5, 1 y 2». El valor del paper entra como punto de partida.

**b) El presupuesto lo fija la comparación.** Todos los modelos tienen el mismo número de intentos \(N\). Un modelo usa menos solo si agota su espacio antes.

- **\(N = 50\)**, que es lo que usó el artículo de MARSS con Optuna (Garlick et al., 2025; `samy.md:125`). Así la réplica no busca menos que el trabajo que replica, y los otros cinco reciben lo mismo.
- **Tope de tiempo.** Después de la corrida de humo se mide cuánto tarda una época de cada red. Si 50 intentos de los tres modelos profundos no caben en la cuota de GPU, \(N\) baja **para los seis** hasta que quepan. Ese número se escribe cuando exista la medición.

**c) El método depende de cuánto cuesta un intento.**

| Modelos | Costo de un intento | Método |
| :--- | :--- | :--- |
| 1 Detector de energía, 4 PCA | Milisegundos, sin azar | **Rejilla completa** del espacio, con los 5 pliegues desde el principio. No hace falta cribado: se prueba todo |
| 3 Isolation Forest, 2.ª etapa de MARSS | Segundos, con azar | **Optuna (TPE)**, \(N\) intentos, 5 pliegues desde el principio. `max_samples` en escala logarítmica. `n_estimators` no se busca: se fija en el valor donde la puntuación deja de cambiar entre repeticiones, y esa curva se enseña |
| 5 CAE, 6 VAE, CNN de MARSS | Minutos, en GPU | **Optuna (TPE) con poda**: un pliegue, y los intentos que van peor que la mediana se cortan antes. Las 4 mejores van a los 5 pliegues |

En todos los casos la **receta de partida se encola como intento 0** (`study.enqueue_trial`), con semilla fija del muestreador, y se guarda el estudio completo.

**Lo que no cambia.** El cribado y la confirmación de `docs/fabian.md`, paso 3, son esta misma idea hecha a mano: muchos intentos baratos, y solo los mejores pagan el entrenamiento completo. La poda de Optuna es la versión automática del «tope de 10 épocas». La confirmación con 5 pliegues y el criterio de la cláusula 10 quedan igual.

**MARSS.** Es un solo modelo con \(N\) intentos en total. Las dos etapas se buscan juntas, como en el artículo: un intento propone la CNN, la PCA y el bosque a la vez. Lo que cambia frente al artículo es el objetivo: allí se maximizó la exactitud sobre normales de entrenamiento; aquí, la \(P_d\) en `dev_ataques` con la falsa alarma controlada.

**VAE.** Busca su propio ancho y su propia tasa dentro de sus \(N\) intentos. Hoy hereda los que ganó el CAE (`diego.md:132-135`), que se eligieron para otra pérdida.

**PCA.** Con 12 características solo hay 11 valores posibles de \(k\). Busca \(k\) de 1 a 11 y agota su espacio con 11 intentos. Seis niveles de varianza pueden dar el mismo \(k\) dos veces.

**Frases que hay que cambiar.** `fabian.md:154` (el tope de 20 y su justificación), `fabian.md:157` («nadie sortea 20 combinaciones»; su motivo era perder la receta de partida, y encolarla lo resuelve), `plan.md:207` y `samy.md:119-125`. `plan.md:311` no se toca: prohíbe «Optuna con más intentos solo para un modelo», y aquí los seis tienen los mismos.

**Para la defensa.** A «¿en qué se basaron para esos hiperparámetros si la imagen del paper era de \(400 \times 400\)?» se responde: el paper dio el método y el punto de partida; el espacio sale de nuestra entrada; el valor sale de una búsqueda con el mismo presupuesto para los seis, con nuestros datos, y el registro de los intentos está guardado.

## 10. Criterio de selección

**Regla.** El de `docs/fabian.md`, paso 2, en este orden:

1. Se descartan las configuraciones con falsa alarma media mayor que \(2\alpha\).
2. Gana la de mayor \(P_d\) media en `dev_ataques` a \(-10\), \(-5\) y 0 dB.
3. Si varias quedan a menos de **un error estándar** de la mejor, se elige la más simple.

**Qué cierra.** `plan.md:304` y `ruben.md:1029` dicen «si empatan», que es otra regla. Vale la de un error estándar, que es la que tiene cita (Hastie, Tibshirani y Friedman, 2009, sección 7.10).

**Falta.** Cada ficha tiene que escribir qué significa «más simple» en su modelo (menos parámetros, menos árboles, menor \(k\)). Hoy solo lo hace `ruben.md:1029`.

## 11. Métrica principal y bloques de Friedman

**Regla.**

- **Métrica principal:** \(P_d\) media sobre INR \(\in \{-10, -5, 0\}\) dB y las **seis** familias, con el umbral al 1 % (`diego.md:245`).
- **Generalización**, aparte: \(P_d\) en las cuatro familias no vistas dividida entre la de las dos de desarrollo.
- **Friedman y Nemenyi:** \(N = 18\) bloques (3 INR × 6 familias), cada uno con la \(P_d\) promediada sobre las semillas 1 a 10 (`diego.md:237-238`).
- **Las semillas** dan la media, la desviación y el intervalo bootstrap. No son bloques de Friedman.

**Qué cierra.** `ruben.md:299` define la principal solo con los ataques no vistos. `fabian.md:165` dice que «esa media entra a Friedman», un solo número por modelo, con el que no hay prueba posible. `ruben.md:256` y `fabian.md:148` describen una comparación pareada por semilla, que `diego.md:237` descarta.

## 12. Qué mide la latencia

**Regla (propuesta).** La latencia de una ventana es el tiempo desde que su espectrograma \(64 \times 64\) está en memoria hasta la decisión. **Incluye** el cálculo de las características que use el modelo, la normalización, la puntuación y la comparación con el umbral. **Excluye** la STFT y la lectura de disco, que son iguales para los seis.

Se mide en CPU, en la misma máquina, con lote de 1: 100 ventanas de calentamiento y después 1 000 medidas. Se informa la mediana y el percentil 95.

**Qué cierra.** `kendry.md:22` incluye la extracción de características y `kendry.md:218` y `fabian.md:299` parten del vector ya calculado. `daniela.md:309` cuenta lectura y z-score. `diego.md:177` cuenta solo «una pasada por la red».

**Por qué incluir las características.** La latencia pesa 20 % en la decisión (`diego.md:261`). Una red convolucional paga dentro de su pasada por extraer su representación. Si a Isolation Forest y a PCA se les regala el vector, se compara medio modelo contra uno entero.

**Por qué en CPU.** El caso de uso es un monitor de espectro. Medir unos modelos en GPU y otros en CPU compara máquinas.

## 13. Semillas

**Regla.** La semilla 0 busca y no evalúa. Las semillas 1 a 10 evalúan con la configuración congelada. Si la GPU no alcanza, se usan las semillas **1 a 5** para los seis modelos, y se decide antes de correr ninguna prueba.

**Qué cierra.** `fabian.md:140` dice «un mínimo de 5» sin decir cuáles.

## 14. Convenciones menores

- **`max_features = 1.0`**, con punto decimal. En scikit-learn el entero `1` significa una sola característica por árbol. Hoy está de las dos formas: `samy.md:138` y `kendry.md:187` frente a `samy.md:153`, `kendry.md:199` y `fabian.md:227`.
- **Número de parámetros de una red:** se escribe el que da el código (`sum(p.numel() for p in model.parameters())`), no una cuenta a mano. `daniela.md:309` dice 58 000 y `diego.md:176` dice 66 000; el conteo de la arquitectura escrita da unos 34 000 y 42 000. Hay que recontar con el código cuando exista.
- **Referencias a pasos del protocolo:** el umbral es el paso 4 y el barrido de INR el paso 7. `diego.md:217`, `diego.md:245` y `ruben.md:1089` apuntan al paso equivocado. Mejor citar por nombre de la cláusula de este archivo.
- **Tres frases del plan que ya no valen:** `plan.md:207` (la limpieza como hiperparámetro; `samy.md:87` la deja encendida), `plan.md:301` (100 o 200 árboles; `kendry.md:184` busca también 300) y `plan.md:356` (fija total y cuatro subbandas; `ruben.md:969` lo busca).
- **Versiones.** Un solo `requirements.txt` en la raíz. Hoy `ruben.md:683` y `kendry.md:252` dan versiones distintas de Python.

## 15. Constantes que todavía no tienen criterio

`plan.md:65` dice que «porque es habitual» no alcanza. Estas siguen sin criterio escrito, o se citan en círculo:

| Constante | Dónde | Qué pasa | Dueño |
| :--- | :--- | :--- | :--- |
| 4 configuraciones a confirmación | `fabian.md:96` | Remite al paso 3, que no explica el 4 | Fabián |
| 10 semillas | `ruben.md:194`, `fabian.md:140` | Cada uno dice que lo fijó el otro | Rubén y Fabián |
| \(\alpha = 0{,}05\) de Friedman | `diego.md:309` | «Valor convencional» | Diego |
| Pesos 50 / 20 / 20 / 10 | `diego.md:255` | «Vienen del documento de apoyo» | Diego |
| Paciencia 5; lote y tope de épocas de CAE y VAE | `daniela.md:301`, `diego.md:138` | Sin criterio; lote y tope no aparecen | Daniela y Diego |
| Filtros 53-21-40-21, kernel, padding, lote 32, 50 épocas | `samy.md` §6 | **Cerrado el 29 dic:** filtros, padding y lote se buscan; kernel y épocas quedan con argumento | Samy |
| Aumentación \(\pm 1\) dB | `samy.md` §4; `ruben.md`, sección 7.2 | **Cerrado el 29 dic en `samy.md`:** se busca entre sin aumentación y \(\pm 0{,}5\) dB. Falta que `ruben.md`, sección 7.2, deje de citar el \(\pm 1\) dB de MARSS | Rubén |
| Arquitectura 16-32-\(C\) | `daniela.md:228` | Sin fuente ni criterio; con \(C = 64\) el latente mide 4 096, igual que la entrada | Daniela |
| \(\beta = 4\) | `diego.md:141` | De Higgins et al., con otro tamaño de latente | Diego |
| \(T_{max}\) | `fabian.md:155` | Sin número y sin decir qué acota | Fabián |

Los rangos de hiperparámetros de esta tabla se resuelven con la cláusula 9.

## 16. Dónde vive cada tema

Cada tema se explica en un solo archivo. Los demás lo citan en una frase.

| Tema | Vive en | Hoy también está en |
| :--- | :--- | :--- |
| Canal, ventana, mezcla, particiones, semillas | `ruben.md` | `plan.md:71`, `fabian.md`, `kendry.md`, `daniela.md`, `diego.md`, `samy.md` |
| Receta del espectrograma | `ruben.md` §8 | `daniela.md:64-69`, `plan.md:350` |
| 12 características | `daniela.md` §3 | `kendry.md:133-146` |
| Cribado, confirmación, umbral | `fabian.md` | `plan.md:290-315`, y resumido en las otras cinco fichas |
| Por qué varias semillas; estadística | `diego.md` | `ruben.md:230-262`, `fabian.md:136-148` |
| Por qué no supervisado; catálogo de ataques | `kendry.md` | `plan.md:228-237` |
| Qué se toma de la tesis de MARSS | `samy.md` | `ruben.md:873-917` |
| Arquitectura del codificador | `daniela.md` §4.4 | `diego.md:104-111` |
| Lo común a los seis | este archivo | — |

## 17. Origen de cada valor y «Desarrollo del modelo»

**Columna de origen.** En la tabla de hiperparámetros de cada ficha, cada valor lleva una de cuatro etiquetas:

- **Buscado**: sale de la búsqueda de la semilla 0. Se escribe el rango y por qué ese rango.
- **Heredado con argumento**: viene de un trabajo citado, y la ficha dice por qué vale con nuestra entrada.
- **Fijado por criterio**: lo decide el equipo, con las opciones que había y por qué esa.
- **Sin sustento**: todavía no tiene ninguna de las tres. No puede quedar ninguno al entregar.

**«Desarrollo del modelo».** Hoy esa sección es, en las seis fichas, una lista de referencias sin texto (`samy.md:157`, `diego.md:149`, `kendry.md:266`, `daniela.md:330`, `ruben.md:1096`, `fabian.md:320`), y varias de esas referencias no se usan en ninguna frase. La sección tiene que responder, en este orden:

1. **Cómo desarrollaron este modelo los trabajos citados**: qué buscaron, con cuántos intentos, sobre qué dato.
2. **Qué cambia en nuestro caso**: tamaño y canales de la entrada, cantidad de ventanas, qué es \(H_0\).
3. **Receta de partida**, y de dónde sale cada número.
4. **Qué se busca y en qué rango**, con el argumento del rango.
5. **Cómo se sabe que el modelo está roto** antes de buscar: qué mira la corrida de humo en este modelo.
6. **Qué se espera ver** si el modelo sirve, escrito como hipótesis.

Una referencia entra a esa sección solo si alguna de esas seis respuestas la usa.

---

## Firmas

Cada dueño pone su nombre y la fecha cuando aprueba la cláusula. Si no está de acuerdo, lo dice en el grupo y se cambia la cláusula antes de firmar. Una cláusula «de todos» necesita las seis firmas.

| # | Cláusula | Firma quien | Firmado |
| ---: | :--- | :--- | :--- |
| 1 | Versión del banco y cambios del `1.2` | Rubén | Rubén (29 dic) |
| 2 | Estructura temporal | Rubén, Samy, Fabián | Rubén (28 dic, por chat); Samy (29 dic) |
| 3 | Qué genera el banco (y WIRID fuera) | Rubén, Fabián | Rubén (29 dic) |
| 4 | Origen de `dev_ataques` | Rubén | Rubén (29 dic) |
| 5 | Forma, ejes y unidades | Daniela, Rubén | Rubén (29 dic); Daniela (30 dic) |
| 6 | Normalización | Daniela, Fabián | Daniela (30 dic) |
| 7 | Vector de 12 características | Daniela, Kendry | Kendry (30 dic); Daniela (30 dic) |
| 8 | Para qué sirve la validación | Fabián, Daniela, Diego, Samy | Samy (29 dic); Diego (29 dic); Daniela (30 dic) |
| 9 | Presupuesto y método de búsqueda | Todos | Samy (29 dic); Rubén (29 dic); Diego (29 dic); Kendry (30 dic); Daniela (30 dic) |
| 10 | Criterio de selección | Fabián | |
| 11 | Métrica principal y Friedman | Diego, Fabián, Rubén | Diego (29 dic); Rubén (30 dic) |
| 12 | Qué mide la latencia | Diego, Kendry | Diego (29 dic); Kendry (30 dic) |
| 13 | Semillas | Fabián | |
| 14 | Convenciones menores | Todos | Samy (29 dic); Diego (29 dic); Rubén (30 dic); Kendry (30 dic); Daniela (30 dic) |
| 15 | Constantes sin criterio | Cada dueño cierra las suyas en su ficha | |
| 16 | Dónde vive cada tema | Todos | Samy (29 dic); Diego (29 dic); Rubén (30 dic); Kendry (30 dic); Daniela (30 dic) |
| 17 | Origen de cada valor y «Desarrollo del modelo» | Todos | Samy (29 dic); Diego (29 dic); Rubén (30 dic); Kendry (30 dic); Daniela (30 dic) |
