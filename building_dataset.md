# Construcción del dataset

Este documento deja escrito, paso a paso, cómo se preparó el entorno para generar el banco de datos del proyecto. La propuesta científica está en `docs/ruben.md`. Aquí se anota lo que hay que tener instalado, los comandos usados, los problemas que aparecieron y la referencia verificable de cada paquete.

Hasta el 24 de diciembre de 2026 el entorno de generación ya quedó instalado y comprobado. Ese mismo día se generaron las primeras ráfagas 802.11g y se comprobó que salen muestras I/Q. La primera corrida completa de la semilla 0 se detuvo por un timeout de la fuente Wi-Fi. La segunda se detuvo porque el sistema cerró la terminal por presión de memoria. La tercera corrida de la semilla 0 terminó bien. Después terminaron también las semillas 1 y 2. La primera corrida de la semilla 3 se detuvo otra vez por presión de memoria. La segunda corrida de la semilla 3 terminó bien. Después terminaron también las semillas 4 a 10. Con eso quedó generado el banco de las 11 semillas. El 25 de diciembre se volvió a generar la semilla 0 con el código actual. El 26 de diciembre se volvieron a generar las semillas 1 y 2 con ese mismo código.

El banco se genera **semilla por semilla**. Primero sale completa la semilla 0. Cuando esa termina, sale la semilla 1, después la 2, y así hasta la 10. Cada semilla deja su propio banco. Una semilla no espera a que existan las demás.

Después de generar los datasets, el repositorio tiene que conservar todas las instrucciones para volver a generarlos. El banco pesado no se sube. Se suben la receta, el código, el entorno, las semillas, los comandos y el manifiesto de cada semilla.

## 1. Qué se va a generar

El banco principal no se descarga. Se genera, porque no hay una captura cubana abierta de 2,4 GHz con muestras I/Q y con el piso de ruido. WIRID queda para después, como prueba de realismo, y no entra al entrenamiento cubano.

La generación es híbrida, como cierra la sección 10 de `docs/ruben.md`:

1. `gr-ieee802-11` genera ráfagas 802.11g a 20 millones de muestras por segundo.
2. Python coloca esas ráfagas en la ventana de 3,2768 ms, con ocupación del 20–60 %.
3. Python añade silencio, canal vecino, corto alcance y ruido.
4. Python suma el ataque con la ganancia del INR.
5. Python calcula el espectrograma de 64 × 64 y guarda el `.npz`.

GNU Radio entra solo como fuente de la forma de onda Wi-Fi. El resto del experimento queda en Python, para poder repetir la semilla, el INR, las particiones y los metadatos.

El banco que está en disco se generó con la versión `1.1`. La receta cerrada el 27 de diciembre de 2026 es la `1.2` de `docs/ruben.md`, sección 10.7. El banco no se regenera todavía. Se regenera al final, cuando el resto de la propuesta ya esté unificado. Hasta entonces, los comandos, hashes y manifiestos de este documento describen el banco `1.1`.

## 2. Máquina donde se instaló

| Dato | Valor comprobado |
| :--- | :--- |
| Sistema | Ubuntu 22.04.5 LTS, 64 bits |
| Python de GNU Radio | `/usr/bin/python3`, versión 3.10.12 |
| Python que aparece al escribir `python3` | pyenv 3.9.7 |
| GNU Radio | 3.10.1.1 |
| Espejo de Ubuntu usado por `apt` | `http://cu.archive.ubuntu.com/ubuntu` |

En esta máquina `python3` no es el Python del sistema. GNU Radio de Ubuntu 22.04 usa Python 3.10. Por eso los comandos de este documento llaman a `/usr/bin/python3`.

## 3. Qué hace falta tener instalado

Hacen falta tres capas:

1. Paquetes de Ubuntu, instalados con `apt`.
2. El módulo `gr-foo`, compilado desde GitHub.
3. El módulo `gr-ieee802-11`, compilado desde GitHub.

`gr-ieee802-11` no está en los repositorios de Ubuntu. El README oficial pide instalar antes `gr-foo`.

No hace falta una radio, MATLAB, TorchSig ni Sionna. El README de `gr-ieee802-11` dice que el mismo código sirve para simular, sin hardware.

### 3.1 Paquetes de Ubuntu

Estos paquetes quedaron instalados en la máquina de trabajo:

