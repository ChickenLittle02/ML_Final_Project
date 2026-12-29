# Proyecto de ML: dónde estamos y qué le toca a cada uno

Gente, mensaje largo, pero es el único que necesitan leer para saber dónde estamos y qué le toca a cada uno. Léanlo completo.

## Dónde estamos

Rubén y yo revisamos todo el repo de ML. El dataset está generado (11 semillas) y las 6 fichas están escritas, pero al juntarlas no encajan. No es culpa de nadie: cada uno escribió por su lado y no había un lugar común. Encontramos tres problemas:

1. **Las fichas se contradicen en lo que comparten:** cómo se normaliza, para qué se usa la validación, cuántas combinaciones busca cada modelo, qué mide la latencia.
2. **«Desarrollo del modelo» es solo una lista de referencias** en las 6 fichas. No explica nada.
3. **Hay valores copiados de papers** sin decir por qué valen con nuestros datos. Es lo primero que va a preguntar Suilan.

Todo lo que viene es trabajo de **texto**. Nadie programa ni regenera nada en esta etapa: estamos cerrando la propuesta.

## Lo que ya está subido

Dos archivos nuevos en el repo, en `docs/`:

- **`contrato.md`**: todo lo que comparten los 6 modelos, escrito una sola vez. Son 17 cláusulas. Incluye la definición completa de lo que genera el dataset (cláusula 3).
- **`plan_trabajo.md`**: cómo vamos a trabajar y la hoja personal de cada uno.

Decisiones ya tomadas con Rubén:

- **El dataset va a tener memoria entre ventanas:** la ventana siguiente se parece a la anterior. Hoy cada ventana se sortea aparte y varias fichas suponían lo contrario.
- **WIRID sale de la propuesta.** No da tiempo. El único banco es el generado.
- **La búsqueda de hiperparámetros cambia:** cada modelo define su espacio completo, sin recortarlo para caber en 20, y todos tienen el mismo número de intentos.

## Las reglas

1. Lo común vive en el contrato. La ficha no lo vuelve a explicar: lo cita.
2. Si no estás de acuerdo con una cláusula, se dice en el grupo y se cambia el contrato. No se escribe otra cosa en la ficha.
3. Nadie cambia por su cuenta algo común (entrada, particiones, umbral, métricas, presupuesto).
4. Cada uno arregla **su** ficha y revisa la de **su pareja**.
5. Pueden usar IA para escribir. Lo que entreguen tienen que poder explicarlo sin leerlo.

## Parejas

| Pareja | Qué comparten |
| :--- | :--- |
| Samy y Rubén | Las dos mitades de MARSS |
| Daniela y Diego | CAE y VAE usan la misma red |
| Kendry y Fabián | Isolation Forest y PCA leen el mismo vector |

## El flujo: 4 puntos en orden

No hay fechas porque esto tiene que estar ya. Cada punto empieza cuando el anterior está listo.

### Punto 1. Leer el contrato y firmar

Leer `docs/contrato.md` completo. Al final hay una tabla: cada uno pone nombre y fecha en las cláusulas donde aparece.

### Punto 2. Arreglar tu ficha

Con tu hoja de `docs/plan_trabajo.md`. Son seis cosas:

- cambiar las líneas que contradicen el contrato (la hoja dice cuáles);
- justificar tus valores sin criterio;
- poner en tu tabla de hiperparámetros una columna «origen»: buscado, heredado con argumento, o fijado por criterio;
- escribir tu espacio de búsqueda completo;
- escribir «Desarrollo del modelo» de verdad, con las 6 respuestas de la cláusula 17;
- responder al final de tu ficha tus 5 preguntas de defensa, en dos o tres líneas cada una.

### Punto 3. Revisar a tu pareja

1. Leer la ficha de tu pareja y dejarle por escrito lo que no entendiste.
2. Audio de 3 minutos explicando **el modelo de tu pareja** y respondiendo dos de sus cinco preguntas, las que ella o él elija.

### Punto 4. Documento único y limpieza

Lo hago yo: uno todo en un solo documento (`propuesta.md`) y borro los archivos viejos del repo.

## Qué le toca a cada uno

El detalle con número de línea está en tu hoja. Aquí va lo principal.

### Rubén — dataset y detector de energía

- Responder los puntos del dataset que te mandé (barrido, potencia del Wi-Fi, `dev_ataques`).
- Escribir en tu sección 10.8 las decisiones nuevas del generador.
- Quitar WIRID: secciones 9.1 a 9.5 y 10.4, y declarar en la sección 12 que no hay prueba con señal real.
- Decir cómo recorre tu detector los dos archivos de prueba.
- Ampliar la búsqueda de tu detector: ahora que el piso se mueve, tiene qué seguir.

### Samy — MARSS

- Rehacer los pares de ventanas con la memoria del dataset.
- Justificar los filtros de la CNN, que vienen de una imagen de 400×400 en colores.
- Buscar las dos etapas juntas, con el mismo presupuesto que los demás.
- Sacar la parada temprana de la validación.

### Kendry — Isolation Forest

- Tu ficha es la mejor sustentada, te toca poco.
- Quitar la tabla de las 12 características: está copiada de Daniela, se cita.
- `max_features` va como `1.0`, con punto: el entero `1` significa una sola característica por árbol.
- El z-score sí se reajusta en cada pliegue.
- Quitar WIRID (3 líneas).

### Fabián — protocolo y PCA

- Eres quien más firma: el contrato sale en buena parte de tu protocolo.
- Cambiar el presupuesto de búsqueda: el tope de 20 se fijó después de ver las rejillas.
- La prueba son dos archivos, no un «Test 6 000».
- En PCA, buscar *k* de 1 a 11 en vez de niveles de varianza.
- Justificar por qué pasan 4 configuraciones a confirmación.
- Quitar WIRID (1 línea).

### Daniela — representación y CAE

- La normalización no se congela con todo el entrenamiento ni se guarda en disco: se ajusta en cada pliegue.
- Fijar el orden de los ejes del espectrograma: primero tiempo, después frecuencia.
- Justificar la arquitectura 16-32-C, que hoy no tiene fuente.
- Explicar por qué la red no aprende a copiar si el latente mide lo mismo que la entrada.
- Corregir el número de parámetros: la arquitectura escrita da unos 34 000, no 58 000.

### Diego — VAE y decisión estadística

- El VAE busca su propio ancho y su propia tasa, no hereda los del CAE.
- Fijar cómo se suma la pérdida, porque de eso depende qué significa beta.
- Justificar los pesos 50/20/20/10 y el 0,05 de Friedman. Los pesos salen de un documento viejo que se va a borrar, así que el criterio tiene que quedar en tu ficha.
- Corregir el número de parámetros: da unos 42 000, no 66 000.
- Quitar WIRID (2 líneas). Ojo: era tu respuesta a «con todo simulado los modelos parecen mejores». Ahora eso pasa a ser un límite que hay que declarar.

## Por dónde empezar hoy

1. `git pull`
2. Leer `docs/contrato.md`
3. Buscar tu nombre en `docs/plan_trabajo.md`
4. Firmar tus cláusulas, o decir en el grupo cuál no te cuadra

Cualquier duda, por aquí o al privado. Si algo de tu hoja no se entiende, pregúntame antes de cambiarlo.
