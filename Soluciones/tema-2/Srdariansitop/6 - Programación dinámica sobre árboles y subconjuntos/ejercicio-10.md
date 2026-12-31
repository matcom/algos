# Pregunta 10: 

**[implementar y medir]** Corre el `held_karp` de §9 en tu máquina con $n$ creciente. ¿Hasta qué $n$ termina en menos de un minuto? Mide la memoria máxima en ese $n$ (con `tracemalloc` o con el sistema operativo) y compárala con la que predice la tabla, $2^{n-1} n$ números. Después supón una implementación compilada cien veces más rápida por transición, con 8 bytes por número: ¿qué se acaba primero, un minuto o la memoria de tu máquina, y en qué $n$? Reescribe el código por capas, como en el ejercicio 8, y mide de nuevo.

---

## Modelo

Se corre el `held_karp` de §9, copiado tal cual, con matrices asimétricas al azar de pesos entre 1 y 50 (`distancias` del capítulo, semilla $n$). Por el ejercicio 8, hace exactamente $T(n) = (n-1)(n-2)\,2^{n-3}$ transiciones, y el script comprueba en cada corrida que su contador da ese valor. Su tabla `g` tiene $2^{n-1}$ filas de $n$ casillas: $2^{n-1} n$ números.

**Cómo se mide.** Cada corrida se hace en un proceso de Python aparte. El tiempo se toma con `perf_counter` alrededor de la llamada. La memoria es el pico del conjunto de trabajo del proceso (`PeakWorkingSetSize` de Windows), menos el de un proceso igual que no hace nada (16,6 MiB). Es memoria del sistema operativo, no solo la de los objetos de Python. Los tiempos son de una sola corrida en la máquina donde se corrió el script y varían entre corridas (en una corrida anterior, $n = 21$ tardó 44,3 s); los de abajo son los de `salida.txt`.

## ¿Hasta qué n termina en menos de un minuto?

| $n$ | 17 | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|
| segundos | 1,74 | 3,65 | 8,93 | 18,85 | **41,64** | 94,88 |

**El mayor es $n = 21$**, con 41,6 s; $n = 22$ ya tarda 94,9 s. Cada $n$ más multiplica el tiempo por algo más de 2, como corresponde a $T(n+1)/T(n) = 2n/(n-2)$: con $n = 21$ es $42/19 \approx 2{,}2$. El costo por transición se mantiene casi constante, entre 0,41 y 0,45 µs desde $n = 14$. En $n = 21$ son 418 ns por transición.

## La memoria en n = 21, contra 2ⁿ⁻¹ n números

La tabla de $n = 21$ tiene $2^{20} \cdot 21 = 22\,020\,096$ números. A 8 bytes por número serían 168 MiB. **Se midieron 250 MiB**, 1,5 veces la predicción, unos 12 bytes por número. La razón se mantiene parecida en todo el rango (por ejemplo, 120,5 MiB contra 80 MiB en $n = 20$, y 500,8 MiB contra 352 MiB en $n = 22$), así que la memoria crece como predice la tabla, $\Theta(2^n n)$, con una constante algo mayor que 8 bytes.

La constante es mayor porque una lista de Python no guarda los números, sino una referencia de 8 bytes a cada uno. A eso se suma la cabecera de cada una de las $2^{n-1}$ listas, y los objetos `int` de los valores que no comparte con otros (los infinitos y los enteros pequeños se comparten). Recuérdese también, del ejercicio 8, que solo la mitad de las casillas son estados: el resto se queda en `inf`.

## Una versión compilada cien veces más rápida

Se supone un costo por transición de $418 / 100 \approx 4{,}2$ ns, y 8 bytes por número para la tabla de $2^{n-1} n$ números. La máquina tiene 15,7 GiB de RAM.

| $n$ | 25 | 26 | 27 | 28 |
|---|---|---|---|---|
| tiempo | 9,7 s | 21,0 s | 45,6 s | 98,5 s |
| tabla | 3,12 GiB | 6,50 GiB | 13,50 GiB | 28,00 GiB |

