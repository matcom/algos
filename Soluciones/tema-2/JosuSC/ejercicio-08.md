# Ejercicio 8: Dinic contra push-relabel FIFO, medidos

> **Enunciado.** **[implementar y medir]** (capítulos 13 y 14) Corre Dinic (capítulo 13, §8) y push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14, §11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y cada algoritmo, di cuál de las cotas $O(E \sqrt V)$, $O(V^2 E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y explica por qué los conteos son más fiables que los segundos para comparar con las cotas.

Todo el código está en `pruebas/prueba_ejercicio_08.py` (biblioteca estándar; corre en menos de un segundo con Python 3.13). Los números de este documento salen de una corrida de ese archivo; los conteos son exactos y reproducibles, los tiempos cambian unos pocos por ciento de una corrida a otra.

## 1. Las dos implementaciones y qué cuentan

**Dinic** es el del capítulo 13, §8, sobre la red residual del capítulo 14, §2 (la arista $k$ y su inversa $k \oplus 1$): una BFS de niveles por fase y un flujo bloqueante con puntero de arista actual. Cuenta:

- **fases**: las BFS que encuentran a $t$;
- **aristas examinadas**: cada vez que la BFS mira una arista de la lista de un vértice, y cada vez que la búsqueda del flujo bloqueante mira la arista `ady[u][it[u]]`. Es exactamente lo que suma el Lema 4 del capítulo 13: $O(V + E)$ de la BFS, los pasos que llegan a $t$ y los que hacen avanzar un puntero.

**Push-relabel FIFO** es la descarga del capítulo 14, §9: los activos esperan en una cola; se descarga el primero empujando por su arista actual mientras sea admisible ($h(u) = h(v) + 1$ con capacidad residual) o avanzando el puntero si no lo es; cuando el puntero llega al final se reetiqueta a $1 + \min h(v)$ y el vértice vuelve **al final de la cola**, aunque le quede exceso. Las heurísticas son las del §11, escritas como en la función `mayor_etiqueta` del capítulo:

- **relabel global**: al empezar y cada $V$ reetiquetados, $h(v)$ pasa a la distancia residual de $v$ a $t$, o $V$ más la distancia a $s$, o $2V - 1$ si no llega a ninguno; solo se suben alturas, y el código comprueba con un `assert` que nunca tendría que bajar ninguna (el lema del §11);
- **gap**: se lleva cuántos vértices hay en cada altura menor que $V$; si un reetiquetado vacía la altura $k$, todos los que están entre $k$ y $V$ suben a $V + 1$.

Cuenta los **empujes** (saturantes y no saturantes), las **subidas de altura** separadas por su causa (reetiquetado, gap, relabel global) y las **aristas recorridas** (puntero, reetiquetados y las BFS del relabel global), que es su equivalente de las aristas examinadas.

**Correctitud antes de medir.** Las dos coinciden con el corte mínimo por fuerza bruta en 400 redes al azar de hasta 8 vértices (FIFO con y sin heurísticas, vigilando en cada descarga el invariante $h(u) \le h(v) + 1$ del capítulo 14, §3) y en 200 redes en capas chicas, y dan el mismo flujo entre sí en todas las redes medidas.

## 2. Las familias

| familia | construcción | $V$ y $E$ |
|---|---|---|
| **escaleras** | las de tamaños $1, \dots, k$ del capítulo 13, §12, con su orden de listas; todas las capacidades 1 | $V = k^2 + k + 2$, $E = 2k^2 + k$ |
| **embudo** | la del capítulo 14, §11: $4n$ aristas al azar de capacidad hasta 100, $n/4$ salidas de $s$ de capacidad 100 y solo 5 entradas a $t$ | $V = n$, $E \approx 4{,}25\,n$ |
| **capas** | $k$ capas de $w$ vértices, cada arista entre capas consecutivas con probabilidad $1/2$ y capacidad en $1..10$ (el generador del capítulo 13, §8), pero con las aristas de $s$ y hacia $t$ de capacidad 100 | $V = kw + 2$, $E \approx 2w + (k-1)w^2/2$ |

**Por qué las capas llevan capacidad 100 en $s$ y en $t$.** Con el generador del capítulo 13 tal cual, todas las capacidades en $1..10$, el cuello de botella son las aristas de $s$ y de $t$, el primer flujo bloqueante ya las satura, y Dinic termina **en una sola fase** en los tres tamaños que probé ($8 \times 10$, $12 \times 14$, $16 \times 20$; la tabla está al final de la salida de la prueba). Una familia donde la primera fase ya es la última no mide nada de lo que las cotas cuentan. Con $s$ y $t$ anchos el cuello queda en el medio, y Dinic necesita entre 2 y 7 fases.

## 3. Qué cota se aplica a cada uno

| | escaleras | embudo | capas |
|---|---|---|---|
| **Dinic** | $O(E\sqrt V)$: es una red unitaria (capacidades 1, una sola entrada en cada $x$ y una sola salida en cada $y$), teorema del capítulo 13, §12. También $O(V^2 E)$, más floja. | $O(V^2 E)$ (capítulo 13, §11). $O(E\sqrt V)$ **no** se aplica: hay capacidades mayores que 1. | $O(V^2 E)$, por lo mismo. |
| **FIFO** | $O(V^3)$ (capítulo 14, §9). También $O(V^2 E)$ del genérico (§8), más floja en redes ralas. Ninguna cota $O(E \sqrt V)$ está demostrada para push-relabel en el curso. | $O(V^3)$ | $O(V^3)$ |

Las heurísticas no cambian estas cotas (capítulo 14, §11): el relabel global y el gap respetan el invariante y no bajan alturas, así que la correctitud y la cuenta de operaciones se heredan; su propio costo se cuenta aparte. Con un relabel global cada $V$ reetiquetados son a lo sumo $2V$ llamadas de $O(V + E)$, $O(VE)$ en total, y el gap que recorre los $V$ vértices cuesta $O(V)$ por hueco, a lo sumo $O(V^3)$: los dos caben en $O(V^3)$.

Para "qué tan cerca", se divide cada conteo entre la expresión de la cota: si el cociente se queda **constante** al crecer el tamaño, la cota describe el crecimiento (es ajustada en esa familia); si **baja**, la cota es holgada, y lo que baja dice cuánto.

## 4. Resultados

### Escaleras

**Dinic**

| tamaño | $V$ | $E$ | flujo | fases | aristas examinadas | $\div E\sqrt V$ | $\div V^2E$ | ms |
|---|---|---|---|---|---|---|---|---|
| k=4 | 22 | 36 | 10 | 4 | 493 | 2,92 | 2,8·10⁻² | 0,1 |
| k=8 | 74 | 136 | 36 | 8 | 3 485 | 2,98 | 4,7·10⁻³ | 0,4 |
| k=16 | 274 | 528 | 136 | 16 | 25 453 | 2,91 | 6,4·10⁻⁴ | 2,5 |
| k=24 | 602 | 1 176 | 300 | 24 | 82 813 | 2,87 | 1,9·10⁻⁴ | 8,8 |
| k=32 | 1 058 | 2 080 | 528 | 32 | 192 461 | 2,84 | 8,3·10⁻⁵ | 18,8 |
| k=48 | 2 354 | 4 656 | 1 176 | 48 | 636 205 | 2,82 | 2,5·10⁻⁵ | 61,9 |

**FIFO con relabel global y gap**

| tamaño | empujes (no saturantes) | subidas (reetiquetado + gap + global) | aristas recorridas | $\div E\sqrt V$ | (empujes + reetiq.) $\div V^3$ | ms |
|---|---|---|---|---|---|---|
| k=4 | 60 (0) | 40 (20 + 0 + 20) | 266 | 1,58 | 7,5·10⁻³ | 0,1 |
| k=8 | 236 (0) | 208 (74 + 0 + 134) | 1 310 | 1,12 | 7,7·10⁻⁴ | 0,3 |
| k=16 | 946 (0) | 794 (274 + 0 + 520) | 5 167 | 0,59 | 5,9·10⁻⁵ | 1,3 |
| k=24 | 2 162 (0) | 1 754 (602 + 0 + 1 152) | 11 753 | 0,41 | 1,3·10⁻⁵ | 2,9 |
| k=32 | 3 822 (0) | 3 110 (1 058 + 0 + 2 052) | 20 802 | 0,31 | 4,1·10⁻⁶ | 5,1 |
| k=48 | 8 726 (0) | 6 963 (2 354 + 0 + 4 609) | 47 133 | 0,21 | 8,5·10⁻⁷ | 12,3 |

**Dinic alcanza su cota.** Hace exactamente $k$ fases, $0{,}99\sqrt V$ con $k = 48$, como predice el capítulo 13, §12, y por debajo de las dos cotas de fases ($2\sqrt V + 1$ del capítulo 13 y $\sqrt{2(V-2)} + 1$ del ejercicio 5, que la prueba verifica). Las aristas examinadas divididas entre $E\sqrt V$ se quedan **clavadas entre 2,8 y 3,0** en todos los tamaños: $O(E\sqrt V)$ no es solo una cota, es el crecimiento real en esta familia, con constante cercana a 3 (cada fase recorre la red unas 3 veces: la BFS, que mira las dos direcciones de cada arista, y la búsqueda del flujo bloqueante). La escalera fue construida en el capítulo 13 justamente para alcanzar la cota de fases, y alcanza también la de aristas. Contra $V^2E$ el cociente cae de $10^{-2}$ a $10^{-5}$: esa cota, que también vale, es holgada por un factor que crece como $V^{3/2}$.

**FIFO queda lejísimos de la suya.** Todos los empujes son saturantes (con capacidades 1 un empuje manda 1 unidad y llena la arista), las subidas son unas $3V$, y las aristas recorridas son unas **$10E$**, constantes por arista: medido, FIFO es **lineal** en esta familia. El cociente con $V^3$ baja hasta $10^{-6}$. El cociente con $E\sqrt V$ también baja (de 1,58 a 0,21), así que en las escaleras FIFO con heurísticas crece más despacio que Dinic. Ninguna cota del curso lo predice: el relabel global pone a cada vértice a su distancia exacta a $t$, y el exceso de cada escalera baja por su camino de aumento sin esperar a que las escaleras más cortas terminen, mientras que Dinic, por fases, completa una escalera por fase.

### Embudo

**Dinic**

| tamaño | $V$ | $E$ | flujo | fases | aristas examinadas | $\div E\sqrt V$ | $\div V^2E$ | ms |
|---|---|---|---|---|---|---|---|---|
| n=50 | 50 | 205 | 402 | 4 | 3 651 | 2,52 | 7,1·10⁻³ | 0,5 |
| n=100 | 100 | 425 | 530 | 4 | 7 600 | 1,79 | 1,8·10⁻³ | 0,8 |
| n=200 | 200 | 851 | 317 | 3 | 11 862 | 0,99 | 3,5·10⁻⁴ | 1,4 |
| n=400 | 400 | 1 696 | 517 | 4 | 30 386 | 0,90 | 1,1·10⁻⁴ | 3,7 |
| n=800 | 800 | 3 400 | 556 | 4 | 61 041 | 0,63 | 2,8·10⁻⁵ | 7,5 |
| n=1200 | 1 200 | 5 097 | 262 | 3 | 70 532 | 0,40 | 9,6·10⁻⁶ | 8,4 |

**FIFO con relabel global y gap**

| tamaño | empujes (no saturantes) | subidas (reetiquetado + gap + global) | aristas recorridas | $\div E\sqrt V$ | (empujes + reetiq.) $\div V^3$ | ms |
|---|---|---|---|---|---|---|
| n=50 | 189 (99) | 230 (102 + 43 + 85) | 3 429 | 2,37 | 2,3·10⁻³ | 0,5 |
| n=100 | 421 (249) | 483 (202 + 78 + 203) | 7 129 | 1,68 | 6,2·10⁻⁴ | 1,0 |
| n=200 | 776 (461) | 714 (333 + 0 + 381) | 10 870 | 0,90 | 1,4·10⁻⁴ | 1,7 |
| n=400 | 1 582 (921) | 1 422 (651 + 1 + 770) | 21 680 | 0,64 | 3,5·10⁻⁵ | 3,8 |
| n=800 | 3 460 (2 103) | 3 586 (1 530 + 737 + 1 319) | 47 745 | 0,50 | 9,7·10⁻⁶ | 8,6 |
| n=1200 | 5 568 (3 440) | 5 727 (2 513 + 0 + 3 214) | 86 266 | 0,49 | 4,7·10⁻⁶ | 15,1 |

**Las dos cotas son holgadísimas.** Dinic hace entre 3 y 4 fases en todos los tamaños, contra las $V - 1$ que permite el corolario del Lema 3, y examina entre 14 y 18 aristas por arista: lineal en $E$. El cociente con $V^2E$ baja de $7 \cdot 10^{-3}$ a $10^{-5}$, como $1/V^2$. FIFO también es lineal (entre 13 y 17 aristas recorridas por arista, entre $3{,}5$ y 5 subidas por vértice), y el cociente con $V^3$ baja de $2 \cdot 10^{-3}$ a $5 \cdot 10^{-6}$. Las heurísticas hacen su trabajo: el capítulo 14 midió que sin ellas mayor etiqueta hace unas $1{,}5\,V^2$ operaciones en esta misma familia, casi todas para devolver el exceso a $s$ escalón por escalón; aquí las subidas son $O(V)$, y entre un tercio y algo más de la mitad las hace el relabel global de un golpe. El gap dispara a veces (737 subidas con $n = 800$) y a veces nada: depende de si la red residual deja una altura vacía antes de que el relabel global la reordene.

### Capas (cuello de botella en el medio)

**Dinic**

| tamaño | $V$ | $E$ | flujo | fases | aristas examinadas | $\div E\sqrt V$ | $\div V^2E$ | ms |
|---|---|---|---|---|---|---|---|---|
| 4x5 | 22 | 54 | 72 | 2 | 595 | 2,35 | 2,3·10⁻² | 0,1 |
| 6x8 | 50 | 155 | 88 | 3 | 2 199 | 2,01 | 5,7·10⁻³ | 0,3 |
| 8x10 | 82 | 371 | 206 | 5 | 8 553 | 2,55 | 3,4·10⁻³ | 1,1 |
| 12x14 | 170 | 1 105 | 397 | 7 | 34 569 | 2,40 | 1,1·10⁻³ | 4,0 |
| 16x20 | 322 | 3 032 | 800 | 6 | 85 686 | 1,57 | 2,7·10⁻⁴ | 10,3 |
| 20x28 | 562 | 7 585 | 1 730 | 6 | 204 034 | 1,13 | 8,5·10⁻⁵ | 25,1 |

**FIFO con relabel global y gap**

| tamaño | empujes (no saturantes) | subidas (reetiquetado + gap + global) | aristas recorridas | $\div E\sqrt V$ | (empujes + reetiq.) $\div V^3$ | ms |
|---|---|---|---|---|---|---|
| 4x5 | 77 (30) | 40 (16 + 4 + 20) | 388 | 1,53 | 8,7·10⁻³ | 0,1 |
| 6x8 | 228 (105) | 95 (38 + 9 + 48) | 1 106 | 1,01 | 2,1·10⁻³ | 0,2 |
| 8x10 | 568 (226) | 189 (85 + 6 + 98) | 3 942 | 1,17 | 1,2·10⁻³ | 0,6 |
| 12x14 | 2 090 (924) | 660 (340 + 0 + 320) | 18 942 | 1,31 | 4,9·10⁻⁴ | 2,7 |
| 16x20 | 5 296 (1 781) | 1 318 (644 + 6 + 668) | 52 591 | 0,97 | 1,8·10⁻⁴ | 7,2 |
| 20x28 | 11 335 (3 129) | 2 098 (1 141 + 97 + 860) | 127 203 | 0,71 | 7,0·10⁻⁵ | 16,5 |

**Otra vez muy por debajo.** Dinic hace entre 2 y 7 fases y entre 11 y 31 aristas examinadas por arista; el cociente con $V^2E$ baja de $2 \cdot 10^{-2}$ a $10^{-4}$. FIFO recorre entre 7 y 17 aristas por arista y sube entre 2 y 4 alturas por vértice; contra $V^3$ el cociente baja de $10^{-2}$ a $7 \cdot 10^{-5}$. En las dos tablas el cociente con $E\sqrt V$ (que aquí **no** es una cota de ninguno) se mantiene entre 0,7 y 2,6: en esta familia los dos crecen más o menos como $E\sqrt V$ o más despacio, muy lejos de sus cotas.

![Conteos contra tamaño en las tres familias](Ilustraciones/ejercicio-08-conteos.png)

### Resumen de la comparación

| familia | algoritmo | cota que se aplica | cociente medido al crecer | veredicto |
|---|---|---|---|---|
| escaleras | Dinic | $O(E\sqrt V)$ | constante, $\approx 2{,}85$ | **ajustada**: la familia la alcanza |
| escaleras | FIFO | $O(V^3)$ | de $7{,}5 \cdot 10^{-3}$ a $8{,}5 \cdot 10^{-7}$ | holgada; medido $\approx 10E$, lineal |
| embudo | Dinic | $O(V^2E)$ | de $7 \cdot 10^{-3}$ a $10^{-5}$ | holgada; 3–4 fases, lineal en $E$ |
| embudo | FIFO | $O(V^3)$ | de $2 \cdot 10^{-3}$ a $5 \cdot 10^{-6}$ | holgada; lineal en $E$ |
| capas | Dinic | $O(V^2E)$ | de $2 \cdot 10^{-2}$ a $8{,}5 \cdot 10^{-5}$ | holgada; 2–7 fases |
| capas | FIFO | $O(V^3)$ | de $9 \cdot 10^{-3}$ a $7 \cdot 10^{-5}$ | holgada |

Una cota de peor caso que queda lejos en una familia no es una cota falsa: es una garantía para toda entrada (resumen de la Parte II, §4, "Una cota superior no es el valor"). La única familia de las tres que alcanza su cota es la que se construyó para eso.

## 5. Los tiempos, y por qué los conteos son más fiables

En segundos, con Python 3.13 en la máquina de la prueba: en las escaleras FIFO es unas **5 veces más rápido** que Dinic ($12{,}3$ ms contra $61{,}9$ ms con $k = 48$); en las capas, $1{,}5$ veces ($16{,}5$ contra $25{,}1$); en el embudo grande gana **Dinic** ($8{,}4$ contra $15{,}1$ ms con $n = 1\,200$). La prueba corre además la escalera $k = 32$ diez veces: los conteos salen **idénticos** las diez veces, y los tiempos varían entre $18{,}7$ y $19{,}2$ ms (Dinic) y entre $5{,}0$ y $5{,}2$ ms (FIFO).

Los conteos son mejores para comparar con las cotas por cinco razones:

1. **Las cotas cuentan operaciones, no segundos.** $O(E\sqrt V)$ es una afirmación sobre el número de pasos de una RAM (capítulo 1). El conteo es exactamente esa cantidad (aristas examinadas, empujes, subidas); el tiempo es esa cantidad multiplicada por un costo por operación que la cota esconde en la $O$.
2. **El costo por operación no es el mismo en los dos algoritmos.** Medido en la escalera $k = 48$: unos **97 ns por arista examinada en Dinic y 261 ns por arista recorrida en FIFO**. Comparar segundos mezcla el crecimiento con esas constantes: FIFO recorre 13 veces menos aristas que Dinic en esa red, pero gana solo por 5 en tiempo.
3. **El tiempo depende de la máquina, del intérprete y de la carga.** Otro procesador, otra versión de Python, el recolector de basura o un proceso en paralelo cambian los segundos; el conteo no cambia. El conteo es **determinista**: la misma red da el mismo número en cualquier computadora.
4. **En tamaños chicos el tiempo es casi todo sobrecosto fijo.** Con $V = 22$ las dos corren en $0{,}1$ ms, dominados por crear listas y llamar funciones; el conteo sigue distinguiendo 493 de 266.
5. **El tiempo incluye trabajo que la cota cuenta aparte o no cuenta**: las llamadas recursivas de la búsqueda de Dinic, cada BFS completa del relabel global, el gap que recorre los $V$ vértices. El capítulo 14, §11 ya advertía que "lo que la tabla no dice es qué algoritmo es más rápido".

Los segundos sirven para decidir qué algoritmo usar en esta máquina con esta implementación; para ver si lo medido sigue a una cota, se dividen los conteos entre la cota, como en las tablas.

## 6. Resumen

| Pregunta | Respuesta |
|---|---|
| ¿Qué se contó? | Dinic: fases y aristas examinadas (BFS + flujo bloqueante). FIFO: empujes saturantes y no saturantes, subidas de altura por reetiquetado, gap y relabel global, y aristas recorridas. |
| Escaleras | Dinic: $O(E\sqrt V)$, alcanzada (cociente $\approx 2{,}85$ constante, $k$ fases $\approx \sqrt V$). FIFO: $O(V^3)$, holgadísima; medido lineal, $\approx 10E$. |
| Embudo | Dinic: $O(V^2E)$, holgada (3–4 fases). FIFO: $O(V^3)$, holgada. Los dos lineales en $E$. |
| Capas | Dinic: $O(V^2E)$, holgada (2–7 fases). FIFO: $O(V^3)$, holgada. Con el generador del capítulo 13 tal cual, Dinic termina en una fase. |
| Tiempos | FIFO gana en escaleras (×5) y capas (×1,5); Dinic gana en el embudo grande (×1,8). |
| ¿Por qué conteos? | Son la cantidad que la cota acota, son deterministas, y no mezclan el crecimiento con constantes que dependen del algoritmo (97 contra 261 ns por arista), de la máquina y del tamaño. |
