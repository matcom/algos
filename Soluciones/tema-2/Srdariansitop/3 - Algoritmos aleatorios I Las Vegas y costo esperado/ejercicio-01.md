# Pregunta 1: 

Para n = 3 elementos distintos, enumera todas las maneras en que quicksort aleatorio puede elegir sus pivotes, con la probabilidad de cada una, y calcula exacto el número esperado de comparaciones. Compáralo con la fórmula de la sección 5.

---

## Modelo

Se usa el quicksort de la §2 del capítulo con el pivote al azar (`al_azar = random.choice`). Los tres elementos son distintos y se llaman $z_1 < z_2 < z_3$, como en la §4. El orden en que vienen en el arreglo no importa: `random.choice` elige una posición uniforme, y como los elementos son distintos, eso es elegir un elemento uniforme del subarreglo. Se cuentan las comparaciones como en el código: partir un subarreglo de $m$ elementos cuesta $m - 1$ (el pivote contra cada uno de los demás), y un subarreglo de 0 o 1 elementos no elige pivote ni compara (`if len(A) <= 1: return`). Cada llamada recursiva tira monedas nuevas, independientes de las anteriores.

Una **manera de elegir los pivotes** es la sucesión completa de pivotes que elige una corrida, en el orden en que los elige (primero el lado de los menores y después el de los mayores, como en el código). Su probabilidad es el producto de las probabilidades de cada elección.

---

## Enumera todas las maneras en que puede elegir sus pivotes

**Primera partición.** El arreglo tiene 3 elementos: cuesta $3 - 1 = 2$ comparaciones, y el pivote es $z_1$, $z_2$ o $z_3$, cada uno con probabilidad $1/3$.

- **Pivote $z_2$.** Quedan $\{z_1\}$ a la izquierda y $\{z_3\}$ a la derecha. Los dos tienen un elemento, así que no se elige nada más. Total: $C = 2$.
- **Pivote $z_1$.** Los menores son $\emptyset$ y los mayores $\{z_2, z_3\}$. Partir ese subarreglo de 2 elementos cuesta 1 comparación, y su pivote es $z_2$ o $z_3$ con probabilidad $1/2$ cada uno. Después todos los subarreglos tienen a lo sumo un elemento. Total: $C = 3$.
- **Pivote $z_3$.** Simétrico: queda $\{z_1, z_2\}$, con pivote $z_1$ o $z_2$ con probabilidad $1/2$. Total: $C = 3$.

**Las cinco maneras.**

| # | Pivotes, en orden | Probabilidad | Comparaciones $C$ |
|---|---|---|---|
| 1 | $z_1, z_2$ | $\frac13 \cdot \frac12 = \frac16$ | $2 + 1 = 3$ |
| 2 | $z_1, z_3$ | $\frac16$ | 3 |
| 3 | $z_2$ | $\frac13$ | 2 |
| 4 | $z_3, z_1$ | $\frac16$ | 3 |
| 5 | $z_3, z_2$ | $\frac16$ | 3 |

Las probabilidades suman $4 \cdot \frac16 + \frac13 = 1$, así que la lista está completa: son todas las ramas del árbol de la figura 1. Por lo tanto $\Pr[C = 2] = 1/3$ y $\Pr[C = 3] = 2/3$.

El script obtiene la misma tabla enumerando todas las ramas con fracciones exactas. Sumando por separado las ramas en que se comparan $z_i$ y $z_j$, también obtiene $\Pr[z_1, z_2 \text{ se comparan}] = \Pr[z_2, z_3 \text{ se comparan}] = 1$ y $\Pr[z_1, z_3 \text{ se comparan}] = 2/3$. Esto coincide con el lema de la §4, $2/(j - i + 1)$. Los extremos $z_1$ y $z_3$ solo dejan de compararse en la manera 3, cuando el primer pivote del intervalo $\{z_1, z_2, z_3\}$ es el interior $z_2$.

---

## Calcula exacto el número esperado de comparaciones

Por la definición de esperanza, sumando sobre las cinco maneras:
$$\mathbb{E}[C] = 4 \cdot \frac16 \cdot 3 + \frac13 \cdot 2 = 2 + \frac23 = \frac83 \approx 2{,}667.$$

**Comprobación por pares.** Por la §4, $C = X_{12} + X_{13} + X_{23}$. Por linealidad, $\mathbb{E}[C] = 1 + \frac23 + 1 = \frac83$, que es lo mismo.

