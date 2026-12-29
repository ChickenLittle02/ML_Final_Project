# Plan de trabajo para cerrar la propuesta

**28 de diciembre de 2026.** Este plan no sustituye a `plan.md`, que reparte qué escribe cada uno. Dice qué falta para que las seis fichas encajen y quede un solo documento de propuesta. Todo lo que hay aquí es trabajo de texto: nadie programa ni regenera el banco en esta etapa.

No lleva fechas: los puntos van en orden y cada uno empieza cuando el anterior está listo. Hay que hacerlo ya.

## Por qué hace falta

Cada uno escribió su ficha por su lado, y al juntarlas aparecieron tres problemas. No son de una persona: salen de haber trabajado en paralelo sin un lugar común.

1. **Las fichas se contradicen en lo que comparten**: cómo se normaliza, para qué se usa la validación, cuántas combinaciones busca cada modelo, qué mide la latencia.
2. **«Desarrollo del modelo» es una lista de referencias en las seis fichas.** No explica nada.
3. **Hay valores tomados de otros trabajos sin decir por qué valen con nuestros datos.** Es lo primero que se va a preguntar en la defensa.

## Cómo trabajamos

1. **Lo común vive en `docs/contrato.md`.** Una ficha no vuelve a explicar lo que está ahí: lo cita. Si alguien no está de acuerdo con una cláusula, se cambia el contrato, no la ficha.
2. **Cada uno arregla su ficha**, con la hoja de más abajo. Así cada quien entiende lo que cambia.
3. **Cada uno revisa la ficha de su pareja**, no la suya.
4. **Nadie cambia por su cuenta algo común** (entrada, particiones, umbral, métricas, presupuesto). Primero al contrato.
5. **Se puede usar IA para escribir.** Lo que se entrega hay que poder explicarlo sin leerlo.

### Parejas

La pareja es con quien se comparte algo real del diseño.

| Pareja | Qué comparten |
| :--- | :--- |
| Samy y Rubén | Las dos mitades de MARSS, y el banco que MARSS lee |
| Daniela y Diego | El CAE y el VAE usan el mismo codificador y el mismo decodificador |
| Kendry y Fabián | Isolation Forest y PCA leen el mismo vector de 12 características |

## Los cuatro puntos

### Punto 1. Leer y firmar el contrato

Cada uno lee `docs/contrato.md` entero y firma, en la tabla del final, las cláusulas donde aparece su nombre. Si algo no cuadra, se dice en el grupo y se cambia la cláusula antes de firmar.

**Listo cuando** la tabla de firmas no tiene huecos.

### Punto 2. Arreglar la ficha propia

Cada uno aplica su hoja (más abajo):

- cambia las líneas que contradicen el contrato;
- cierra sus constantes sin criterio (contrato, cláusula 15);
- pone la columna de origen en su tabla de hiperparámetros (cláusula 17);
- escribe su espacio de búsqueda completo, sin mirar el tope (cláusula 9);
- escribe «Desarrollo del modelo» con las seis respuestas de la cláusula 17;
- responde, al final de su ficha, sus cinco preguntas de defensa, en dos o tres líneas cada una.

**Listo cuando** la ficha no contradice el contrato, no queda ningún valor «sin sustento» y las cinco preguntas tienen respuesta.

### Punto 3. Revisar a la pareja y explicar su modelo

1. Cada uno lee la ficha de su pareja y le deja por escrito lo que no entendió o no le cuadra.
2. Ronda de audios, tres minutos cada uno: se explica **el modelo de la pareja** (qué entra, qué calcula, cómo se sabe si sirvió) y se responden dos de las cinco preguntas de la pareja, elegidas por la pareja.

**Listo cuando** están los seis audios y cada dueño corrigió lo que su pareja le marcó.

### Punto 4. Documento único y limpieza

Lo hace Samy, cuando los puntos 1 a 3 estén listos.

1. Se arma `propuesta.md` en la raíz: un solo documento con toda la propuesta, cada tema explicado una vez y una sola bibliografía.
2. Las seis fichas pasan a `docs/fichas/` como archivo. Desde ese momento manda `propuesta.md`.
3. Se borran los archivos que ya no son de este proyecto: `idea.md`, `detalles.md`, los auxiliares de LaTeX de `docs/dudas/` (`.aux`, `.log`, `.out`, `.toc`) y `Detección_de_anomalías_y_ataques_en_el_espectro_con_aprendizaje.md`. Antes de borrar este último, Diego pasa a su ficha el criterio de los pesos 50 / 20 / 20 / 10, que hoy sale de ahí.
4. Se quedan: `state_of_art.md`, `building_dataset.md`, `docs/dudas/guía.pdf` y `guía.tex`.