| Paquete | Versión instalada | Para qué se usa | Referencia verificable |
| :--- | :--- | :--- | :--- |
| `gnuradio` | 3.10.1.1-2 | Motor de radio definida por software. Genera las ráfagas Wi-Fi. | https://packages.ubuntu.com/jammy/gnuradio |
| `gnuradio-dev` | 3.10.1.1-2 | Cabeceras y archivos CMake para compilar `gr-foo` y `gr-ieee802-11`. | https://packages.ubuntu.com/jammy/gnuradio-dev |
| `cmake` | 3.22.1-1ubuntu1.22.04.2 | Configura la compilación de los dos módulos. | https://packages.ubuntu.com/jammy/cmake |
| `pkg-config` | 0.29.2-1ubuntu3 | Localiza bibliotecas al compilar. | https://packages.ubuntu.com/jammy/pkg-config |
| `pybind11-dev` | 2.9.1-2 | Une el código C++ de GNU Radio con Python. | https://packages.ubuntu.com/jammy/pybind11-dev |
| `libboost-all-dev` | 1.74.0.3ubuntu7 | Bibliotecas Boost que pide la compilación. | https://packages.ubuntu.com/jammy/libboost-all-dev |
| `python3-dev` | 3.10.6-1~22.04.1 | Cabeceras de Python 3.10. | https://packages.ubuntu.com/jammy/python3-dev |
| `python3-numpy` | 1:1.21.5-1ubuntu22.04.1 | NumPy 1.21.5 del sistema. GNU Radio 3.10.1 se compiló con NumPy 1.x. | https://packages.ubuntu.com/jammy/python3-numpy |
| `python3-scipy` | 1.8.0-1exp2ubuntu1 | Cálculo científico del Python del sistema. | https://packages.ubuntu.com/jammy/python3-scipy |
| `python3-matplotlib` | 3.5.1-2build1 | Figuras del Python del sistema. | https://packages.ubuntu.com/jammy/python3-matplotlib |
| `python3-mako` | 1.1.3+ds1-2ubuntu0.2 | Plantillas que usa GNU Radio. | https://packages.ubuntu.com/jammy/python3-mako |
| `python3-yaml` | 5.4.1-1ubuntu1 | Lectura de archivos YAML de GNU Radio. | https://packages.ubuntu.com/jammy/python3-yaml |
| `python3-packaging` | 21.3-1 | Utilidades de empaquetado de Python. | https://packages.ubuntu.com/jammy/python3-packaging |
| `libsndfile1-dev` | 1.0.31-2ubuntu0.4 | Cabeceras de `libsndfile`. Sin este paquete no compilan `gr-foo` ni `gr-ieee802-11`. | https://packages.ubuntu.com/jammy/libsndfile1-dev |
| `libsndfile1` | 1.0.31-2ubuntu0.4 | Biblioteca de ejecución de `libsndfile`. | https://packages.ubuntu.com/jammy/libsndfile1 |
| `build-essential` | 12.9ubuntu3 | Compilador y `make`. Ya estaba instalado. | https://packages.ubuntu.com/jammy/build-essential |
| `git` | 1:2.34.1-1ubuntu1.18 | Clona los repositorios de GitHub. Ya estaba instalado. | https://packages.ubuntu.com/jammy/git |
| `g++` | 4:11.2.0-1ubuntu1 | Compilador de C++. Ya estaba instalado. | https://packages.ubuntu.com/jammy/g++ |

La ficha de Ubuntu 22.04 confirma que esa versión trae GNU Radio 3.10.1.1:

- Paquete fuente: https://packages.ubuntu.com/source/jammy/gnuradio
- Launchpad, Jammy: https://launchpad.net/ubuntu/+source/gnuradio
- Archivo `.deb` de amd64: http://archive.ubuntu.com/ubuntu/pool/universe/g/gnuradio/gnuradio_3.10.1.1-2_amd64.deb

La página oficial de instalación de GNU Radio es https://wiki.gnuradio.org/index.php/InstallingGR. Esa página indica `sudo apt install gnuradio` para Ubuntu 22.04 y anota la versión 3.10.1.1.

`libsndfile1-dev` en Jammy puede aparecer como `1.0.31-2ubuntu0.2` en la ficha de la versión original, y como `1.0.31-2ubuntu0.4` si `apt` toma la actualización de seguridad. En esta máquina quedó `1.0.31-2ubuntu0.4`.

### 3.2 Módulos compilados desde GitHub

| Módulo | Rama | Commit instalado | Fecha del commit | Referencia verificable |
| :--- | :--- | :--- | :--- | :--- |
| `gr-foo` | `maint-3.10` | `4c2a471b0453b9dca669b2d9dfcbfba6278741d7` | 30 de enero de 2025 | https://github.com/bastibl/gr-foo |
| `gr-ieee802-11` | `maint-3.10` | `ad0598e4a874f4b8e1f391a1e0323e80df2b34ff` | 19 de mayo de 2026 | https://github.com/bastibl/gr-ieee802-11 |

Las ramas `maint-3.10` se eligen porque GNU Radio instalado es 3.10. El README de ambos repositorios dice que `maint-3.10` corresponde a GNU Radio 3.10.

Descarga directa del código usado:

- `gr-foo`, rama `maint-3.10`: https://github.com/bastibl/gr-foo/tree/maint-3.10
- `gr-foo`, commit instalado: https://github.com/bastibl/gr-foo/commit/4c2a471b0453b9dca669b2d9dfcbfba6278741d7
- `gr-ieee802-11`, rama `maint-3.10`: https://github.com/bastibl/gr-ieee802-11/tree/maint-3.10
- `gr-ieee802-11`, commit instalado: https://github.com/bastibl/gr-ieee802-11/commit/ad0598e4a874f4b8e1f391a1e0323e80df2b34ff
- README de instalación de `gr-foo`: https://raw.githubusercontent.com/bastibl/gr-foo/maint-3.10/README.md
- README de instalación de `gr-ieee802-11`: https://raw.githubusercontent.com/bastibl/gr-ieee802-11/maint-3.10/README.md

