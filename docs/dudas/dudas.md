# Dudas, en orden de lectura

En este archivo solo hay dudas. Cada pregunta espera su respuesta en la guía. [`guía.tex`](guía.tex) y el PDF compilado [`guía.pdf`](guía.pdf) responden esas preguntas, en el mismo orden. Aquí no se escriben las respuestas.

Esta lista es el camino de lectura. Cada sección usa solo palabras que las secciones anteriores ya definieron. Si una pregunta se resiste, la causa casi siempre está más arriba.

La guía está escrita para un estudiante que tiene que trabajar con estas mediciones y no viene de telecomunicaciones. El vocabulario es el del tema, y cada término se explica cuando aparece.

El texto describe cómo se reconoce cada fenómeno en una medición. Emitir a propósito para estorbar una comunicación ajena está prohibido; la guía no explica cómo construir ni cómo ajustar un equipo para hacerlo.

## 1. Qué se puede medir de una transmisión

Sección 1 de la guía.

1. ¿Qué onda transporta la energía de una transmisión, y qué es la potencia: la energía que esa onda transporta cada segundo?
2. En el espectro radioeléctrico, ¿cómo se sabe quién transmite, en qué frecuencia, con qué potencia y durante cuánto tiempo?
3. ¿Qué parte de eso sale de la medición y qué parte necesita otro dato (licencia, mensaje decodificado, dirección de llegada)?
4. ¿Por qué un número en dB, solo, no dice cuántos vatios hay, y por qué sí dice cuántas veces es una potencia respecto de otra?
5. En la tabla de decibelios, ¿por qué 3 dB, 10 dB, 20 dB, 30 dB y −10 dB quieren decir que la potencia se multiplica por cerca de 2, por 10, por 100, por 1 000 y por 0,1?
6. ¿Por qué el dBm sí es una potencia? ¿Cómo se llega a que 10 dBm = 10 mW, 20 dBm = 100 mW, 30 dBm = 1 W y −30 dBm = 0,001 mW?
7. ¿Cómo es un ejemplo con valores y unidades que relacione la onda, la energía por segundo, los decibelios y los dBm: frecuencia, ancho de banda, potencia transmitida, potencia recibida y duración?

## 2. La onda que llega a la antena

Sección 2 de la guía.

8. Cuando la antena capta ondas de radio, ¿por qué se dice que recibe una sola señal eléctrica?
9. ¿Por qué en un osciloscopio (amplitud frente a tiempo) esa señal se ve irregular y no deja leer las frecuencias?

## 3. Señales I/Q y cómo se guardan

Sección 3 de la guía.

10. ¿Qué son las señales I y Q, cómo se ven y a partir de qué se generan?
11. ¿Qué permiten obtener: amplitud, fase y el signo de la frecuencia?
12. ¿Cómo se convierten en datos que un programa pueda procesar, y en qué datos quedan?
13. ¿Cómo se guarda una captura del espectro radioeléctrico, y qué hay que anotar junto a los números para no perder la frecuencia?

## 4. De la suma de ondas a una lista de frecuencias

Sección 4 de la guía.

14. ¿Cómo la transformada de Fourier separa esa suma en frecuencias y en la intensidad de cada una?
15. ¿Qué es un bin y qué ancho en hercios tiene?
16. ¿Un radar y un vigilante del espectro hacen el mismo primer paso? ¿Qué añade el radar (retraso y Doppler) y qué se queda a medir el vigilante?

## 5. Espectrógrafo, espectrograma, dB y dBm

Sección 5 de la guía.

17. ¿Qué es un espectrógrafo y qué es un espectrograma?
18. ¿Por qué a veces el nivel se escribe en dBm y otras veces en dB?
19. ¿Cómo se pasa de dB (o de dBFS) a dBm, y qué dato de calibración hace falta?
20. ¿Cómo, a partir de los valores que calcula el espectrógrafo, se construye la imagen del espectrograma?
21. ¿Qué significa, en esa imagen, “tantos kilohertz a tantos decibelios”?

## 6. Densidad espectral de potencia

Sección 6 de la guía. Incluye dos gráficas de ejemplo.

22. ¿Qué es la densidad espectral de potencia? ¿Qué imagen cotidiana ayuda a verla, en qué unidades se mide y cómo se distingue de la potencia total?
23. ¿De qué datos sale, cómo se calcula y qué valores aproximados toma (el ruido térmico por hercio, un piso real, una señal concentrada y una señal repartida)? ¿Qué enseña que la potencia de una cajita todavía no muestra?
24. Si la captura viene de un SDR, ¿cuáles son los pasos hasta tener la gráfica?
25. En una gráfica de PSD, ¿qué representa cada eje, qué es el piso de ruido, cómo se ve un tono estrecho frente a una meseta ancha, qué es la máscara espectral y qué aporta promediar varias capturas?
26. ¿En qué vector o tabla queda, lista para estudiar el uso del espectro?

## 7. Radio definida por software

Sección 7 de la guía.

