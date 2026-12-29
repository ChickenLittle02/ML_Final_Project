# Propuesta de dataset: simulación del canal Wi-Fi cubano de 2,4 GHz para detectar anomalías del espectro

El objetivo de este proyecto es armar un marco que se pueda usar en Cuba para vigilar un canal de la banda de 2,4 GHz y avisar cuando aparece una interferencia. Comparar seis modelos forma parte de ese trabajo. Los seis modelos son el detector de energía adaptativo, la réplica de MARSS, Isolation Forest, PCA, el autoencoder convolucional (CAE) y el autoencoder variacional (VAE, modelo 6 de Diego).

El tema pide un framework de vigilancia espectral, como MARSS, con aprendizaje no supervisado, capaz de detectar interferencias o anomalías sin conocer de antemano el patrón del ataque, y resistente cuando la interferencia es débil frente al ruido.

Para entrenarlos hace falta un conjunto de datos donde se sepa qué es tráfico normal y qué es un ataque, y donde se pueda controlar qué tan débil es la interferencia. En diciembre de 2026 busqué capturas publicadas de esa banda en Cuba y conjuntos abiertos del espectro. No apareció un dataset cubano abierto de 2,4 GHz con muestras en fase y cuadratura (I/Q), ni con el nivel de ruido de fondo. Por eso el banco principal de esta propuesta se genera. WIRID, que sí es una captura real de Wi-Fi, queda como prueba de realismo y no entra al entrenamiento cubano.

Este documento fija el canal, el tráfico normal, la forma de generar los ataques, la forma de medir la interferencia débil, el piso de ruido, el espectrograma de 64 × 64, las particiones, el papel de los datos públicos y la forma de generar el banco. El papel de cada familia, desarrollo o no visto, lo cierra el catálogo de `docs/kendry.md`. Cada decisión lleva su justificación. La receta cerrada de esta etapa es el generador `1.2`, con las decisiones de la sección 10.8. El banco que está en disco sigue siendo el `1.1`. Se regenera al final, cuando el resto de la propuesta ya esté unificado, para no repetir la corrida si otra decisión obliga a reajustar el generador. La exploración del banco `1.1`, con cifras sacadas de los archivos, está en la sección 13. Esas cifras se vuelven a medir cuando exista el banco `1.2`. La primera mitad operativa de MARSS, camino de los datos, supresión de fondo y doble validación en simulación y por aire, está en la sección 14. La ficha del modelo 1, el detector de energía con umbral adaptativo, está en la sección 15. Cómo se reproduce el banco `1.1`, con semilla, ventana, solape nulo, versión del generador y hashes, está en la sección 10.7. El entorno y los comandos están en `building_dataset.md`. El Wi-Fi sale de `gr-ieee802-11`. El resto del experimento se arma en Python. WIRID sigue sin descargarse.

---

## 1. Justificación del espectro y del dataset

El rango de investigación pedido va de 800 MHz a 3,5 GHz. En ese tramo hay bandas con tráfico, como la telefonía móvil, el Wi-Fi de 2,4 GHz o algunos enlaces de 3,5 GHz, y también hay canales que pueden estar en silencio. MARSS ensayó el caso sin tráfico: entrenó con un canal vacío, solo con ruido, y trató cualquier señal distinta de ese fondo como interferencia. Ese ensayo es válido para su red táctica, porque allí no querían usar una transmisión propia como referencia. En esta propuesta se prueba el otro caso, un canal con tráfico, porque en una banda compartida lo normal no es el silencio.

Dentro de 800 MHz a 3,5 GHz se elige el canal 6 de 2,4 GHz, a 2437 MHz y 20 MHz. En Cuba esa banda está regulada para Wi-Fi, equipos de corto alcance y control de drones, según las Resoluciones 98/2019, 95/2019, 67/2021 y 70/2021. El canal 6 sale de la canalización \(f_c = 2407 + 5n\) MHz.

La búsqueda de datasets, entre 800 MHz y 3,5 GHz, no encontró un conjunto que cumpliera las normativas cubanas y, a la vez, sirviera para este experimento. WIRID es Wi-Fi real de 2,4 GHz, pero de Bogotá, a 15 millones de muestras por segundo y en los canales 1 a 11. WASD cubre LTE entre 862 y 2700 MHz y 5G entre 3,4 y 3,7 GHz, medido en Corea. CIPSEC está en 2,4 GHz, a 5 millones de muestras por segundo. El conjunto de Montreal mide 2,4 GHz en Canadá, también a 15 millones de muestras por segundo. La campaña cubana de Bejucal–Quivicán llega solo hasta 1 GHz, y describe ocupación, no un banco de anomalías en 2,4 GHz. Ninguno reproduce el canal cubano de 20 MHz, la canalización de la Resolución 98/2019 y un tráfico normal separable de los ataques. Por eso el banco principal se genera, y WIRID queda solo como prueba de realismo.

### 1.1 Trabajos de este canal y qué se tomó de cada uno

| Referencia | Qué hicieron en este canal | Qué se aprovechó en el proyecto |
| :--- | :--- | :--- |
| Garlick et al., 2025, y Garlick, 2024. MARSS | Vigilancia no supervisada en 2,4 GHz y 20 MHz, con canal vacío. Comparan la interferencia con el ruido y ensayan también otras bandas. | El método: aprender solo lo normal, puntuar una interferencia desconocida y medir el caso de interferencia débil. El canal vacío no se copia como único tráfico normal. |
| Xu et al., 2021 | Detección no supervisada en la banda ISM de 2,4 GHz, con Wi-Fi como uso normal. Espectrograma de 64 × 64 y anomalía sumada sobre capturas normales. | El tamaño 64 × 64, la transformada sin solape y la forma de armar el ataque: primero lo normal, encima la interferencia. |
| Tian, Xu et al., 2022 | El mismo tipo de detección en 2,432 GHz y 20 MHz. Bajan el espectrograma de 256 × 256 a 64 × 64 y tratan la dilución de señales cortas. | El ancho de 20 MHz y el cuidado de no borrar un ataque breve al reducir el espectrograma. |
| Rugeles, Guillén y Sampaio, 2024. WIRID | Captura real de Wi-Fi de 2,4 GHz, con tramos normales y un interferidor. | Prueba de realismo. No entra al entrenamiento cubano, porque no cumple el canal de 20 MHz ni la canalización cubana. |
| Resoluciones 98/2019, 95/2019, 67/2021 y 70/2021 | Fijan en Cuba el uso de 2400–2483,5 MHz. | Definen qué cuenta como tráfico normal: Wi-Fi, corto alcance autorizado, control legal de drones y silencio. |

Estas referencias no dicen que el canal cubano ya esté medido. Dicen que 2,4 GHz y 20 MHz ya se usaron para vigilancia y detección de anomalías, y que de ahí se pueden tomar el método, la representación y la forma de inyectar el ataque.

### 1.2 Qué es una red táctica cognitiva

Una red táctica comunica unidades en operación con un centro de mando. En ese entorno puede haber interferencia o interferencia intencional, y el enlace puede perderse. Cognitiva quiere decir que la red escucha el espectro, ve qué canales están libres o interferidos, y puede cambiar de frecuencia para seguir comunicando. MARSS se propuso para esa vigilancia: detectar una interferencia desconocida, también cuando llega débil.

MARSS ensayó el primer caso: entrenó con un canal vacío y trató cualquier señal distinta del ruido como interferencia. Eso vale cuando el canal debía estar en silencio. En una red táctica real, las transmisiones propias forman parte de lo normal. Si el detector solo conoce el silencio, el tráfico de la propia red dispararía falsas alarmas.

### 1.3 Cómo aporta este proyecto a esas redes

El tema pide un framework como MARSS. El aporte de entrenar con tráfico, y no solo con un canal vacío, es este:

1. **Cubre la exigencia del tema.** El modelo aprende solo lo normal, no ve los ataques reservados, y se mide cuando la interferencia queda al nivel del ruido o por debajo.
2. **Prueba un caso que MARSS dejó fuera.** MARSS mostró que el método detecta interferencia en un canal en silencio. En una banda compartida, y también en una red cognitiva que puede encontrar canales ocupados por otros usuarios, lo normal puede incluir tráfico. Si el modelo solo conoce el silencio, ese tráfico legal dispara falsas alarmas.
3. **Separa dos preguntas que una red cognitiva necesita.** En las ventanas en silencio, que son el 20 % del tráfico normal, se mide si el canal sigue libre. En las ventanas con Wi-Fi, se mide si aparece una interferencia encima del tráfico legal. Las dos preguntas importan para decidir si un canal se puede usar.
4. **Deja el método listo para otra red, sin afirmar que ya está validado allí.** Una red táctica cognitiva en Cuba tendría su propio tráfico normal. El aporte actual es el marco de detección y la prueba en un canal con tráfico. Para usarlo en esa red habría que redefinir lo normal, recalibrar y, si hace falta, reentrenar.

Entrenar con tráfico completa la prueba de MARSS. El silencio sigue dentro del experimento, y la detección se informa también en esas ventanas. El caso principal es el canal con tráfico, porque ese es el caso que el canal elegido y el rango de investigación permiten probar, y porque ningún dataset encontrado entre 800 MHz y 3,5 GHz cumplía las normativas cubanas. MARSS ya ensayó el canal vacío. En 2,4 GHz, el tráfico legal forma parte de lo normal.

Esta prueba valida el marco en un canal Wi-Fi cubano simulado. El uso en una red táctica cognitiva, o en una antena instalada en Cuba, queda fuera de lo que este dataset demuestra por sí solo.

---

## 2. Por qué el banco principal se genera

Un dataset me sirve si cumple varias cosas a la vez: está en 2,4 GHz, trae I/Q o la potencia por frecuencia, permite separar tramos de solo tráfico normal, deja superponer ataques y barrer su intensidad, permite estimar el piso de ruido, tiene licencia clara y un enlace estable. Además, para el objetivo de Cuba, tiene que corresponder al canal de 20 MHz que se usa aquí.

La revisión del proyecto ya había concluido que no hay I/Q ni potencia espectral cubanos abiertos en repositorios como Zenodo o GitHub. La búsqueda de esta etapa llegó a la misma conclusión para 2,4 GHz.

Lo que sí encontré, y por qué no alcanza para entrenar el modelo cubano:

- En noviembre de 2023, Juventud Técnica informó que en LACETEL se estaban midiendo redes Wi-Fi de 2,4 y 5 GHz, cada 20 a 50 cm, para un modelo de pérdida de propagación. Esas mediciones no aparecen publicadas como dataset. Los artículos abiertos de ese grupo trabajan con pérdida de propagación simulada: el de *Applied Sciences* (2022) simula 3,5 GHz, y el de 2024 simula 28 GHz. Sirven para citar el trabajo de LACETEL. No traen el espectro del canal Wi-Fi cubano.
- La campaña de Bejucal–Quivicán midió 84 puntos entre 170 MHz y 1 GHz. El artículo de 2020 describe un archivo CSV por punto, pero no encontré un enlace abierto de esos archivos. El umbral de −95 dBm de esa campaña marca si un canal se considera ocupado. El artículo de 2023, que reutiliza esas mediciones, informa que el piso del instrumento fue −110 dBm. Los dos números son de otra banda y de otro ancho de medición. No los puedo usar como piso de un canal de 20 MHz en 2,4 GHz.
- El conjunto abierto de IEEE DataPort del mismo autor es el de Nevele, Bélgica, también por debajo de 1 GHz. No es Cuba y no es 2,4 GHz.
- En Camagüey, el catálogo OnAir tiene dos filas de televisión digital, con SNR de −3,7 dB y 12,6 dB. No trae la señal ni el piso de ruido, y la banda es de televisión, no de Wi-Fi.
- Una captura cubana de televisión digital circuló en 2026 por un enlace temporal. Es de otra banda, no tiene licencia de dataset y el enlace no sirve como repositorio estable.
- El monitor de televisión digital de LACETEL publica el método y no publica las series.

Por eso el banco principal se genera. La justificación de esa elección es esta, y queda como decisión de este informe.

El objetivo del proyecto es ver qué modelo detecta mejor lo que el tema pide detectar: una interferencia o anomalía no conocida de antemano, también cuando es débil frente al ruido, con una decisión por ventana. Esa comparación se hace en el canal cubano de 2,4 GHz, canal 6 a 2437 MHz y 20 MHz, porque ese es el canal que este informe quiere vigilar. La Resolución 98/2019 fija para las redes RLAN un ancho mínimo de 20 MHz y la canalización \(f_c = 2407 + 5n\) MHz, con \(n\) de 1 a 13.

No hay un dataset público con lecturas del espectro radioeléctrico cubano que sirva para ese experimento. La búsqueda de diciembre de 2026 no encontró un conjunto cubano abierto de 2,4 GHz con muestras I/Q, ni con el piso de ruido de ese canal. Las mediciones cubanas que sí aparecen, como Bejucal–Quivicán o las filas de televisión de Camagüey, son de otra banda, no traen la señal usable, o no están publicadas como dataset estable. Sin esa lectura, no se puede entrenar ni comparar los seis modelos sobre tráfico real de Cuba.

Las lecturas extranjeras que sí están publicadas, como WIRID, están tomadas en las condiciones de otro país. WIRID es Wi-Fi real de 2,4 GHz, pero se grabó en el laboratorio WIRID-LAB de Bogotá, a 15 millones de muestras por segundo y en los canales 1 a 11. A esa tasa el receptor ve unos 15 MHz, no los 20 MHz del canal cubano, y no incluye los canales 12 y 13 de la canalización cubana. El tráfico, el entorno y la escala de esa captura son los de Bogotá, no los de un canal en Cuba. Entrenar ahí permitiría comparar modelos sobre Wi-Fi real de otro país. No permitiría decir qué modelo detecta mejor en el canal cubano que este proyecto fija.

Generar el banco es una práctica aceptada en las investigaciones de radiofrecuencia revisadas. MARSS generó en GNU Radio un canal de 2,4 GHz y 20 MHz. RadioML generó un dataset sintético de modulaciones. SAIFE usó un banco sintético para medir el modelo en un entorno controlado. WASD generó el tono, el barrido y el pulso y los sumó sobre capturas. Schösser et al. (2026) publicaron espectrogramas simulados con varios interferidores. Esos trabajos no entregan el canal cubano, pero sí muestran que un banco generado o con ataques inyectados se puede usar para comparar detectores cuando no hay una captura propia. El detalle de cada trabajo está en la sección 10.1.

Con esas cuatro piezas, el generado es el banco principal: permite medir la comparación de modelos en el canal cubano de 20 MHz, con tráfico normal separable, ataques fuera del entrenamiento y un barrido controlado de la interferencia débil. WIRID queda como prueba de realismo, no como banco de entrenamiento cubano.

Esta decisión no dice que la simulación sea igual a una antena en Cuba. Dice que, con los datos publicados que encontré, es el único banco que se puede ajustar al canal que el proyecto quiere vigilar. El informe tiene que dejar escrito que el entrenamiento es sobre un canal cubano simulado.

Como todavía no hay lecturas reales publicadas de ese canal, el camino queda abierto. Cuando existan capturas cubanas de 2,4 GHz, a 20 millones de muestras por segundo y con los 20 MHz del canal, se repite el mismo proceso: mismas ventanas, mismo espectrograma, mismas particiones de solo normal para entrenar y validar, mismos ataques fuera del ajuste y el mismo protocolo de comparación. Con esa captura se recalibra el piso y el umbral y, si hace falta, se reentrenan los modelos. Ese uso posterior está escrito en la sección 11. Mientras esa lectura no exista, el resultado de esta etapa vale para el canal cubano simulado.

---

## 3. Canal y parámetros físicos

La banda de trabajo es 2400–2483,5 MHz. En Cuba esa banda está atribuida a servicios fijo, móvil y radiolocalización, y en ella conviven redes Wi-Fi, equipos de corto alcance y el control de drones.

| Parámetro | Valor | Por qué lo elijo |
| :--- | :--- | :--- |
| Banda | 2400–2483,5 MHz | Es la banda Wi-Fi regulada en Cuba por la Resolución 98/2019, junto con las Resoluciones 95/2019, 67/2021 y 70/2021. |
| Canal | Canal 6, frecuencia central 2437 MHz | La Resolución 98/2019 fija los canales con \(f_c = 2407 + 5n\) MHz, con \(n\) de 1 a 13. El canal 6 queda en el centro de la banda. |
| Ancho y muestreo | 20 MHz y 20 millones de muestras por segundo, en I/Q | El artículo 38 de la Resolución 98/2019 exige 20 MHz de ancho mínimo para las redes RLAN. En muestreo complejo, 20 millones de muestras por segundo cubren esos 20 MHz. Con 15 millones solo se ven unos 15 MHz. |
| Duración de cada ventana | 3,2768 ms, es decir 65 536 muestras | 65 536 es \(2^{16}\). A 20 millones de muestras por segundo dura \(65536 / 20\,000\,000 = 3,2768\) ms. Esa cantidad, partida en tramos de 256, da 256 espectros exactos y después una matriz de 64 × 64 sin interpolar. La duración no se eligió porque un ataque dure exactamente eso. |
| Solape entre ventanas | Ninguno | Cada ventana es independiente. Así una misma muestra no cae a la vez en entrenamiento y en prueba. |

Esos tres valores cierran juntos. La STFT de 256, sin solape, da una franja de \(20\,\text{MHz} / 256 = 78,125\) kHz. Al sumar 4 franjas quedan 312,5 kHz, que es la separación de subportadoras del Wi-Fi OFDM de 20 MHz. En tiempo, cada espectro dura \(256 / 20\,\text{MHz} = 12,8\) µs, y al tomar el máximo de 4 quedan 51,2 µs.

WIRID no cumple estos parámetros. Su ficha informa capturas de Wi-Fi en Bogotá, a 15 millones de muestras por segundo, en los canales 1 a 11. A esa tasa el receptor ve unos 15 MHz, no los 20 MHz del canal cubano. Remuestrear el archivo a 20 millones de muestras por segundo no recupera los 5 MHz que no se grabaron. Tampoco incluye los canales 12 y 13 de la canalización cubana. Por eso WIRID no puede ser el banco con el que se entrena el modelo de 20 MHz.

---

## 4. Tráfico normal

Los modelos aprenden solo lo que consideramos normal. Si lo normal fuera únicamente ruido, cualquier Wi-Fi cotidiano dispararía una alarma. Si el canal estuviera ocupado todo el tiempo, una pausa natural entre ráfagas parecería una anomalía.

Esta es la definición de \(H_0\) del informe, y la cierra este archivo porque el dataset es quien fija qué ventanas son normales. El documento de apoyo del tema define \(H_0\) como señal legítima más ruido, y \(H_1\) como eso más una anomalía. Kendry recoge esa misma hipótesis: actividad radioeléctrica legítima y ruido habitual. El plan pide entrenar solo con ventanas normales. En el canal cubano de 2,4 GHz, la señal legítima es el tráfico autorizado de esa banda, no el silencio.

Por eso no se usa \(H_0: x[n] = w[n]\), canal vacío con solo ruido. Esa fórmula describe el ensayo de MARSS sobre un canal que debía estar callado, y el detector clásico de ocupación. En una banda compartida, el Wi-Fi, el corto alcance autorizado y el control legal de drones son uso normal. Si el modelo solo conoce el ruido, ese tráfico legal se marca como anomalía. El silencio sigue dentro de \(H_0\), como un estado más del canal, no como la definición entera de lo normal.

El tráfico normal de esta propuesta tiene tres partes:

1. **Wi-Fi.** Ráfagas OFDM de 20 MHz, con ocupación variable entre el 20 % y el 60 % de la ventana. El artículo 37 de la Resolución 98/2019 restringe esas redes a modulación digital con espectro ensanchado y OFDM. El artículo 38 fija 20 MHz de ancho mínimo. La ocupación no es del 100 % porque el Wi-Fi transmite a ratos. No encontré una medición cubana publicada de ocupación por canal en 2,4 GHz, así que el 20–60 % queda como decisión de este informe.
2. **Tráfico autorizado de baja potencia.** En una fracción menor de las ventanas aparecen ráfagas cortas de equipos de corto alcance o de control de drones, dentro de las Resoluciones 95/2019 y 67/2021. El control legal de un dron se queda en el tráfico normal. La forma de la señal no dice si el equipo tiene licencia.
3. **Silencio.** El 20 % de las ventanas normales llevan solo ruido. Así el modelo aprende que un canal libre también es un estado normal. En la prueba, la detección se informa también por separado en estas ventanas: ahí se ve si el canal sigue libre cuando no hay tráfico.

### 4.1 Mezcla de ventanas normales

No hay una estadística cubana publicada de cuántas ventanas de 2,4 GHz están en silencio o llevan un equipo de corto alcance. Por eso la mezcla queda escrita como decisión de este informe, y se elige para que el Wi-Fi sea el tráfico principal:

| Tipo de ventana normal | Fracción | En 6 000 de entrenamiento |
| :--- | :--- | :--- |
| Silencio, solo ruido | 20 % | 1 200 |
| Wi-Fi, sin otro tráfico legal | 70 % | 4 200 |
| Wi-Fi y, además, corto alcance o control de dron | 10 % | 600 |

El 20 % de silencio deja 1 200 ventanas enteras en el entrenamiento. El 10 % de tráfico autorizado es una fracción menor: esos equipos existen en la banda, y el caso principal sigue siendo el Wi-Fi.

### 4.2 Forma de onda del Wi-Fi