---

## Compáralo con la fórmula de la sección 5

La §5 da $\mathbb{E}[C] = 2(n+1)H_n - 4n$. Con $n = 3$, $H_3 = 1 + \frac12 + \frac13 = \frac{11}{6}$, y
$$2 \cdot 4 \cdot \frac{11}{6} - 12 = \frac{44}{3} - \frac{36}{3} = \frac83.$$
**Coincide exactamente** con la enumeración. La cota del teorema, $2n\ln n = 6\ln 3 \approx 6{,}592$, queda muy por encima: con $n$ tan chico, el término lineal $-(4 - 2\gamma)n$ que la cota ignora es casi todo el valor (§5). El peor caso, $n(n-1)/2 = 3$, sí se alcanza, en las maneras 1, 2, 4 y 5, que suman probabilidad $2/3$.

**Más allá de $n = 3$.** El script repite la enumeración completa para $n = 1, \dots, 7$. Siempre obtiene exactamente la fórmula de la §5, y el mismo valor da la recurrencia $E(n) = n - 1 + \frac2n \sum_{k<n} E(k)$:

| $n$ | maneras | $\mathbb{E}[C]$ | $2n\ln n$ |
|---|---|---|---|
| 1 | 1 | 0 | 0 |
| 2 | 2 | 1 | 2,773 |
| 3 | 5 | 8/3 | 6,592 |
| 4 | 14 | 29/6 | 11,090 |
| 5 | 42 | 37/5 | 16,094 |
| 6 | 132 | 103/10 | 21,501 |
| 7 | 429 | 472/35 | 27,243 |

El número de maneras sigue los números de Catalan (1, 2, 5, 14, 42, ...). Es razonable: cada manera de elegir los pivotes queda determinada por el árbol binario de búsqueda que forman los pivotes, y hay $C_n$ árboles con $n$ nodos. Esto solo se comprobó hasta $n = 7$, y no hace falta para el ejercicio.

Por último, el script corre 100 000 veces el código de la §2 sobre $[3, 1, 2]$. La media es $2{,}6681$ y la fracción de corridas con 3 comparaciones es $0{,}6682$, cerca de $8/3$ y de $2/3$.

**Conclusión.** Con $n = 3$ hay cinco maneras de elegir los pivotes: el del medio primero (probabilidad $1/3$, 2 comparaciones) o un extremo primero y después cualquiera de los dos que quedan (cuatro maneras de probabilidad $1/6$, 3 comparaciones cada una). La esperanza exacta es $8/3$, que es exactamente $2(n+1)H_n - 4n$ con $n = 3$, y queda bastante por debajo de la cota $2n\ln n \approx 6{,}59$.

## Código

`extra 01/generate.py` implementa el quicksort de la §2 y una función `maneras` que recorre todas las elecciones de pivote posibles con probabilidades exactas (`Fraction`). La enumeración se compara con la fórmula de la §5 y con la recurrencia para $n \le 7$, y la media se compara con una simulación del código. La salida queda en `salida.txt`, y los números de la solución salen de ahí.

**`fig1_arbol_de_pivotes.png` (Enumera todas las maneras).** El árbol de las elecciones con $n = 3$. Cada flecha lleva su probabilidad, cada nodo interior dice cuántas comparaciones agrega su partición, y en las cinco hojas verdes están la sucesión de pivotes, su probabilidad y su $C$. Abajo aparece la cuenta de $\mathbb{E}[C] = 8/3$.

**`fig2_distribucion.png` (Calcula exacto el número esperado).** La distribución exacta de $C$ ($1/3$ en 2 y $2/3$ en 3) junto a la de 100 000 corridas del código, con la esperanza $8/3$ y la media simulada. La simulación respalda el cálculo, pero no lo sustituye.

**`fig3_enumeracion_vs_formula.png` (Compáralo con la fórmula de la sección 5).** Para $n = 1, \dots, 7$, la esperanza por enumeración exacta (puntos) cae sobre $2(n+1)H_n - 4n$ (naranja), por debajo de la cota $2n\ln n$ (rojo) y del peor caso $n(n-1)/2$ (gris). Cada punto lleva su valor exacto y el número de maneras.

**`fig4_traza_maneras.gif` (animación).** Las cinco maneras, una tras otra y partición por partición. Azul es el pivote, verde un elemento que ya está en su lugar, y las cajas punteadas son los subarreglos. Cada fotograma da el contador de comparaciones.