**Listo cuando** `propuesta.md` se puede leer sin abrir otro archivo, toda cita tiene su entrada y toda entrada de la bibliografía se usa.

---

## Hojas personales

Los números de línea son los del commit `d3cdf11`.

### Rubén — `docs/ruben.md` (banco y modelo 1, detector de energía)

**Firma:** cláusulas 1, 2, 3, 4, 5, 9, 11, 14, 16 y 17.

**Decide primero** (cláusula 1): INR del barrido con el ancho de una franja, potencia del Wi-Fi por racha entre 15 y 25 dB, quitar la regla del 50 %, y `dev_ataques` sobre ventanas nuevas.

**Cambia en su ficha:**

- Sección 10.8: añadir las decisiones nuevas del generador `1.2` (cláusula 1).
- **WIRID sale de la propuesta** (cláusula 3.7): se quitan las secciones 9.1 a 9.5 y 10.4 y las menciones sueltas que lista esa cláusula, y la sección 12 declara que no hay prueba con captura real.
- `:183`: «el corte es temporal» pasa a citar la cláusula 2. Vale para `train`, `val` y `test_normal`.
- `:656`: la mezcla suma 110 %. El canal vecino es condicional, no un cuarto tipo (cláusula 3).
- `:560`: no es un `.npz` único; el I/Q va en `*_iq.npy` (cláusula 3).
- `:299`: la métrica principal usa las seis familias, no solo las no vistas (cláusula 11).
- `:256`: la comparación entre modelos no es pareada por semilla (cláusula 11).
- `:960-961` y `:1005`: decir cómo recorre el detector los dos archivos de prueba y que el piso queda congelado al puntuar `test_attack` (cláusulas 2 y 3).
- `:1051`: el piso ya viene restado; no se recalcula con el submuestreo (cláusula 5).
- `:1029`: la regla de empate es la de un error estándar (cláusula 10).
- `:1089`: el umbral es el paso 4 de Fabián, no el 3.
- `:274`: el submuestreo del 90 % no es opcional (cláusula 6).
- Bibliografía: `:1102` dice «Informe UIT-R SM.1880» y `:1167` «Recomendación»; `:1114` «Gusain, K.» frente a «Gusain, A.» en `kendry.md:307`.

**Constantes sin criterio:** 10 semillas (con Fabián); aumentación de ±1 dB (con Samy, `:384`); `L/2` y `2L` para congelar el piso; el umbral de 6 dB (`:1012`), que sale del banco `1.1`.

**Espacio de búsqueda:** el modelo cuesta milisegundos, así que va rejilla completa. Ampliar \(N_{upd}\) y \(L\) más allá de dos valores (`:1033`, `:1035`): con memoria en el banco ya tienen algo que seguir.

**«Desarrollo del modelo»** (`:1096`): hoy son cinco referencias; Lim (2012) no se usa en el cuerpo.

**Cinco preguntas:**

1. ¿Por qué simular el banco y no usar una captura real?
2. ¿Qué significa exactamente INR \(= -10\) dB, y por qué no se usa el SNR de todo el canal?
3. ¿Por qué \(64 \times 64\), si el trabajo del que sale ese tamaño muestreaba a otra velocidad?
4. ¿Qué gana el detector de energía con un piso adaptativo, y qué pasa si el piso no se mueve?
5. ¿Por qué 11 semillas, y qué cambia de una a otra?

### Samy — `docs/samy.md` (modelo 2, réplica de MARSS)

**Firma:** cláusulas 2, 8, 9, 14, 16 y 17.

**Cambia en su ficha:**

- `:43`: los pares (ventana \(t\), ventana \(t+1\)) citan la cláusula 2. Con el banco `1.1` eran pares al azar.
- `:119-125` y `:129-155`: el presupuesto y la rejilla. Pasa a espacio propio y los mismos intentos que los demás, con las dos etapas buscadas juntas (cláusula 9).
- `:132` y `:145`: el ancho como «53-21-40-21 por 0,5, 1 y 2». Falta decir por qué esa base vale en una imagen de un canal y \(64 \times 64\); `:149` sí descarta los 89 y 165 componentes de PCA con ese mismo argumento.
- `:155`: la parada temprana no mira `val` (cláusula 8). Falta la paciencia.
- `:138` y `:153`: `max_features = 1.0` (cláusula 14).
- `:184`: la latencia según la cláusula 12.
- `:55`: se espera fallar en banda ancha, que es la mitad del criterio de selección. Decirlo como limitación.

**Constantes sin criterio:** filtros 53-21-40-21; kernel \(3 \times 3\), padding 2 y pooling (`:136`); lote 32 y 50 épocas (la tesis entrenó con 500 imágenes, `:201`; aquí hay 6 000 ventanas); tasa «habitual» (`:147`); aumentación de ±1 dB (`:93`, circular con `ruben.md:384`); cómo se redondea el ancho por 0,5.