El generador usa IEEE 802.11g, el modo OFDM de 20 MHz en 2,4 GHz. La Resolución 98/2019 no nombra esa norma, pero sí exige OFDM y 20 MHz. Las ráfagas las produce `gr-ieee802-11`, un transmisor 802.11 a/g/p de GNU Radio. Python no reescribe esa forma de onda. Los números de la forma de onda salen de esa familia de Wi-Fi:

| Parámetro | Valor | Origen |
| :--- | :--- | :--- |
| Frecuencia central | 2437 MHz, canal 6 | Resolución 98/2019, \(f_c = 2407 + 5n\) MHz |
| Ancho del canal | 20 MHz | Resolución 98/2019, artículo 38 |
| Subportadoras | 64, de las cuales 52 ocupadas | IEEE 802.11 OFDM de 20 MHz |
| Separación | 312,5 kHz | \(20\,\text{MHz} / 64\) |
| Ancho ocupado | unos 16,25 MHz | 52 × 312,5 kHz |
| Símbolo | 4 µs, con prefijo de 0,8 µs | IEEE 802.11 OFDM |
| Modulación de las ráfagas | QPSK 1/2, 12 Mbit/s | Tasa intermedia de 802.11g. En `gr-ieee802-11` esa tasa es la codificación `QPSK_1_2`. Decisión de este informe, para no mezclar varias tasas en esta etapa. |

En una ventana de 3,2768 ms caben varias ráfagas. Cada ráfaga dura entre 100 µs y 800 µs, con huecos entre ellas, hasta completar la ocupación sorteada entre el 20 % y el 60 %. Esas duraciones son una decisión de este informe: una trama Wi-Fi real suele durar de unas decenas de microsegundos a cerca de 1 ms, y así la ventana no queda ni vacía ni llena.

La ocupación Wi-Fi de la receta `1.2` se arma así. Se sortea un objetivo entre el 20 % y el 60 %. Se van añadiendo ráfagas. Si la siguiente ráfaga pasaría de ese objetivo o del 60 %, se sortea una PSDU más corta que quepa en lo que falta. Si ni la trama mínima de 100 µs cabe, se para. La ocupación de muestras del Wi-Fi del canal 6 no supera el 60 %. El canal vecino y el corto alcance se suman después y no entran en esa cuenta. En el banco `1.1` el bucle añadía la última ráfaga aunque se pasara: en 500 ventanas Wi-Fi de la semilla 0, el 22,6 % superaba el 60 %, y el máximo llegaba a 79,8 %. Encajar una trama más corta conserva ráfagas reales de `gr-ieee802-11` y deja la ocupación dentro del rango cerrado.

`gr-ieee802-11` no recibe esa duración en microsegundos. Recibe una trama, y la duración sale de la longitud de esa trama. Con QPSK 1/2, cada símbolo de datos lleva 48 bits. La norma IEEE 802.11 calcula el número de símbolos así:

\[
N_{\text{SYM}} = \left\lceil \frac{16 + 8L + 6}{48} \right\rceil
\]

\(L\) es la longitud de la PSDU en bytes, es decir la trama que entra a la capa física, con la cabecera MAC. El preámbulo dura 16 µs y el campo SIGNAL dura 4 µs. Cada símbolo dura 4 µs. Por eso una PSDU de 117 bytes dura 100 µs, y una de 1 167 bytes dura 800 µs. El generador sortea la duración y elige la \(L\) que deja la trama dentro de 100–800 µs. Si el bloque MAC añade cabecera, esa cabecera se descuenta al elegir la carga de aplicación. El ejemplo `wifi_tx` de `gr-ieee802-11` admite una carga de hasta 1 500 bytes, así que ese rango cabe.

En el banco `1.1`, cuando el Wi-Fi transmite, su potencia queda 20 dB por encima del ruido. Todas las ráfagas de todas las ventanas usan ese mismo valor (`config/generator_v1.1.json`, `wifi_snr_db`). El informe UIT-R SM.2256, sección 3.2, toma 15 dB como \(S/N\) mínimo para medir ocupación de sistemas digitales. 20 dB deja el Wi-Fi por encima de ese mínimo, sin convertirlo en el eje del experimento. El eje sigue siendo el INR del ataque.

Esa potencia fija tiene un costo: lo normal casi no varía, y cualquier cambio de potencia delata al ataque. En la receta `1.2` la potencia del Wi-Fi del canal 6 se sortea por racha, entre 15 y 25 dB sobre el ruido (sección 10.8, decisión 10; `docs/contrato.md`, cláusula 1). 15 dB es el mínimo de la UIT. 25 dB deja el rango centrado en 20 dB. El ancho de 10 dB cubre la variación de un enlace en un punto fijo; no cubre la diferencia de decenas de dB entre un punto de acceso cercano y un cliente lejano. No hay medición cubana que fije este rango. El canal vecino sigue 10 dB más débil que el Wi-Fi del canal 6 de esa racha.

En el 10 % de las ventanas con Wi-Fi aparece también un Wi-Fi de canal vecino, centrado 5 MHz a un lado, 10 dB más débil que el Wi-Fi del canal 6. La canalización cubana separa los canales 5 MHz y cada uno mide 20 MHz, así que el canal 5 y el canal 7 se solapan con el canal 6. El 10 % y los 10 dB son decisión de este informe.

Ese Wi-Fi vecino sale del mismo `gr-ieee802-11`. Python lo desplaza 5 MHz, hacia el canal 5 o hacia el canal 7, multiplicando cada muestra por \(e^{j 2\pi f n / f_s}\), con \(f = \pm 5\) MHz y \(f_s = 20\) millones de muestras por segundo. A esa tasa de muestreo, un desplazamiento de 5 MHz cabe dentro del canal observado. No hace falta otra herramienta para el canal vecino.

La Resolución 98/2019 limita la potencia de emisión. En 2,4 GHz, una red privada de persona jurídica puede emitir 100 mW, y la p.i.r.e. de una persona natural titular de red privada llega a 100 mW. Esos milivatios no se copian al generador. Lo que ve el receptor depende de la distancia, y no hay una medición cubana de esa potencia recibida. El experimento trabaja en dB respecto del ruido.

### 4.3 Corto alcance y control de drones

La Resolución 95/2019, en 2400–2483,5 MHz, autoriza sensores de perturbación de campo hasta 5 mW, telemando, telecontrol, alarmas, RFID y voz o video de corto alcance hasta 10 mW, micrófonos inalámbricos hasta 10 mW, y otros dispositivos no especificados hasta 100 mW. La Resolución 67/2021 autoriza el control por radio de drones en esa misma banda, hasta 100 mW, con espectro ensanchado.

En el generador, ese tráfico es un salto de frecuencia de 1 MHz de ancho, con permanencia de 625 µs, y solo se ve cuando el salto cae dentro de los 20 MHz del canal 6. El ancho de 1 MHz y los 625 µs coinciden con el salto clásico de Bluetooth, que es un uso habitual de red de área personal en esta banda. La Resolución 98/2019 también nombra las redes de área personal. Cuando esa ráfaga está presente, queda 10 dB por encima del ruido y por debajo del Wi-Fi. Así es tráfico legal visible, y no se confunde con el ataque del barrido de INR. El nivel de 10 dB es decisión de este informe, porque la potencia recibida depende de la distancia.

En la receta `1.2`, una ventana `wifi_short` tiene que verse al menos un salto dentro del canal 6. Se mantienen los saltos de 1 MHz entre 2402 y 2480 MHz. Si en los 6 saltos de la ventana ninguno cae entero dentro del canal, se vuelve a sortear la secuencia hasta que al menos uno se vea. No se fuerza un salto a una frecuencia fija. Esa clase es el 10 % de “Wi-Fi y, además, corto alcance o control de dron”. En el banco `1.1`, cerca del 19 % de esas ventanas no traía ningún salto dentro del canal, y el modelo las veía como Wi-Fi solo. Repetir el sorteo conserva el salto y cumple la etiqueta.

MARSS entrena sobre un canal vacío, con ruido y sin tráfico legítimo. Ese escenario sirve para su red táctica. En un canal Wi-Fi cubano, el tráfico legítimo tiene que estar dentro de lo normal. Xu et al. (2021) también construyen las anomalías sumando una señal extra sobre capturas normales de 2,4 GHz. Esa forma de armar la prueba es la que sigo: primero el tráfico normal, y encima el ataque. El silencio se sigue midiendo dentro del mismo dataset. El caso principal es el canal con tráfico.

---

## 5. Ataques y particiones

Sobre el tráfico normal se suma el ataque. Las familias son seis: tono continuo, barrido de frecuencia, ruido de banda ancha, interferencia de banda parcial, señal pulsada y señal débil de aspecto ruidoso. El papel de cada familia lo cierra el catálogo de `docs/kendry.md`, sección 3. Este archivo genera esas familias y deja las cuentas.

El tono y el ruido de banda ancha son ataques de desarrollo. Solo aparecen en un banco aparte, `dev_ataques`, que se mira durante la validación cruzada para elegir hiperparámetros. Esas ventanas no entrenan a ningún modelo. El barrido, la banda parcial, la señal pulsada y la señal débil se guardan para la prueba final. En la prueba también hay muestras nuevas de tono y de banda ancha, distintas de las de desarrollo, para informar por separado los tipos de desarrollo y los tipos no vistos. Ningún ataque entra al entrenamiento ni al cálculo del umbral. La razón es la del protocolo común del proyecto: en el uso real el detector no conoce de antemano la interferencia que va a recibir.

El corte es temporal:

| Partición | Contenido | Ventanas | Para qué |
| :--- | :--- | :--- | :--- |
| Entrenamiento | Solo normal | 6 000 | Ajustar los modelos, el piso y la normalización |
| Validación | Solo normal, tramo posterior | 2 000 | Fijar el umbral |
| Desarrollo | Tono y banda ancha. En el `1.1`, sobre copias de entrenamiento. En la receta `1.2`, sobre 300 ventanas normales nuevas, fuera de `train` | 300 | Elegir hiperparámetros. No entra al umbral ni a la prueba |
| Prueba | Normal y ataques | 6 000 | Una evaluación final por semilla |

El umbral se fija con la validación normal, a una tasa de falsa alarma del 1 %. El 5 % queda como contraste. Los escaladores se calculan solo con el entrenamiento y se aplican igual a validación y prueba.

Hay 10 semillas de evaluación, numeradas del 1 al 10. La semilla 0 queda solo para elegir hiperparámetros, como pide el protocolo de Fabián. Cada semilla regenera el ruido, la posición de las ráfagas y la posición de los ataques. Todos los modelos ven el mismo banco de esa semilla. Entrenamiento, validación y prueba suman 14 000 ventanas. Con las 300 de `dev_ataques`, cada semilla tiene 14 300 ventanas. Ese volumen es del orden del usado en los experimentos de Rajendran et al. (2018) y alcanza para repetir el experimento sin pedir un equipo especial.

Dentro de las 6 000 ventanas de prueba, 3 060 son normales y 2 940 llevan ataque. Cada una de las 42 combinaciones de 6 familias y 7 niveles tiene 70 ventanas: \(6 \times 7 \times 70 = 2940\). El 70 es una decisión de este informe, tomada para que el reparto sea entero y cada combinación tenga el mismo número de ventanas. La proporción queda escrita, porque métricas como el área bajo la curva de precisión y exhaustividad cambian si hay muchas más ventanas de un tipo que de otro.

`dev_ataques` tiene 50 ventanas por familia y por nivel, solo con tono y banda ancha, a −10, −5 y 0 dB: \(2 \times 3 \times 50 = 300\). Fabián pide medir la detección de desarrollo justo en esos tres niveles. El 50 es una decisión de este informe.

En el banco `1.1`, cada una de esas 300 ventanas es una copia de una ventana de `train` elegida al azar, con el ataque sumado. En la validación cruzada el modelo se ajusta con 4 de los 5 bloques, así que cerca del 80 % de esos fondos ya los vio. Un autoencoder reconstruye bien un fondo memorizado, y la \(P_d\) de desarrollo sale inflada. En la receta `1.2`, `dev_ataques` se arma sobre 300 ventanas normales nuevas, que no están en `train` (sección 10.8, decisión 12; `docs/contrato.md`, cláusula 4). Así la búsqueda mide detección sobre fondos que el modelo no vio al ajustarse, igual que `test_attack`. Guardar el índice de la copia y filtrar por pliegue dejaría unas 10 ventanas por celda: poco para una \(P_d\). Con fondos nuevos deja de hacer falta `train_noise.npy`.

### 5.1 Parámetros de los seis ataques

Todos se suman con la ganancia del INR. El ancho \(B_a\) es el ancho real del ataque, y como mínimo una franja de 312,5 kHz. Los anchos y las duraciones son decisión de este informe.

| Ataque | Valor | Criterio |
| :--- | :--- | :--- |
| Tono | Frecuencia fija, sorteada entre −8 y +8 MHz. Dura toda la ventana. | Traza estrecha y persistente. Cabe en el centro útil del canal. |
| Banda ancha | Ruido que cubre 16 MHz, centrado en el canal. | Se parece al ancho ocupado del Wi-Fi, y se distingue del tono. |
| Barrido | Barrido lineal de 5 MHz, de un extremo a otro de la ventana. Inicio sorteado entre −8 y +3 MHz. En cada instante es un tono. En la receta `1.2` el INR se etiqueta con \(B_a = 312{,}5\) kHz, el ancho de una franja, como cierra la sección 6.1. | Xu et al. (2021) usaron un barrido como anomalía en 2,4 GHz. El ancho de 5 MHz describe el recorrido; no es el \(B_a\) de la etiqueta. |
| Banda parcial | Ruido de 4 MHz, centro sorteado entre −6 y +6 MHz. | Ocupa una parte del canal, no todo. 4 MHz son unas 13 franjas finales. |
| Pulso | Ancho de 51,2 µs a 204,8 µs, es decir de 1 a 4 columnas finales. Periodo de 409,6 µs. El tono del pulso se sortea entre −8 y +8 MHz. El INR se mide con la potencia mientras el pulso está encendido, como cierra la sección 6.1. | El pulso más corto cabe en una sola columna de 51,2 µs. Así se comprueba que el máximo de 4 tramas no lo borra. El INR en encendido deja al pulso y al tono, en el mismo nivel, con la misma fuerza frente al ruido mientras cada uno transmite. |
| Señal débil | Ruido de 2 MHz, presente toda la ventana, con aspecto de fondo. Centro sorteado entre −8 y +8 MHz. | El catálogo la describe como anomalía débil de aspecto ruidoso. El informe no afirma que sea una señal LPI real. |

Una ventana es ataque si se le sumó un ataque. El generador etiqueta así `dev_ataques` y `test_attack`; `train`, `val` y `test_normal` quedan en `is_attack = 0`. El tono, la banda ancha, el barrido, la banda parcial y la señal débil cubren toda la ventana. El pulso no la cubre entera: su ciclo de trabajo va de 12,5 % a 50 %, y la ventana cuenta como ataque si el pulso cae dentro. La regla antigua del 50 % no la aplica el código, y con la excepción del pulso no cambiaba ninguna etiqueta. Se quita en la receta `1.2` (sección 10.8, decisión 11; `docs/contrato.md`, cláusula 1).

Los archivos guardan las ventanas y estos datos de cada una: si es normal o ataque, el tipo de ventana normal, el nivel de la interferencia frente al ruido, el nivel de la interferencia frente al Wi-Fi cuando hay Wi-Fi, el tipo de ataque, la semilla y la versión del generador.

En la receta `1.2` cada ventana guarda también estos campos, para poder auditar el banco sin regenerarlo:

| Campo | Para qué |
| :--- | :--- |
| `adjacent` | Saber si hubo canal vecino |
| `occupancy` | Ocupación real de muestras del Wi-Fi del canal 6 |
| `n0` | Ruido verdadero de esa ventana |
| `pa`, `ba_hz`, `center_hz` | Rehacer el INR y la ISR |
| `short_visible` | Confirmar que el salto de corto alcance cayó en el canal |
| `pulse_duty` | Ciclo de trabajo del pulso |

No hace falta guardar la máscara de ocupación completa ni `train_noise.npy`. El piso y \(N_0\) se calculan durante la generación. \(N_0\) por ventana basta para auditar después.

### 5.2 Por qué hacen falta varias semillas

El proyecto no quiere saber si un modelo acertó una vez. Quiere saber si detecta interferencias débiles de forma estable, y si un modelo es mejor que otro de verdad. Una sola corrida no alcanza para eso. El canal, el ruido, las ráfagas Wi-Fi, los ataques y el propio entrenamiento tienen azar. Si solo se genera y se entrena una vez, el resultado puede salir bien o mal por suerte.

Cada semilla arma un banco completo del canal cubano simulado:

- 6 000 ventanas normales de entrenamiento, para que los seis modelos aprendan cómo se ve el canal cuando no hay ataque;
- 2 000 ventanas normales de validación, para fijar el umbral de alarma;
- 300 ventanas de desarrollo, con tono y banda ancha, para elegir hiperparámetros;
- 6 000 ventanas de prueba: 3 060 normales y 2 940 con ataque.

Esas ventanas no son copias. Cada una cambia el ruido, la ocupación Wi-Fi, el silencio, el corto alcance y, en prueba, el tipo y el nivel del ataque. Con pocas ventanas no se puede medir bien una falsa alarma del 1 %, ni ver si el modelo detecta un pulso a −10 dB o un barrido a +20 dB.

Después, el proyecto no se queda con un solo banco. El protocolo pide 11 semillas:

| Semilla | Para qué se usa |
| :--- | :--- |
| 0 | Elegir hiperparámetros. Se mira una sola vez y luego esos valores quedan fijos. |
| 1 a 10 | Evaluar. Cada una regenera ruido, ráfagas y ataques. Los seis modelos se reentrenan y se prueban sobre ese mismo banco. |

La semilla 0 sirve para decidir, por ejemplo, cuántos componentes deja PCA o cómo se configura el autoencoder. Las semillas 1 a 10 sirven para el resultado del informe: detección por tipo de ataque, por INR, y en ventanas de silencio.

Si se usa un solo banco para todo, se mezclan tres problemas.

1. **El ajuste se contamina con la prueba.** Si se eligen hiperparámetros mirando el mismo banco con el que luego se informa la detección, el modelo queda afinado a esos datos concretos. En el uso real no se conoce de antemano el ataque ni el ruido de ese día. Por eso la semilla 0 queda aparte: se busca ahí, y se evalúa en bancos que esa búsqueda no vio.
2. **Una corrida puede ganar por azar.** El CAE, el VAE y MARSS parten de pesos al azar. Isolation Forest también muestrea. El generador cambia el ruido y la posición de las ráfagas. Con una sola semilla, MARSS puede quedar por encima del CAE, o al revés, solo porque esa realización del canal le favoreció. El protocolo lo dice así: un solo entrenamiento puede salir mejor o peor por azar; repetir permite separar lo que es del modelo de lo que es suerte.
3. **No se podría dar un resultado con incertidumbre.** Con 10 semillas de evaluación se informa la media, la desviación y un intervalo de confianza. Además, como todos los modelos ven el mismo banco en cada semilla, se comparan de forma pareada: en la semilla 3, quién detectó más, y así hasta la 10. Eso es más justo que comparar dos números sueltos de una sola corrida.

El mínimo del protocolo es 5 semillas de evaluación. El objetivo es 10. Si el tiempo no alcanza, se baja igual para los seis modelos, y se decide antes de mirar la prueba.

No hace falta regenerar 11 veces el Wi-Fi por si acaso. Cada semilla es un experimento independiente del mismo canal: mismo 2 437 MHz, mismo 20 MHz, misma mezcla, mismos ataques. Lo que cambia es la realización aleatoria. Tampoco se mezclan ventanas de dos semillas. Cada semilla entrena, calibra el umbral y se prueba sola. Al final se promedian esos 10 resultados.

Con una sola simulación habría un ejemplo, no una conclusión. La semilla 0 sirve para elegir cómo entrenar. Las semillas 1 a 10 sirven para demostrar, con repetición, qué modelo detecta mejor las interferencias.

### 5.3 Cómo se usa cada partición de cada semilla

No se usan todas las particiones de todas las semillas para lo mismo. El generador arma el banco completo en cada semilla, porque así cada semilla queda autocontenida. Después, el protocolo usa unas partes u otras según el papel de esa semilla.

De la semilla 0 se usan las 6 000 de entrenamiento para el cribado y la confirmación de Fabián, y las 300 de desarrollo, con tono y banda ancha a −10, −5 y 0 dB, para medir qué configuración detecta mejor sin tocar la prueba. El cribado usa un pliegue. La confirmación parte el entrenamiento en 5 bloques. Con eso se elige, por ejemplo, cuántos componentes deja PCA o cómo se arma el autoencoder. Esos valores se congelan.

De la semilla 0 no salen los números del informe. Su prueba de 6 000 ventanas no se usa para decir qué modelo es mejor. Si se mirara, la búsqueda quedaría contaminada. Las 2 000 de validación de la semilla 0 tampoco fijan el umbral final. En la validación cruzada el umbral provisional se saca del propio entrenamiento, partido en bloques.

En cada semilla de evaluación, del 1 al 10, el flujo es este:

1. **6 000 de entrenamiento.** Se ajusta el modelo, la normalización y el piso. El protocolo también puede tomar un submuestreo del 90 % de ese tramo. El modelo solo ve tráfico normal.
2. **2 000 de validación.** El modelo ya entrenado puntúa esas ventanas normales. El umbral se pone para que solo un 1 % quede por encima. Se repite con 5 % como contraste. Aquí no hay ataques.
3. **Se congela todo.** Hiperparámetros, pesos y umbral ya no cambian.
4. **6 000 de prueba, una sola vez.** Las 3 060 normales miden si la falsa alarma se parece al 1 % o al 5 %. Las 2 940 con ataque miden la detección por familia y por INR.

Las 300 de desarrollo de las semillas 1 a 10 no se usan para volver a elegir hiperparámetros. Esos ya quedaron fijos con la semilla 0. El generador las crea igual, para que cada banco tenga la misma forma.

| Partición | Semilla 0 | Semillas 1 a 10 |
| :--- | :--- | :--- |
| 6 000 entrenamiento | validación cruzada | entrenar el modelo |
| 2 000 validación | no fija el umbral final | fijar el umbral |
| 300 desarrollo | elegir hiperparámetros | no se usan para elegir otra vez |
| 3 060 prueba normal | no entra al informe | medir falsa alarma |
| 2 940 prueba con ataque | no entra al informe | medir detección |

Dentro de una semilla de evaluación sí se usan entrenamiento, validación y prueba. Lo que no ocurre es juntar las 11 semillas en un solo montón, ni usar la prueba para ajustar el modelo.

Cada partición tiene ese tamaño por una razón. Las 6 000 de entrenamiento alcanzan para que el modelo vea silencio, Wi-Fi y corto alcance. Con 2 000 de validación y umbral al 1 %, unas 20 ventanas quedan por encima; con menos validación, el umbral dependería de dos o tres ventanas. Las 300 de desarrollo son 2 familias × 3 niveles × 50: sirven para elegir, no para el resultado final. Las 6 000 de prueba dejan 3 060 normales y 2 940 ataques, con 70 ventanas en cada una de las 42 combinaciones de familia e INR, para que cada casilla de la tabla final tenga el mismo peso.

El resultado del informe sale de repetir ese ciclo en las semillas 1 a 10: entrenar con su entrenamiento, umbral con su validación, prueba una vez, y al final promediar.

---

## 6. Cómo mido una interferencia débil

El proyecto quiere ver si los modelos detectan una interferencia cuando esta es igual o más débil que el ruido. El barrido tiene siete puntos: −10, −5, 0, +5, +10, +15 y +20 dB. El resultado principal es la detección en 0 dB o por debajo, en los ataques que el modelo no vio.

Ese número no garantiza que la detección vaya a ser alta. Tandra y Sahai (2008) demostraron que, si el nivel de ruido no se conoce con exactitud, el detector de energía deja de ser fiable por debajo de cierto nivel, aunque se tomen muchas muestras. El proyecto mide si alguno de los seis modelos detecta en esa zona. No da por hecho el resultado.

### 6.1 Por qué no uso el SNR de todo el canal

En la propuesta anterior, −10 dB quería decir que la potencia del ataque, medida en todo el canal, estaba 10 dB por debajo de la potencia del ruido de todo el canal. Esa cuenta trata igual a un tono y a un ruido que llena los 20 MHz.

Un tono concentra su potencia en una franja estrecha. Un ruido de banda ancha la reparte. Si los dos se ajustan para tener la misma potencia total, el tono queda mucho más alto en su franja, y el ruido de banda ancha queda más bajo en cada franja. Entonces −10 dB no significa la misma dificultad para los dos ataques.

Por eso el nivel se mide en la banda que ocupa el ataque:

\[
\text{INR} = \frac{P_a}{N_0 B_a}
\]

\(P_a\) es la potencia del ataque. \(B_a\) es el ancho que ocupa, y como mínimo es el ancho de una franja del espectrograma. INR quiere decir relación entre la interferencia y el ruido.

En tono, banda ancha, barrido, banda parcial y señal débil, \(P_a\) es la potencia media de la ventana. En el pulso, \(P_a\) es la potencia media solo durante las muestras en que el pulso está encendido. El INR etiquetado dice entonces: mientras el pulso transmite, en su franja, la interferencia queda a esos dB del ruido. El ciclo de trabajo se guarda en `pulse_duty`. El espectrograma se armó con el máximo de 4 tiempos para no diluir el pulso. Si el INR usara la potencia media de toda la ventana, un pulso etiquetado a 0 dB quedaría, mientras dura, 3 a 9 dB más alto, porque el ciclo de trabajo va de 12,5 % a 50 %. En el banco `1.1`, en silencio y a +20 dB, el máximo del pulso quedó unos 5,5 dB por encima del tono. Con la potencia en encendido, un tono y un pulso al mismo INR tienen la misma fuerza frente al ruido mientras cada uno está presente. El detector de energía seguirá viendo menos energía media en el pulso, y eso es parte de lo que hay que medir.

En el banco `1.1` el barrido se escala con \(B_a = 5\) MHz. A lo largo de la ventana recorre 5 MHz, pero en cada instante es un tono que cabe en una franja de 312,5 kHz. Con 5 MHz el generador inyecta \(5\,\text{MHz} / 312{,}5\,\text{kHz} = 16\) veces más potencia que a un tono con la misma etiqueta, unos 12 dB. En el espectrograma, que se lee celda a celda, un barrido a 0 dB queda entonces unos 12 dB más fuerte que un tono a 0 dB. La frase «−10 dB significa lo mismo» no se cumple para ese banco.

En la receta `1.2` el barrido se etiqueta con \(B_a = 312{,}5\) kHz, igual que el tono y el pulso (sección 10.8, decisión 9; `docs/contrato.md`, cláusula 1). Así, mientras el barrido está en una franja, un tono y un barrido al mismo INR tienen la misma fuerza frente al ruido. El barrido sigue siendo más difícil de otra manera: se mueve, y cada franja lo ve poco tiempo. Los 5 MHz siguen describiendo el recorrido de la sección 5.1. No entran en la ganancia. La cifra de 12 dB sale de la fórmula, no de una medición.

En el banco generado, el \(N_0\) de la etiqueta es el ruido verdadero del generador. Así −10 dB significa exactamente −10 dB. El piso estimado se usa después, para pasar el espectrograma a dB y para el detector de energía. En los metadatos se guardan los dos: `inr_db` nominal e `inr_db_estimado`. Si se diferencian mucho, el informe lo dice.

En la receta `1.2`, `inr_db_estimado` usa una \(N_0\) estimada en el dominio temporal. Del mismo entrenamiento, y en los mismos huecos del piso, se toma la potencia media de las muestras libres y se divide por 20 millones. Esa \(N_0\) estimada, con la \(P_a\) y la \(B_a\) del ataque, da el INR estimado. El piso de 64 franjas sigue usándose solo para pasar el espectrograma a dB y para el detector de energía. En el banco `1.1`, el error absoluto medio de `inr_db_estimado` rondaba 43,4 dB, porque la cuenta trataba la potencia de la STFT como si fuera \(N_0\). \(N_0\) es una densidad temporal. Medirla en las muestras de los huecos deja el estimado cerca del nominal.

En WIRID no existe un ruido verdadero conocido. Ahí el \(N_0\) de la etiqueta es el piso estimado con el entrenamiento normal de WIRID.

La ganancia con la que se suma el ataque sale de despejar esa misma relación:

\[
g = \sqrt{10^{\text{INR}/10}\cdot N_0 B_a / P_a}
\]

Así, −10 dB significa lo mismo para un tono y para un ruido de banda ancha: en la banda que cada uno ocupa, el ataque queda 10 dB por debajo del ruido de esa banda.

MARSS ya compara la interferencia con el ruido, y no con la potencia absoluta del receptor. Trabajar en dB relativos también permite comparar el barrido con WANDA, que evalúa de −10 dB a +20 dB, y con SAIFE, que evalúa de −20 dB a +20 dB.

### 6.2 La relación con el Wi-Fi queda como dato secundario

Cuando en la ventana hay Wi-Fi, guardo también

\[
\text{ISR} = \frac{P_a}{P_{\text{Wi-Fi}}}
\]

ISR quiere decir relación entre la interferencia y la señal Wi-Fi. Sirve para leer después si el ataque era débil o fuerte frente al tráfico legítimo.

En la receta `1.2`, \(P_a\) es la misma potencia que entra al INR. \(P_{\text{Wi-Fi}}\) es la potencia media del Wi-Fi del canal 6 solo en las muestras de sus ráfagas. El canal vecino y el corto alcance no entran en \(P_{\text{Wi-Fi}}\). Si la ventana no tiene Wi-Fi, la ISR queda vacía.

No uso la ISR para fijar la ganancia del ataque. En las pausas entre ráfagas el Wi-Fi vale cero, y esa división no se puede hacer. Además, el objetivo de esta etapa es detectar una interferencia débil frente al ruido, incluso cuando el canal está en silencio. La ISR describe el caso con Wi-Fi activo. No es el eje de la curva principal. En el banco `1.1` la ISR se dividía por la potencia media de toda la ventana, con las pausas en cero: un tono a 0 dB quedaba con ISR mediana −35,2 dB. Medir \(P_{\text{Wi-Fi}}\) solo durante las ráfagas deja el número guardado de acuerdo con esta definición.

La propuesta anterior guardaba la relación al revés, la potencia del Wi-Fi dividida por la del ataque. Aquí dejo la ISR, con el ataque en el numerador, para que un valor más alto signifique un ataque más fuerte frente al Wi-Fi. Las dos formas dicen lo mismo. Hay que usar una sola en todo el informe.

El SNR de todo el canal puede guardarse como dato extra. No es el número con el que se arma el barrido.

---

## 7. Piso de ruido

El piso es el nivel de fondo cuando no hay una señal. Todo el experimento se expresa en dB respecto de ese piso: 0 dB es el nivel del ruido, y un valor positivo es una señal por encima del ruido.

### 7.1 Por qué −101 dBm no es el piso del experimento

El ruido térmico ideal de un canal de 20 MHz, a temperatura ambiente, ronda −101 dBm. Esa cifra sale de la fórmula \(kTB\): la constante de Boltzmann, la temperatura y el ancho de banda. Johnson midió ese ruido y Nyquist lo explicó. MARSS usa ese mismo piso ideal en su simulación.

Un receptor real añade su propio ruido. Ese aporte se mide con la figura de ruido, definida por Friis (1944): el receptor empeora la relación entre señal y ruido porque él mismo genera ruido. El piso que ve el experimento es entonces el ruido térmico más el ruido del receptor, y además el filtro del receptor no deja pasar todas las frecuencias con la misma ganancia.

Las capturas sin calibrar, como WIRID, tampoco vienen en dBm. Vienen en una escala relativa al conversor. Comparar esas capturas con −101 dBm mezcla dos escalas distintas.

Por eso −101 dBm se cita solo como ruido térmico ideal. No es la escala del experimento.

### 7.2 Cómo se arma el piso en el dataset generado

Las lecturas cubanas publicadas no permiten fijar el piso de 2,4 GHz:

- El −110 dBm de la campaña de las afueras de La Habana es el piso de un analizador que midió de 170 MHz a 1 GHz.
- El −95 dBm de esa misma campaña es un umbral para decidir si una frecuencia está ocupada. La propia recomendación de la UIT para medir ocupación separa el piso de ruido del umbral de decisión, y pide que el umbral quede por encima del ruido.
- Las dos filas de Camagüey dan SNR de televisión, no el nivel de ruido de un canal Wi-Fi.
- Las mediciones Wi-Fi anunciadas por LACETEL en 2023 no están publicadas, así que no hay un nivel de ruido cubano de 2,4 GHz que se pueda copiar al generador.

Mientras no exista esa medición, el piso del generador se arma así:

1. **Nivel de partida.** Ruido térmico de 20 MHz más una figura de ruido de 3 dB. Esa cifra es la de la hoja del AD9363 a 2,4 GHz, con ganancia máxima de recepción. El AD9363 es el receptor del ADALM-Pluto, el mismo tipo de radio con el que se grabó WIRID. El nivel de partida queda en −101 dBm + 3 dB = −98 dBm. Sigue sin ser una medición cubana. Es el piso de un receptor declarado. Una placa Pluto completa puede tener una figura de ruido mayor que la del chip. El generador usa la cifra del chip, y el informe lo declara.
2. **Forma.** El ruido sigue la respuesta del filtro del receptor. Queda plano entre −8 MHz y +8 MHz respecto del centro, y cae 3 dB desde 8 MHz hasta el borde de 10 MHz. El OFDM de 802.11g ocupa unos 16,25 MHz, no los 20 MHz enteros. El ruido del receptor sigue esa forma, en vez de un rectángulo perfecto. La caída de 3 dB es decisión de este informe.
3. **Variación.** Hasta ±1 dB entre capturas, y hasta ±0,5 dB dentro de una misma captura. Garlick (2024) documentó que un ruido perfectamente plano resultaba demasiado uniforme frente a un entorno real, y por eso MARSS varió el brillo del fondo durante el entrenamiento. Samy tradujo esa idea a un desplazamiento de ±1 dB. Aquí se usa esa misma escala entre capturas, y la mitad dentro de una captura.

### 7.3 El piso que usan el espectrograma y el detector de energía es el estimado

La fórmula sirve para generar el ruido. El piso que entra al espectrograma y al detector de energía se estima con los datos. En el banco generado, la etiqueta de INR usa el ruido verdadero del generador, como dice la sección 6.

En los huecos de tráfico normal del entrenamiento tomo la mediana de la potencia de cada franja de frecuencia. Un hueco válido es un tramo sin Wi-Fi, sin Wi-Fi de canal vecino, sin corto alcance y sin control de drones. Las ventanas de silencio entran enteras. Un tramo con tráfico legal no entra al piso, aunque no tenga Wi-Fi. Esa mediana es el piso de esa franja. Se calcula una sola vez, con el entrenamiento, y se reutiliza en validación y en prueba.

El piso se estima en la misma rejilla que ve el modelo: 64 franjas y 64 columnas de 51,2 µs. La UIT pide medir el ruido con los mismos ajustes de la medición. Primero se suma la potencia de cada grupo de 4 franjas. Después se toma el máximo de cada grupo de 4 espectros, igual que en el espectrograma de la sección 8. Un hueco válido de la receta `1.2` es una columna de 1 024 muestras sin Wi-Fi, sin canal vecino y sin corto alcance. En esas columnas se toma la mediana de cada una de las 64 franjas. En el banco `1.1` el piso salía de tramas de 12,8 µs, sin el máximo: el silencio del entrenamiento de la semilla 0 quedaba con mediana 2,69 dB. Con el piso de esta rejilla, una ventana de silencio de esa semilla pasó a mediana −0,05 dB. El máximo de 4 tiempos sube el aspecto del ruido, así que el piso tiene que incluir ese mismo máximo.

Estimar el ruido en los momentos en que el canal está libre es el método que describe el informe UIT-R SM.2256: el nivel de ruido se mide en los intervalos sin ocupación del propio canal. Uso la mediana porque un pico suelto no debe subir el piso. El conjunto de Montreal de 2026 también estima el piso de ruido a partir de las propias mediciones de 2,4 GHz, con un percentil bajo de la potencia. Eso confirma que el piso se saca de los datos. No copio el percentil de Montreal, porque ese conjunto está en dB relativos al conversor y fue grabado en Canadá.

Después, el espectrograma se pasa a dB y se le resta el piso de cada franja. El informe deja escrito que este piso no está calibrado contra una medición cubana de 2,4 GHz.

---

## 8. Espectrograma de 64 × 64

Los modelos de espectrograma, y la réplica de MARSS, reciben una matriz de 64 × 64. Los modelos clásicos pueden resumir esa misma ventana en un vector de características. Todos ven las mismas ventanas.

Un espectrograma es una secuencia de espectros cortos: se corta la señal en tramos y a cada tramo se le calcula la transformada de Fourier. Allen y Rabiner (1977) describen esa construcción. Cada fila, o cada columna según se dibuje, es el espectro de un tramo.

A 20 millones de muestras por segundo, el procedimiento es este:

1. Se toma la ventana de 3,2768 ms, con 65 536 muestras.
2. Se calcula la transformada de Fourier de tiempo corto con tramos de 256 muestras, ventana de Hann y sin solape. Salen 256 espectros, cada uno de 12,8 µs.
3. Se baja la matriz a 64 × 64 sin promediar el tiempo. En frecuencia se suma la potencia de grupos de 4 franjas. En tiempo se conserva el valor máximo de cada grupo de 4 espectros.
4. La resolución final es 312,5 kHz y 51,2 µs. Después se pasa a dB y se resta el piso de cada franja, estimado en esa misma rejilla, como cierra la sección 7.3.

El pipeline de representación lee este espectrograma ya guardado. No vuelve a calcular otra STFT, otro solape ni otro promedio.

### 8.1 Por qué dejo de promediar 8 tramas

La propuesta anterior calculaba tramos de 256 muestras con solape de 128, y después promediaba bloques de 4 franjas por 8 tramas. El promedio baja la variación del ruido. Ese efecto es real. El problema aparece con un ataque corto.

Si un pulso ocupa una sola de las 8 tramas que se promedian, su exceso de potencia se reparte entre las 8. En potencia, eso lo baja unas 9 veces, cerca de 9 dB. El catálogo de este proyecto incluye un ataque pulsado. Bajarle 9 dB justo en la zona de interferencia débil puede hacer que el ataque desaparezca del espectrograma.

En este proyecto todavía no hay un experimento que compare el promedio con la reducción que propongo. La decisión evita diluir el pulso. No afirma que una medición propia ya haya demostrado la diferencia.

Xu et al. (2022), en la continuación del trabajo de 2021, tratan la dilución de señales cortas y de banda estrecha como un problema real de los puntajes de anomalía sobre el espectrograma. Esa dilución es de otro tipo: ocurre al resumir todo el espectrograma en un solo número. Aun así, muestra que una señal breve puede perderse si el procesamiento la reparte o la promedia con tramos donde no está.

### 8.2 Qué tomo de Xu y qué no

Xu et al. (2021) detectan anomalías en 2,4 GHz con un autoencoder variacional sobre espectrogramas de 64 × 64. Calculan la transformada sin solape y después bajan la matriz por un factor de 4. Con esa representación, su puntaje pasó de un área bajo la curva de 0,857 a 0,986, frente al error de reconstrucción.

De ese trabajo tomo dos ideas: la transformada sin solape, y bajar después la matriz hasta 64 × 64. El tamaño 64 × 64 también cabe en el presupuesto de cómputo del proyecto.

No copio el resto de su montaje:

- Ellos muestrean a 50 millones de muestras por segundo y miran 25 MHz. Este canal es de 20 MHz y 20 millones de muestras por segundo.
- El artículo dice que baja la matriz por 4, y no dice si ese factor promedia, se queda con una muestra o toma el máximo.
- Las cifras publicadas no cierran del todo: con 80 µs por fila, 64 filas cubren 5,12 ms, y el texto habla de 20 ms.
- Su prueba fue un barrido de frecuencia y un solo modelo. No midió un pulso, ni este barrido de INR, ni los seis modelos.

El trabajo de 2022 de la misma línea ya usa 20 MHz. Parte de un espectrograma de 256 × 256 y lo baja a 64 × 64, otra vez sin decir el operador. Por eso el tamaño y el ancho de banda tienen respaldo, y el operador de reducción hay que definirlo en esta propuesta.

Sumar 4 franjas conserva la potencia de un tono: si el tono cae en una de las 4, la suma no lo borra. Quedarme con el máximo de 4 tramas conserva el pico de un pulso. El máximo también puede retener picos casuales del ruido. Eso se controla con el umbral, que se fija solo con tráfico normal de validación.

El promedio de espectros puede seguir usándose para dibujar la potencia media del canal cuando se explora el dataset. No es la entrada de los modelos.

Esta entrada todavía no está validada sobre los seis modelos, este barrido de INR y el canal de 20 MHz. Esa comprobación se hace en la prueba del proyecto.

El procesamiento se hace en memoria, sobre arreglos numéricos. En MARSS, guardar cada espectrograma como imagen llegó a costar cerca de 180 ms por muestra. Evitar ese paso deja el tiempo para el modelo.

---

## 9. WIRID y los demás conjuntos públicos

### 9.1 WIRID es una prueba de realismo

WIRID es una captura real de Wi-Fi de 2,4 GHz, hecha en Bogotá con radios ADALM-Pluto y Maia. Tiene 165 archivos sin interferidor y 165 con un interferidor, formato SigMF y licencia CC BY 4.0. Cada archivo dura un segundo, a 15 millones de muestras por segundo, y hay 15 puntos de medición en cada uno de los canales 1 a 11. Es la captura latinoamericana abierta que encontré y que permite separar tráfico normal de un ataque.

No la uso para entrenar el modelo cubano, por las diferencias de la sección 3: 15 MHz visibles, canales 1 a 11, y escala sin calibrar. Además, el tráfico es de Bogotá. Aprender ese tráfico no demuestra que el modelo conozca un canal en Cuba.

El modelo entrenado con los datos generados no se usa tal cual sobre WIRID. WIRID no sirve para desplegar ese modelo. Sirve para comprobar si el mismo método, reentrenado con Wi-Fi real, ordena a los seis modelos de forma parecida.

### 9.2 Por qué el modelo ya entrenado no lee WIRID

El modelo no ve la frecuencia en MHz. Ve una matriz de 64 × 64. En el banco generado, cada casilla de esa matriz significa 312,5 kHz de ancho, 51,2 µs de tiempo y un canal de 20 MHz.

