# Pregunta 7: 

**[traza]** Cuatro ciudades con la matriz de costos (fila de salida, columna de llegada):

 0 1 2 3 **0** 0 3 9 5 **1** 4 0 2 8 **2** 7 6 0 3 **3** 2 9 4 0 

Escribe la tabla completa de Held-Karp, $g(S, j)$ para cada $S \subseteq
\{1, 2, 3\}$ y $j \in S$, con el predecesor que realiza cada mínimo. Reconstruye la gira óptima y compárala con las seis giras posibles.

---

## Modelo

Cuatro ciudades, con salida y llegada en la 0. $d(i, j)$ es la fila $i$, columna $j$ de la matriz; no es simétrica (por ejemplo, $d(0, 2) = 9$ y $d(2, 0) = 7$). Para $S \subseteq \{1, 2, 3\}$ no vacío y $j \in S$, $g(S, j)$ es el costo del camino más barato que sale de 0, visita exactamente $S$ y termina en $j$ (§9):

$$g(\{j\}, j) = d(0, j), \qquad g(S, j) = \min_{i \in S \setminus \{j\}} \big(g(S \setminus \{j\}, i) + d(i, j)\big).$$

El **predecesor** de $(S, j)$ es el $i$ que realiza el mínimo. Hay $3 \cdot 2^{2} = 12$ estados.

## La tabla completa de Held-Karp

**Tamaño 1.** El predecesor es la salida, 0.

| $S$ | $j$ | cuenta | $g(S, j)$ | pred |
|---|---|---|---|---|
| $\{1\}$ | 1 | $d(0,1) = 3$ | **3** | 0 |
| $\{2\}$ | 2 | $d(0,2) = 9$ | **9** | 0 |
| $\{3\}$ | 3 | $d(0,3) = 5$ | **5** | 0 |

**Tamaño 2.** Cada estado tiene un solo candidato, la otra ciudad.

| $S$ | $j$ | cuenta | $g(S, j)$ | pred |
|---|---|---|---|---|
| $\{1, 2\}$ | 1 | $g(\{2\},2) + d(2,1) = 9 + 6$ | **15** | 2 |
| $\{1, 2\}$ | 2 | $g(\{1\},1) + d(1,2) = 3 + 2$ | **5** | 1 |
| $\{1, 3\}$ | 1 | $g(\{3\},3) + d(3,1) = 5 + 9$ | **14** | 3 |
| $\{1, 3\}$ | 3 | $g(\{1\},1) + d(1,3) = 3 + 8$ | **11** | 1 |
| $\{2, 3\}$ | 2 | $g(\{3\},3) + d(3,2) = 5 + 4$ | **9** | 3 |
| $\{2, 3\}$ | 3 | $g(\{2\},2) + d(2,3) = 9 + 3$ | **12** | 2 |

**Tamaño 3.** Dos candidatos por estado.

| $S$ | $j$ | candidatos | $g(S, j)$ | pred |
|---|---|---|---|---|
| $\{1,2,3\}$ | 1 | $i=2$: $g(\{2,3\},2) + d(2,1) = 9 + 6 = 15$; $i=3$: $g(\{2,3\},3) + d(3,1) = 12 + 9 = 21$ | **15** | 2 |
| $\{1,2,3\}$ | 2 | $i=1$: $g(\{1,3\},1) + d(1,2) = 14 + 2 = 16$; $i=3$: $g(\{1,3\},3) + d(3,2) = 11 + 4 = 15$ | **15** | 3 |
| $\{1,2,3\}$ | 3 | $i=1$: $g(\{1,2\},1) + d(1,3) = 15 + 8 = 23$; $i=2$: $g(\{1,2\},2) + d(2,3) = 5 + 3 = 8$ | **8** | 2 |

Ningún mínimo tiene empate, así que los predecesores están bien definidos.

**Cierre.** Se vuelve a 0 desde cada final:

| $j$ | $g(\{1,2,3\}, j) + d(j, 0)$ |
|---|---|
| 1 | $15 + 4 = 19$ |
| 2 | $15 + 7 = 22$ |
| 3 | $8 + 2 = \mathbf{10}$ |

