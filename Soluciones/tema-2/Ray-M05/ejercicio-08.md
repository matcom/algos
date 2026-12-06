# Ejercicio 8. Dinic y push-relabel FIFO, medidos

> **Enunciado.** [implementar y medir] (capítulos 13 y 14) Corre Dinic (capítulo 13, §8) y push-relabel FIFO con relabel global y gap (capítulo 14, §9 y §11) sobre tres familias: las escaleras bipartitas del capítulo 13, §12, el embudo del capítulo 14, §11, y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y cada algoritmo, di cuál de las cotas $O(E\sqrt{V})$, $O(V^2E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y explica por qué los conteos son más confiables que los segundos para comparar con las cotas.

## Respuesta

El código está en `ejercicio-08.py` (`python ejercicio-08.py` imprime las tablas de abajo). Los dos algoritmos devuelven el mismo flujo en todas las redes, y coincide con el valor esperado en las escaleras ($k(k+1)/2$) y en el embudo ($r$).

- **Escaleras (red unitaria).** Dinic: se aplica $O(E\sqrt{V})$. Las fases son $k \approx \sqrt{V}$, es decir, la cota de fases se alcanza, y las aristas examinadas son $2.8$ a $3.1$ veces $E\sqrt{V}$: la cota es justa salvo una constante. Push-relabel: se aplica $O(V^3)$, y lo medido es $2.2$ a $2.5$ operaciones por vértice, lineal, lejísimos de la cota.
- **Embudo.** Dinic: se aplica $O(V^2E)$ (capacidades 3, la red no es unitaria). Hace $1$ fase y examina $6E$ aristas. Push-relabel: se aplica $O(V^3)$ y hace unas $3$ operaciones por vértice.
- **Capas al azar.** Dinic: se aplica $O(V^2E)$. Hace $1$ o $2$ fases y examina entre $4E$ y $10E$ aristas. Push-relabel: se aplica $O(V^3)$ y hace entre $2.4$ y $5$ operaciones por vértice.
- Salvo las fases de Dinic en las escaleras, todo lo medido queda órdenes de magnitud por debajo de las cotas, que son de peor caso. Los conteos son más confiables que los segundos porque no cambian de una corrida a otra.

### Qué se cuenta

- **Dinic.** Una *fase* es un BFS de niveles más un flujo bloqueante (DFS iterativo con puntero a la arista actual, que no avanza tras un empuje parcial). Las *aristas examinadas* son las que se miran en el BFS, en el DFS y al actualizar las del camino.
- **Push-relabel FIFO.** Cola FIFO de vértices activos, descarga completa de cada uno con puntero a la arista actual. Relabel global (BFS hacia atrás desde $t$, y desde $s$ con desplazamiento $n$, sin bajar alturas) al empezar y cada $V$ subidas locales. Gap: si una altura $k < n$ queda vacía, los vértices con altura entre $k$ y $n$ pasan a $n+1$. Se cuentan los empujes saturantes y no saturantes, las *subidas* (relabels locales), los relabels globales y los gaps. Las *operaciones* son empujes más subidas.

### Las familias

- **Escalera($k$).** Unión de $k$ caminos en zigzag $P_1, \dots, P_k$; $P_i$ tiene $i$ vértices a cada lado, aristas $a_j b_j$ y $a_j b_{j+1}$, y cada $a_j$ mira primero a $b_{j+1}$. La primera fase deja libres $a_i$ y $b_1$, y completar $P_i$ exige un camino de aumento de largo $2i+1$: cada largo aparece una vez, y $V \approx k^2$. La red tiene capacidades $1$ y es unitaria.
- **Embudo($n$).** $n$ vértices $u_i$ con $s \to u_i$ y $u_i \to v_{i \bmod r}$ de capacidad $3$, y $r = \lceil\sqrt{n}\rceil$ aristas $v_j \to t$ de capacidad $1$: entra mucho más de lo que sale.
- **Capas($k$, $w$).** $s$, $k = 5$ capas de ancho $w$ con cada arista entre capas consecutivas con probabilidad $\min(1/2, 6/w)$, capacidades al azar en $1..5$, y $t$. Semilla fija.

### Resultados


#### Escaleras bipartitas (red unitaria)

Dinic (cota que se aplica: O(E√V))

| V | E | fases | √V | aristas examinadas | examinadas / E | cota | examinadas / cota | tiempo (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 112 | 210 | 10 | 10.6 | 6,793 | 32.35 | 2.22e+03 | 3.1e+00 | 0.001 |
| 422 | 820 | 20 | 20.5 | 49,473 | 60.33 | 1.68e+04 | 2.9e+00 | 0.009 |
| 1642 | 3240 | 40 | 40.5 | 374,533 | 115.60 | 1.31e+05 | 2.9e+00 | 0.066 |
| 6482 | 12880 | 80 | 80.5 | 2,907,453 | 225.73 | 1.04e+06 | 2.8e+00 | 0.349 |
| 25762 | 51360 | 160 | 160.5 | 22,896,493 | 445.80 | 8.24e+06 | 2.8e+00 | 3.032 |

Push-relabel FIFO (cota que se aplica: O(V³))

| V | E | empujes sat. | empujes no sat. | subidas | globales | gaps | operaciones | operaciones / V | V³ | operaciones / V³ | tiempo (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 112 | 210 | 200 | 0 | 45 | 1 | 0 | 245 | 2.19 | 1.40e+06 | 1.7e-04 | 0.000 |
| 422 | 820 | 800 | 0 | 190 | 1 | 0 | 990 | 2.35 | 7.52e+07 | 1.3e-05 | 0.001 |
| 1642 | 3240 | 3,200 | 0 | 780 | 1 | 0 | 3,980 | 2.42 | 4.43e+09 | 9.0e-07 | 0.006 |
| 6482 | 12880 | 12,800 | 0 | 3,160 | 1 | 0 | 15,960 | 2.46 | 2.72e+11 | 5.9e-08 | 0.016 |
| 25762 | 51360 | 51,200 | 0 | 12,720 | 1 | 0 | 63,920 | 2.48 | 1.71e+13 | 3.7e-09 | 0.073 |

#### Embudo (capacidades 3 y 1, no unitaria)

Dinic (cota que se aplica: O(V²E))

| V | E | fases | √V | aristas examinadas | examinadas / E | cota | examinadas / cota | tiempo (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 217 | 415 | 1 | 14.7 | 2,520 | 6.07 | 1.95e+07 | 1.3e-04 | 0.001 |
| 422 | 820 | 1 | 20.5 | 4,960 | 6.05 | 1.46e+08 | 3.4e-05 | 0.001 |
| 831 | 1629 | 1 | 28.8 | 9,832 | 6.04 | 1.12e+09 | 8.7e-06 | 0.002 |
| 1642 | 3240 | 1 | 40.5 | 19,520 | 6.02 | 8.74e+09 | 2.2e-06 | 0.003 |
| 3259 | 6457 | 1 | 57.1 | 38,856 | 6.02 | 6.86e+10 | 5.7e-07 | 0.007 |

Push-relabel FIFO (cota que se aplica: O(V³))

| V | E | empujes sat. | empujes no sat. | subidas | globales | gaps | operaciones | operaciones / V | V³ | operaciones / V³ | tiempo (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 217 | 415 | 585 | 30 | 16 | 1 | 1 | 631 | 2.91 | 1.02e+07 | 6.2e-05 | 0.001 |
| 422 | 820 | 1,180 | 40 | 21 | 1 | 1 | 1,241 | 2.94 | 7.52e+07 | 1.7e-05 | 0.001 |
| 831 | 1629 | 2,371 | 58 | 30 | 1 | 1 | 2,459 | 2.96 | 5.74e+08 | 4.3e-06 | 0.002 |
| 1642 | 3240 | 4,760 | 80 | 41 | 1 | 1 | 4,881 | 2.97 | 4.43e+09 | 1.1e-06 | 0.007 |
| 3259 | 6457 | 9,543 | 114 | 58 | 1 | 1 | 9,715 | 2.98 | 3.46e+10 | 2.8e-07 | 0.013 |

#### Redes en capas al azar

Dinic (cota que se aplica: O(V²E))

| V | E | fases | √V | aristas examinadas | examinadas / E | cota | examinadas / cota | tiempo (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 102 | 526 | 1 | 10.1 | 3,441 | 6.54 | 5.47e+06 | 6.3e-04 | 0.001 |
| 202 | 1012 | 2 | 14.2 | 7,725 | 7.63 | 4.13e+07 | 1.9e-04 | 0.001 |
| 402 | 2077 | 1 | 20.0 | 8,384 | 4.04 | 3.36e+08 | 2.5e-05 | 0.002 |
| 802 | 4187 | 2 | 28.3 | 31,973 | 7.64 | 2.69e+09 | 1.2e-05 | 0.007 |
| 1602 | 8308 | 2 | 40.0 | 86,635 | 10.43 | 2.13e+10 | 4.1e-06 | 0.021 |

Push-relabel FIFO (cota que se aplica: O(V³))

| V | E | empujes sat. | empujes no sat. | subidas | globales | gaps | operaciones | operaciones / V | V³ | operaciones / V³ | tiempo (s) |
|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| 102 | 526 | 154 | 106 | 53 | 1 | 1 | 313 | 3.07 | 1.06e+06 | 2.9e-04 | 0.001 |
| 202 | 1012 | 303 | 243 | 83 | 1 | 0 | 629 | 3.11 | 8.24e+06 | 7.6e-05 | 0.001 |
| 402 | 2077 | 506 | 373 | 101 | 1 | 0 | 980 | 2.44 | 6.50e+07 | 1.5e-05 | 0.002 |
| 802 | 4187 | 1,250 | 1,039 | 408 | 1 | 0 | 2,697 | 3.36 | 5.16e+08 | 5.2e-06 | 0.005 |
| 1602 | 8308 | 3,561 | 2,930 | 1,602 | 2 | 0 | 8,093 | 5.05 | 4.11e+09 | 2.0e-06 | 0.019 |

### Qué tan cerca queda lo medido

**Escaleras.** La cota $O(E\sqrt{V})$ de Dinic viene de $\sqrt{V}$ fases de costo $O(E)$. Aquí las fases son exactamente $k$, con $V = k^2 + k + 2$, así que fases$/\sqrt{V}$ va de $0.94$ a $1.0$. Las aristas examinadas crecen como $E\sqrt{V}$ con constante cerca de $3$ (columna "examinadas / cota": $3.1, 2.9, 2.9, 2.8, 2.8$). En push-relabel todos los empujes son saturantes (las capacidades son 1) y hay un solo relabel global. Las operaciones son $2.2$ a $2.5$ por vértice y la cota $V^3$ es entre $6 \cdot 10^{3}$ y $3 \cdot 10^{8}$ veces mayor.

**Embudo.** Todos los caminos de $s$ a $t$ miden $3$, así que Dinic termina en una fase y examina unas $6E$ aristas, contra $V^2E$. Push-relabel hace unas $3V$ operaciones: un gap y un relabel global bastan para devolver el exceso que no cabe por las $r$ aristas finales, y los empujes no saturantes crecen como $\sqrt{n}$ ($30, 40, 58, 80, 114$ para $n = 200, \dots, 3200$).

**Capas al azar.** Pocas fases ($1$ o $2$), y las operaciones de push-relabel crecen un poco más que $V$ ($3.1$ a $5.1$ por vértice), pero lejos de $V^3$. Las cotas son de peor caso, y estas redes aleatorias están lejos del peor caso.

### Tiempos y por qué los conteos son mejores

Los segundos están en la última columna de cada tabla. En Python, push-relabel es mucho más rápido que Dinic en las escaleras grandes ($0.1$ s frente a unos $3$ s con $V = 25762$) y los dos quedan parecidos en el embudo y en las capas. Esa comparación vale para esta implementación y esta máquina, y no se transfiere a otras.

Los conteos son más confiables para comparar con las cotas por tres razones:

- Las cotas $O(E\sqrt{V})$, $O(V^2E)$ y $O(V^3)$ cuentan operaciones elementales del modelo, no segundos. Los segundos mezclan además el intérprete, la memoria caché y la máquina.
- Los conteos son deterministas: dependen solo de la red y de la semilla. Los segundos no: la misma escalera con $V = 25762$ tardó entre $2.8$ y $3.4$ s en Dinic en cuatro corridas.
- Dos operaciones distintas cuestan segundos distintos (un empuje, un BFS completo de relabel global), y los conteos permiten ver cuál cota se está acercando a qué.