**«Desarrollo del modelo»** (`:157`): cinco referencias que repiten la bibliografía del final.

**Cinco preguntas:**

1. ¿Qué son \(X\) e \(Y\) en la pérdida Soft-HGR, y por qué el par tiene que compartir información?
2. ¿Por qué hay una PCA entre la CNN y el bosque?
3. Los filtros salieron de una imagen RGB de \(400 \times 400\). ¿Por qué valen aquí?
4. ¿En qué se diferencia MARSS del CAE, si los dos aprenden solo de lo normal?
5. ¿Por qué las cifras de esta réplica van a salir peores que las de la tesis?

### Kendry — `docs/kendry.md` (respuesta al problema y modelo 3, Isolation Forest)

**Firma:** cláusulas 7, 9, 12, 14, 16 y 17.

**Cambia en su ficha:**

- `:133-146`: la tabla de las 12 características está copiada de `daniela.md`. Se cita (cláusula 16).
- `:187` y `:199`: `max_features = 1.0`, con punto decimal. El entero 1 es una sola característica por árbol (cláusula 14).
- `:241`: «no se vuelve a ajustar el z-score» contradice la cláusula 6: se ajusta en cada pliegue.
- `:22` frente a `:218`: una frase incluye la extracción de características en la latencia y la otra parte del vector ya calculado. Vale la cláusula 12.
- `:184`, `:193` y `:195`: el espacio de búsqueda. `n_estimators` deja de buscarse y se fija donde la puntuación se estabiliza; `max_samples` se busca en escala logarítmica, en un rango más ancho que 128 a 512 (cláusula 9).
- `:252`: versiones. Va un solo `requirements.txt` (cláusula 14).
- `:64-69`: la tabla de los seis modelos se revisa cuando cada dueño cierre su fila.
- `:15`, `:73` y `:159`: quitar WIRID (cláusula 3.7).

**Constantes sin criterio:** ninguna grave. Es la ficha mejor sustentada.

**«Desarrollo del modelo»** (`:266`): cinco referencias; Hariri (2021) y Tian (2022) no se usan en el cuerpo.

**Cinco preguntas:**

1. ¿Por qué un punto raro queda aislado con menos cortes que uno normal?
2. ¿Por qué no se usa `contamination` para decidir la alarma?
3. ¿Qué pasa con la puntuación si se sube `max_samples`, y por qué 256 es el valor del artículo?
4. ¿Por qué hace falta aprendizaje no supervisado en este problema?
5. ¿Qué diferencia hay entre un ataque de desarrollo y uno no visto, y por qué importa?

### Fabián — `docs/fabian.md` (protocolo y modelo 4, PCA)

**Firma:** cláusulas 2, 3, 6, 8, 9, 10, 11, 13, 14, 16 y 17. Es quien más firma: el contrato sale en buena parte de su protocolo.

**Cambia en su ficha:**

- `:30`, `:57` y `:146`: «tramos» y «corte temporal» citan la cláusula 2 y definen tramo como una racha de ventanas del mismo tipo.
- `:36`: la prueba son dos archivos, `test_normal` y `test_attack`, no un «Test 6 000» (cláusula 3).
- `:92`: el vector de 12 características todavía no está guardado (cláusula 7).
- `:103`: la parada temprana no mira `val` (cláusula 8), como ya dicen `:35` y `:72`.
- `:140`: si se baja a 5 semillas, son la 1 a la 5 (cláusula 13).
- `:152-157`: el presupuesto. El tope de 20 se fijó después de ver las rejillas; pasa a la cláusula 9.
- `:165`: lo que entra a Friedman son 18 bloques, no una media por modelo (cláusula 11). `:148`: las semillas no son bloques.
- `:167`: se quita la regla del 50 % (cláusula 1).
- `:227`: `max_features = 1.0`.
- `:39`: quitar WIRID (cláusula 3.7).
- `:299`: la latencia según la cláusula 12.
- PCA (`:282`): con 12 características solo hay 11 valores de \(k\). Buscar \(k\) de 1 a 11 en vez de seis niveles de varianza.

**Constantes sin criterio:** las 4 configuraciones que pasan a confirmación (`:96`, `:346`); \(T_{max}\) (`:155`); 10 semillas (con Rubén); `whiten=False` y `svd_solver="full"` (`:288`).

**«Desarrollo del modelo»** (`:320`): cinco referencias; Kresta (1991) y Tian (2022) no se usan en el cuerpo.

**Cinco preguntas:**

1. ¿Por qué el umbral se fija con ventanas normales y sin mirar ningún ataque?
2. ¿Por qué la normalización se recalcula en cada pliegue?
3. ¿Por qué la semilla 0 busca y no evalúa?
4. ¿Por qué el error de reconstrucción de PCA sube cuando hay un ataque?
5. ¿Qué pasaría con la comparación si un modelo prueba 50 configuraciones y otro 6?