El artículo que presenta el receptor OFDM 802.11 a/g/p es:

Bloessl, B., Segata, M., Sommer, C., & Dressler, F. (2013). *An IEEE 802.11a/g/p OFDM Receiver for GNU Radio*. ACM SIGCOMM SRIF workshop. DOI: https://doi.org/10.1145/2491246.2491248

Los clones quedaron en:

- `/home/nebur02/src/gr-foo`
- `/home/nebur02/src/gr-ieee802-11`

La instalación dejó los módulos en:

- `/usr/local/lib/python3.10/dist-packages/foo`
- `/usr/local/lib/python3.10/dist-packages/ieee802_11`
- `/usr/local/lib/x86_64-linux-gnu/libgnuradio-foo.so`
- `/usr/local/lib/x86_64-linux-gnu/libgnuradio-ieee802_11.so`
- `/usr/local/share/gnuradio/examples/ieee802_11/`

## 4. Paso a paso de la instalación

Todos los comandos de GNU Radio se ejecutan con `PYTHONNOUSERSITE=1`. El motivo está en la sección 5.1.

### 4.1 Actualizar la lista de paquetes

```bash
sudo apt update
```

### 4.2 Instalar GNU Radio y las herramientas de compilación

```bash
sudo apt install -y gnuradio gnuradio-dev cmake pkg-config pybind11-dev \
  libboost-all-dev python3-dev python3-numpy python3-scipy python3-matplotlib \
  python3-mako python3-yaml python3-packaging
```

En esta máquina esa instalación descargó del orden de 190 MB y ocupó alrededor de 1,1 GB en disco, con las dependencias que `apt` añade solo.

### 4.3 Comprobar GNU Radio

```bash
gnuradio-config-info --version
```

Tiene que salir `3.10.1.1`.

La importación desde Python se hace así:

```bash
export PYTHONNOUSERSITE=1
/usr/bin/python3 -c "from gnuradio import gr; print(gr.version())"
```

Tiene que salir `3.10.1.1`.

### 4.4 Instalar `libsndfile` de desarrollo

Este paso no estaba en la primera lista. Hizo falta después del primer intento de compilación. Ver la sección 5.2.

```bash
sudo apt install -y libsndfile1-dev
```

En esta máquina `apt` descargó 1 628 kB.

### 4.5 Compilar e instalar `gr-foo`

```bash
export PYTHONNOUSERSITE=1

mkdir -p ~/src
cd ~/src
git clone https://github.com/bastibl/gr-foo.git
cd gr-foo
git checkout maint-3.10
sudo rm -rf build
mkdir build
cd build
cmake ..
make -j"$(nproc)"
sudo make install
sudo ldconfig
```

`cmake` tiene que encontrar `sndfile`. En esta máquina salió:

```text
-- Found SNDFILE: /usr/lib/x86_64-linux-gnu/libsndfile.so
```

El aviso de UHD puede aparecer. UHD sirve para una radio USRP. Esta etapa genera en simulación, así que ese aviso no detiene el trabajo. El aviso de Doxygen tampoco hace falta: solo afecta la documentación del módulo.

### 4.6 Compilar e instalar `gr-ieee802-11`

```bash
export PYTHONNOUSERSITE=1

cd ~/src
git clone https://github.com/bastibl/gr-ieee802-11.git
cd gr-ieee802-11
git checkout maint-3.10
sudo rm -rf build
mkdir build
cd build
cmake ..
make -j"$(nproc)"
sudo make install
sudo ldconfig
```

`sudo rm -rf build` se usa porque `sudo make install` puede dejar archivos de `root` dentro de `build`. Un `rm -rf` normal falló en esta máquina con `Permission denied`.

### 4.7 Comprobar los dos módulos

```bash
export PYTHONNOUSERSITE=1
/usr/bin/python3 -c "import foo, ieee802_11; print('gr-foo y gr-ieee802-11 ok')"
```

El 24 de diciembre de 2026 esa comprobación salió bien:

```text
gnuradio 3.10.1.1
foo /usr/local/lib/python3.10/dist-packages/foo/__init__.py
ieee802_11 /usr/local/lib/python3.10/dist-packages/ieee802_11/__init__.py
gr-foo y gr-ieee802-11 ok
```

### 4.8 Memoria compartida

El README de `gr-ieee802-11` pide subir `kernel.shmmax` porque el transmisor guarda la trama completa antes de procesarla. En esta máquina el valor ya era:

```text
18446744073692774399
```

Ese valor se lee con:

```bash
cat /proc/sys/kernel/shmmax
```

En esta PC no hizo falta cambiarlo. En otra máquina, si el valor es el antiguo de 32 MB, el README indica:

```bash
sudo sysctl -w kernel.shmmax=2147483648
```

## 5. Problemas que aparecieron y cómo se resolvieron

### 5.1 GNU Radio no importaba por NumPy 2

`gnuradio-config-info --version` ya devolvía `3.10.1.1`, pero esta orden fallaba:

```bash
/usr/bin/python3 -c "from gnuradio import gr; print(gr.version())"
```

El error decía que un módulo compilado con NumPy 1.x no puede correr con NumPy 2.0.2.

La causa fue esta:

- `apt` instaló `python3-numpy` 1.21.5 en `/usr/lib/python3/dist-packages/numpy`.
- `/usr/bin/python3` carga primero los paquetes de usuario.
- En esta cuenta, NumPy 2.0.2 está en `/home/nebur02/.local/lib/python3.10/site-packages/numpy`.

GNU Radio 3.10.1 de Ubuntu se compiló con NumPy 1.x. Por eso hay que ocultar los paquetes de usuario cuando se usa GNU Radio:

```bash
export PYTHONNOUSERSITE=1
```

Con esa variable, Python usa NumPy 1.21.5 del sistema y GNU Radio importa bien.

No se bajó el NumPy 2 de `~/.local`. En esa misma carpeta hay TensorFlow, pandas, SciPy y Matplotlib de usuario, y esos paquetes usan NumPy 2. `PYTHONNOUSERSITE=1` vale solo para la terminal donde se exporta.

El `python3` de pyenv 3.9.7 no se usa para GNU Radio.

### 5.2 Faltaba `libsndfile1-dev`

El primer `cmake` de `gr-foo` y de `gr-ieee802-11` falló con:

```text
No package 'sndfile' found
Could NOT find SNDFILE
Target "foo_python" links to target "sndfile::sndfile" but the target was not found
cannot find -lsndfile::sndfile
```

En la máquina estaba `libsndfile1`, la biblioteca para ejecutar programas, y faltaba `libsndfile1-dev`, que hace falta para compilar. Después de instalar `libsndfile1-dev`, `cmake` encontró `sndfile` y la compilación terminó.

### 5.3 `gr-foo` quedó sin instalar en el primer intento

La primera compilación de `gr-foo` falló por `libsndfile`. Después se recompiló `gr-ieee802-11` y ese módulo sí se instaló. La comprobación `import foo, ieee802_11` falló con `No module named 'foo'`, porque `gr-foo` todavía no estaba instalado.

`gr-ieee802-11` depende de `gr-foo`. El orden correcto es: primero `gr-foo`, después `gr-ieee802-11`, y al final la importación conjunta.

### 5.4 El bloque de comandos siguió aunque `cmake` había fallado

Si se pegan varios comandos juntos, la terminal sigue aunque `cmake` o `make` fallen. Cada bloque de esta guía se ejecuta por separado. Si `cmake` no termina con `Generating done`, o si `make` no llega a `Built target`, hay que parar y leer el error.

## 6. Comprobación rápida en una terminal nueva

```bash
export PYTHONNOUSERSITE=1
gnuradio-config-info --version
/usr/bin/python3 -c "from gnuradio import gr; import foo, ieee802_11, numpy; print(gr.version()); print(numpy.__version__, numpy.__file__); print('ok')"
```

La salida esperada en esta máquina es:

```text
3.10.1.1
3.10.1.1
1.21.5 /usr/lib/python3/dist-packages/numpy/__init__.py
ok
```

## 7. Otras referencias oficiales usadas

| Recurso | Referencia verificable |
| :--- | :--- |
| Sitio de GNU Radio | https://www.gnuradio.org/ |
| Guía de instalación de GNU Radio | https://wiki.gnuradio.org/index.php/InstallingGR |
| Código fuente de GNU Radio | https://github.com/gnuradio/gnuradio |
| Repositorio Ubuntu de GNU Radio en Launchpad | https://launchpad.net/ubuntu/+source/gnuradio |
| Buscador de paquetes de Ubuntu 22.04 | https://packages.ubuntu.com/jammy/ |
| Espejo Ubuntu usado en esta máquina | http://cu.archive.ubuntu.com/ubuntu |
| Archivo principal de Ubuntu | http://archive.ubuntu.com/ubuntu |
| Proyecto WIME, de `gr-ieee802-11` | https://www.wime-project.net/ |
| Propuesta del dataset | `docs/ruben.md` |

WIRID, cuando se use más adelante, se descarga desde Zenodo. DOI: https://doi.org/10.5281/zenodo.10456777. Ese banco no forma parte de la instalación de este apartado.

## 8. Paso 1: primeras ráfagas 802.11g e I/Q

El 24 de diciembre de 2026 se comprobó que `gr-ieee802-11` genera ráfagas 802.11g en simulación y que esas ráfagas salen como muestras I/Q. Esta prueba no arma todavía las ventanas del banco. Solo demuestra que la fuente de Wi-Fi entrega la forma de onda que pide `docs/ruben.md`.

### 8.1 Por qué hizo falta un bloque extra

`wifi_tx.grc` está pensado para una radio. En esta etapa no hay radio. El transmisor útil está dentro de `wifi_phy_hier.grc`, el bloque jerárquico de la capa física. El README de `gr-ieee802-11` dice que ese bloque no queda instalado con el módulo: hay que compilarlo desde el ejemplo oficial.

En esta máquina se compiló así:

```bash
export PYTHONNOUSERSITE=1
mkdir -p /tmp/wifi_phy_hier_build
/usr/bin/grcc -o /tmp/wifi_phy_hier_build \
  /usr/local/share/gnuradio/examples/ieee802_11/wifi_phy_hier.grc
```

`grcc` dejó `wifi_phy_hier.py`. Esa copia quedó en `scripts/wifi_phy_hier.py`, para que la prueba se pueda repetir sin volver a abrir GNU Radio Companion.

