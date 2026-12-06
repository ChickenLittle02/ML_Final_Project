# Dudas, en orden de lectura

Las respuestas están en [`guía.tex`](guía.tex), en este mismo orden. Cada bloque usa solo palabras que el bloque anterior ya definió. Conviene leer la guía seguida: una pregunta suelta da por sabido lo que está más arriba.

La guía describe cómo se ve cada fenómeno en una medición. Emitir a propósito para estorbar una comunicación ajena está prohibido; el texto no explica cómo construir ni cómo ajustar un equipo para hacerlo.

## 1. Qué se puede medir de una transmisión

Sección 1 de la guía.

1. En el espectro radioeléctrico, ¿cómo se sabe quién transmite, en qué frecuencia, con qué potencia y durante cuánto tiempo?
2. ¿Qué parte de eso sale de la medición y qué parte necesita otro dato (licencia, mensaje decodificado, dirección de llegada)?
3. ¿Cómo es un ejemplo con valores y unidades: frecuencia, ancho de banda, potencia transmitida, potencia recibida y duración?

## 2. La onda que llega a la antena

Sección 2 de la guía.

4. Cuando la antena capta ondas de radio, ¿por qué se dice que recibe una sola señal eléctrica?
5. ¿Por qué en un osciloscopio (amplitud frente a tiempo) esa señal se ve irregular y no deja leer las frecuencias?

## 3. Señales I/Q y cómo se guardan

Sección 3 de la guía.

6. ¿Qué son las señales I y Q, cómo se ven y a partir de qué se generan?
7. ¿Qué permiten obtener: amplitud, fase y el signo de la frecuencia?
8. ¿Cómo se convierten en datos que un programa pueda procesar, y en qué datos quedan?
9. ¿Cómo se guarda una captura del espectro radioeléctrico, y qué hay que anotar junto a los números para no perder la frecuencia?

## 4. De la suma de ondas a una lista de frecuencias

Sección 4 de la guía.

10. ¿Cómo la transformada de Fourier separa esa suma en frecuencias y en la intensidad de cada una?
11. ¿Qué es un bin y qué ancho en hercios tiene?
12. ¿Un radar y un vigilante del espectro hacen el mismo primer paso? ¿Qué añade el radar (retraso y Doppler) y qué se queda a medir el vigilante?

## 5. Espectrógrafo, espectrograma, dB y dBm

Sección 5 de la guía.

13. ¿Qué es un espectrógrafo y qué es un espectrograma?
14. ¿Por qué a veces el nivel se escribe en dBm y otras veces en dB?
15. ¿Cómo se pasa de dB (o de dBFS) a dBm, y qué dato de calibración hace falta?
16. ¿Cómo, a partir de los valores que calcula el espectrógrafo, se construye la imagen del espectrograma?
17. ¿Qué significa, en esa imagen, “tantos kilohertz a tantos decibelios”?

## 6. Densidad espectral de potencia

Sección 6 de la guía.

18. ¿Qué es la densidad espectral de potencia, en qué unidades se mide y cómo se ve?
19. ¿A partir de qué se calcula y qué permite ver que la potencia del bin todavía no muestra?
20. ¿En qué tabla o vector queda, lista para estudiar el uso del espectro?

## 7. Radio definida por software

Sección 7 de la guía.

21. En telecomunicaciones, ¿qué es un SDR, cómo está partido entre hardware y software, y qué capta de verdad?
22. ¿Para qué se usa?

## 8. SNR y detección cuando la señal está cerca del ruido

Sección 8 de la guía.

23. ¿Qué es el SNR y cómo se escribe en dB?
24. ¿Qué significa bajo SNR, con un número de ejemplo?
25. ¿Qué otras relaciones parecidas se usan (SINR, SIR, CNR, \(E_b/N_0\), \(C/N_0\)) y qué cambia en el denominador?
26. ¿Qué es un sistema de detección de anomalías espectrales a bajo SNR?
27. ¿En qué situaciones reales se trabaja con bajo SNR?

## 9. Interferencias

Sección 9 de la guía.

28. ¿Qué es una interferencia en vigilancia espectral y qué le hace, por el mismo mecanismo, a la recepción?
29. ¿En qué se separan las no intencionales de las maliciosas, si un detector no supervisado ve las dos como algo distinto de lo normal?
30. De cada interferencia no intencional de la lista: ¿qué energía aparece, qué equipo la produce, cuándo aparece, cómo cambia el espectrograma y qué consecuencia tiene en la red? La lista es: co-canal, canal adyacente, intermodulación, radiación fuera de la banda permitida, redes privadas vecinas, banda ISM (horno de microondas y Bluetooth sobre Wi-Fi), equipo mal configurado, aparatos de otro país, repetidor móvil no autorizado.
31. De cada forma maliciosa: ¿cuándo está encendido el transmisor, cómo se reparte la energía, cómo queda el espectrograma y qué efecto tiene en los receptores? La lista es: tono continuo (y varios tonos), barrido o chirp, ruido de banda ancha y de banda parcial, jamming pulsado, suplantación, repetición y transmisor pirata.
32. El jamming reactivo: ¿en qué momento empieza a transmitir, sobre qué canal, qué emite (ruido o tono) y por qué una medida promediada puede parecer normal?

## 10. Señales de baja probabilidad de interceptación

Sección 10 de la guía.

33. ¿Qué son, qué propiedades cumplen y cómo se apoyan en la cuenta de potencia por hercio ya hecha?
34. ¿Para qué se usan, qué equipos las usan y en qué situaciones?
35. ¿Qué relación tienen con las interferencias? ¿Toda señal de este tipo es una interferencia, o solo cuando la energía es no deseada?

## 11. Redes tácticas cognitivas y MARSS

Secciones 11 y 12 de la guía.

36. ¿Qué es una red inalámbrica táctica cognitiva, cómo evita una interferencia cambiando de frecuencia con la medida más reciente, y en qué casos se usa?
37. ¿Por qué MARSS se diseñó en ese contexto?
38. ¿Por qué ese diseño da resiliencia cuando la interferencia es débil o desconocida, y conciencia del espectro mientras la radio está trabajando?
