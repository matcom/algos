# Pregunta 1: 

**[traza]** Cinco claves tienen frecuencias $f = (4, 2, 6, 3, 1)$. Llena a mano las tablas $c(i, j)$ y $K(i, j)$ (la mayor raíz óptima) y dibuja el árbol óptimo. Marca en la tabla de raíces las celdas donde Knuth prueba una sola raíz.

---

## Modelo

Las claves son $1, \dots, 5$ con $f = (f_1, \dots, f_5) = (4, 2, 6, 3, 1)$. Como en la §2, $c(i, j)$ es el costo mínimo de un árbol con las claves $i+1, \dots, j$, con $c(i, i) = 0$, y $w(i, j) = f_{i+1} + \dots + f_j$:

$$c(i, j) = w(i, j) + \min_{i < k \le j} \bigl( c(i, k-1) + c(k, j) \bigr),$$

y $K(i, j)$ es la **mayor** $k$ que realiza el mínimo. Las sumas de prefijos son $P = (0, 4, 6, 12, 15, 16)$, así que $w(i, j) = P_j - P_i$.

Para cada celda escribimos los candidatos $c(i, k-1) + c(k, j)$, uno por raíz $k$, y después sumamos $w(i, j)$. La franja de Knuth de la §4 es $[K(i, j-1),\, K(i+1, j)]$.

## Las tablas $c(i, j)$ y $K(i, j)$, llenadas a mano

**Largo 1.** Un solo candidato, $k = j$, que vale $c(i, i) + c(j, j) = 0$. Entonces $c(i, i+1) = f_{i+1}$ y $K(i, i+1) = i + 1$:

| celda | $w$ | $c$ | $K$ |
|---|---|---|---|
| $[0,1]$ | 4 | 4 | 1 |
| $[1,2]$ | 2 | 2 | 2 |
| $[2,3]$ | 6 | 6 | 3 |
| $[3,4]$ | 3 | 3 | 4 |
| $[4,5]$ | 1 | 1 | 5 |

**Largo 2.** Dos candidatos: $k = i+1$ da $0 + c(i+1, j)$ y $k = j$ da $c(i, j-1) + 0$.

| celda | $w$ | candidatos | $c$ | $K$ | franja de Knuth |
|---|---|---|---|---|---|
| $[0,2]$ | 6 | $k{=}1$: $0 + 2 = 2$; $k{=}2$: $4 + 0 = 4$ | $2 + 6 = 8$ | 1 | $[1, 2]$ |
| $[1,3]$ | 8 | $k{=}2$: $0 + 6 = 6$; $k{=}3$: $2 + 0 = 2$ | $2 + 8 = 10$ | 3 | $[2, 3]$ |
| $[2,4]$ | 9 | $k{=}3$: $0 + 3 = 3$; $k{=}4$: $6 + 0 = 6$ | $3 + 9 = 12$ | 3 | $[3, 4]$ |
| $[3,5]$ | 4 | $k{=}4$: $0 + 1 = 1$; $k{=}5$: $3 + 0 = 3$ | $1 + 4 = 5$ | 4 | $[4, 5]$ |

**Largo 3.**

| celda | $w$ | candidatos $c(i,k-1) + c(k,j)$ | $c$ | $K$ | franja |
|---|---|---|---|---|---|
| $[0,3]$ | 12 | $k{=}1$: $0 + 10 = 10$; $k{=}2$: $4 + 6 = 10$; $k{=}3$: $8 + 0 = 8$ | $8 + 12 = 20$ | 3 | $[1, 3]$ |
| $[1,4]$ | 11 | $k{=}2$: $0 + 12 = 12$; $k{=}3$: $2 + 3 = 5$; $k{=}4$: $10 + 0 = 10$ | $5 + 11 = 16$ | 3 | $[3, 3]$ |
| $[2,5]$ | 10 | $k{=}3$: $0 + 5 = 5$; $k{=}4$: $6 + 1 = 7$; $k{=}5$: $12 + 0 = 12$ | $5 + 10 = 15$ | 3 | $[3, 4]$ |

**Largo 4.**

| celda | $w$ | candidatos | $c$ | $K$ | franja |
|---|---|---|---|---|---|
| $[0,4]$ | 15 | $k{=}1$: $0 + 16$; $k{=}2$: $4 + 12$; $k{=}3$: $8 + 3 = 11$; $k{=}4$: $20 + 0$ | $11 + 15 = 26$ | 3 | $[3, 3]$ |
| $[1,5]$ | 12 | $k{=}2$: $0 + 15$; $k{=}3$: $2 + 5 = 7$; $k{=}4$: $10 + 1 = 11$; $k{=}5$: $16 + 0$ | $7 + 12 = 19$ | 3 | $[3, 3]$ |

**Largo 5.**

| celda | $w$ | candidatos | $c$ | $K$ | franja |
|---|---|---|---|---|---|
| $[0,5]$ | 16 | $k{=}1$: $0 + 19$; $k{=}2$: $4 + 15$; $k{=}3$: $8 + 5 = 13$; $k{=}4$: $20 + 1 = 21$; $k{=}5$: $26 + 0$ | $13 + 16 = 29$ | 3 | $[3, 3]$ |

En ninguna celda hay empate en el mínimo (en $[0,3]$ empatan $k = 1$ y $k = 2$ con 10, pero el mínimo es 8), así que la mayor raíz óptima es la única.

**Las tablas completas** (fila $i$, columna $j$):