Referencias:

- Ejemplo oficial: `/usr/local/share/gnuradio/examples/ieee802_11/wifi_phy_hier.grc`
- README de instalación: https://raw.githubusercontent.com/bastibl/gr-ieee802-11/maint-3.10/README.md
- El README indica comprobar la simulación con `wifi_loopback`. Esa prueba usa 10 millones de muestras por segundo. Aquí se pidió 20 millones, porque ese es el muestreo del canal de 20 MHz.

### 8.2 Cómo se generaron las ráfagas

La prueba está en `scripts/probe_wifi_iq.py`. El flujo es este:

1. `foo.random_periodic_msg_source` entrega una carga de aplicación.
2. `ieee802_11.mac` añade la cabecera de 24 bytes y el FCS de 4 bytes. Por eso la PSDU mide 28 bytes más que la carga de aplicación.
3. `wifi_phy_hier` transmite en QPSK 1/2, con ancho de 20 MHz y frecuencia declarada de 2437 MHz.
4. Las muestras I/Q se guardan en un archivo `complex64`, en banda base.

La entrada de recepción de `wifi_phy_hier` se alimentó con ceros, igual que hace `wifi_tx.grc` con su fuente de ceros. No se usó radio.

Se pidieron tres casos, los dos extremos de duración de `docs/ruben.md` y una repetición corta:

| Archivo | PSDU | Carga de aplicación | Mensajes |
| :--- | :--- | :--- | :--- |
| `data/probe/rafaga_100us.c64` | 117 bytes | 89 bytes | 1 |
| `data/probe/rafaga_800us.c64` | 1 167 bytes | 1 139 bytes | 1 |
| `data/probe/tres_rafagas_100us.c64` | 117 bytes | 89 bytes | 3 |

Comando usado:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/probe_wifi_iq.py
```

### 8.3 Qué salió

La prueba terminó bien. Python leyó los archivos con `numpy.fromfile(..., dtype=np.complex64)`.

| Medida | Ráfaga corta | Ráfaga larga | Tres ráfagas cortas |
| :--- | :--- | :--- | :--- |
| Muestras I/Q | 2 001 | 16 001 | 6 003 |
| Bytes del archivo | 16 008 | 128 008 | 48 024 |
| Duración a 20 millones/s | 100,05 µs | 800,05 µs | 300,15 µs |
| Ráfagas | 1 de 2 001 | 1 de 16 001 | 3 de 2 001 |
| std(I) | 0,7154 | 0,7097 | 0,7083 |
| std(Q) | 0,7007 | 0,7029 | 0,7037 |
| Ancho ocupado aproximado, a −10 dB | 16,57 MHz | 16,51 MHz | 16,52 MHz |
| Primera muestra | 0,204124 + 0,204124 j | igual | igual |

`docs/ruben.md` espera 100 µs para una PSDU de 117 bytes y 800 µs para una de 1 167 bytes. A 20 millones de muestras por segundo, esas duraciones serían 2 000 y 16 000 muestras. `gr-ieee802-11` entregó una muestra más en cada trama: 2 001 y 16 001. Esa muestra extra ya está en `ieee802_11.payload_to_samples()`, que calcula `símbolos × 80 + 1`. El generador del banco tiene que usar el número real de muestras de cada ráfaga.

El ancho ocupado de unos 16,5 MHz coincide con el OFDM de 802.11g de 20 MHz, que ocupa unos 16,25 MHz. I y Q tienen variación, las muestras son finitas y la potencia media queda cerca de 1.

El resumen de la corrida quedó en `data/probe/probe_summary.txt`.

### 8.4 Problemas de este paso

El bloque jerárquico no venía instalado. Sin `wifi_phy_hier.py`, el transmisor de simulación no se puede armar desde Python.

La primera corrida se quedó colgada. `foo.random_periodic_msg_source` puede pedir el cierre del flujo al terminar los mensajes, pero en este grafo de Python la fuente de ceros de recepción sigue entregando muestras y `tb.wait()` no vuelve. La prueba ahora espera a que el archivo tenga las muestras esperadas y después llama a `tb.stop()`.

Si se piden varias tramas seguidas, el transmisor las entrega pegadas. No hay hueco de potencia entre una y otra. En el banco, esos huecos los tiene que poner Python al colocar las ráfagas en la ventana.

## 9. Primera corrida de la semilla 0 y el timeout

El 24 de diciembre de 2026 se lanzó la semilla 0 con:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
bash scripts/generar_semilla_0.sh
```

La corrida terminó las 6 000 ventanas de entrenamiento, estimó el piso, guardó el entrenamiento y las 2 000 ventanas de validación. Después, al generar las ventanas normales de prueba, se detuvo en la ventana 2 000 de 3 060 con este error:

```text
TimeoutError: no salieron 11281 muestras I/Q para PSDU 813
```

Esa corrida usaba `wifi_phy_hier`, el mismo bloque jerárquico de la prueba de I/Q. Ese bloque incluye la cadena de recepción. En una prueba corta las ráfagas salen. En una corrida larga, con miles de tramas, el flujo se puede atascar y `wifi.generate()` espera las muestras hasta agotar el tiempo.