En WIRID, si se conservan 65 536 muestras y la misma STFT de 256, cada casilla significa otra cosa: 234,4 kHz de ancho, 68,3 µs de tiempo y un canal de unos 15 MHz.

La matriz tiene el mismo tamaño, pero no representa el mismo pedazo de espectro. Un tono que en el banco generado ocupa una columna puede ocupar otra en WIRID. El Wi-Fi de 20 MHz tampoco cabe entero en esos 15 MHz. Por eso el modelo entrenado a 20 millones de muestras por segundo no debe leer directamente una ventana de WIRID.

### 9.3 Para qué sirve entonces WIRID

WIRID responde otra pregunta: si el método aguanta Wi-Fi real.

El banco generado permite controlar el canal cubano, el tráfico legal y el INR. WIRID no permite ese control. WIRID sí trae Wi-Fi real, aunque sea de Bogotá.

El uso queda así:

1. Se genera el banco cubano y se entrenan los seis modelos. Ese es el resultado principal.
2. Aparte, se toma solo el Wi-Fi normal de WIRID, se le suman los mismos ataques y se entrenan otra vez los seis modelos, con la receta adaptada a 15 millones de muestras por segundo.
3. Se compara el orden de los modelos en los dos bancos.

Si en los dos bancos gana el mismo tipo de modelo, el simulador no cambió la conclusión. Si el orden cambia, el informe dice que el Wi-Fi simulado no se comportó como el Wi-Fi real.

WIRID no valida que el modelo cubano ya funcione en Cuba. Solo comprueba que la comparación no depende por completo del simulador.

El experimento principal puede hacerse sin WIRID. El tema pide detectar anomalías a bajo SNR, sin conocer el ataque, y el banco generado ya permite medirlo. Sin WIRID, el informe declara que todos los resultados salen de un simulador. Con WIRID, ese límite se reduce un poco: sigue sin ser una prueba en Cuba, pero sí hay una captura real de 2,4 GHz. Si el tiempo no alcanza, es más importante cerrar y generar el banco cubano que meter WIRID.

### 9.4 Por qué no se redefinen los parámetros para usar un solo modelo

Se pueden cambiar los parámetros, pero no hay un cambio que deje a la vez el canal cubano de 20 MHz y una entrada idéntica para WIRID.

- Bajar el banco generado a 15 millones de muestras por segundo igualaría las dos matrices. El proyecto dejaría de vigilar el canal cubano de 20 MHz.
- Remuestrear WIRID a 20 millones de muestras por segundo permitiría armar la misma matriz. Los 5 MHz que WIRID no grabó no reaparecen. El modelo vería un canal de 20 MHz con los bordes vacíos o inventados.
- Recortar el banco generado a los 15 MHz centrales haría que el modelo viera el mismo ancho que WIRID. Se perdería el canal cubano completo.
- Igualar solo la duración de la ventana no alcanza. A 15 millones de muestras por segundo ya no salen 65 536 muestras en 3,2768 ms, y la resolución en frecuencia seguiría distinta.

La incompatibilidad está en la tasa de muestreo y en el ancho grabado. Por eso el banco generado se queda en 20 millones de muestras por segundo, 65 536 muestras y 3,2768 ms. WIRID, si hay tiempo, usa otro entrenamiento.

Si más adelante hay una captura cubana, esa sí puede usarse para recalibrar o reentrenar el modelo cubano, siempre que se haya grabado a 20 millones de muestras por segundo y cubra los 20 MHz. WIRID no cumple esa condición.

Entrenar ya con WIRID tampoco evita el reentrenamiento en Cuba. WIRID es Bogotá, a 15 millones de muestras por segundo. Un modelo entrenado ahí también tendría que reentrenarse en un sitio cubano, y partiría de otra receta. El banco generado, en cambio, ya usa el muestreo y el ancho del canal que una captura cubana futura debería respetar.

### 9.5 Receta de WIRID a 15 millones de muestras por segundo

Para conservar 65 536 muestras y el mismo armado de 64 × 64:

| Parámetro | Banco generado | WIRID |
| :--- | :--- | :--- |
| Muestreo | 20 millones/s | 15 millones/s |
| Duración de ventana | 3,2768 ms | 4,369 ms |
| Muestras por ventana | 65 536 | 65 536 |
| STFT | 256, Hann, sin solape | 256, Hann, sin solape |
| Espectros por ventana | 256 | 256 |
| Reducción | sumar 4 franjas, máximo de 4 tiempos | igual |
| Resolución final | 312,5 kHz y 51,2 µs | 234,4 kHz y 68,3 µs |
| Ancho visible | 20 MHz | unos 15 MHz |

No se remuestrea WIRID a 20 millones de muestras por segundo. Cada archivo de 1 s tiene 15 000 000 de muestras. Caben 228 ventanas de 65 536, y el resto se descarta: \(228 \times 65536 = 14\,942\,208\).

Se usan solo los archivos NORMAL de los canales 1 a 11. El grupo JAMMER no entrena, no calibra y no sustituye el catálogo de ataques. Ese interferidor es de un solo tipo, un Legacy Short Training Field, y no trae el barrido de INR.

El corte se hace por punto de medición, para no partir una misma captura entre entrenamiento y prueba:

| Partición | Puntos | Ventanas disponibles | Ventanas que se usan |
| :--- | :--- | :--- | :--- |
| Entrenamiento | P1 a P9 | \(11 \times 9 \times 228 = 22\,572\) | 6 000, sorteadas con la semilla |
| Validación | P10 a P12 | \(11 \times 3 \times 228 = 7\,524\) | 2 000, sorteadas con la semilla |
| Prueba | P13 a P15 | 7 524 | 3 060 normales y 2 940 bases de ataque |

Se usan los 11 canales, y no solo el 1, el 6 y el 11. Con tres canales, los puntos de prueba dejan \(3 \times 3 \times 228 = 2\,052\) ventanas, y no alcanzan para 3 060 normales más 2 940 ataques. Con los 11 canales sí alcanza, y el sorteo deja el mismo tamaño de partición que el banco generado. WIRID no es una prueba de la canalización cubana, así que usar los 11 canales no cambia su papel.

Sobre las 2 940 bases de prueba se suman los mismos seis ataques y los mismos siete niveles de INR. El tono y la banda ancha de desarrollo se arman aparte, sobre copias de entrenamiento, igual que en el banco generado. El piso de WIRID se estima con el entrenamiento normal de WIRID, en la misma rejilla de 64 × 64 de su receta: suma de 4 franjas y máximo de 4 tiempos. El INR de WIRID usa la \(N_0\) estimada en los huecos de ese entrenamiento, en el dominio temporal. La escala queda en dB relativos al conversor. No se compara con −101 dBm.

### 9.6 Otros conjuntos, como respaldo

| Conjunto | Qué es | Por qué no es el banco cubano | Papel posible |
| :--- | :--- | :--- | :--- |
| WIRID | Wi-Fi real de Bogotá, 2,4 GHz, 15 millones de muestras por segundo | No cubre el canal cubano de 20 MHz ni está calibrado | Prueba de realismo |
| Montreal, 2026 | Barridos reales de 2,4 GHz en cuatro interiores de Canadá, a 15 millones de muestras por segundo, con piso de ruido estimado | Es de Canadá, y cada tramo se captura a 15 millones de muestras por segundo | Respaldo de ocupación y de piso real, fuera de Cuba |
| WASD | LTE y 5G de Corea, con tono, barrido y pulso | La banda no es Wi-Fi | Respaldo en otra banda |
| CIPSEC | 2,4 GHz, 5 millones de muestras por segundo, con varios tipos de interferencia | El muestreo no cubre 20 MHz, y hay una toma por tipo | Respaldo de formas de ataque |
| CRAWDAD | Wi-Fi y Bluetooth de laboratorio, con barrido de SNR | Cada captura tiene 128 muestras, insuficientes para este espectrograma | Respaldo de separación Wi-Fi frente a Bluetooth |
| Electrosense | Sensores en Europa, sobre todo por debajo de 1 GHz | Entrega potencia ya resumida, y el ancho es de unos 2,4 MHz | Respaldo de deriva real del espectro |
| Nevele, IEEE DataPort | Niveles de pico de 170 MHz a 1 GHz, en Bélgica | No es Cuba y no es 2,4 GHz | No entra al experimento de Wi-Fi |
| Bejucal–Quivicán | Campaña cubana de 170 MHz a 1 GHz | Otra banda, sin I/Q de 2,4 GHz, y sin archivos abiertos encontrados | Contexto de mediciones cubanas |
| Camagüey, OnAir | Dos SNR de televisión digital | No hay señal ni piso, y no es Wi-Fi | Contexto, no dato de entrenamiento |

La captura de Montreal muestra que sí existen mediciones abiertas de 2,4 GHz con piso de ruido. También muestra que esas mediciones no son cubanas y que su tasa de muestreo es la misma limitación de WIRID: 15 millones de muestras por segundo.

---

## 10. Cómo se generan los dos bancos y cómo entra cada uno al experimento

La generación de este banco queda así:

1. `gr-ieee802-11` genera ráfagas 802.11g a 20 millones de muestras por segundo.
2. Python las coloca en la ventana de 3,2768 ms, con la ocupación del 20–60 %, sin pasar del 60 %.
3. Python añade silencio, canal vecino, corto alcance visible y ruido.
4. Python suma el ataque con la ganancia del INR.
5. Python calcula el espectrograma de 64 × 64, el piso de esa misma rejilla y guarda el `.npz`.

El plan admite GNU Radio o Python. Aquí se usan las dos, cada una en la parte que mejor controla. GNU Radio, con el módulo `gr-ieee802-11`, entrega la trama Wi-Fi. Python, con NumPy y SciPy, arma el experimento: mezcla, ruido, INR, particiones, semilla, espectrograma y metadatos. Cada partición y cada semilla se guarda en un `.npz` con el I/Q en complejo de 64 bits, el espectrograma de 64 × 64 y los metadatos. Así se puede regenerar el banco sin guardar espectrogramas como imagen. En MARSS, ese paso llegó a costar cerca de 180 ms por muestra.

La versión cerrada de esta etapa es `1.2`. El banco que está en disco sigue siendo `1.1`. Si cambia un parámetro de este documento, cambia también la versión. El paso de `1.0` a `1.1` marca que el Wi-Fi ya no se escribe a mano en Python. El paso de `1.1` a `1.2` marca las decisiones de la sección 10.8: piso en la rejilla del espectrograma, INR estimado con \(N_0\) temporal, ocupación sin pasar del 60 %, corto alcance visible, INR del pulso en encendido, ISR con Wi-Fi activo, metadatos de auditoría, INR del barrido con una franja, y potencia del Wi-Fi por racha entre 15 y 25 dB. El código y la configuración pasan a `1.2` cuando se regenere el banco, al final de la unificación.

### 10.1 Qué encontré sobre generar datasets de espectro

En diciembre de 2026 busqué investigaciones y herramientas que generan datos parecidos a los de este proyecto. Ninguna entrega ya el banco cubano de 20 MHz, con la mezcla de la sección 4, el barrido de INR y las particiones de este informe. Sí muestran que generar o inyectar señales es una práctica aceptada, y dejan ver qué parte conviene tomar de cada trabajo.

| Trabajo o herramienta | Cómo armaron los datos | Qué tomo y qué no |
| :--- | :--- | :--- |
| Garlick et al., 2025, MARSS | Generaron en GNU Radio un canal vacío de 2,4 GHz y 20 MHz, con piso de −101 dBm. El entrenamiento fueron 500 espectrogramas de solo ruido. La prueba añadió una interferencia de audio y barrió su potencia. | Tomo GNU Radio como herramienta válida para simular el canal. No copio el canal vacío como único tráfico normal, ni el guardado de cada espectrograma como imagen. |
| Xu et al., 2021, y Tian, Xu et al., 2022 | Capturaron Wi-Fi real de 2,4 GHz. Las anomalías se obtuvieron sumando o transmitiendo una señal extra sobre ese tráfico normal. | Tomo la forma de armar el ataque: primero lo normal, encima la interferencia. Ellos partieron de capturas reales. Aquí lo normal se genera, porque no hay captura cubana abierta. |
| Rajendran et al., 2018, SAIFE | Dicen que un banco sintético hace falta para medir el modelo en un entorno controlado. Generaron señales continuas, pulsos y saltos, y anomalías con SNR de −20 dB a +20 dB. | Tomo la idea del banco controlado y el barrido de nivel. Sus señales no son Wi-Fi de 20 MHz. |
| Kim, Kim y Kim, 2024, WASD | Generaron en Python un tono, un barrido y un pulso, y los sumaron sobre capturas reales de LTE y 5G. | Tomo Python para fabricar el ataque y sumarlo. WASD no es Wi-Fi, y su nivel no es el INR de este informe. |
| O'Shea y West, 2016, RadioML | Generaron con GNU Radio un dataset sintético de modulaciones, con canal, ruido y ventanas cortas de I/Q. | Confirma que GNU Radio ya se usó para armar datasets de radio. Ese dataset clasifica modulaciones. No vigila un canal Wi-Fi. |
| Schösser et al., 2026 | Simularon un sistema OFDMA y publicaron espectrogramas con cinco tipos de interferidor. El marco usa Sionna. | Confirma que un banco simulado de anomalías de espectro se puede publicar y comparar. Su escenario es OFDMA industrial, no el canal Wi-Fi cubano. |
| Bloessl et al., 2013, `gr-ieee802-11` | El artículo presenta el receptor OFDM 802.11 a/g/p en GNU Radio, con 20 MHz para Wi-Fi. El repositorio oficial añade el transmisor y dice que el código también corre en simulación, sin radio. | Es la fuente de las ráfagas Wi-Fi de este banco. |
| Boegner et al., 2022, TorchSig | Biblioteca para generar señales de radio, incluida una trama 802.11a con preámbulo. | Sirve para clasificación de modulaciones. Su modulador Wi-Fi exige que el ancho de banda no pase de la mitad de la tasa de muestreo. A 20 millones de muestras por segundo, eso impide pedir un canal de 20 MHz. Además omite la cadena de codificación. |
| MATLAB `wlanWaveformGenerator` | Genera formas de onda IEEE 802.11, incluida 802.11g. | Es la forma de onda más fiel de las herramientas comerciales. Pide licencia. No la uso, porque el proyecto no depende de ese programa. |
| Hoydis et al., 2022, Sionna | Biblioteca abierta de simulación de capa física, con OFDM y modelos de canal. | Sirve para enlaces 5G y 6G. No entrega un transmisor 802.11g listo para este canal. |
| Katzef et al., 2022, Comms-ML | Generador para aprendizaje de anomalías en redes inalámbricas. | Ya estaba en las referencias del proyecto. No reproduce la canalización cubana ni esta mezcla de tráfico. |

De esa búsqueda salen tres hechos. Primero, MARSS, RadioML, SAIFE, WASD y Schösser ya publicaron experimentos con datos generados o con ataques inyectados. Segundo, no hay una herramienta que arme sola el canal cubano de este informe. Tercero, el Wi-Fi de 20 MHz sí se puede generar con un transmisor 802.11, y el resto del experimento se puede controlar en Python, como hizo WASD con el tono, el barrido y el pulso.

### 10.2 Por qué elijo esta forma de generar

Los modelos se entrenan solo con tráfico normal. Si el Wi-Fi es un OFDM inventado, sin preámbulo y sin la cadena de una trama 802.11, el modelo aprende esa forma simplificada. Después, una ventana de WIRID o de un canal real puede parecer anómala solo porque no se parece al simulador. Por eso el Wi-Fi no se reescribe en Python.

Tampoco dejo todo el banco en GNU Radio. MARSS pudo hacerlo porque su entrenamiento era ruido. Este banco pide otra cosa: mezcla de silencio, Wi-Fi y corto alcance; ocupación del 20–60 %; ganancia exacta del INR; diez semillas; particiones; y el mismo ataque sobre WIRID. Esas cuentas quedan escritas y regenerables en Python. En WIRID el I/Q ya existe: hay que leer el archivo, inyectar el ataque y armar el espectrograma. GNU Radio no hace falta para ese banco.

Comparé estas posibilidades:

| Posibilidad | Qué permite | Por qué no es la forma elegida |
| :--- | :--- | :--- |
| Todo en Python, con un OFDM simplificado | Arranca rápido y deja la semilla escrita. | El tráfico normal queda menos fiel a 802.11g. Los modelos no supervisados aprenden esa forma. |
| GNU Radio completo, como MARSS | Sirve para un canal vacío y una interferencia. | Complica el INR exacto, las particiones, los metadatos y WIRID. Esas piezas son el control científico de este experimento. |
| TorchSig para el Wi-Fi | Genera una trama 802.11a en Python. | A 20 millones de muestras por segundo no admite un canal de 20 MHz. Omite aleatorización, código e intercalado. |
| MATLAB WLAN Toolbox | Genera 802.11g con la cadena de la norma. | Pide licencia. El proyecto puede cerrarse con una herramienta abierta. |
| Sionna | Simula OFDM y canales 5G. | No trae el transmisor 802.11g de este canal. |
| `gr-ieee802-11` y Python | Wi-Fi 802.11 a 20 millones de muestras por segundo, y control del INR, las particiones y WIRID. | Es la forma elegida. |

`gr-ieee802-11` encaja con este canal por estas razones documentadas. Bloessl et al. (2013) lo presentaron como receptor OFDM 802.11 a/g/p en GNU Radio, con 20 MHz para Wi-Fi. El repositorio oficial dice que el mismo código sirve para transmitir y para simular, sin hardware. El ejemplo `wifi_tx` admite 20 millones de muestras por segundo y el canal 6 a 2 437 MHz. El autor indica que el Wi-Fi normal se genera a 20 millones de muestras por segundo. La interoperabilidad se ensayó con tarjetas Wi-Fi comerciales. Esa simulación sigue sin ser una captura cubana. El tráfico normal queda más cerca de una trama 802.11g que un OFDM escrito a mano.

Python se queda con lo que este informe tiene que poder repetir. WASD ya generó así el tono, el barrido y el pulso. Xu et al. (2021) ya armaron la anomalía sumándola sobre lo normal. Aquí Python mide la potencia del ataque, calcula la ganancia del INR, coloca las ráfagas, añade el ruido de la sección 7 y guarda la semilla. Así −10 dB significa exactamente −10 dB, como pide la sección 6.

GNU Radio entra solo como fuente de la forma de onda. El flujo de `wifi_tx` está pensado para una radio. En esta etapa no hay radio. El generador usa los bloques de transmisión de `gr-ieee802-11` en simulación, a 20 millones de muestras por segundo, y guarda las muestras I/Q en un archivo. Python lee ese archivo. El README oficial indica que la simulación se comprueba con `wifi_loopback`, un flujo que no necesita hardware. La rama de `gr-ieee802-11` tiene que coincidir con la versión instalada de GNU Radio: `maint-3.10` con GNU Radio 3.10, y así con cada versión.

Si GNU Radio o `gr-ieee802-11` no se pueden instalar, el respaldo es generar en Python un OFDM de 802.11g con preámbulo, 52 subportadoras ocupadas y prefijo cíclico, a 20 millones de muestras por segundo. Ese respaldo es menos fiel. El informe tiene que decir cuál de los dos caminos se usó. El camino principal es `gr-ieee802-11`.

### 10.3 Banco generado, canal cubano simulado

La generación se hace en banda base. El centro declarado del canal sigue siendo 2 437 MHz. En simulación, el canal 6 queda en el centro de la ventana de 20 MHz. No hace falta una radio sintonizada a esa frecuencia.

Para cada semilla de evaluación, del 1 al 10:

1. `gr-ieee802-11` genera las ráfagas 802.11g en QPSK 1/2, a 20 millones de muestras por segundo. Cada ráfaga dura entre 100 µs y 800 µs, según la sección 4.2.
2. Python arma 6 000 ventanas normales de entrenamiento, 2 000 de validación y 3 060 de prueba. En cada ventana coloca las ráfagas hasta la ocupación sorteada del 20–60 %, sin pasar del 60 %, añade el silencio, el canal vecino, el corto alcance visible y el ruido de las secciones 4 y 7.
3. El corte es temporal: primero el tramo de entrenamiento, después validación, después prueba. No hay solape entre ventanas.
4. Con el entrenamiento se estima el piso de las 64 franjas en la rejilla de 51,2 µs, y la \(N_0\) temporal de los mismos huecos.
5. Se arman 300 ventanas de `dev_ataques`. En el banco `1.1` se copian ventanas de entrenamiento y se suma tono o banda ancha a −10, −5 y 0 dB. En la receta `1.2` el fondo son 300 ventanas normales nuevas, fuera de `train`, y encima se suma el mismo ataque.
6. Se arman 2 940 ventanas de prueba con ataque, 70 por familia y por nivel, sumando el ataque sobre tráfico normal nuevo de prueba. Python mide la potencia del ataque, con la regla del pulso de la sección 6.1, y aplica la ganancia de la sección 6.
7. Se calcula el espectrograma de la sección 8 y se guarda todo, con los metadatos de la sección 5.1.

La semilla 0 genera un banco igual, usado solo para la búsqueda de hiperparámetros. La semilla fija el ruido, la posición de las ráfagas, la longitud de cada trama y la posición de los ataques. Todos los modelos ven el mismo banco de esa semilla. El uso de cada partición, y la razón de no quedarse con una sola semilla, quedan en las secciones 5.2 y 5.3.

### 10.4 Banco WIRID