27. En telecomunicaciones, ¿qué es un SDR, cómo está partido entre hardware y software, y qué capta de verdad?
28. ¿Para qué se usa?

## 8. SNR y detección cuando la señal está cerca del ruido

Sección 8 de la guía.

29. En el camino de lectura se dice que el SNR dice cuánto destaca la señal sobre el ruido. ¿Cómo lo dice: qué dos potencias compara, qué significa ese número en dB y cómo se lee con el ejemplo del Wi-Fi?
30. ¿Qué es el SNR, qué imagen cotidiana lo resume y cómo se escribe en dB?
31. ¿Cómo se calcula si los datos están en vatios, en dBm o en voltaje? ¿Qué valores orientan si un enlace de datos va bien o mal, y por qué ese margen no vale para todos los sistemas?
32. ¿Cómo se conoce la potencia del ruido, el piso: midiéndola en el equipo y calculándola con el ruido térmico?
33. ¿Qué significa un piso de ruido de −101 dBm en un canal Wi-Fi de 20 MHz? ¿Por qué el número es negativo y qué pasa si el canal es más ancho?
34. ¿Qué significa bajo SNR, con un número de ejemplo?
35. ¿Qué otras relaciones parecidas se usan (SINR, SIR, CNR, \(E_b/N_0\), \(C/N_0\)) y qué cambia en el denominador?
36. ¿Qué es un sistema de detección de anomalías espectrales a bajo SNR?
37. ¿En qué situaciones reales se trabaja con bajo SNR?

## 9. Interferencias

Sección 9 de la guía.

38. ¿Qué es una interferencia en vigilancia espectral y qué le hace, por el mismo mecanismo, a la recepción?
39. ¿En qué se separan las no intencionales de las maliciosas, si un detector no supervisado ve las dos como algo distinto de lo normal?
40. De cada interferencia no intencional de la lista: ¿qué energía aparece, qué equipo la produce, cuándo aparece, cómo cambia el espectrograma y qué consecuencia tiene en la red? La lista es: co-canal, canal adyacente, intermodulación, radiación fuera de la banda permitida, redes privadas vecinas, banda ISM (horno de microondas y Bluetooth sobre Wi-Fi), equipo mal configurado, aparatos de otro país, repetidor móvil no autorizado.
41. De cada forma maliciosa: ¿cuándo está encendido el transmisor, cómo se reparte la energía, cómo queda el espectrograma y qué efecto tiene en los receptores? La lista es: tono continuo (y varios tonos), barrido o chirp, ruido de banda ancha y de banda parcial, jamming pulsado, suplantación, repetición y transmisor pirata.
42. El jamming reactivo: ¿en qué momento empieza a transmitir, sobre qué canal, qué emite (ruido o tono) y por qué una medida promediada puede parecer normal?

## 10. Señales de baja probabilidad de interceptación

Sección 10 de la guía.

43. ¿Qué son, qué propiedades cumplen y cómo se apoyan en la cuenta de potencia por hercio ya hecha?
44. ¿Para qué se usan, qué equipos las usan y en qué situaciones?
45. ¿Qué relación tienen con las interferencias? ¿Toda señal de este tipo es una interferencia, o solo cuando la energía es no deseada?

## 11. Redes tácticas cognitivas y MARSS

Secciones 11 y 12 de la guía.

46. ¿Qué es una red inalámbrica táctica cognitiva, cómo evita una interferencia cambiando de frecuencia con la medida más reciente, y en qué casos se usa?
47. ¿Por qué MARSS se diseñó en ese contexto?
48. ¿Por qué ese diseño da resiliencia cuando la interferencia es débil o desconocida, y conciencia del espectro mientras la radio está trabajando?

## 13. Semillas, media, desviación e intervalo

Sección 13 de la guía.

49. Si cada semilla es una corrida del mismo experimento, ¿cómo salen de esas corridas la media, la desviación y el intervalo bootstrap de un modelo?

## 14. Los seis ataques del banco

Sección 14 de la guía.

50. ¿Cuáles son los seis ataques que usa el banco del proyecto, y en qué se distinguen el tono, la banda ancha, el barrido, la banda parcial, el pulso y la señal débil?
51. ¿Qué es el tono continuo de ese banco, cómo funciona dentro de la ventana y cómo se ve en el espectrograma?
52. ¿Qué es el ruido de banda ancha de ese banco, cómo funciona dentro de la ventana y cómo se ve en el espectrograma?
53. ¿Qué es el barrido de ese banco, cómo funciona dentro de la ventana y cómo se ve en el espectrograma?
54. ¿Qué es el ruido de banda parcial de ese banco, cómo funciona dentro de la ventana y cómo se ve en el espectrograma?
55. ¿Qué es el pulso de ese banco, cómo funciona dentro de la ventana y cómo se ve en el espectrograma?
56. ¿Qué es la señal débil de ese banco, cómo funciona dentro de la ventana y cómo se ve en el espectrograma? ¿Es una señal LPI?