La fuente del banco quedó en `scripts/wifi_source.py`. Ahora arma solo la cadena de transmisión de `wifi_phy_hier`, deja los mismos búferes mínimos del bloque oficial, y si una trama no sale reinicia el flujo y reintenta. La recepción no hace falta para generar el banco.

Después del cambio se comprobó:

1. PSDU 117, 813 y 1 167 entregan 2 001, 11 281 y 16 001 muestras.
2. 40 000 ráfagas seguidas, con PSDU al azar entre 117 y 1 167, terminaron a unas 128 ráfagas por segundo.
3. `generate_dataset.py --seed 0 --smoke` terminó en 7,2 s.

La carpeta incompleta `data/banks/seed_00/` se borró. La semilla 0 hay que volver a generarla desde cero.

## 10. Segunda corrida de la semilla 0 y el corte por memoria

Después de corregir la fuente Wi-Fi se volvió a lanzar la semilla 0, con Cursor cerrado. La corrida empezó a las 15:44. A las 15:50 ya estaban las 6 000 ventanas de entrenamiento y el piso. A las 15:51, mientras se guardaban los espectrogramas de entrenamiento, `systemd-oomd` mató la terminal de GNOME:

```text
systemd-oomd: Killed .../app-org.gnome.Terminal.slice/... due to memory pressure
for /user.slice/user-1000.slice/user@1000.service being 50.60% > 50.00% for > 20s
```

En ese momento no había otra aplicación pesada abierta. El corte lo produjo el propio generador. Esta máquina tiene 7,5 GB de RAM y 2 GB de intercambio. Al guardar el entrenamiento quedaban abiertos a la vez:

- `train_iq_build.npy`, unos 3 GB
- `train_noise.npy`, unos 3 GB
- una copia nueva `train_iq.npy`, otros 3 GB

Esos tres archivos no caben holgados en 7,5 GB. El sistema empezó a recuperar memoria, la presión pasó del 50 % y se cerró la terminal. El banco quedó a medias: 1 221 de 6 000 espectrogramas de entrenamiento, sin validación, sin prueba y sin manifiesto.

El generador ya no copia el I/Q de entrenamiento. Calcula los espectrogramas sobre `train_iq_build.npy` y después renombra ese archivo a `train_iq.npy`. Validación y prueba normal escriben I/Q y espectrograma en la misma pasada. Los mapas de memoria se cierran cuando dejan de hacer falta.

Después del cambio, `generate_dataset.py --seed 0 --smoke` terminó bien. La semilla 0 completa hay que volver a generarla desde cero, otra vez con Cursor cerrado.

## 11. Tercera corrida de la semilla 0