### Daniela — `docs/daniela.md` (representación de datos y modelo 5, CAE)

**Firma:** cláusulas 5, 6, 7, 8, 9, 14, 16 y 17.

**Cambia en su ficha:**

- `:93` y `:118-122`: \(\mu_0\) y \(\sigma_0\) no se congelan con todo `train` ni se guardan en disco. Son parte del modelo (cláusula 6). El banco guarda solo `*_feat.npy`, sin z-score.
- `:144` y `:188`: fijar el orden de los ejes: el primero es tiempo y el segundo frecuencia (cláusula 5).
- `:70`: «0 dB es el piso» vale para la receta `1.2`. En el banco `1.1` el silencio queda a 2,69 dB.
- `:175`: el umbral de 6 dB de F10 sale del banco `1.1`. Es provisional hasta regenerar.
- `:301`: la parada temprana no mira `val` (cláusula 8). Faltan el lote y el tope de épocas.
- `:309`: «del orden de 58 000 parámetros». La arquitectura escrita en la sección 4.4 da 33 969 con \(C = 64\).
- `:303`: con \(C = 64\) el latente mide 4 096, igual que la entrada, y con \(C = 128\) es mayor. Hay que decir por qué la red no aprende a copiar.
- `:330`: «4.8 Desarrollo del modelo» quedó dentro de la sección 5.
- `:342`: la tesis de Garlick lleva el título del artículo.
- Falta: qué valen F4 y F5 si la desviación es 0, y quién escribe el script de las 12 características (cláusula 7).

**Constantes sin criterio:** la arquitectura 16-32-\(C\) con BatchNorm y kernel 3 (`:228`); paciencia 5; lote y tope de épocas.

**«Desarrollo del modelo»** (`:330`): cinco referencias y ninguna se cita en el cuerpo.

**Cinco preguntas:**

1. ¿Por qué un autoencoder entrenado solo con lo normal reconstruye mal un ataque?
2. Si el latente mide lo mismo que la entrada, ¿por qué no aprende a copiar?
3. ¿Por qué no se normaliza cada ventana por separado?
4. ¿Por qué se suma en frecuencia y se toma el máximo en tiempo al reducir el espectrograma?
5. ¿Qué ve cada una de las 12 características que no vea la energía total?

### Diego — `docs/diego.md` (modelo 6, VAE, y decisión estadística)

**Firma:** cláusulas 8, 9, 11, 12, 14, 16 y 17.

**Cambia en su ficha:**

- `:132-135`: el VAE busca su propio ancho y su propia tasa. Hoy hereda los que ganó el CAE, elegidos para otra pérdida (cláusula 9).
- `:138`: la parada temprana no mira `val` (cláusula 8).
- `:67`, `:75` y `:122`: la pérdida. `:67` escribe \(\lVert x - \hat{x} \rVert^2\), que es una suma; `:75` dice que es la misma del CAE, que es una media; y el KL va sumado sobre 4 096 celdas. De esa reducción depende qué significa \(\beta\): hay que fijarla.
- `:176`: «66 000 parámetros». La arquitectura da 42 289 con \(C = 64\).
- `:177`: la latencia según la cláusula 12.
- `:217` y `:245`: el barrido de INR es el paso 7 de Fabián, no el 6.
- `:296`: «bloques temporales» cita la cláusula 2.
- `:295`: falta decir qué pasa en el ranking con un modelo que no cumple su tasa de falsas alarmas.
- `:209-211`: filas copiadas de la tabla de Kendry. Se citan.
- `:7` y `:293`: quitar WIRID (cláusula 3.7). El riesgo de `:293`, que con todo simulado los modelos parezcan mejores, se queda sin su prueba: pasa a límite declarado.

**Constantes sin criterio:** pesos 50 / 20 / 20 / 10 (`:255`, `:312`: «tomados del documento de apoyo»; ese documento se borra en el punto 4, así que el criterio se escribe aquí); \(\alpha = 0{,}05\) (`:309`, «valor convencional»); \(\beta = 4\) (`:141`, de Higgins et al., con otro tamaño de latente); paciencia 5.

**«Desarrollo del modelo»** (`:149`): siete referencias; cuatro no se usan en ninguna frase del archivo.

**Cinco preguntas:**

1. ¿Qué añade el término KL frente al CAE, y qué hace \(\beta\)?
2. ¿Por qué Friedman y no una prueba \(t\)?
3. ¿Por qué los bloques son INR por familia y no las semillas?
4. ¿Por qué esos pesos en la decisión y no otros?
5. ¿Qué se concluye si Friedman no rechaza?