**Los dos límites se cruzan en el mismo $n$, 28.** Con $n = 27$, la corrida tarda 45,6 s y la tabla, 13,5 GiB, cabe en los 15,7 GiB. Con $n = 28$, se pasa de un minuto (98,5 s) y la tabla, 28 GiB, ya no cabe. Las dos cantidades se multiplican por algo más de 2 con cada ciudad, así que avanzan al mismo ritmo y el empate no es casual: con una máquina el doble de rápida o el doble de grande, el límite se movería una sola ciudad.

En la práctica, **la memoria se acaba primero**. Los 13,5 GiB de $n = 27$ son el 86 % de toda la RAM, y el sistema operativo y los demás programas usan una parte. Así que ese $n$ probablemente no cabría en esta máquina, mientras que el tiempo, 45,6 s, sí está por debajo del minuto. Guardar solo los estados, $(n-1)\,2^{n-2}$ números, la mitad, devolvería una ciudad. La versión por capas, que sigue, ahorra más.

## La versión por capas

`held_karp_capas` recorre los conjuntos por tamaño con `itertools.combinations` y guarda solo dos diccionarios, la capa $k-1$ y la capa $k$, cada uno de la forma {máscara: fila de $n$ valores}. Es la recurrencia de §9, con los candidatos en el mismo orden. Solo devuelve el costo, no la gira (ejercicio 8, (b)). El script comprueba que coincide con `held_karp` y con `gira_fuerza_bruta` para $n = 2, \dots, 8$, y que da el mismo costo y el mismo número de transiciones que `held_karp` en cada $n$ medido.

| $n = 21$ | tiempo | memoria |
|---|---|---|
| tabla completa (§9) | 41,6 s | 250 MiB |
| por capas | 28,7 s | 109 MiB |

- **Memoria: 2,3 veces menos.** A lo más hay 352716 filas vivas a la vez (las dos capas centrales, con 10 y 11 ciudades), contra las 1048576 filas de la tabla, una razón de 3,0. La medida queda por debajo de esa razón. Es esperable, porque un diccionario gasta por fila más que una lista indexada por máscara, aunque el script no separa ese costo. Por el ejercicio 8, la ventaja crece como $\sqrt n$.
- **Tiempo: también baja**, de 41,6 s a 28,7 s, aunque las transiciones son exactamente las mismas. El código de §9 recorre las $n - 1$ ciudades para cada $(S, j)$ y pregunta si están en $S$. La versión por capas recorre directamente la tupla `elegido`, sin preguntar.

Con la versión por capas, el límite en Python sigue en $n = 21$, porque lo que manda es el tiempo. Para la versión compilada hipotética, las dos capas de $n = 28$ son menos de la quinta parte de la tabla. En el ejercicio 8, con $n = 20$, las dos capas ya eran el 35 % de los estados, la fracción baja con $n$, y los estados son la mitad de la tabla. Así que ocupan menos de $28/5 = 5{,}6$ GiB y caben. Entonces el límite pasa a ser el minuto, en $n = 28$.

**Conclusión.** En esta máquina, `held_karp` termina en menos de un minuto hasta $n = 21$ (41,6 s), con 250 MiB de pico, 1,5 veces los 168 MiB que predicen $2^{n-1} n$ números de 8 bytes. Compilado cien veces más rápido, con 8 bytes por número, el minuto y la RAM se agotan los dos en $n = 28$, aunque en la práctica la memoria aprieta antes. Por capas, la memoria en $n = 21$ baja a 109 MiB y el tiempo a 28,7 s, y la memoria deja de ser el límite.

## Código

`extra 10/generate.py` mide cada $n$ en un proceso aparte (`generate.py medir <versión> <n>`), lee el pico de memoria del proceso con `ctypes`, y para en el primer $n$ que pasa de 60 s. Después hace la extrapolación con el costo por transición medido en el $n$ mayor, y mide la versión por capas. Toda la salida queda en `salida.txt`; la corrida completa tarda unos 4 minutos.

**`fig1_tiempos.png` (hasta qué n).** Tiempos de las dos versiones en escala logarítmica, con la línea de un minuto.

**`fig2_memoria.png` (la memoria).** El pico de memoria medido de las dos versiones, contra la predicción $2^{n-1} n \cdot 8$ bytes.

**`fig3_compilado.png` (la versión compilada).** El tiempo extrapolado y el tamaño de la tabla, contra un minuto y la RAM de la máquina: los dos cruzan su límite entre $n = 27$ y $n = 28$. Respalda el análisis, pero no lo sustituye.