El 24 de diciembre de 2026, a las 16:02, se volvió a lanzar la semilla 0 con el generador ya corregido. Terminó a las 16:28, en 1 522 s, unos 25 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_00/` con 7,5 GB y el manifiesto `manifests/seed_00.json`. Las particiones coinciden con la receta:

| Partición | Ventanas | Contenido |
| :--- | :--- | :--- |
| train | 6 000 | solo normal |
| val | 2 000 | solo normal |
| test_normal | 3 060 | solo normal |
| dev_ataques | 300 | tono y banda ancha, −10, −5 y 0 dB |
| test_attack | 2 940 | 6 familias × 7 INR × 70 |

Los hashes del manifiesto coinciden con los archivos. El banco pesado no se sube al repositorio.

Esa tercera corrida usó el generador de las 16:02, anterior al último cambio de memoria de las 23:01. El 25 de diciembre de 2026, a las 23:08, se volvió a generar la semilla 0 con el código actual. Terminó a las 23:26, en 1 116 s, unos 19 minutos. No hubo timeout ni corte por memoria. Los hashes coinciden con los de la corrida del 24 de diciembre: el último cambio no alteró el banco de la semilla 0.

## 12. Semilla 1

El 24 de diciembre de 2026, a las 17:05, se lanzó la semilla 1. Terminó a las 17:28, en 1 414 s, unos 24 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_01/` con 7,5 GB y el manifiesto `manifests/seed_01.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 1 es distinto del de la semilla 0: cambian el piso, el ruido de captura y el I/Q de entrenamiento.

Esa corrida usó el generador anterior al último cambio de memoria de las 23:01. El 25 de diciembre de 2026, a las 23:55, se volvió a generar la semilla 1 con el código actual. Terminó el 26 de diciembre a las 00:14, en 1 183 s, unos 20 minutos. No hubo timeout ni corte por memoria. La mezcla de entrenamiento quedó igual que el 24 de diciembre: 1 166 de silencio, 4 223 de Wi-Fi y 611 de Wi-Fi con corto alcance.

## 13. Semilla 2

El 24 de diciembre de 2026, a las 21:52, se lanzó la semilla 2. Terminó a las 22:15, en 1 340 s, unos 22 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_02/` con 7,5 GB y el manifiesto `manifests/seed_02.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 2 es distinto de los de las semillas 0 y 1.

Esa corrida usó el generador anterior al último cambio de memoria. El 26 de diciembre de 2026 se volvió a generar la semilla 2 con el código actual. El manifiesto actual, `manifests/seed_02.json`, quedó escrito a las 00:55. La corrida duró 1 499 s, unos 25 minutos, según `elapsed_s` de ese manifiesto.

## 14. Primera corrida de la semilla 3 y otro corte por memoria

El 24 de diciembre de 2026, a las 22:26, se lanzó la semilla 3. A las 22:37 ya estaban las 6 000 ventanas de entrenamiento y el piso. A las 22:38, mientras se guardaban los espectrogramas de entrenamiento, `systemd-oomd` mató otra vez la terminal:

```text
systemd-oomd: Killed ... due to memory pressure
for /user.slice/.../user@1000.service being 76.37% > 50.00% for > 20s
```

El banco quedó a medias: 1 426 de 6 000 espectrogramas de entrenamiento, sin `train_iq.npy`, sin validación, sin prueba y sin manifiesto. En ese momento ya estaban en disco las semillas 0, 1 y 2. El generador todavía dejaba mapeado `train_noise.npy`, unos 3 GB, mientras leía el I/Q de entrenamiento.

Después de ese corte, el generador cierra el ruido de entrenamiento antes de armar los espectrogramas, y suelta las páginas ya escritas. El ruido se vuelve a abrir solo en `dev_ataques`. Al empezar una semilla suelta la caché de los bancos anteriores. Al terminar suelta la caché de esa semilla. Así se pueden correr semillas seguidas sin dejar 7,5 GB de cada banco ocupando RAM. `generate_dataset.py --seed 3 --smoke` terminó bien. La semilla 3 hay que volver a generarla desde cero.

## 15. Segunda corrida de la semilla 3

El 24 de diciembre de 2026 se volvió a lanzar la semilla 3 con el generador que suelta la caché. Terminó a las 23:36, en 1 153 s, unos 19 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_03/` con 7,5 GB y el manifiesto `manifests/seed_03.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 3 es distinto de los de las semillas 0, 1 y 2.

## 16. Semilla 4

El 24 de diciembre de 2026, a las 23:56, se lanzó la semilla 4. Terminó el 25 de diciembre a las 00:17, en 1 236 s, unos 21 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_04/` con 7,5 GB y el manifiesto `manifests/seed_04.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 4 es distinto de los de las semillas 0, 1, 2 y 3.

## 17. Semilla 5

El 25 de diciembre de 2026, a las 14:37, se lanzó la semilla 5. Terminó a las 14:58, en 1 312 s, unos 22 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_05/` con 7,5 GB y el manifiesto `manifests/seed_05.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 5 es distinto de los de las semillas 0, 1, 2, 3 y 4.

## 18. Semilla 6

El 25 de diciembre de 2026, a las 15:10, se lanzó la semilla 6. Terminó a las 15:32, en 1 357 s, unos 23 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_06/` con 7,5 GB y el manifiesto `manifests/seed_06.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 6 es distinto de los de las semillas 0, 1, 2, 3, 4 y 5.

## 19. Semilla 7

El 25 de diciembre de 2026, a las 15:57, se lanzó la semilla 7. Terminó a las 16:20, en 1 379 s, unos 23 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_07/` con 7,5 GB y el manifiesto `manifests/seed_07.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 7 es distinto de los de las semillas 0, 1, 2, 3, 4, 5 y 6.

## 20. Semilla 8

El 25 de diciembre de 2026, a las 16:53, se lanzó la semilla 8. Terminó a las 17:15, en 1 337 s, unos 22 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_08/` con 7,5 GB y el manifiesto `manifests/seed_08.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 8 es distinto de los de las semillas 0, 1, 2, 3, 4, 5, 6 y 7.

## 21. Semilla 9

El 25 de diciembre de 2026, a las 18:08, se lanzó la semilla 9. Terminó a las 18:32, en 1 426 s, unos 24 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_09/` con 7,5 GB y el manifiesto `manifests/seed_09.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 9 es distinto de los de las semillas 0 a 8.

## 22. Semilla 10

El 25 de diciembre de 2026, a las 22:08, se lanzó la semilla 10. Terminó a las 22:33, en 1 444 s, unos 24 minutos. No hubo timeout ni corte por memoria.

Quedó `data/banks/seed_10/` con 7,5 GB y el manifiesto `manifests/seed_10.json`. Las particiones coinciden con la receta: 6 000 de entrenamiento, 2 000 de validación, 3 060 normales de prueba, 300 de desarrollo y 2 940 de prueba con ataque. Los hashes coinciden con los archivos. El banco de la semilla 10 es distinto de los de las semillas 0 a 9.

Con esta corrida quedaron generadas y revisadas las 11 semillas, de la 0 a la 10.

## 23. Cómo se generan las semillas

El banco no se genera de una sola vez. Se genera una semilla completa, se revisa, y después se pasa a la siguiente.

Orden:

1. Semilla 0, solo para elegir hiperparámetros.
2. Semilla 1.
3. Semilla 2.
4. Seguir igual hasta la semilla 10.

Cada comando genera todo lo de esa semilla: entrenamiento, validación, desarrollo y prueba. No se mezclan ventanas de dos semillas en la misma corrida.

Los comandos quedan así, con el Python de GNU Radio:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/generate_dataset.py --seed 0
/usr/bin/python3 scripts/generate_dataset.py --seed 1
/usr/bin/python3 scripts/generate_dataset.py --seed 2
```