1. Se descargan los archivos NORMAL de los canales 1 a 11. DOI: 10.5281/zenodo.10456777.
2. Se lee cada `.sigmf-data` como I/Q, a 15 millones de muestras por segundo, sin remuestrear.
3. Cada archivo de 1 s se parte en 228 ventanas de 65 536 muestras, sin solape.
4. Se parte por punto de medición, como en la sección 9.5, y se sortean las ventanas de cada partición con la semilla.
5. Se estima el piso con el entrenamiento normal de WIRID, en la rejilla ya reducida de 64 × 64, y la \(N_0\) temporal de los huecos de ese entrenamiento.
6. Se inyectan los mismos ataques y los mismos INR, con el ancho de franja de WIRID: 234,4 kHz en la rejilla final, y 58,6 kHz en la STFT de 256. El mínimo de \(B_a\) pasa a ser esa franja. El pulso usa la potencia en encendido, igual que en el banco generado.
7. Se arma el espectrograma de 64 × 64 con la receta de 15 millones de muestras por segundo.

Los ataques de WIRID se reescalan a 15 millones de muestras por segundo. Un tono sigue siendo un tono. Un pulso de 51,2 µs del banco generado no dura lo mismo en columnas de 68,3 µs. En WIRID, el pulso dura de 1 a 4 columnas de esa receta, es decir de 68,3 µs a 273,1 µs. Así el pulso más corto sigue cabiendo en una columna, y se puede comprobar que el máximo de 4 tramas no lo borra.

### 10.5 Cómo se usa cada banco en la experimentación

Los dos bancos siguen el mismo protocolo de Fabián. Cambian los datos y la receta del espectrograma. No se mezclan.

| Paso | Banco generado | WIRID |
| :--- | :--- | :--- |
| Entrenar los seis modelos | Sí. Resultado principal. | Sí. Otro entrenamiento, con su propio piso y su propio umbral. |
| Validación cruzada | Semilla 0, con `dev_ataques` | Semilla 0, con su propio `dev_ataques` |
| Umbral | Validación normal, 1 % y 5 % | Validación normal de WIRID, 1 % y 5 % |
| Prueba | Una vez por semilla | Una vez por semilla |
| Qué se compara al final | Detección por INR, tipo de ataque y silencio | El orden de los seis modelos, frente al orden del banco generado |
| Qué no se hace | Leer WIRID con el modelo cubano | Presentar WIRID como prueba en Cuba |

El resultado principal del informe sale del banco generado. WIRID entra después, si hay tiempo, y solo para la comparación de orden. En los dos bancos, la semilla 0 elige hiperparámetros y las semillas 1 a 10 entrenan, calibran el umbral y se prueban una vez, como detallan las secciones 5.2 y 5.3.

### 10.6 Qué queda como decisión de este informe

Estas cifras no salen de una medición cubana de 2,4 GHz. Hay que etiquetarlas así:

- 20 % de silencio, 70 % de Wi-Fi solo, 10 % de tráfico autorizado y 10 % de Wi-Fi de canal vecino;
- ocupación Wi-Fi del 20–60 %, sin pasar del 60 %, ráfagas de 100–800 µs, QPSK 1/2, y, en la receta `1.2`, potencia del Wi-Fi sorteada por racha entre 15 y 25 dB sobre el ruido;
- 10 dB del tráfico autorizado y del canal vecino sobre el ruido;
- repetir el sorteo de saltos hasta que una ventana `wifi_short` tenga al menos un salto dentro del canal 6;
- 70 ventanas por combinación de prueba y 50 por combinación de desarrollo;
- filtro con caída de 3 dB en los bordes, y deriva de ±1 dB y ±0,5 dB;
- anchos y duraciones de los ataques, la etiqueta de ataque por inyección, con el pulso contado si cae dentro, el INR del pulso con la potencia en encendido, y el INR del barrido con \(B_a\) de una franja;
- ISR con la potencia del Wi-Fi del canal 6 solo durante sus ráfagas;
- piso de 64 franjas estimado después del máximo de 4 tiempos, y \(N_0\) estimada en el dominio temporal de los mismos huecos.

Las que sí tienen respaldo directo son: canal 6 a 2437 MHz, 20 MHz y OFDM de la Resolución 98/2019; límites de potencia y de uso de las Resoluciones 95/2019 y 67/2021; 10 semillas y semilla 0 del protocolo; ataques de desarrollo solo en la validación cruzada; figura de ruido de 3 dB del AD9363; OFDM de 802.11g a 312,5 kHz; mínimo de 15 dB del informe UIT-R SM.2256 para sistemas digitales; receta de WIRID tomada de su ficha; transmisor 802.11 a/g de Bloessl et al. (2013) a 20 millones de muestras por segundo; y la práctica de sumar el ataque sobre lo normal, tomada de Xu et al. (2021) y de WASD.

### 10.7 Cómo se reproduce el banco cubano `1.1`

Esta sección deja cerrado cómo se vuelve a obtener el banco `1.1` que está en disco. No regenera ninguna semilla. La receta que se usará al regenerar es la `1.2` de la sección 10.8. El entorno, la instalación y el diario de las corridas están en `building_dataset.md`.

Lo que hay que fijar para repetir una semilla es esto:

| Qué se fija | Valor | De dónde sale |
| :--- | :--- | :--- |
| Semillas | 0 a 10. La 0 solo elige hiperparámetros. Las 1 a 10 entrenan, calibran el umbral y se prueban una vez. | Sección 5 de este archivo; `docs/fabian.md`; `config/generator_v1.1.json`. |
| Tamaño de ventana | 65 536 muestras, 3,2768 ms a 20 millones de muestras por segundo. | Sección 3; `config/generator_v1.1.json`, campo `window_samples`. |
| Solape entre ventanas | Ninguno. Cada muestra entra en una sola ventana. | Sección 3. El generador escribe cada partición con forma `(n, 65536)` y no reutiliza muestras de la ventana anterior. |
| Solape de la STFT | Ninguno. Tramos de 256 muestras, ventana de Hann. | Sección 8. En `scripts/generate_dataset.py`, `stft_power` parte el I/Q con `reshape(-1, 256)`. |
| Versión del generador | `1.1` | `config/generator_v1.1.json`; manifiestos `manifests/seed_00.json` a `manifests/seed_10.json`. |
| Canal y muestreo | Canal 6, 2437 MHz, 20 MHz, 20 millones de muestras por segundo, I/Q. | Sección 3; Resolución 98/2019. |
| Herramienta del Wi-Fi | `gr-ieee802-11` sobre GNU Radio 3.10.1.1, en simulación. | Sección 10.2; Bloessl et al., 2013; `building_dataset.md` secciones 2 y 6. |
| Python | `/usr/bin/python3` 3.10.12, con `PYTHONNOUSERSITE=1`, para usar NumPy 1.21.5 del sistema. | `building_dataset.md` secciones 2, 5.1 y 6. |

El banco pesado no se sube. `.gitignore` deja fuera `data/banks/`. En el repositorio quedan la receta, el código, la configuración, los manifiestos y las figuras. Cada manifiesto guarda la semilla, la versión `1.1`, el piso de las 64 franjas, los conteos y el SHA-256 de los 20 archivos de esa semilla: I/Q, espectrograma, metadatos y el `.npz` del espectrograma, en las cinco particiones. El mismo JSON se escribe en `data/banks/seed_XX/manifest.json` y en `manifests/seed_XX.json`. El piso también queda en `data/banks/seed_XX/floor.npy`. El generador calcula esos hashes en `scripts/generate_dataset.py`.

Para comprobar el banco que ya está en disco, sin regenerarlo:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/verificar_hashes.py
```

Esa orden lee `config/generator_v1.1.json`, los 11 manifiestos y los archivos de `data/banks/`. Compara la versión, la ventana, el piso, el manifiesto de la carpeta con el del repositorio, y los 220 hashes. No llama a `generate_dataset.py`.

El 26 de diciembre de 2026 se corrió esa comprobación sobre el banco ya generado. Las 11 semillas tenían versión `1.1` y `smoke` falso. Los 220 hashes coincidieron con los manifiestos. En cada semilla, `floor.npy` coincidió con el piso del manifiesto, y `data/banks/seed_XX/manifest.json` coincidió con `manifests/seed_XX.json`. Esa corrida no regeneró ninguna semilla.

Para volver a generar una semilla, si el banco falta o un hash no coincide:

1. Instalar el entorno de `building_dataset.md`, secciones 3 a 6.
2. Comprobar GNU Radio, `gr-ieee802-11` y NumPy 1.21.5 como en la sección 6 de ese documento.
3. Correr solo esa semilla, con el generador `1.1`:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/generate_dataset.py --seed 0
```

El mismo comando vale para las semillas 1 a 10, cambiando el número. También sirven los lanzadores `scripts/generar_semilla_0.sh` a `scripts/generar_semilla_10.sh`. Cada corrida tarda del orden de 19 a 25 minutos en esta máquina, según los `elapsed_s` de los manifiestos actuales: 1 116 s en la semilla 0 y 1 499 s en la semilla 2.

4. Volver a correr `scripts/verificar_hashes.py --seed N` y exigir que los 20 hashes de esa semilla coincidan con el manifiesto que se quiere conservar.

Si se regenera con el mismo código y la misma semilla, el banco tiene que salir igual. El 25 de diciembre se volvió a generar la semilla 0 con el código actual, y los hashes coincidieron con la corrida del 24 de diciembre, como anota `building_dataset.md` sección 11. El 26 de diciembre se volvieron a generar las semillas 1 y 2 con ese mismo código. Los manifiestos actuales de esas tres semillas son los de esas corridas.

WIRID no se reproduce con esta receta. Cuando se use, el identificador es el DOI 10.5281/zenodo.10456777, y las capturas se leen a 15 millones de muestras por segundo, sin remuestrear, como dice la sección 10.4. Ese banco todavía no está descargado.

### 10.8 Decisiones para el generador `1.2`

El 27 de diciembre de 2026 se revisó el banco `1.1` antes de regenerarlo. La receta que queda cerrada es la `1.2`. El 29 de diciembre de 2026 se añadieron las decisiones 9 a 12. El banco no se regenera todavía. Se regenera al final, cuando el resto de la propuesta ya esté unificado, por si otra decisión obliga a reajustar el generador. Hasta entonces, el resto del informe se basa en esta receta, y las cifras de la sección 13 siguen describiendo el banco `1.1`.

Estas son las decisiones, y por qué se tomaron:

1. **Piso en la rejilla del espectrograma.** El espectrograma guarda el máximo de 4 tramas de 12,8 µs. El piso se estima después de esa misma reducción, en columnas de 1 024 muestras sin tráfico legal. Así el silencio queda cerca de 0 dB, y el modelo y el detector de energía miden sobre el mismo piso. La UIT pide medir el ruido con los mismos ajustes de la medición.

2. **INR estimado con \(N_0\) temporal.** `inr_db_estimado` usa la potencia media de las muestras libres del entrenamiento, dividida por 20 millones. El piso de 64 franjas no entra en esa cuenta. En el banco `1.1` el estimado se desviaba unos 43,4 dB porque trataba la potencia de la STFT como \(N_0\).

3. **Ocupación Wi-Fi dentro de 20–60 %.** Si la siguiente ráfaga no cabe en el objetivo sorteado ni en el 60 %, se sortea una PSDU más corta. Si ni la de 100 µs cabe, se para. El canal vecino y el corto alcance no entran en esa cuenta. En el banco `1.1` la última ráfaga podía pasar el 60 %.

4. **Corto alcance visible.** Si ningún salto de la ventana cae dentro del canal 6, se vuelve a sortear la secuencia. Una ventana `wifi_short` tiene que traer el tráfico que su etiqueta nombra.

5. **INR del pulso en encendido.** \(P_a\) del pulso es la potencia media mientras el pulso transmite. Así −10 dB significa lo mismo para un tono y para un pulso mientras cada uno está presente. El ciclo de trabajo se guarda. El detector de energía seguirá viendo menos energía media en el pulso.

6. **ISR con Wi-Fi activo.** \(P_{\text{Wi-Fi}}\) es la potencia media del Wi-Fi del canal 6 solo durante sus ráfagas. El canal vecino y el corto alcance no entran. La ISR no fija la ganancia del ataque.

7. **Metadatos de auditoría.** Además de los campos del banco `1.1`, cada ventana guarda `adjacent`, `occupancy`, `n0`, `pa`, `ba_hz`, `center_hz`, `short_visible` y `pulse_duty`. Con eso se puede revisar ocupación, canal vecino e INR sin regenerar otra vez.

8. **Versión y regeneración.** Cuando se regenere, la versión pasa a `1.2` en el generador, la configuración, los manifiestos, `verificar_hashes.py` y `explorar_banco.py`. Se regeneran las 11 semillas de una vez. Después se rehacen hashes, exploración, figuras y las cifras de la sección 13.

9. **INR del barrido con el ancho de una franja.** Decidido el 29 de diciembre de 2026. El INR se mide en la banda que el ataque ocupa. El barrido recorre 5 MHz a lo largo de la ventana, pero en cada instante es un tono que cabe en una franja de 312,5 kHz. En el `1.1`, \(B_a = 5\) MHz inyecta 16 veces más potencia que a un tono con la misma etiqueta, unos 12 dB, y en cada celda del espectrograma el barrido queda más fuerte de lo que dice su INR. En la receta `1.2`, \(B_a = 312{,}5\) kHz, igual que el tono y el pulso. Un barrido y un tono al mismo INR tienen entonces la misma fuerza frente al ruido mientras cada uno está en su franja. El barrido sigue siendo más difícil porque se mueve. Los 5 MHz describen el recorrido, no la ganancia. Los 12 dB salen de \(10\log_{10}(16)\), no de una medición. El detalle está en la sección 6.1.

10. **Potencia del Wi-Fi por racha, entre 15 y 25 dB.** Decidido el 29 de diciembre de 2026. En el `1.1` todas las ráfagas están a 20 dB exactos sobre el ruido. Lo normal casi no varía, y cualquier cambio de potencia delata al ataque. En la receta `1.2`, al empezar cada racha de Wi-Fi se sortea un valor entre 15 y 25 dB, y esa racha conserva el mismo valor, junto con el tipo y la ocupación (`docs/contrato.md`, cláusula 2). 15 dB es el \(S/N\) mínimo del informe UIT-R SM.2256 para medir ocupación de sistemas digitales: el Wi-Fi sigue usable, y queda por encima del umbral de 6 dB y del corto alcance a 10 dB. 25 dB centra el rango en 20 dB. El ancho de 10 dB modela la variación temporal de un enlace fijo. No modela un punto de acceso cercano frente a un cliente lejano, que puede diferir en decenas de dB. No hay medición cubana de 2,4 GHz que fije estos extremos. El canal vecino sigue 10 dB más débil que el Wi-Fi del canal 6 de esa racha. El detalle está en la sección 4.2.

11. **Se quita la regla del 50 %.** Decidido el 29 de diciembre de 2026. Una ventana es ataque si se le sumó un ataque. El generador ya etiqueta así: no mide si el ataque cubre media ventana. Cinco familias cubren el 100 % del tiempo. El pulso cubre entre 12,5 % y 50 %, y la ventana cuenta como ataque si el pulso cae dentro. La regla del 50 %, con esa excepción, no cambiaba ninguna etiqueta, y el texto no coincidía con el código. El detalle está en la sección 5.1.

12. **`dev_ataques` sobre ventanas nuevas.** Decidido el 29 de diciembre de 2026. En el `1.1` cada ventana de desarrollo copia una ventana de `train` y le suma el ataque. En la validación cruzada el modelo se ajusta con 4 de 5 bloques, así que cerca del 80 % de esos fondos ya los vio. Un autoencoder reconstruye bien lo memorizado, el ataque resalta más, y la \(P_d\) de desarrollo sale inflada, más en CAE, VAE y MARSS. `test_attack` ya usa fondos nuevos. En la receta `1.2`, `dev_ataques` se arma sobre 300 ventanas normales nuevas, fuera de `train`. El tamaño, las familias y los niveles no cambian. Filtrar copias por pliegue dejaría unas 10 ventanas por celda. Con fondos nuevos no hace falta `train_noise.npy`, unos 3 GB que solo servían para rearmar esas copias. El detalle está en la sección 5.

Lo que no cambia: canal 6, 20 MHz, 20 millones de muestras por segundo, ventanas de 65 536, mezcla 20 / 70 / 10, once semillas, particiones, seis familias, barrido de −10 a +20 dB, STFT de 256 sin solape, suma de 4 franjas y máximo de 4 tiempos.

El pipeline de representación tiene que leer el espectrograma ya guardado con esta receta. Esa alineación de texto se hace al unificar el resto de la propuesta. No pide regenerar el banco ahora.

---

## 11. Cómo se usaría el modelo con una lectura cubana

El modelo de esta etapa se entrena con el canal cubano simulado, porque no hay lecturas reales publicadas de ese canal. El proceso queda abierto para repetirse cuando existan esas capturas. Para usarlo en un sitio concreto hace falta una captura de ese sitio, solo con tráfico normal del canal que se quiere vigilar, a 20 millones de muestras por segundo y cubriendo los 20 MHz.

Con esa captura se harían tres pasos:

1. Estimar otra vez el piso y la escala con ese tráfico normal.
2. Volver a fijar el umbral con ese tráfico normal, a la misma tasa de falsa alarma.
3. Si la falsa alarma sigue alta en un tramo que no se usó para calibrar, reentrenar con ese tráfico normal.

En el detector de energía, PCA e Isolation Forest es más probable que alcance con recalibrar. En el CAE, el VAE y MARSS es más probable que haga falta reentrenar, porque esos modelos aprenden la forma del espectrograma.

Sin esa captura, el informe dice que el modelo está entrenado para el canal cubano simulado, y que el uso en un sitio concreto queda pendiente. Recalibrar tampoco garantiza detectar a INR de 0 dB o menos. Eso se vuelve a medir cuando la prueba sea posible.

---

## 12. Límites que el informe debe declarar

- No encontré un dataset, entre 800 MHz y 3,5 GHz, que cumpliera las normativas cubanas y sirviera a la vez para este experimento. Tampoco hay un dataset cubano abierto de 2,4 GHz. Las mediciones de Wi-Fi anunciadas por LACETEL en 2023 no están publicadas.
- Esta prueba valida el marco en un canal Wi-Fi cubano simulado, con tráfico. No demuestra todavía el uso en una red táctica cognitiva ni en una antena instalada en Cuba.
- El piso del generador es el de un receptor declarado, estimado en los huecos del tráfico normal. No es −101 dBm y no está calibrado contra una medición cubana de 2,4 GHz.
- Las cifras cubanas publicadas que encontré, −95 dBm y −110 dBm, pertenecen a una campaña de 170 MHz a 1 GHz. El primer número es un umbral de ocupación y el segundo es el piso de ese instrumento.
- WIRID ve unos 15 MHz, no el canal cubano de 20 MHz, y no incluye los canales 12 y 13. El modelo entrenado con el banco generado no lee las ventanas de WIRID.
- No encontré una medición cubana publicada de ocupación, de potencia recibida ni de mezcla de tráficos en 2,4 GHz. La ocupación del 20–60 %, el 20 % de silencio, el 10 % de tráfico autorizado y el rango de 15 a 25 dB del Wi-Fi son decisiones de este informe. El 15 dB sale del mínimo de ocupación de la UIT-R SM.2256; el 25 dB centra el rango en 20 dB. Ese rango no es una medición del Wi-Fi cubano.
- La figura de ruido de 3 dB es la del chip AD9363. No es la de una antena instalada en Cuba, y una placa completa puede tener más ruido.
- El espectrograma no promedia tramas en el tiempo. Esa elección evita diluir el pulso. Su ventaja frente al promedio todavía no está medida en este proyecto.
- El banco que está en disco es el `1.1`. La receta cerrada es la `1.2` de la sección 10.8. Las cifras de exploración, las figuras y los ejemplos del detector de energía que salen del banco `1.1` se vuelven a medir cuando se regenere.
- Detectar a INR de 0 dB o menos es lo que el experimento mide. No es un resultado garantizado.
- El Wi-Fi del banco generado sale de `gr-ieee802-11`, en simulación. No es una captura de un canal cubano. El generador no incluye un multitrayecto medido en Cuba.
- No encontré una herramienta que entregue ya este banco cubano, con la mezcla de tráfico, el barrido de INR y las particiones de este informe.
- Si el Wi-Fi se genera con el respaldo en Python, el informe lo declara. Ese respaldo es menos fiel que `gr-ieee802-11`.
- Esta etapa no corre una captura SDR por aire. El resultado principal sale de la simulación. Sin esa captura no se afirma detección en una antena en Cuba. El camino de datos y la regla de esa captura quedan en la sección 14.

---

## 13. Exploración del banco generado

Esta sección no repite la receta. Mira el banco `1.1` que ya está en disco. La receta cerrada es la `1.2` de la sección 10.8. Cuando se regenere el banco, esta exploración se vuelve a hacer sobre los archivos nuevos. La muestra principal es la semilla 0, porque esa semilla queda solo para hiperparámetros y no entra al resultado del informe. Los conteos, la mezcla y el piso se leyeron también en las semillas 1 a 10, con los manifiestos y con los metadatos, que caben en memoria. No se regeneró ninguna semilla.

Los archivos usados son estos:

- manifiestos `manifests/seed_00.json` a `manifests/seed_10.json`;
- en cada semilla, `*_meta.npz`, `floor.npy` y, para la semilla 0, `*_spec.npy`;
- de la semilla 0, el I/Q solo de unas pocas ventanas: `train_iq.npy` ventanas 0 y 7, `test_attack_iq.npy` ventanas 2461 y 2591, y una muestra de 15 ventanas por partición para buscar saturación;
- el resumen numérico quedó en `docs/figuras/exploracion_banco.json`, escrito por `scripts/explorar_banco.py`.

El banco pesado sigue en `data/banks/`. Esa carpeta no se sube.

### 13.1 Cuántas ventanas hay y cómo se parten

Cada semilla tiene 14 300 ventanas. Las 11 semillas suman 157 300. El corte es el de la sección 5: primero entrenamiento, después validación, después prueba. No hay solape entre ventanas. Cada ventana dura 3,2768 ms y tiene 65 536 muestras, como cierra la sección 3.

| Partición | Ventanas por semilla | En las 11 semillas | Contenido comprobado en los metadatos |
| :--- | ---: | ---: | :--- |
| train | 6 000 | 66 000 | solo normal, `is_attack = 0` |
| val | 2 000 | 22 000 | solo normal |
| test_normal | 3 060 | 33 660 | solo normal |
| dev_ataques | 300 | 3 300 | tono y banda ancha, INR −10, −5 y 0 dB |
| test_attack | 2 940 | 32 340 | 6 familias × 7 INR × 70 |

Esos tamaños coinciden con la receta y con los manifiestos. En la semilla 0, `train_meta.npz` tiene 6 000 filas, `val_meta.npz` 2 000, `test_normal_meta.npz` 3 060, `dev_ataques_meta.npz` 300 y `test_attack_meta.npz` 2 940. La versión guardada en cada ventana es `1.1`.

La prueba de cada semilla junta 3 060 ventanas normales y 2 940 con ataque. Hay un 4,1 % más de ventanas normales que de ataque: \(3060 / 2940 = 1{,}041\). El desbalance fuerte no está entre normal y ataque. Está dentro de lo normal, porque el Wi-Fi es el tráfico principal, y entre el entrenamiento, que no tiene ataques, y la prueba, que sí los tiene.

### 13.2 Cómo se ve el espectro normal

La ocupación de esta exploración no es la ocupación de muestras de la receta. Aquí una columna del espectrograma cuenta como ocupada si la mediana de las 40 franjas centrales, de la 12 a la 51, supera 6 dB sobre el piso estimado. El umbral de 6 dB queda por encima del ruido y por debajo del Wi-Fi, que en el banco `1.1` está a 20 dB. En la receta `1.2` el Wi-Fi más flojo queda a 15 dB, todavía por encima de 6 dB. Es una decisión de esta exploración. El informe UIT-R SM.1880 pide un umbral por encima del ruido para medir ocupación; no fija estos 6 dB.

En el entrenamiento de la semilla 0, `train_spec.npy` y `train_meta.npz`:

| Tipo | Ventanas | Media del espectrograma | Ocupación temporal, mediana | Percentil 10 | Percentil 90 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Silencio | 1 199 | 2,69 dB | 0 % | 0 % | 0 % |
| Wi-Fi | 4 187 | 12,05 dB | 53,1 % | 34,4 % | 73,4 % |
| Wi-Fi y corto alcance | 614 | 12,42 dB | 54,7 % | 35,9 % | 73,4 % |

La receta sortea la ocupación de muestras del Wi-Fi entre el 20 % y el 60 %. La ocupación medida aquí es de columnas del espectrograma. Cada columna se queda con el máximo de 4 tramas de 12,8 µs, así que una ráfaga corta puede marcar toda la columna. Por eso el percentil 90 llega a 73,4 %, por encima del 60 % de la receta. Las dos cifras miden cosas distintas. En el banco `1.1` la ocupación de muestras también podía pasar del 60 %, porque el generador añadía la última ráfaga aunque se pasara. Esa cuenta se cierra en la receta `1.2`, sección 4.2.

El piso estimado de la semilla 0 está en `floor.npy`. En las franjas centrales, de la 8 a la 55, la mediana es 367,0 en la escala lineal del generador, unos 25,65 dB. En los bordes el piso baja, porque el filtro del receptor cae 3 dB. Después de restar ese piso, el espectrograma de silencio no queda en 0 dB. En 200 ventanas de silencio del entrenamiento de la semilla 0, la mediana es 2,69 dB. El espectrograma toma el máximo de 4 tramas, y el piso del banco `1.1` se estimó sobre tramas de 12,8 µs, sin ese máximo. El 2,69 dB describe cómo se ve el silencio en ese banco. La receta `1.2` estima el piso en la misma rejilla del espectrograma, sección 7.3.

La PSD de la figura 1 sale de dos ventanas de `train_iq.npy` de la semilla 0: la ventana 0, de Wi-Fi, y la ventana 7, de silencio. En la ventana de silencio, la mediana de la PSD es 20,38 dB en la escala del generador, y 20,43 dB en el centro del canal. En la ventana de Wi-Fi, la mediana es 38,38 dB y el pico 40,37 dB. Se ve el peine OFDM, el hueco del centro del canal y la caída en los bordes. Esa PSD no está en dBm.

![PSD normal de la semilla 0, ventanas 0 y 7 del entrenamiento](figuras/psd_normal_seed00.png)

**Figura 1.** PSD normal de la semilla 0. Silencio: `data/banks/seed_00/train_iq.npy`, ventana 7. Wi-Fi: la misma partición, ventana 0. El eje vertical es la potencia media de la STFT de 256, en la escala lineal del generador.

![Espectrograma normal de la semilla 0, entrenamiento, ventana 0](figuras/espectrograma_normal_seed00.png)

**Figura 2.** Espectrograma normal de la semilla 0, `train_spec.npy`, ventana 0, tipo Wi-Fi. Hay ráfagas de unos 20 a 25 dB sobre el piso, huecos entre ráfagas y bordes más bajos. La ocupación temporal de esa ventana, con el criterio de arriba, es 67,2 %. El máximo del espectrograma es 26,55 dB.

Entre semillas, el piso lineal sí cambia. En las 11 semillas, la mediana de las franjas centrales de `floor.npy` va de 285,3, en la semilla 3, a 425,7, en la semilla 10. El desplazamiento de ruido de captura, leído en los manifiestos, va de −0,83 dB a +0,91 dB. Eso cabe en el ±1 dB de la receta. Después de restar el piso, el espectrograma se parece entre semillas: en el entrenamiento, la mediana del silencio va de 2,67 dB a 2,73 dB, y la media de todo el entrenamiento va de 10,15 dB a 10,27 dB. La ocupación de celdas de las ventanas Wi-Fi va de 52,9 % a 53,7 %. El espectro normal no deriva de una semilla a otra una vez restado el piso.

Dentro de una misma semilla tampoco aparece una deriva grande. En la semilla 0, la media del espectrograma de las primeras 200 ventanas de entrenamiento es 10,83 dB, y la de las últimas 200 es 10,31 dB. En las demás semillas esa diferencia queda por debajo de 0,9 dB.

### 13.3 Qué ataques hay y cuáles quedan como no vistos

Los metadatos de `test_attack_meta.npz` de la semilla 0 tienen 490 ventanas de cada familia: tono, banda ancha, barrido, banda parcial, pulso y señal débil. Cada combinación de familia e INR tiene 70 ventanas. Los siete niveles son −10, −5, 0, +5, +10, +15 y +20 dB. `dev_ataques_meta.npz` tiene 150 ventanas de tono y 150 de banda ancha, 50 por cada INR de −10, −5 y 0 dB. La misma tabla se cumple en las semillas 1 a 10.

El tono y la banda ancha son ataques de desarrollo. El barrido, la banda parcial, el pulso y la señal débil se reservan como no vistos, como cierra `docs/kendry.md`, sección 3. En la prueba de cada semilla hay 980 ventanas de tipos de desarrollo y 1 960 de tipos no vistos. Ningún ataque aparece en train ni en val: en esas particiones `attack_type` es `none` y `is_attack` es 0. Los ataques de desarrollo no entran a esas particiones: solo están en `dev_ataques`, y ahí no entrenan al modelo.

La etiqueta de INR que usa el experimento es `inr_db`, el valor nominal con el que se inyectó el ataque. En la semilla 0 del banco `1.1`, `inr_db_estimado` no coincide con ese valor. En `test_attack`, el error absoluto medio es 43,44 dB, y el estimado queda siempre por debajo. El mismo desplazamiento aparece en las seis familias. El barrido de 30 dB del nominal se conserva: el estimado va de unos −53,9 dB a unos −23,0 dB. La causa está en la cuenta de `estimated_inr`: el piso de la STFT no está en la misma escala que la \(N_0\) del dominio temporal. El informe usa `inr_db`. El campo estimado no se usa para etiquetar ni para el umbral. La receta `1.2` estima \(N_0\) en el dominio temporal de los huecos, sección 6.1. El banco no se regeneró todavía.

![Espectrograma con ataque débil, semilla 0, prueba, ventana 2591](figuras/espectrograma_ataque_debil_seed00.png)

**Figura 3.** Ataque débil sobre silencio. Semilla 0, `test_attack_spec.npy`, ventana 2591, familia `weak`, INR nominal 0 dB. Se ve una banda un poco más clara cerca de +2 MHz. El máximo del espectrograma es 10,37 dB. En la misma semilla, la ventana 2461 de `test_attack`, también `weak` sobre silencio, pero a −10 dB, no se distingue a simple vista del ruido: su máximo es 8,07 dB, parecido al de una ventana de silencio. Encima de Wi-Fi, la ventana 2450, `weak` a −10 dB, queda tapada por las ráfagas. Eso describe cómo se ve el banco. No es un resultado de detección.

### 13.4 Huecos, saturaciones y tramos sin señal

En la semilla 0 no hay NaN ni infinitos en los espectrogramas de las cinco particiones. El mínimo del entrenamiento es −7,33 dB y el máximo 33,81 dB. En `test_attack` el máximo sube a 35,81 dB.

El silencio es el tramo sin señal de este banco. En el entrenamiento de la semilla 0 hay 1 199 ventanas de silencio, el 19,98 %. En las 11 semillas de entrenamiento hay 13 075, el 19,81 %. Dentro de una ventana de Wi-Fi también hay huecos entre ráfagas: en la figura 2 se ven pausas cerca de 1,1 ms, 1,55 ms y después de 2,4 ms.

No apareció una ventana de solo ceros ni una muestra no finita en la revisión de espectrogramas de la semilla 0. El I/Q se miró en 15 ventanas por partición de esa semilla, con los índices guardados en `docs/figuras/exploracion_banco.json`. En esa muestra no hay ventanas vacías ni valores no finitos. El máximo de \(\lvert I+jQ\rvert\) llega a 35,6 en train, 40,2 en val, 36,2 en test_normal, 38,0 en dev_ataques y 45,6 en test_attack. El generador guarda `complex64` y no recorta a un fondo de escala de conversor. Esta exploración no encontró saturación de ADC, porque el banco no simula ese recorte.

La mezcla no sale exactamente 20 / 70 / 10 en cada semilla, porque cada ventana se sortea. En el entrenamiento de la semilla 0 hay 1 199 de silencio, 4 187 de Wi-Fi y 614 de Wi-Fi con corto alcance. En las 11 semillas juntas, el entrenamiento queda en 19,81 % de silencio, 70,34 % de Wi-Fi y 9,85 % de Wi-Fi con corto alcance. El silencio del entrenamiento va de 1 159 ventanas, en la semilla 7, a 1 254, en la semilla 10.

### 13.5 Qué queda dicho para el resto del informe

El banco `1.1` existe, está partido y se puede leer sin regenerarlo. Las tres figuras de esta sección salen de la semilla 0 de ese banco, con las ventanas dichas arriba. Cuando exista el banco `1.2`, esas figuras y estas cifras se vuelven a medir. El detector de energía y los demás modelos todavía no se han corrido. Esta sección no adelanta detección, umbral ni ganador.

---

## 14. Primera mitad operativa de MARSS

Este bloque cierra el camino de los datos hasta la red de MARSS, la supresión de ruido y fondo, y la doble validación en simulación y, cuando haya radio, por aire. El núcleo algorítmico, CNN, Soft-HGR, PCA e Isolation Forest, lo cierra `docs/samy.md`. La entrada de imagen la cierra `docs/daniela.md`. El protocolo lo cierra `docs/fabian.md`. Aquí no se inventa otra tasa de muestreo, otra ventana ni otro tamaño de imagen solo para MARSS.

La tesis y el artículo validan MARSS en dos bancos. Primero, una simulación en GNU Radio: canal de 2,4 GHz y 20 MHz, entrenamiento con canal vacío (Garlick, 2024, secciones 4.2 y 4.3; Garlick et al., 2025, Dataset Generation). Después, una captura SDR por aire con USRP (Garlick, 2024, sección 5.5; Garlick et al., 2025, Experimental Performance Evaluation). Este informe conserva esa idea: el mismo camino de datos, primero en simulación y después por aire, con entrenamiento y umbral solo normales. El \(H_0\) de canal vacío no se copia: aquí lo normal incluye Wi-Fi, como cierra la sección 4.

### 14.1 Cómo llegan los datos al modelo

MARSS lee la misma ventana y el mismo espectrograma que el CAE y el VAE.

1. La simulación, o una captura futura, entrega I/Q a 20 millones de muestras por segundo, canal 6, 20 MHz (sección 3).
2. Se corta en ventanas de 65 536 muestras, 3,2768 ms, sin solape (sección 3).
3. El generador arma el espectrograma \(64 \times 64\): STFT de 256, Hann, sin solape, suma de 4 franjas, máximo de 4 tiempos, dB menos el piso de Train \(H_0\) de esa semilla (secciones 7.3 y 8). El archivo queda en `*_spec.npy`.
4. El pipeline de Daniela lee ese archivo. No recalcula la STFT (`docs/daniela.md`, sección 2).
5. MARSS recibe el tensor \(1 \times 64 \times 64\), con el z-score de Train \(H_0\) (`docs/daniela.md`, sección 2.4; `docs/samy.md`, sección 4).

GNU Radio, con `gr-ieee802-11`, entrega la trama Wi-Fi. Python arma la mezcla, el ruido, el INR, las particiones y el espectrograma (sección 10). El espectrograma se guarda como arreglo numérico. En el artículo, generar la imagen y guardarla en disco llevó el ciclo de una predicción a unos 181 ms, frente a menos de 1 ms del modelo sin esa imagen (Garlick et al., 2025, Analysis of Time Complexity). Aquí ese paso ya está hecho al generar el banco.

**Simplificación de este informe.** La tesis pasa de I/Q a STFT y guarda un PNG RGB de \(400 \times 400\), dividido entre 255 (Garlick, 2024, sección 4.3). El artículo usa PNG RGB de \(256 \times 256\) (Garlick et al., 2025, Dataset Generation). La prueba por aire del artículo arma un espectrograma de \(1024 \times 102\) a partir de 208 896 muestras I/Q (Garlick et al., 2025, Experimental Performance Evaluation). La tesis, en esa misma prueba, usa 104 448 muestras y el mismo tamaño \(1024 \times 102\) (Garlick, 2024, sección 5.5). Aquí la entrada es un canal en dB, \(64 \times 64\), receta de las secciones 7.3 y 8. El dB conserva la magnitud. El color de un mapa reparte esa magnitud en tres canales. El tamaño \(64 \times 64\) es el del pipeline común: si MARSS viera otra imagen, la comparación con el CAE y el VAE mezclaría el método con la representación.

### 14.2 Supresión previa de ruido y fondo

Hay tres capas. Las dos primeras son preprocesamiento de este informe. La tercera la aprende la red.

| Capa | Qué se hace | Qué se estima | Dónde se aplica |
| :--- | :--- | :--- | :--- |
| Restar el piso | El espectrograma queda en dB sobre el piso de cada franja | Solo Train \(H_0\), sección 7.3 | Igual en validación, `dev_ataques` y prueba |
| Z-score de Train \(H_0\) | Cada celda se centra y se escala con \(\mu_0\) y \(\sigma_0\) de Train \(H_0\) | Solo Train \(H_0\), `docs/daniela.md`, sección 2.3 | Igual en validación, `dev_ataques` y prueba |
| Soft-HGR | La CNN se queda con lo común del par de espectrogramas normales | Lo aprende la red, solo con Train \(H_0\) | La cierra `docs/samy.md` |

La tesis y el artículo atribuyen la «supresión de ruido y de fondo» a Soft-HGR: la red se queda con lo común del par y deja fuera el ruido irrelevante (Garlick, 2024, p. 10; Garlick et al., 2025). Eso no es un filtro de píxel. El umbral de píxel aparece en los niveles de potencia, y esos niveles quedan fuera de esta réplica (`docs/samy.md`, sección 11).

No se normaliza cada ventana por su cuenta. Una normalización por ventana borra un cambio de potencia que el detector tiene que ver (`docs/daniela.md`, sección 2.3). Diego deja escrito que el pipeline común no tiene otra supresión: restar el piso y aplicar el z-score ya es ese pipeline (`docs/diego.md`, sección 4.1). El CAE, el VAE y MARSS ven la misma imagen.

La aumentación de \(\pm 1\) dB es de Samy. Ocurre solo al entrenar la CNN, para imitar la variación de brillo de la tesis y del artículo (`docs/samy.md`, sección 4). No entra al pipeline común ni a la validación ni a la prueba.

**Criterio.** Si MARSS tuviera su propia limpieza, la diferencia con el CAE y el VAE mezclaría el método con el preprocesamiento. Por eso la supresión previa es la del pipeline común, y lo que la tesis atribuye a la pérdida queda en el núcleo de Samy.

### 14.3 Doble validación: simulación y captura por aire

**Simulación, banco principal.** El camino de la sección 14.1 se comprueba en el banco cubano generado. GNU Radio entrega el Wi-Fi. Python arma el resto. Ahí se mide el barrido de INR de −10 a +20 dB, las seis familias del catálogo y los seis modelos, con el protocolo de `docs/fabian.md`. El entrenamiento usa solo ventanas normales. El umbral sale de la validación normal. Ese es el resultado del informe.

**Captura por aire, cuando haya radio.** Se recorre el mismo camino: I/Q a 20 millones de muestras por segundo, misma ventana, mismo espectrograma \(64 \times 64\), mismo piso estimado con tráfico normal, mismo umbral de validación normal. El entrenamiento sigue siendo solo normal. Una captura por aire no sustituye el barrido de INR del banco generado si no da para ese barrido. El artículo, en su prueba por aire, recorre ganancias de interferencia y también encuentra interferencia ambiente (Garlick et al., 2025, Experimental Performance Evaluation). Aquí esa captura, si se hace, informa si el mismo camino aguanta una radio real. No reemplaza las 42 combinaciones de familia e INR de la sección 5.

La tesis y el artículo, en la prueba por aire, vuelven a fijar el umbral mirando el resultado (Garlick, 2024, sección 5.5; Garlick et al., 2025). Este informe no copia esa regla: el umbral sigue saliendo de la validación normal (`docs/fabian.md`, paso 4).

**Si la captura por aire no se corre.** El informe declara que el resultado sale del simulador. No se afirma detección en una antena en Cuba, ni en una red táctica. La sección 11 deja el camino para una lectura cubana futura: misma tasa, mismo ancho, piso y umbral recalibrados con tráfico normal de ese sitio. WIRID sigue siendo prueba de realismo, con reentrenamiento propio (sección 9): es Wi-Fi real de Bogotá, a 15 millones de muestras por segundo. No es la captura cubana de 20 MHz, y no sustituye la prueba por aire de este canal.

**Criterio.** Copiar el montaje USRP del artículo pediría radio, otros canales y un espectrograma de \(1024 \times 102\), distinto del \(64 \times 64\) de este informe. Lo que se conserva es la doble comprobación del mismo camino de datos. Mientras no haya radio, se declara el límite y se mide en la simulación, que es el único banco que hoy permite el barrido de INR.

### 14.4 Qué queda cerrado aquí y qué no

| Pieza | Dónde queda |
| :--- | :--- |
| Camino I/Q \(\rightarrow\) ventana \(\rightarrow\) espectrograma \(64 \times 64\) | Esta sección; secciones 3, 7.3 y 8; `docs/daniela.md`, sección 2 |
| Restar el piso y z-score de Train \(H_0\) | Esta sección; `docs/daniela.md`, sección 2.3 |
| Soft-HGR, CNN, PCA, Isolation Forest | `docs/samy.md` |
| Umbral, semillas, barrido de INR | `docs/fabian.md` |
| Captura por aire de esta etapa | No se corre. El límite queda en la sección 12 |
| Lectura cubana futura | Sección 11 |
| WIRID | Sección 9, prueba de realismo |

---

## 15. Modelo 1. Detector de energía con umbral adaptativo

Este es el modelo 1 de la comparación. No es una red ni un bosque. Mide la potencia de la ventana y la compara con un umbral. Entra para saber si los otros cinco modelos, que sí aprenden la forma de lo normal, detectan algo que un umbral de potencia no ve. Todavía no hay una corrida de este detector. Lo que sigue es la ficha: qué entra, qué calcula y cómo se va a medir. Ninguna cifra de detección de esta sección es un resultado.

### 15.1 Por qué sirve y qué se espera que permita

