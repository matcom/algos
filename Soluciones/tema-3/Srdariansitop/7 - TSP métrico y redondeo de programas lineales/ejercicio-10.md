# Pregunta 10: 

En el TSP **asimétrico** las distancias cumplen la desigualdad triangular pero $d(u, v)$ puede ser distinta de $d(v, u)$. Recorre la demostración del teorema 5 paso a paso y di cuáles dejan de valer: el lema 2, los atajos, el lema 4 y el circuito euleriano. Para cada uno, da una entrada chica que lo muestre o explica por qué sigue valiendo.

---

## Planteamiento

Ahora $d(u, v) \ge 0$, $d(u, u) = 0$, y vale la desigualdad triangular **dirigida**, $d(u, w) \le d(u, v) + d(v, w)$, pero puede pasar que $d(u, v) \ne d(v, u)$. Un recorrido es una secuencia cíclica de ciudades, y su costo se mide en el sentido en que se recorre.

Christofides trabaja con un grafo no dirigido: el árbol, el emparejamiento y el circuito euleriano no tienen sentido. Para aplicarlo hay que elegir un peso simétrico. La elección natural es

$$m(u, v) = \min\{d(u, v), d(v, u)\},$$

que es la única que hace funcionar el lema 2 (ver abajo). Recorremos la demostración del teorema 5 paso a paso con ese peso.

## Lema 2 (el árbol acota el óptimo): sigue valiendo, con $m$

Sea $R$ un recorrido óptimo dirigido y $(a \to b)$ uno de sus arcos. $R$ sin ese arco es un camino hamiltoniano dirigido, y como camino no dirigido es un árbol generador. Su peso con $m$ es a lo sumo su costo dirigido, porque $m(u, v) \le d(u, v)$ arco por arco. Entonces

$$w_m(T) \le w_m(R - (a \to b)) \le d(R) - d(a, b) \le \mathrm{OPT}.$$

La demostración no usa la simetría ni la desigualdad triangular. Es lo mismo que observa el capítulo: el lema 2 no usa la métrica.

**Pero depende del peso elegido.** Con el peso $M(u, v) = \max\{d(u, v), d(v, u)\}$, el lema falla. Tres ciudades, con $a \to b$, $b \to c$ y $c \to a$ de costo 1, y los arcos en sentido contrario de costo 2. Cumplen la desigualdad triangular dirigida, por ejemplo $d(b, a) = 2 \le d(b, c) + d(c, a) = 2$. El óptimo es $a \to b \to c \to a$, de costo 3, pero todo árbol con el peso $M$ pesa $2 + 2 = 4 > 3$.

## Los atajos: siguen valiendo, sobre paseos dirigidos

La demostración del ejercicio 2 aplicada a un paseo $W$ **dirigido**, es decir, recorrido en un sentido y con su costo medido en ese sentido, funciona igual. Cada tramo $r_j = a_0 \to a_1 \to \dots \to a_k = r_{j+1}$ cumple $d(a_0, a_k) \le \sum d(a_{t-1}, a_t)$ por la desigualdad triangular dirigida, aplicada en el mismo orden en que se recorre. La partición en tramos no usa ninguna propiedad de $d$. La simetría no aparece en ningún paso, así que $\mathrm{costo}(R) \le \mathrm{costo}(W)$ sigue valiendo.

## Lema 4 (el emparejamiento cuesta a lo sumo $\mathrm{OPT}/2$): sigue valiendo, con $m$

Atajar el recorrido óptimo $R$ a las ciudades de $I$ da un ciclo dirigido $R_I$ con $d(R_I) \le \mathrm{OPT}$, por los atajos dirigidos del punto anterior. Sus arcos $u_1 \to u_2, u_2 \to u_3, \dots, u_{2k} \to u_1$ se parten en dos conjuntos: los de posición impar y los de posición par. Cada conjunto, mirado como pares no dirigidos, es un emparejamiento perfecto de $I$, cuyo peso con $m$ es a lo sumo el costo dirigido de sus arcos. Uno de los dos cuesta a lo sumo $d(R_I)/2$, así que el emparejamiento mínimo cumple

$$w_m(M) \le \mathrm{OPT}/2.$$

## El circuito euleriano: aquí se rompe

$T + M$ es un multigrafo **no dirigido**, conexo y con todos los grados pares, así que tiene un circuito euleriano no dirigido. Lo que el teorema 5 necesita es que ese circuito, **recorrido en algún sentido**, cueste $w_m(T) + w_m(M)$. Eso deja de ser cierto: cada arista $\{u, v\}$ pesa $m(u, v)$, el sentido barato, pero el circuito la recorre en el sentido que le toque, y puede pagar $\max\{d(u,v), d(v,u)\}$. Para recorrer un multigrafo dirigido con un circuito euleriano habría que tener, en cada vértice, tantos arcos de entrada como de salida. Christofides no garantiza esa condición, ni sabe en qué sentido recorre cada arista.

**Entrada chica: la recta de 3 ciudades.** Ciudades $0, 1, 2$, con $d(i, j) = j - i$ hacia adelante y $d(i, j) = 10(i - j)$ hacia atrás. Son caminos más cortos en una red dirigida, así que cumplen la desigualdad triangular. Con $m$:

- $T = \{01, 12\}$, con $w_m(T) = 2$;
- los impares son 0 y 2, y $M = \{02\}$, con $w_m(M) = 2$;
- $w_m(T) + w_m(M) = 4$.

Pero los dos sentidos del circuito triangular cuestan $1 + 1 + 11 = 13$ (adelante: $0 \to 1 \to 2 \to 0$) y $2 + 10 + 10 = 22$ ($0 \to 2 \to 1 \to 0$). El código del capítulo, aplicado a $m$, devuelve el circuito $0, 2, 1, 0$, que cuesta $22$. Eso es mayor que $w_m(T) + w_m(M) = 4$, y su razón contra el óptimo, $22/13 \approx 1.69$, pasa de $3/2$.

**Familia sin razón constante: el ciclo dirigido.** Ciudades $0, \dots, n-1$ en un ciclo. El arco $i \to i+1$ cuesta 1 y el arco $i+1 \to i$ cuesta $L$, y $d$ es la distancia de caminos más cortos en esa red. Así, ir "hacia atrás" un paso cuesta $\min(L, n - 1)$: o se toma el arco caro, o se da la vuelta entera hacia adelante.

- $\mathrm{OPT} = n$, recorriendo el ciclo hacia adelante. Ningún recorrido cuesta menos, porque cada uno de sus $n$ arcos cuesta al menos 1.
- Con $m$, todas las aristas del ciclo pesan 1. $T$ es el camino $0 - 1 - \dots - (n-1)$, sus impares son 0 y $n - 1$, y $M = \{\{n-1, 0\}\}$, con $m = 1$. $T + M$ es el ciclo no dirigido, de peso $n$. Las cotas de los lemas 2 y 4 se cumplen.
- Hay dos circuitos eulerianos, uno por sentido. El de adelante cuesta $n$. El de atrás cuesta $n \cdot \min(L, n-1)$.

El código del capítulo devuelve el de atrás. Con $L = 100$, la razón es $5, 7, 9, 11$ para $n = 6, 8, 10, 12$, es decir, $n - 1$. Crece sin límite, así que la demostración no puede dar ninguna razón constante.

## Resumen paso a paso

| paso de la demostración | ¿vale en el TSP asimétrico? | por qué |
|---|---|---|
| lema 2: $w(T) \le \mathrm{OPT}$ | sí, con $m = \min$ (falla con $\max$) | quitar un arco del óptimo deja un camino, y $m \le d$ |
| atajos | sí, sobre paseos dirigidos | solo usa la desigualdad triangular dirigida, en el orden del paseo |
| lema 4: $w(M) \le \mathrm{OPT}/2$ | sí, con $m$ | atajos dirigidos de $R$ a $R_I$, y $m \le d$ arco por arco |
| circuito euleriano de costo $w(T) + w(M)$ | **no** | el circuito existe, pero recorrido en un sentido paga $d$ y no $m$; en el ciclo dirigido cuesta $(n-1)$ veces más |

Lo que se rompe es la conexión entre las cotas y el algoritmo. Las cotas de los lemas 2 y 4 son válidas, pero están calculadas con $m$, que "elige" el sentido barato de cada arista. El circuito, en cambio, tiene que elegir un sentido para todas, y el sentido que fija el circuito puede ser el caro en casi todas.

## Comprobación con código

`extra 10/generate.py` genera 400 distancias asimétricas al azar con $n$ de 4 a 9, como cierre de Floyd-Warshall de pesos al azar en arcos dirigidos, así que todas cumplen la desigualdad triangular. Aplica Christofides con $m$, usando el código del capítulo, y compara con `held_karp`.

- **Lema 2 con $m$.** Se cumple en las 400. Con $\max$, solo en 71.
- **Atajos sobre paseos dirigidos al azar.** Se cumplen en las 400.
- **Lema 4 con $m$.** Se cumple en las 400.
- **Circuito euleriano, recorrido como paseo dirigido.** Cuesta a lo sumo $w_m(T) + w_m(M)$ solo en **4** de las 400.
- **Los ejemplos de arriba.** El triángulo da óptimo 3, árbol 2 con $\min$ y 4 con $\max$. La recta da circuitos de 22 y 13 contra un óptimo de 13. El ciclo da las razones $n - 1$. Con $n = 8$ y $L = 3$, la razón es 3, que es $\min(L, n-1)$.

**Conclusión.** En el TSP asimétrico, con el peso simétrico $m = \min\{d(u,v), d(v,u)\}$, el lema 2, los atajos y el lema 4 siguen valiendo, porque solo usan la desigualdad triangular dirigida y que $m \le d$. Lo que deja de valer es el paso del circuito euleriano: el circuito de $T + M$ existe, pero al recorrerlo en un sentido paga $d$ y no $m$, y nada garantiza que el sentido sea el barato. En el ciclo dirigido, el propio código del capítulo paga $n - 1$ veces el óptimo, así que el teorema 5 no tiene versión asimétrica. El código respalda el análisis, pero no lo sustituye.

## Código

**`fig1_ciclo_dirigido.png` (el ciclo dirigido).** El ciclo dirigido con $n = 8$. A la izquierda, el circuito de $T + M$ recorrido en el sentido barato, que cuesta $8 = \mathrm{OPT}$. A la derecha, el mismo circuito al revés, que es lo que devuelve el código del capítulo: cada paso cuesta 7, y el total es 56.
