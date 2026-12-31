# Pregunta 8: 

[implementar y medir] ★ Escribe un branch and bound para vertex cover mínimo, que ramifica en una arista como `cover_k` y poda un nodo cuando lo elegido más una cota inferior del grafo que queda no mejora lo mejor visto. Usa dos cotas: el tamaño de un emparejamiento maximal del grafo que queda (21, lema 1), y el óptimo de la relajación lineal con `relajacion` del capítulo 22, §11. (a) Demuestra que las dos son cotas inferiores válidas, y que para todo emparejamiento $M$ de un grafo la relajación vale al menos $|M|$. (b) Demuestra que el algoritmo es exacto, adaptando el teorema 3 del capítulo 20 a minimizar. (c) Mide nodos y tiempo con cada cota en grafos al azar de 10 a 30 vértices, y di cuándo compensa la cota más fuerte su costo. (20, 21, 22)

---

## El algoritmo

`vc_bb` (en `extra 08/generate.py`) mantiene el mejor cubrimiento visto, `mejor`. Lo inicializa con `cubrimiento_emparejamiento`, que ya es un cubrimiento válido. Cada nodo tiene un conjunto de vértices **elegidos**, y el **grafo que queda**, $G'$, que son las aristas que ningún elegido cubre.

- Si $G'$ no tiene aristas, los elegidos forman un cubrimiento, y si es más chico que `mejor`, se guarda.
- Si $|\text{elegidos}| + \mathrm{cota}(G') \ge \texttt{mejor}$, se poda.
- Si no, se toma la primera arista $(u, v)$ de $G'$ y se ramifica: primero se agrega $u$ y luego $v$, quitando en cada rama las aristas que el vértice cubre. Es la regla de `cover_k`.

Hay dos cotas posibles:

- **$\mathrm{cota}_M(G') = |M|$**, con $M$ el emparejamiento maximal que encuentra `cubrimiento_emparejamiento` sobre $G'$. Cuesta $O(m)$.
- **$\mathrm{cota}_{LP}(G') = \lceil \mathrm{LP}(G') \rceil$**, el techo del óptimo de `relajacion` del capítulo 22, §11 sobre $G'$, con pesos 1. El simplex trabaja con fracciones exactas.

## (a) Las dos cotas son válidas, y $\mathrm{LP} \ge |M|$

Sea $\tau(G')$ el tamaño de un cubrimiento mínimo de $G'$.

**Lema A.** $|M| \le \tau(G')$ para todo emparejamiento $M$ de $G'$.

**Demostración.** Es el lema 1 del capítulo 21. Las aristas de $M$ son disjuntas, y un cubrimiento necesita al menos un extremo de cada una, todos distintos. $\square$

**Lema B.** $\lceil \mathrm{LP}(G') \rceil \le \tau(G')$.

**Demostración.** Por el lema 6 del capítulo 22, $\mathrm{LP} \le \mathrm{OPT} = \tau(G')$, porque el vector característico de un cubrimiento óptimo es factible para la relajación. Como $\tau(G')$ es entero, también $\lceil \mathrm{LP} \rceil \le \tau(G')$. $\square$

**Lema C.** Para todo emparejamiento $M$ de un grafo, el óptimo de la relajación cumple $\mathrm{LP} \ge |M|$.

**Demostración.** Sea $x$ cualquier solución factible. Para cada arista $\{u, v\} \in M$, la restricción da $x_u + x_v \ge 1$. Como las aristas de $M$ son disjuntas, los vértices que tocan son todos distintos, y como $x \ge 0$,

$$\sum_v x_v \;\ge\; \sum_{\{u,v\} \in M} (x_u + x_v) \;\ge\; |M|.$$

Esto vale para toda solución factible, y en particular para la óptima. $\square$

Así, $|M| \le \lceil\mathrm{LP}\rceil \le \tau$: la cota de la relajación es **siempre al menos tan fuerte** como la del emparejamiento, y poda todo lo que esta poda. En 150 grafos chicos, $|M| \le \mathrm{LP} \le \tau$ se cumplió siempre.

## (b) El algoritmo es exacto

**Teorema D.** Con cualquier cota inferior válida (lemas A y B), `vc_bb` devuelve un cubrimiento de tamaño $\tau(G)$.

**Demostración.** Es la adaptación del teorema 3 del capítulo 20 a minimizar.

*`mejor` es siempre el tamaño de un cubrimiento.* Empieza siendo el de `cubrimiento_emparejamiento`, que es un cubrimiento (teorema 2 del capítulo 21), y solo se actualiza en hojas sin aristas que quedan, donde los elegidos cubren todo. Así que el resultado nunca es menor que $\tau(G)$.

*El resultado es a lo sumo $\tau(G)$.* Sea $S^*$ un cubrimiento óptimo. Hay un camino de la raíz en el que, en todo nodo, $\text{elegidos} \subseteq S^*$. En la raíz vale, porque no hay elegidos. Si vale en un nodo que ramifica en $(u,v)$, como $S^*$ cubre esa arista contiene a $u$ o a $v$, y el hijo correspondiente lo sigue cumpliendo. En cada nodo de ese camino, $S^* - \text{elegidos}$ cubre el grafo que queda, así que

$$\tau(G') \le |S^*| - |\text{elegidos}|.$$

Cada nodo agrega un vértice distinto, así que el camino termina, y hay dos casos.

- Llega a una hoja sin aristas. Ahí los elegidos son un cubrimiento de tamaño $\le |S^*|$, y `mejor` baja hasta él.
- Algún nodo del camino se poda. En ese momento $\texttt{mejor} \le |\text{elegidos}| + \mathrm{cota}(G') \le |\text{elegidos}| + \tau(G') \le |S^*|$, por la validez de la cota. Como `mejor` nunca sube, al final vale a lo sumo $|S^*| = \tau(G)$. $\blacksquare$

En la demostración, la cota solo se usa como "$\le \tau(G')$". La cota más fuerte poda más, pero la exactitud es la misma con las dos. En 150 grafos con $n \le 11$, las dos versiones dieron el $\tau$ de la fuerza bruta y un cubrimiento válido.

## (c) Medición

Para cada $n$ se tomaron 5 grafos al azar con grado medio cercano a 4. Las dos versiones dieron siempre el mismo $\tau$.

| $n$ | nodos con $M$ | nodos con LP | tiempo con $M$ | tiempo con LP | costo por nodo, $M$ / LP |
|---|---|---|---|---|---|
| 10 | 55.0 | 25.0 | 0.0001 s | 0.048 s | $2.2\cdot 10^{-6}$ / $1.9\cdot 10^{-3}$ s |
| 15 | 91.8 | 37.4 | 0.0002 s | 0.171 s | $2.6\cdot 10^{-6}$ / $4.6\cdot 10^{-3}$ s |
| 20 | 366.6 | 53.8 | 0.0014 s | 0.594 s | $3.9\cdot 10^{-6}$ / $1.1\cdot 10^{-2}$ s |
| 25 | 1121.0 | 85.8 | 0.0039 s | 1.818 s | $3.5\cdot 10^{-6}$ / $2.1\cdot 10^{-2}$ s |
| 30 | 2563.8 | 151.0 | 0.0099 s | 2.799 s | $3.9\cdot 10^{-6}$ / $1.9\cdot 10^{-2}$ s |

En dos grafos más densos, con $p = 0.3$: con $n = 20$, 559 nodos contra 123 y 0.002 s contra 4.7 s; con $n = 25$, 3323 nodos contra 713 y 0.018 s contra 58 s.

**Lectura.**

- **Nodos.** La relajación poda mucho más, y la ventaja crece con $n$: el árbol es 2.2 veces menor con $n = 10$ y 17 veces menor con $n = 30$. Las dos curvas son exponenciales, pero la de la relajación crece más despacio.
- **Costo por nodo.** El emparejamiento cuesta del orden de microsegundos, y el simplex en fracciones exactas, de milisegundos a centésimas de segundo: entre unas 860 y 6100 veces más caro.
- **Cuándo compensa.** La cota fuerte gana cuando el factor de reducción de nodos supera el cociente de costo por nodo. En lo medido, el primero llega a 17 y el segundo está entre 860 y 6100, así que **en ningún tamaño medido compensa**: en la tabla, el emparejamiento es entre unas 280 y 720 veces más rápido, y en los dos grafos densos, unas 2300 y 3200 veces. Como el factor de nodos crece exponencialmente con $n$ y el costo de un LP crece polinomialmente, en principio existe un $n$ a partir del cual la relajación gana, pero está fuera de lo medido. Lo que más acerca ese punto es abaratar cada LP: el simplex exacto con fracciones es la versión más lenta posible. Un solucionador en coma flotante, o uno especializado en esta relajación, bajaría el costo por nodo en órdenes de magnitud. También ayudan los grafos donde el emparejamiento es una cota mala y la relajación no, que son los más densos: ahí el factor de nodos ya es 4.5 o 5 en tamaños chicos.

Estas medidas son de grafos al azar de un tipo concreto, en una máquina compartida. Respaldan la comparación, pero no la generalizan.

**Conclusión.** Las dos cotas son válidas: $|M| \le \tau$ porque las aristas del emparejamiento piden extremos distintos, y $\lceil\mathrm{LP}\rceil \le \tau$ porque la relajación es más permisiva y $\tau$ es entero. Además, $\mathrm{LP} \ge |M|$, sumando las restricciones de las aristas de $M$. El algoritmo es exacto con cualquiera de ellas, por el argumento del camino que sigue a una solución óptima. En la medición, la relajación reduce el árbol hasta 17 veces con $n = 30$, pero cada nodo cuesta miles de veces más con el simplex exacto, así que en estos tamaños gana el emparejamiento. La cota fuerte compensa solo cuando el factor de reducción de nodos supera el de costo por nodo: con árboles mucho más grandes o con un LP mucho más barato.

## Código

**`fig1_nodos_y_tiempo.png` (nodos y tiempo).** Los nodos medios y el tiempo medio con cada cota contra $n$, en escala logarítmica.