**Por qué sirve.** La vigilancia espectral ya decidía con un umbral de energía: si la ventana trae más potencia que el fondo, se declara ocupada o anómala. Urkowitz (1967) formuló ese detector para una señal desconocida en ruido: se suma la energía de la ventana y se compara con un umbral. En este problema el espectro es normal casi todo el tiempo, la decisión es por ventana y el ataque futuro no viene etiquetado. El detector de energía cubre ese caso sin catálogo de ataques. Los otros modelos de la lista miran la forma del espectro, un subespacio o una reconstrucción. Este mira solo la potencia. Por eso es el piso de la comparación.

**Qué se espera que permita.** Se espera que marque “anomalía” cuando la interferencia sube la potencia de la ventana o de una subbanda, y que deje a la vista los ataques del catálogo de la sección 5 que no se ven así. Hipótesis de este informe, no resultado: este modelo será débil con jamming de baja potencia, con el pulsado de ciclo corto y con la señal débil de aspecto ruidoso. Esas tres familias son justo las que el problema pide detectar. Tampoco se espera que nombre el tipo de ataque ni que aguante cuando el INR queda en 0 dB o por debajo. Tandra y Sahai (2008) demostraron que, si el nivel de ruido no se conoce con exactitud, el detector de energía deja de ser fiable por debajo de cierto nivel, aunque se tomen muchas muestras.

**No aprende.** Estima un piso con ventanas normales y aplica un umbral. No ajusta pesos, ni un subespacio, ni una reconstrucción. Entra en la comparación para que el resto demuestre que el aprendizaje no supervisado aporta algo frente a esa regla. El argumento completo de por qué hace falta aprendizaje no supervisado lo escribe Kendry, en `docs/kendry.md`, sección 2. Esta frase coincide con ese argumento: trabajar sin etiquetas de ataque no basta para decir que el modelo aprende.

### 15.2 Cómo funciona, en sencillo

Una portería puede decidir si alguien entra mirando solo el peso en la báscula. Si el peso se parece al de las personas que suelen pasar, deja seguir. Si de pronto la báscula marca mucho más, avisa. No mira la cara ni la ropa.

El mecanismo real es ese. De cada ventana se saca la potencia, o la potencia por subbanda. Esa potencia se compara con el piso de lo normal. Si la supera en más de lo que el umbral permite, la ventana se marca anómala. Urkowitz (1967) mostró que, en ruido gaussiano, esa suma de energía basta para decidir si hay una señal desconocida, sin conocer su forma. El umbral no se elige a ojo. Sale de las ventanas normales de validación, para dejar la misma tasa de falsas alarmas que los demás modelos.

“Adaptativo” aquí no significa que el detector aprenda el ataque. Significa que el piso se vuelve a estimar con un tramo reciente de ventanas que el propio detector declaró normales. El umbral de falsa alarma sigue saliendo de la validación. Lo que se mueve es el fondo contra el que se mide la potencia. Lehtomäki, Juntti y Saarnisaari (2005) ya trataron el umbral de un radiómetro canalizado como un umbral de tasa constante de falsas alarmas, estimado con celdas de referencia. Aquí las celdas de referencia son ventanas recientes declaradas normales, no un banco de ataques.

### 15.3 Qué hay que hacer en este proyecto

1. Leer las mismas ventanas del banco de la sección 5. El detector no recibe el espectrograma entero.
2. Con el entrenamiento normal, estimar el piso de las 64 franjas, como cierra la sección 7.3. Ese es el piso de partida.
3. Convertir cada ventana en el vector de potencia de la sección 15.4.
4. En la semilla 0, elegir los hiperparámetros de la sección 15.6 con el cribado y la confirmación de Fabián. Esos valores quedan fijos.
5. En cada semilla de evaluación, del 1 al 10, estimar el piso con su entrenamiento, puntuar su validación normal y fijar el umbral al 1 %, y también al 5 % como contraste.
6. Congelar piso, hiperparámetros y umbral. Correr la prueba una sola vez.
7. Durante validación y prueba, reestimar el piso con la regla de la sección 15.5. La etiqueta de ataque no entra en esa reestimación.

Se guarda el piso de partida, el vector de cada ventana, los hiperparámetros elegidos, los dos umbrales y la decisión por ventana. No se guarda un modelo entrenado, porque no hay pesos.

### 15.4 Entradas

La entrada no es el espectrograma de 64 × 64. Es la potencia de la ventana, o la potencia por subbanda. El plan pide esa entrada para este modelo. El espectrograma se usa solo como paso intermedio, porque ya está en dB sobre el piso y ya tiene 64 franjas.

Hay tres formas candidatas. Cuál queda titular se elige en la semilla 0:

| Forma | Tamaño | Qué contiene |
| :--- | ---: | :--- |
| Potencia total | 1 número | media lineal de las 4 096 celdas del espectrograma, pasada a dB sobre el piso |
| Cuatro subbandas | 4 números | la misma cuenta en cuatro bloques de 16 franjas, de 5 MHz cada uno |
| Total y cuatro subbandas | 5 números | las dos anteriores juntas |

Las unidades son dB sobre el piso estimado de esa semilla. 0 dB es el piso. No se usa dBm. No se estandariza con media y desviación: restar el piso ya deja la escala. El vector sale del espectrograma de la sección 8, no de una imagen aparte.

Las cuatro subbandas cubren el canal así: franjas 0–15, 16–31, 32–47 y 48–63. En frecuencia, cada bloque mide \(16 \times 312{,}5\,\text{kHz} = 5\,\text{MHz}\). Esa partición es una decisión de este informe, para que un ataque de banda parcial pueda subir una subbanda sin subir igual todo el canal.

Ejemplos sacados del banco `1.1` de la semilla 0, no de una corrida del detector. La energía total y las subbandas se calcularon sobre el espectrograma ya restado el piso. Esas cifras se vuelven a medir con el banco `1.2`:

| Ventana | Archivo | Energía total | Subbandas, dB sobre el piso |
| :--- | :--- | ---: | :--- |
| Normal, Wi-Fi | `train_spec.npy`, ventana 0 | 19,94 dB | 19,06; 20,72; 20,60; 19,09 |
| Normal, silencio | `train_spec.npy`, ventana 7 | 3,17 dB | 3,19; 3,13; 3,19; 3,18 |
| Ataque débil, INR 0 dB, silencio | `test_attack_spec.npy`, ventana 2591 | 3,63 dB | 3,31; 3,15; 4,63; 3,27 |

En la ventana de Wi-Fi la potencia está alta porque el tráfico legal también es normal. Por eso el umbral no puede ser “cualquier cosa por encima del silencio”: el Wi-Fi dispararía falsas alarmas. En la ventana 2591 la energía total apenas se mueve respecto del silencio de la ventana 7, y la tercera subbanda sube a 4,63 dB. Eso describe la entrada. No dice si el detector la marcará.

En 200 ventanas de entrenamiento de la semilla 0 del banco `1.1`, la mediana de la energía total fue 3,04 dB en silencio y 19,36 dB en Wi-Fi. Esas cifras salen de `train_spec.npy` y `train_meta.npz`. Sirven para ver la escala de la entrada de ese banco. Con el piso de la receta `1.2`, el silencio tiene que quedar cerca de 0 dB.

### 15.5 Qué hace el modelo con esas entradas

No aprende una representación. Con el entrenamiento normal fija el piso de partida. Con cada ventana nueva calcula el vector de la sección 15.4. La puntuación es el mayor de esos números: la energía total, o la subbanda más alta, según la forma elegida. Una puntuación más alta significa “más potencia sobre el piso”, y en este protocolo eso es “más anómalo”.

El umbral sale de los cuantiles de esa puntuación en la validación normal, como pide Fabián:

\[
\tau_\alpha = s_{(\lceil(1-\alpha)N\rceil)}
\]

\(N = 2000\) en la validación de cada semilla de evaluación. \(\alpha = 1\,\%\) es la tasa principal. \(\alpha = 5\,\%\) es el contraste. La ventana es anómala si \(s > \tau_\alpha\). El umbral no mira ataques.

**Cada cuántas ventanas se reestima el piso.** El piso se reestima cada \(N_{\text{upd}}\) ventanas del tramo que se está recorriendo, en el orden temporal de validación o de prueba. Los valores a comparar son 100 y 200. A 3,2768 ms por ventana, 100 ventanas son unos 0,33 s y 200 ventanas unos 0,66 s. Esos dos periodos son una decisión de este informe.

**Con qué tramo.** En cada reestimación se usan las últimas \(L\) ventanas que el detector declaró normales. Los valores a comparar son 200 y 400. Esas ventanas no se toman de la etiqueta verdadera. Se toman de la decisión del propio detector, porque en el uso real el ataque no viene marcado.

**Cómo se evita que un ataque largo contamine el piso.** Hay tres reglas, las tres decisiones de este informe:

1. Una ventana declarada anómala no entra al tramo de reestimación.
2. Dentro de una ventana declarada normal, solo entran al piso las columnas cuya mediana en las 40 franjas centrales no supera 6 dB sobre el piso vigente. Así el Wi-Fi legal, que es normal, no sube el piso de ruido. El criterio de 6 dB es el mismo de la exploración de la sección 13.2.
3. Si en las últimas \(2L\) ventanas hay menos de \(L/2\) ventanas declaradas normales, el piso se congela. Un ataque largo, o una ráfaga de alarmas, no puede reescribir el fondo. El piso se vuelve a actualizar cuando otra vez hay al menos \(L/2\) ventanas declaradas normales en ese tramo.

Si el ataque es tan débil que el detector lo declara normal, esas reglas no lo apartan. Ese es un límite del método, no un resultado medido.

El umbral \(\tau_\alpha\) no se reestima en la prueba. Lo adaptativo es el piso. Si el piso cambia, la puntuación de las ventanas siguientes cambia, y el umbral congelado se aplica a esa puntuación nueva.

### 15.6 Hiperparámetros a comparar

El presupuesto de Fabián deja como máximo 20 combinaciones. Aquí hay 12. En la semilla 0 se criban las 12 con un solo pliegue, y las 4 mejores pasan a confirmación en los 5 pliegues (`docs/fabian.md`, paso 3).

| Qué se compara | Valores | Punto de partida |
| :--- | :--- | :--- |
| Forma de la entrada | potencia total; 4 subbandas; total y 4 subbandas | total y 4 subbandas |
| Periodo de reestimación \(N_{\text{upd}}\) | 100 y 200 ventanas | 200 |
| Tramo reciente \(L\) | 200 y 400 ventanas declaradas normales | 200 |

Eso da \(3 \times 2 \times 2 = 12\) combinaciones. Se eligen en la semilla 0, con el cribado y la confirmación de Fabián y con `dev_ataques`. El criterio es el de ese protocolo: primero se descartan las configuraciones cuya falsa alarma media supera el 2 %, después se elige la de mayor detección media en los ataques de desarrollo, y si hay empate se deja la más simple. La más simple, en este modelo, es la de potencia total, \(N_{\text{upd}} = 200\) y \(L = 200\).

**Por qué esas tres formas de entrada.** **Decisión de este informe.** La potencia total es el detector clásico de Urkowitz (1967): un solo número. Las cuatro subbandas de 5 MHz preguntan si un ataque de banda parcial sube un trozo del canal sin subir igual todo el ancho. Juntar total y subbandas pregunta si hace falta mirar las dos cosas. No se parte el canal en más de cuatro subbandas: con 8 bloques de 2,5 MHz la entrada dejaría de ser la regla simple que este modelo tiene que ser.

**Por qué \(N_{\text{upd}} \in \{100, 200\}\).** **Decisión de este informe.** 100 ventanas son unos 0,33 s; 200 ventanas, unos 0,66 s. Un periodo más corto sigue antes un cambio de piso, y también se mueve más con el ruido. Un periodo más largo deja el piso más quieto. Esos dos valores cubren ese compromiso. 50 ventanas reestimaría demasiado a menudo. 400 ventanas, más de 1 s, llegaría tarde a un cambio de fondo.

**Por qué \(L \in \{200, 400\}\).** **Decisión de este informe.** El piso se estima con las últimas \(L\) ventanas declaradas normales. 200 ventanas son unos 0,66 s. 400 ventanas, unos 1,3 s. Un tramo más corto ve menos ruido y más variación. Un tramo más largo estabiliza la mediana. 100 ventanas dejarían pocas columnas de silencio para la mediana de cada franja. 800 ventanas mezclarían un tramo demasiado viejo.

Quedan fijos, y no se buscan:

- el piso de partida de la sección 7.3;
- las cuatro subbandas de 16 franjas;
- el umbral por cuantil al 1 % y al 5 %;
- las tres reglas contra la contaminación;
- la puntuación “mayor = más anómalo”.

La semilla 0 no aporta el resultado del informe. Las semillas 1 a 10 usan los hiperparámetros ya congelados.

### 15.7 Cómo se valida

Se aplica el protocolo de Fabián, con las particiones de la sección 5 y el uso de cada semilla de la sección 5.3.

- Entrenamiento: solo normal. Aquí se estima el piso de partida. Fabián pide además un submuestreo del 90 % del entrenamiento, igual para todos los modelos. El detector usa ese mismo submuestreo.
- Semilla 0: cribado de un pliegue sobre las 12 combinaciones, confirmación de las 4 mejores en 5 bloques, umbral provisional al 1 %, y `dev_ataques` con tono y banda ancha a −10, −5 y 0 dB. El barrido de este banco es de INR, no de SNR de todo el canal, como cierra la sección 6.
- Semillas 1 a 10: piso con el entrenamiento, umbral con las 2 000 ventanas de validación normal, prueba una sola vez sobre 3 060 normales y 2 940 con ataque.
- Los ataques no vistos, barrido, banda parcial, pulso y señal débil, no entran a la elección de hiperparámetros.
- En la prueba se informa la detección por familia y por INR, y la falsa alarma obtenida. Esas cifras todavía no existen.

Si se hiciera una sola corrida, el umbral y la detección podrían salir bien o mal por el ruido y por las ráfagas de esa semilla. El detector de energía no tiene pesos al azar, pero el banco sí cambia con la semilla. Por eso se repite en las semillas 1 a 10 y se informa media, desviación e intervalo, como pide Fabián. El resultado de una semilla no se publica solo.

### 15.8 Costo

Todavía no hay latencia medida. Lo que se espera, y hay que medir en la misma máquina que los demás modelos, es esto:

- Ajuste: estimar un piso de 64 medianas y, después, un cuantil sobre 2 000 puntuaciones. Cabe en segundos, en CPU.
- Memoria: el piso, el vector de 1 a 5 números y el tramo reciente de a lo sumo 400 ventanas. No hay red ni bosque.
- Latencia: sumar 4 096 celdas y comparar con un umbral. Debería quedar muy por debajo de los 3,2768 ms de la ventana. Esa frase es una expectativa. La cifra sale cuando se mida, con lote de 1, como pide Fabián.
- No hace falta GPU ni Kaggle. Fabián ya deja este modelo en cualquier laptop.

La reestimación cada 100 o 200 ventanas no cambia el costo de decidir una ventana. Cambia el costo de actualizar el piso, y esa actualización es una mediana sobre un tramo corto.

### 15.9 Cómo responde al problema original

El detector decide normal o anomalía sin haber visto el ataque. El umbral se fija con tráfico normal. Eso responde a la detección sin etiquetas de ataque. No responde igual al INR bajo: la hipótesis de la sección 15.1 es que, cuando la interferencia queda al nivel del ruido, o dura poco, o se parece al fondo, la potencia de la ventana casi no cambia. La exploración de la sección 13.3 ya mostró que, en la semilla 0, la ventana 2461, ataque débil a −10 dB sobre silencio, no se distingue a simple vista del ruido. Eso describe el banco. No es la \(P_d\) del detector.

Sobre el tiempo, se espera que la decisión quepa en la ventana, porque la cuenta es una suma. Esa latencia se mide; no se da por medida.

**Fortaleza.** Es la regla más simple y la más rápida de la lista, y deja un piso contra el cual se mide si aprender la forma de lo normal aporta algo.

**Límite.** Solo ve potencia. Un ataque que cambia la forma del espectro y casi no cambia la energía de la ventana, o de su subbanda, queda fuera de lo que este modelo puede mirar.

### 15.10 Referencias de lo definido y de lo obtenido

| Qué se afirma | Origen |
| :--- | :--- |
| El detector suma la energía de la ventana y la compara con un umbral | Urkowitz, 1967. Ya estaba en `state_of_art.md`. |
| Si el ruido no se conoce con exactitud, el detector de energía deja de ser fiable bajo cierto nivel | Tandra y Sahai, 2008. Secciones 6 y 15.1. |
| El umbral de un radiómetro canalizado puede fijarse para una tasa constante de falsas alarmas | Lehtomäki, Juntti y Saarnisaari, 2005. |
| El piso se estima en los huecos del tráfico normal | Sección 7.3; informe UIT-R SM.2256. |
| La entrada es potencia de la ventana o por subbanda, no el espectrograma entero | `plan.md`, modelo 1. Decisión de este informe: las cuatro subbandas de 5 MHz. |
| El umbral sale de la validación normal al 1 % y al 5 % | `docs/fabian.md`, paso 3. Sección 5 de este archivo. |
| Semilla 0 para hiperparámetros; semillas 1 a 10 para el resultado; prueba una sola vez | `docs/fabian.md` y sección 5.3. |
| Periodo de 100 o 200 ventanas, tramo de 200 o 400, y las tres reglas contra la contaminación | Decisión de este informe. |
| Ejemplos de energía total y subbandas | Semilla 0, `train_spec.npy` ventanas 0 y 7, `test_attack_spec.npy` ventana 2591. Sección 13. |
| Debilidad esperada ante jamming de baja potencia, pulso corto y señal de aspecto ruidoso | Hipótesis de este informe, pedida por `plan.md`. No es un resultado. |
| Cifras de detección, umbral numérico, latencia medida | Todavía no existen. No se escriben. |

### 15.11 Desarrollo del modelo

1. **Urkowitz, H. (1967).** *Energy detection of unknown deterministic signals.* Proceedings of the IEEE, 55(4), 523–531. https://doi.org/10.1109/PROC.1967.5573
2. **Tandra, R., & Sahai, A. (2008).** *SNR walls for signal detection.* IEEE Journal of Selected Topics in Signal Processing, 2(1), 4–17. https://doi.org/10.1109/JSTSP.2007.914879
3. **Lehtomäki, J. J., Juntti, M., & Saarnisaari, H. (2005).** *CFAR strategies for channelized radiometer.* IEEE Signal Processing Letters, 12(1), 13–16. https://doi.org/10.1109/LSP.2004.839701
4. **Lim, C. H. (2012).** *Adaptive energy detection for spectrum sensing in unknown white Gaussian noise.* IET Communications, 6(13), 1884–1889. https://doi.org/10.1049/iet-com.2010.1064
5. **Unión Internacional de Telecomunicaciones.** *Informe UIT-R SM.1880*: medición de la ocupación del espectro.

---

## 16. Referencias

A continuación se mantienen las referencias del proyecto y se agregan las que sustentan las decisiones nuevas de esta propuesta.

### 16.1 Literatura científica sobre detección de anomalías en el espectro y bajo SNR