La gira óptima cuesta **10** y termina en la ciudad 3.

## Reconstruye la gira óptima

Se siguen los predecesores hacia atrás desde el estado que realiza el cierre:

- $(\{1,2,3\}, 3)$ tiene predecesor 2: la penúltima ciudad es 2;
- $(\{1,2\}, 2)$ tiene predecesor 1;
- $(\{1\}, 1)$ tiene predecesor 0, la salida.

Leído al derecho, la gira es $0 \to 1 \to 2 \to 3 \to 0$, con costo $d(0,1) + d(1,2) + d(2,3) + d(3,0) = 3 + 2 + 3 + 2 = 10$.

## Comparación con las seis giras posibles

| gira | aristas | costo |
|---|---|---|
| $0 \to 1 \to 2 \to 3 \to 0$ | $3 + 2 + 3 + 2$ | **10** |
| $0 \to 1 \to 3 \to 2 \to 0$ | $3 + 8 + 4 + 7$ | 22 |
| $0 \to 2 \to 1 \to 3 \to 0$ | $9 + 6 + 8 + 2$ | 25 |
| $0 \to 2 \to 3 \to 1 \to 0$ | $9 + 3 + 9 + 4$ | 25 |
| $0 \to 3 \to 1 \to 2 \to 0$ | $5 + 9 + 2 + 7$ | 23 |
| $0 \to 3 \to 2 \to 1 \to 0$ | $5 + 4 + 6 + 4$ | 19 |

La mínima es la de Held-Karp, con costo 10. Tres observaciones:

- **Cada gira es un camino de la tabla más una arista de vuelta.** Los tres cierres de Held-Karp, 19, 22 y 10, son exactamente los costos de las giras $0 \to 3 \to 2 \to 1 \to 0$, $0 \to 1 \to 3 \to 2 \to 0$ y $0 \to 1 \to 2 \to 3 \to 0$: para cada final $j$, la mejor de las dos giras que terminan en $j$. Las otras tres (25, 25, 23) fueron descartadas sin calcularlas completas, en los mínimos de tamaño 3.
- **La asimetría importa.** La gira óptima recorrida al revés, $0 \to 3 \to 2 \to 1 \to 0$, cuesta 19, no 10. Con una matriz simétrica, cada gira y su reversa costarían lo mismo y solo habría tres giras distintas.
- **Lo que ahorra el estado.** En $(\{1,2\}, \cdot)$ los dos órdenes $0\,1\,2$ y $0\,2\,1$ terminan en ciudades distintas, así que se guardan los dos. En tamaño 3, para cada final se descarta uno de los dos órdenes posibles de las otras dos ciudades. Con 4 ciudades no se ahorra casi nada (12 estados y 12 transiciones contra 6 giras), pero la tabla ya muestra cómo se descartan órdenes, que con $n$ grande es lo que hace $2^n n^2$ frente a $(n-1)!$.

**Conclusión.** La tabla da $g(\{1,2,3\}, j) = 15, 15, 8$ para $j = 1, 2, 3$, y el cierre por 3 gana con $8 + 2 = 10$. Siguiendo los predecesores 2, 1 y 0, la gira óptima es $0 \to 1 \to 2 \to 3 \to 0$, de costo 10. Es la más barata de las seis; la siguiente es su reversa, que cuesta 19.

## Código

`extra 07/generate.py` calcula la tabla con los conjuntos escritos explícitamente, guardando todos los candidatos y el predecesor de cada estado, reconstruye la gira y enumera las seis giras. Confirma el resultado con `held_karp` y `gira_fuerza_bruta` del capítulo: los dos dan 10, y `held_karp` cuenta 12 estados y 12 transiciones. La salida queda en `salida.txt`, y las tablas de arriba salen de ella.

**`fig1_tabla.png` (La tabla completa).** Los 12 estados con sus candidatos, el valor $g(S, j)$ y el predecesor.

**`fig2_gira_optima.png` (Reconstruye la gira).** La gira $0 \to 1 \to 2 \to 3 \to 0$ con el costo de cada arista.

**`fig3_seis_giras.png` (Comparación).** Las seis giras que salen de 0, con su costo. En verde la óptima.