También se puede usar un lanzador por semilla:

```bash
bash scripts/generar_semilla_0.sh
bash scripts/generar_semilla_1.sh
bash scripts/generar_semilla_2.sh
```

El mismo patrón sigue hasta `generar_semilla_10.sh`. Cada lanzador genera solo esa semilla.

## 24. Qué hay que dejar en el repositorio para replicar el banco

Después de generar los datasets, el repositorio tiene que dejar todas las instrucciones para volver a generarlos. No hace falta subir el banco completo. La receta científica de reproducción está en la sección 10.6 de `docs/ruben.md`.

Tiene que quedar:

1. La receta científica de `docs/ruben.md`.
2. Este documento, con el entorno, los comandos y los problemas.
3. El código del generador: `scripts/generate_dataset.py`, `scripts/wifi_source.py`, `scripts/wifi_phy_hier.py`, los lanzadores `scripts/generar_semilla_N.sh` y la versión `1.1`.
4. La configuración cerrada de `config/generator_v1.1.json`.
5. Un manifiesto por semilla, con conteos, piso estimado y hashes SHA-256.
6. El comprobador `scripts/verificar_hashes.py`.
7. Una muestra mínima para el informe: las tres figuras de `docs/figuras/` y la prueba de I/Q.
8. Un `.gitignore` que deje fuera `data/banks/`.

Lo que hay que fijar para repetir el banco cubano:

| Qué se fija | Valor |
| :--- | :--- |
| Semilla | Un entero de 0 a 10. Una corrida genera una sola semilla. |
| Ventana | 65 536 muestras, campo `window_samples` de `config/generator_v1.1.json`. |
| Solape entre ventanas | Nulo. |
| Solape de la STFT | Nulo. Tramos de 256, Hann. |
| Versión del generador | `1.1` |
| Python | `/usr/bin/python3`, con `PYTHONNOUSERSITE=1` |

Para replicar una semilla:

1. Instalar el entorno de las secciones 3 a 6.
2. Comprobar GNU Radio, los módulos y NumPy como en la sección 6.
3. Correr el comando de esa semilla, con la versión `1.1`:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/generate_dataset.py --seed 0
```

4. Comparar los hashes con el manifiesto. Si el banco ya está en disco, no hace falta regenerarlo para esa comparación:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/verificar_hashes.py --seed 0
```

Sin `--seed`, el comprobador revisa las 11 semillas. Lee `data/banks/` y `manifests/`. No regenera nada. En cada semilla compara 20 hashes SHA-256, el piso de `floor.npy` y el manifiesto de la carpeta con `manifests/seed_XX.json`. También comprueba que la configuración diga versión `1.1` y ventana de 65 536 muestras.

El 26 de diciembre de 2026 se corrió `scripts/verificar_hashes.py` sobre el banco ya generado. Las 11 semillas coincidieron: 220 hashes, 11 pisos y 11 pares de manifiestos. Esa corrida no regeneró ninguna semilla.

WIRID, si se usa después, se vuelve a descargar desde Zenodo. DOI: https://doi.org/10.5281/zenodo.10456777. No se remuestrea a 20 millones de muestras por segundo.

## 25. Qué queda pendiente

Las 11 semillas, de la 0 a la 10, ya quedaron generadas y revisadas. Las semillas 0, 1 y 2 ya se volvieron a generar con el código actual. El 26 de diciembre de 2026 se exploró el banco ya generado, sin regenerar ninguna semilla. La exploración está en la sección 13 de `docs/ruben.md`. Ese mismo día se comprobó la reproducción del banco ya escrito: semilla, ventana de 65 536, solape nulo, generador `1.1` y hashes. El procedimiento está en la sección 10.6 de `docs/ruben.md` y en la sección 24 de este documento. `scripts/verificar_hashes.py` encontró coincidencia en las 11 semillas. Las tres figuras del informe quedaron en `docs/figuras/`:

- `psd_normal_seed00.png`: PSD de silencio y de Wi-Fi, semilla 0, `train_iq.npy`, ventanas 7 y 0.
- `espectrograma_normal_seed00.png`: espectrograma de Wi-Fi, semilla 0, `train_spec.npy`, ventana 0.
- `espectrograma_ataque_debil_seed00.png`: ataque débil sobre silencio, semilla 0, `test_attack_spec.npy`, ventana 2591, INR 0 dB.

El resumen numérico está en `docs/figuras/exploracion_banco.json`. Se puede repetir con:

```bash
export PYTHONNOUSERSITE=1
cd "/home/nebur02/Documents/4to Año/Machine Learning/Proyecto/ML_Final_Project"
/usr/bin/python3 scripts/explorar_banco.py
```

Esa orden lee el banco. No lo regenera.

Todavía falta:

1. Regenerar las 11 semillas con el generador `1.2`, cuando el resto de la propuesta ya esté unificado. Las decisiones y el porqué están en `docs/ruben.md`, sección 10.7. Esa corrida cambia el código, `config/generator_v1.2.json`, los manifiestos, los hashes, la exploración y las figuras.
2. Dejar WIRID para el final, si hay tiempo.

Esos pasos se añadirán a este documento cuando se hagan.