1. **Garlick, E., Hesham, N., Hassan, Z., Ahmed, I., Chaaban, A., & Hossain, J. (2025).** *Machine Learning Aided Resilient Spectrum Surveillance for Cognitive Tactical Wireless Networks: Design and Proof-of-Concept.* IEEE Transactions on Machine Learning in Communications and Networking, Vol. 3, pp. 814–834. DOI: https://doi.org/10.1109/tmlcn.2025.3585849
2. **Garlick, E. (2024).** *An Unsupervised Machine Learning Approach to Real-Time Spectrum Sensing.* Tesis de Maestría en Ciencias Aplicadas, The University of British Columbia (UBC). Acceso abierto: https://open.library.ubc.ca/cIRcle/collections/24/items/1.0447512
3. **Gusain, K., Hassan, Z., Couto, D. J., Abdel-Malek, M. A., Shah, V. K., Zheng, L., & Reed, J. H. (2024).** *Automated and Blind Detection of Low Probability of Intercept RF Anomaly Signals (WANDA).* Proceedings of ACM MobiCom '24, Washington D.C., USA. DOI: https://doi.org/10.1145/3636534.3698243 | Acceso abierto: https://hdl.handle.net/1721.1/158078
4. **Xu, J., Tian, Y., Yuan, S., & Liu, N. (2021).** *Noise Attention based Spectrum Anomaly Detection Method for Unauthorized Bands.* arXiv preprint arXiv:2104.08517. Acceso abierto: https://arxiv.org/abs/2104.08517
5. **Rajendran, S., Meert, W., Lenders, V., & Pollin, S. (2018 / 2019).** *SAIFE: Unsupervised Wireless Spectrum Anomaly Detection with Interpretable Features.* IEEE DySPAN 2018 / IEEE Transactions on Cognitive Communications and Networking, 5(3), 637–647. Acceso abierto: https://arxiv.org/abs/1807.08316
6. **Rajendran, S., Calvo-Palomino, R., Fuchs, M., Van den Bergh, B., Cordobés, H., Giustiniano, D., Pollin, S., & Lenders, V. (2018).** *Electrosense: Open and Big Spectrum Data.* IEEE Communications Magazine, 56(1), 210–217. arXiv:1703.09989.
7. **Rajendran, S., Lenders, V., Meert, W., & Pollin, S. (2019).** *Crowdsourced wireless spectrum anomaly detection.* KU Leuven / armasuisse (arXiv preprint).
8. **O'Shea, T. J., Clancy, T. C., & McGwier, R. W. (2016).** *Recurrent Neural Radio Anomaly Detection.* Virginia Tech, arXiv preprint arXiv:1611.00301.
9. **Tandra, R., & Sahai, A. (2008).** *SNR Walls for Signal Detection.* IEEE Journal of Selected Topics in Signal Processing, Vol. 2, No. 1, pp. 4–17.
10. **Tandra, R., & Sahai, A. (2008).** *Noise calibration, delay coherence and SNR walls for signal detection.* IEEE International Symposium on New Frontiers in Dynamic Spectrum Access Networks (DySPAN 2008).
11. **Krause, A., Khursheed, M. D., Schulz, P., Burmeister, F., & Fettweis, G. (2024).** *Digital Twin of the Radio Environment: A Novel Approach for Anomaly Detection in Wireless Networks.* TU Dresden (arXiv). *(Incluye fundamentación basada en Atapattu, S., Tellambura, C., & Jiang, H., 2014, Energy Detection for Spectrum Sensing in Cognitive Radio, Springer).*
12. **Katzef, M., Cullen, A. C., Alpcan, T., Leckie, C., & Kopacz, J. (2022).** *Failure-tolerant Distributed Learning for Anomaly Detection in Wireless Networks (Tol-FL / Comms-ML).* The University of Melbourne (arXiv) y generador Comms-ML: https://github.com/mkatzef/comms-ml
13. **Liu, Z., Xu, C., Sie, E., Singh, G., & Vasisht, D. (2023).** *Exploring Practical Vulnerabilities of Machine Learning-based Wireless Systems (RAFA).* 20th USENIX Symposium on Networked Systems Design and Implementation (NSDI '23), pp. 1801–1817. Acceso abierto: https://www.usenix.org/conference/nsdi23/presentation/liu-zikun
14. **Lindenschmitt, D., Schösser, A., Aghai, A., Schulz, P., Fettweis, G., & Schotten, H. D. (2026).** *Self-Healing 6G Networks-in-Network for Resilient Wireless Communication.* RPTU Kaiserslautern-Landau & TU Dresden (Preprint arXiv).

### 16.2 Fundamentos de Machine Learning, clasificación de patrones y material docente

15. **Duda, R. O., Hart, P. E., & Stork, D. G. (2001).** *Pattern Classification* (2.ª edición). Wiley-Interscience.
16. **Murphy, K. P. (2012).** *Machine Learning: A Probabilistic Perspective.* MIT Press.
17. **Russell, S., & Norvig, P. (2020).** *Artificial Intelligence: A Modern Approach* (4.ª edición). Pearson.
18. **Material Docente del Curso de Machine Learning (Conferencias 4–13).** *Fundamentos de clasificación, árboles ID3 y Naive Bayes, Regresión Logística, Redes Neuronales, Máquinas de Vectores de Soporte (SVM), Conceptos Avanzados, Clustering, Métodos Aglomerativos y DBSCAN, PCA y Mapas Autoorganizados (SOM), y Aprendizaje por Reforzamiento.*

### 16.3 Fundamentos de SDR, DSP, muestreo I/Q, PSD y espectrogramas

19. **Lichtman, M. (2026).** *PySDR: A Guide to SDR and DSP using Python* (Capítulos: *Frequency Domain*, *IQ Sampling* e *IQ Files and SigMF*). Acceso abierto: https://pysdr.org/
20. **Tektronix.** *What's Your IQ – About Quadrature Signals.* Acceso abierto: https://www.tek.com/en/blog/quadrature-iq-signals-explained
21. **Ettus Research.** *GNU Radio Tutorials (Labs 1–5).* Acceso abierto: https://files.ettus.com/tutorials/labs/Lab_1-5.pdf

### 16.4 Investigaciones y trabajos académicos en Cuba

22. **Mena Valdés, A. I., Morejón Betancourt, D., Cabrera Álvarez, R. R., & Hernández Sánchez, Y. (2020).** *Monitorización de la señal de televisión digital mediante el escaneo de canales utilizando la caja decodificadora SDP160.* Revista de Ingeniería Electrónica, Automática y Comunicaciones (RIELAC), Vol. 41(2), pp. 30–38. Acceso abierto: https://dialnet.unirioja.es/descarga/articulo/9513877.pdf | SciELO: http://scielo.sld.cu/pdf/eac/v41n2/1815-5928-eac-41-02-30.pdf
23. **LACETEL.** *Design of an Energy Detector in Simulink and its implementation on FPGA.* Instituto de Investigación y Desarrollo de Telecomunicaciones, La Habana. Acceso: http://www.lacetel.cu/assets/web_page_files/evento/4389e-11_radio_cognitivo_detector_energia_simulink_acimutt2_art.pdf
24. **Ramírez Núñez, D. (2011).** *Infraestructura móvil de comprobación del espectro radioeléctrico para la Agencia de Control y Supervisión de Villa Clara.* Trabajo de Diploma, Universidad Central "Marta Abreu" de Las Villas (UCLV). Acceso abierto: https://dspace.uclv.edu.cu/server/api/core/bitstreams/216e8256-b28a-48ea-a7d8-3c2be15f4ac0/content

### 16.5 Marco regulatorio de la República de Cuba y redes nacionales

25. **Consejo de Ministros de la República de Cuba (2021).** *Decreto 43/2021 (GOC-2021-761-O92): Reglamento sobre el Uso del Espectro Radioeléctrico.* Gaceta Oficial No. 92 Ordinaria de 2021. Acceso: https://www.gacetaoficial.gob.cu/es/decreto-43-de-2021-de-consejo-de-ministros
26. **Unidad Presupuestada Técnica de Control del Espectro Radioeléctrico — UPTCER (2022–2025).** *Marcos Regulatorios Vigentes.* Portal oficial: https://www.uptcer.gob.cu/marcos-regulatorios
27. **Ministerio de Comunicaciones de Cuba — MINCOM (2021).** *Resolución 70/2021: Cuadro Nacional de Atribución de Bandas de Frecuencias.* La Habana, Cuba.
28. **Ministerio de Comunicaciones de Cuba — MINCOM (2019).** *Resolución 98/2019: Reglamento para el empleo de redes de telecomunicaciones inalámbricas de alta velocidad en las bandas de frecuencias de 2,4 GHz y 5 GHz.* Gaceta Oficial No. 39 Ordinaria de 2019, GOC-2019-490-O39. En especial los artículos 37, 38 y 39: OFDM, ancho mínimo de 20 MHz para RLAN y canalización \(f_c = 2407 + 5n\) MHz. Acceso: https://www.gacetaoficial.gob.cu/sites/default/files/goc-2019-o39.pdf
29. **Ministerio de Comunicaciones de Cuba — MINCOM (2019).** *Resolución 95/2019 (GOC-2019-477-O38): Reglamento para el empleo de los dispositivos de radiocomunicaciones de corto alcance (DRCA).* Gaceta Oficial No. 38 Ordinaria de 2019. En especial la tabla del artículo 3 para 2400–2483,5 MHz. Acceso: https://www.gacetaoficial.gob.cu/sites/default/files/goc-2019-o38.pdf
30. **Ministerio de Comunicaciones de Cuba — MINCOM (2021).** *Resolución 67/2021: Disposiciones sobre el uso del espectro radioeléctrico por aeronaves no tripuladas (drones).* Gaceta Oficial No. 70 Ordinaria de 2021, GOC-2021-603-O70. Control por radio en 2400–2483,5 MHz, hasta 100 mW, con espectro ensanchado. Acceso: https://www.gacetaoficial.gob.cu/sites/default/files/goc-2021-o70.pdf
31. **Ministerio de Comunicaciones de Cuba — MINCOM (2022/2023).** *Resoluciones 79/2022 (GOC-2023-104-O11, Aplicaciones ICM) y 80/2022 (GOC-2023-105-O11, Límites de valores máximos permitidos de potencia de las emisiones no esenciales).* Gaceta Oficial No. 11 Ordinaria de 2023.
32. **Ministerio de Comunicaciones de Cuba — MINCOM (2023).** *Resolución 3/2023 (GOC-2023-308-EX23): Reglamento para el otorgamiento de la autorización del uso del espectro radioeléctrico, su modificación, renovación, cancelación y valoración económica.* Gaceta Oficial No. 23 Extraordinaria de 2023. Acceso: https://www.directoriocubano.com/wp-content/uploads/dc-gaceta/archive/pdf/2023/04/extraordinaria/023/gaceta.pdf
33. **Ministerio de Comunicaciones de Cuba — MINCOM (2025).** *Resolución 13/2025 (GOC-2025-448-EX62): Bandas de frecuencias y canalizaciones para la operación de sistemas de relevadores radioeléctricos analógicos y digitales.* Gaceta Oficial No. 62 Extraordinaria de 2025.
34. **ETECSA (2025) & Kimovil (2026).** *Las telecomunicaciones en el contexto actual (Ampliación de frecuencias 900 MHz y 2100 MHz)* y *Bandas de frecuencia 2G, 3G y 4G de Cubacel ETECSA en Cuba.* Accesos: https://www.etecsa.cu/es/noticias/telecomunicaciones-en-contexto-actual | https://www.kimovil.com/es/frequency-checker/CU

### 16.6 Referencias agregadas para esta propuesta

35. **Tian, Y., Liao, H., Xu, J., Wang, Y., Yuan, S., & Liu, N. (2022).** *Unsupervised Spectrum Anomaly Detection Method for Unauthorized Bands.* Space: Science & Technology, 2022, 9865016. DOI: https://doi.org/10.34133/2022/9865016 | PDF: https://www.sciopen.com/local/article_pdf/10.34133/2022/9865016.pdf
36. **Allen, J. B., & Rabiner, L. R. (1977).** *A Unified Approach to Short-Time Fourier Analysis and Synthesis.* Proceedings of the IEEE, 65(11), 1558–1564. DOI: https://doi.org/10.1109/PROC.1977.10770
37. **Johnson, J. B. (1928).** *Thermal Agitation of Electricity in Conductors.* Physical Review, 32, 97–109.
38. **Nyquist, H. (1928).** *Thermal Agitation of Electric Charge in Conductors.* Physical Review, 32, 110–113.
39. **Friis, H. T. (1944).** *Noise Figures of Radio Receivers.* Proceedings of the IRE, 32(7), 419–422.
40. **Unión Internacional de Telecomunicaciones (2026).** *Informe UIT-R SM.2256-2: Spectrum occupancy measurements and evaluation.* En especial la sección 3.4, sobre la estimación del nivel de ruido y el umbral de ocupación. Acceso: https://www.itu.int/dms_pub/itu-r/opb/rep/R-REP-SM.2256-2-2026-PDF-E.pdf
41. **Unión Internacional de Telecomunicaciones.** *Recomendación UIT-R SM.1880: Spectrum occupancy measurement and evaluation.* Acceso: https://www.itu.int/rec/R-REC-SM.1880
42. **Rugeles, J., Guillén, E., & Sampaio Cardoso, L. (2024).** *WiFi 2.4 GHz Jamming attack scenario P2 measurements using ADALM Pluto and Maia SDR* (versión 1.0) [conjunto de datos]. Zenodo. DOI: https://doi.org/10.5281/zenodo.10456777
43. **Martínez Alonso, R., Coto Guerra, A., Fontes Pupo, E., Plets, D., Guillén Nieto, G., Martens, L., & Joseph, W. (2020).** *Assessment of White Spaces Quality in Rural Areas: a large-scale spectrum survey.* IEEE International Symposium on Broadband Multimedia Systems and Broadcasting (BMSB). DOI: https://doi.org/10.1109/bmsb49480.2020.9379402 | PDF: https://backoffice.biblio.ugent.be/download/8733571/8733573
44. **Martínez Alonso, R., Plets, D., Martens, L., Joseph, W., Fontes Pupo, E., & Guillén Nieto, G. (2023).** *White spaces pattern finding and inference based on machine learning for multi-frequency spectrum footprints.* Computer Networks, 233, 109871. DOI: https://doi.org/10.1016/j.comnet.2023.109871
45. **Martínez Alonso, R., Plets, D., Pollin, S., Martens, L., & Joseph, W. (2025).** *Sub-Gigahertz Spectrum Survey* [conjunto de datos]. IEEE DataPort. DOI: https://doi.org/10.21227/fv00-ws43 | Acceso: https://ieee-dataport.org/documents/sub-gigahertz-spectrum-survey
46. **Hervis Santana, Y., Martínez Alonso, R., Guillén Nieto, G., Martens, L., Joseph, W., & Plets, D. (2022).** *Indoor Genetic Algorithm-Based 5G Network Planning Using a Machine Learning Model for Path Loss Estimation.* Applied Sciences, 12(8), 3923. DOI: https://doi.org/10.3390/app12083923 | Acceso: https://www.mdpi.com/2076-3417/12/8/3923
47. **Hervis Santana, Y., Martínez Alonso, R., Guillén Nieto, G., Martens, L., Joseph, W., & Plets, D. (2024).** *5G mmWave Network Planning Using Machine Learning for Path Loss Estimation.* IEEE Open Journal of the Communications Society, 5, 3451–3467. DOI: https://doi.org/10.1109/ojcoms.2024.3405742
48. **Juventud Técnica (26 de noviembre de 2023).** *Optimización de la conectividad inalámbrica en Cuba mediante el uso de inteligencia artificial.* Acceso: https://www.juventudtecnica.cu/articulos/optimizacion-de-la-conectividad-inalambrica-en-cuba-mediante-el-uso-de-inteligencia-artificial/
49. **OnAir channels.** *dtmb/CU.csv* (Camagüey, televisión digital de 6 MHz). CC0. Acceso: https://github.com/adswill/OnAir-channels/blob/main/dtmb/CU.csv
50. **OnAir, issue 719 (2026).** Captura temporal de I/Q de televisión digital cubana, compartida por un enlace caducable. Acceso: https://github.com/adswill/OnAir/issues/719
51. **Mahabub, A., & Vakili, S. (2026).** *A Real-World 2.4 GHz Wi-Fi/ISM Spectrum Occupancy Dataset from Four Indoor Environments for Forecasting, Allocation and Sharing* [conjunto de datos]. IEEE DataPort. DOI: https://doi.org/10.21227/2zh7-zk86 | Acceso: https://ieee-dataport.org/documents/real-world-24-ghz-wi-fiism-spectrum-occupancy-dataset-four-indoor-environments
52. **Kim, J., Kim, H., & Kim, B. (2024).** *Wireless Anomaly Signal Dataset (WASD): An Open Dataset for Wireless Cellular Spectrum Monitoring and Anomaly Detection.* IEEE Access. DOI: https://doi.org/10.1109/ACCESS.2024.3521946 | Datos: https://github.com/bk-squared/WASD
53. **Lampropulos, A. (2019).** *Jammer data sets* [conjunto de datos]. Zenodo. DOI: https://doi.org/10.5281/zenodo.3461578
54. **Schmidt, M., Block, D., & Meier, U.** *CRAWDAD dataset owl/init* [conjunto de datos]. IEEE DataPort. DOI: https://doi.org/10.15783/c7-zn22-9y94
55. **IEEE (2003 / 2020).** *IEEE Std 802.11: Wireless LAN Medium Access Control and Physical Layer Specifications.* El modo OFDM de 20 MHz usa 64 subportadoras separadas 312,5 kHz, 52 subportadoras ocupadas y un símbolo de 4 µs. El canal 6 de 2,4 GHz queda en 2437 MHz. En QPSK 1/2, cada símbolo de datos lleva 48 bits, y el número de símbolos es \(N_{\text{SYM}} = \lceil (16 + 8L + 6)/48 \rceil\).
56. **Analog Devices.** *AD9363 RF Agile Transceiver, Data Sheet Rev. D.* Figura de ruido típica de 3 dB a 2,4 GHz, con ganancia máxima de recepción, y ancho de recepción de hasta 20 MHz. Acceso: https://www.analog.com/media/en/technical-documentation/data-sheets/ad9363.pdf
57. **Bluetooth SIG.** *Bluetooth Core Specification, Radio Specification.* Bluetooth clásico: 79 canales de 1 MHz en 2400–2483,5 MHz, \(f = 2402 + k\) MHz, y salto nominal de 1600 veces por segundo, es decir 625 µs por salto. Acceso: https://www.bluetooth.com/specifications/specs/core-specification/

### 16.7 Referencias sobre generación de datasets y herramientas de forma de onda

58. **Blossom, E. (2004).** *GNU Radio: Tools for Exploring the Radio Frequency Spectrum.* Linux Journal, Issue 122. Acceso abierto: https://www.linuxjournal.com/article/7319
59. **GNU Radio.** *About GNU Radio.* El sitio oficial indica que GNU Radio puede usarse con hardware de radio o sin hardware, en un entorno de simulación. Acceso: https://www.gnuradio.org/about/
60. **Bloessl, B., Segata, M., Sommer, C., & Dressler, F. (2013).** *An IEEE 802.11a/g/p OFDM Receiver for GNU Radio.* Proceedings of the ACM SIGCOMM 2013 Workshop on Software Radio Implementation Forum (SRIF), pp. 9–16. DOI: https://doi.org/10.1145/2491246.2491248 | PDF: https://www.bastibl.net/bib/bloessl2013ofdmreceiver/bloessl2013ofdmreceiver.pdf
61. **Bloessl, B.** *gr-ieee802-11: IEEE 802.11 a/g/p transceiver for GNU Radio.* El repositorio indica soporte de 802.11 a/g/p, uso en simulación y, en el ejemplo `wifi_tx`, tasas de 5, 10 y 20 millones de muestras por segundo y el canal 6 a 2437 MHz. Acceso: https://github.com/bastibl/gr-ieee802-11
62. **O'Shea, T. J., Corgan, J., & Clancy, T. C. (2016).** *Convolutional Radio Modulation Recognition Networks.* arXiv:1602.04105. El dataset se genera en GNU Radio. Acceso abierto: https://arxiv.org/abs/1602.04105
63. **O'Shea, T. J., & West, N. (2016).** *Radio Machine Learning Dataset Generation with GNU Radio.* Proceedings of the GNU Radio Conference. Acceso abierto: https://pubs.gnuradio.org/index.php/grcon/article/download/11/10/23
64. **Boegner, L., Gulati, M., Vanhoy, G., Vallance, P., Comar, B., Kokalj-Filipovic, S., Lennon, C., & Miller, R. D. (2022).** *Large Scale Radio Frequency Signal Classification.* arXiv:2207.09918. Presenta TorchSig como herramienta para generar datasets de radio. Acceso abierto: https://arxiv.org/abs/2207.09918
65. **TorchSig.** *IEEE 802.11a OFDM PHY Signal Builder.* El modulador exige que el ancho de banda no pase de la mitad de la tasa de muestreo, y documenta que omite aleatorización, código convolucional e intercalado. Acceso: https://torchsig.readthedocs.io/latest/_modules/torchsig/signals/builders/wifi.html
66. **MathWorks.** *wlanWaveformGenerator: Generate WLAN waveform.* WLAN Toolbox. Genera formas de onda IEEE 802.11, incluida 802.11g. Acceso: https://www.mathworks.com/help/wlan/ref/wlanwaveformgenerator.html
67. **Hoydis, J., Cammerer, S., Aït Aoudia, F., Vem, A., Binder, N., Marcus, G., & Keller, A. (2022).** *Sionna: An Open-Source Library for Next-Generation Physical Layer Research.* arXiv:2203.11854. Acceso abierto: https://arxiv.org/abs/2203.11854 | Documentación: https://nvlabs.github.io/sionna/
68. **Schösser, A., Salehi, M., Ma, S., Schulz, P., & Fettweis, G. (2026).** *Spectrum Anomaly Detection in OFDMA Systems: Simulation Framework and Benchmark Dataset.* arXiv:2606.02102. Acceso abierto: https://arxiv.org/abs/2606.02102 | Datos: https://doi.org/10.5281/zenodo.20341905

### 16.8 Referencias del detector de energía

69. **Urkowitz, H. (1967).** *Energy detection of unknown deterministic signals.* Proceedings of the IEEE, 55(4), 523–531. DOI: https://doi.org/10.1109/PROC.1967.5573
70. **Lehtomäki, J. J., Juntti, M., & Saarnisaari, H. (2005).** *CFAR strategies for channelized radiometer.* IEEE Signal Processing Letters, 12(1), 13–16. DOI: https://doi.org/10.1109/LSP.2004.839701
71. **Lim, C. H. (2012).** *Adaptive energy detection for spectrum sensing in unknown white Gaussian noise.* IET Communications, 6(13), 1884–1889. DOI: https://doi.org/10.1049/iet-com.2010.1064
72. **Tandra, R., & Sahai, A. (2008).** *SNR walls for signal detection.* IEEE Journal of Selected Topics in Signal Processing, 2(1), 4–17. DOI: https://doi.org/10.1109/JSTSP.2007.914879
73. **Unión Internacional de Telecomunicaciones.** *Informe UIT-R SM.1880*: medición de la ocupación del espectro.

---

## Pendiente, no hecho

Estas dos tareas quedan anotadas el 29 de diciembre de 2026. No están hechas.

1. Revisar `docs/dudas/dudas.md` y añadir la pregunta de qué es cada uno de los seis ataques que usa el proyecto (tono, banda ancha, barrido, banda parcial, pulso y señal débil) y cómo funciona cada uno.
2. En `docs/dudas/guía.tex`, y en el PDF compilado, añadir las visualizaciones de cada uno de esos seis ataques en los gráficos.