| $c(i,j)$ | $j{=}1$ | $j{=}2$ | $j{=}3$ | $j{=}4$ | $j{=}5$ |
|---|---|---|---|---|---|
| $i{=}0$ | 4 | 8 | 20 | 26 | **29** |
| $i{=}1$ |  | 2 | 10 | 16 | 19 |
| $i{=}2$ |  |  | 6 | 12 | 15 |
| $i{=}3$ |  |  |  | 3 | 5 |
| $i{=}4$ |  |  |  |  | 1 |

| $K(i,j)$ | $j{=}1$ | $j{=}2$ | $j{=}3$ | $j{=}4$ | $j{=}5$ |
|---|---|---|---|---|---|
| $i{=}0$ | 1 | 1 | 3 | **3*** | **3*** |
| $i{=}1$ |  | 2 | 3 | **3*** | **3*** |
| $i{=}2$ |  |  | 3 | 3 | 3 |
| $i{=}3$ |  |  |  | 4 | 4 |
| $i{=}4$ |  |  |  |  | 5 |

El costo óptimo es $c(0, 5) = 29$. Las filas y las columnas de $K$ no bajan, como predice la desigualdad $K(i, j-1) \le K(i, j) \le K(i+1, j)$ de la §3.

## El árbol óptimo

Se lee de $K$ de arriba hacia abajo: la raíz de $[i, j]$ es $k = K(i, j)$, su hijo izquierdo es la raíz de $[i, k-1]$ y el derecho la de $[k, j]$.

- $K(0, 5) = 3$: la raíz es la clave 3. Quedan $[0, 2]$ (claves 1, 2) y $[3, 5]$ (claves 4, 5).
- $K(0, 2) = 1$: la clave 1, con $[0,0]$ vacío a la izquierda y $[1, 2]$ (clave 2) a la derecha.
- $K(3, 5) = 4$: la clave 4, con $[3,3]$ vacío y $[4, 5]$ (clave 5) a la derecha.

```
          3
        /   \
       1     4
        \     \
         2     5
```

Comprobación con la definición $\sum_k f_k (p_k + 1)$: $6 \cdot 1 + 4 \cdot 2 + 3 \cdot 2 + 2 \cdot 3 + 1 \cdot 3 = 6 + 8 + 6 + 6 + 3 = 29$. La enumeración de los 42 árboles con 5 claves da el mismo mínimo, 29, y este es el único árbol que lo alcanza.

La clave más buscada, la 3 con $f_3 = 6$, va a la raíz, y debajo de ella el árbol queda cojo, con dos cadenas en lugar de un árbol equilibrado, como anuncia la §2.

## Las celdas donde Knuth prueba una sola raíz

Knuth recorre $k \in [K(i, j-1),\, K(i+1, j)]$ en las celdas de largo $\ge 2$; las de largo 1 se llenan aparte, sin evaluar ningún corte. La franja tiene una sola raíz cuando $K(i, j-1) = K(i+1, j)$:

| celda | vecina izquierda $K(i, j-1)$ | vecina de abajo $K(i+1, j)$ | raíces probadas |
|---|---|---|---|
| $[1,4]$ | $K(1,3) = 3$ | $K(2,4) = 3$ | 1 |
| $[0,4]$ | $K(0,3) = 3$ | $K(1,4) = 3$ | 1 |
| $[1,5]$ | $K(1,4) = 3$ | $K(2,5) = 3$ | 1 |
| $[0,5]$ | $K(0,4) = 3$ | $K(1,5) = 3$ | 1 |

Son las cuatro celdas marcadas con * en la tabla de $K$ (en verde en la figura 1). En las otras seis celdas de largo $\ge 2$ la franja tiene dos o tres raíces: $[0,2]$, $[1,3]$, $[2,4]$, $[3,5]$ y $[2,5]$ prueban 2 y $[0,3]$ prueba 3.

En total Knuth hace $4 \cdot 2 + (3 + 1 + 2) + (1 + 1) + 1 = 17$ evaluaciones, contra las $5 \cdot 6 \cdot 7/6 = 35$ de la DP cúbica. Las cuatro celdas de una raíz son justamente las de arriba a la derecha: una vez que la clave 3 queda atrapada como raíz de $[1, 4]$, todos los intervalos que lo contienen la heredan.

**Conclusión.** $c(0, 5) = 29$ y el árbol óptimo tiene la clave 3 en la raíz, la 1 y la 4 debajo, y la 2 y la 5 como hijos derechos de estas. Knuth prueba una sola raíz en $[1,4]$, $[0,4]$, $[1,5]$ y $[0,5]$, y hace 17 evaluaciones en lugar de 35.

## Código

`extra 01/generate.py` llena las tablas guardando todos los candidatos de cada celda, y confirma el resultado con `abb_optimo` y `abb_knuth` del capítulo (mismas tablas, 35 y 17 evaluaciones) y con la enumeración de los 42 árboles (`arboles` y `costo`). La salida queda en `salida.txt`, y las tablas de arriba salen de ella.

**`fig1_tablas_c_y_K.png` (Las tablas y las celdas de una sola raíz).** A la izquierda, $c(i, j)$. A la derecha, $K(i, j)$ con la franja de Knuth debajo de cada valor: en verde las celdas donde la franja tiene una sola raíz y en naranja las que tienen dos o más. Las celdas de largo 1 van en blanco porque se llenan aparte.

**`fig2_arbol_optimo.png` (El árbol óptimo).** El árbol leído de $K$, con cada clave en su posición en orden y la cuenta $f_k \cdot (p_k + 1)$ debajo. Suman 29.

**`fig3_traza_tabla.gif` (animación de la tabla).** Una celda por fotograma, en el orden en que la llena la DP. La celda actual va en azul y sus dos vecinas (las que definen la franja) en gris; a la derecha están los candidatos, con una flecha en los que caen dentro de la franja, el valor de $c$ y la raíz elegida.
