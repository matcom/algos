# Pregunta 2: 

[traza] Sea $\varphi = (x_1 \lor x_2 \lor \lnot x_3) \land (\lnot x_1 \lor x_2 \lor x_3)$. Construye las tres instancias: el grafo de conjunto independiente del capítulo 18, §2, el grafo de 3-coloración del capítulo 18, §8, y la tabla de suma de subconjuntos del capítulo 19, §8. Da el tamaño de cada una. Para la asignación $x_1 = x_3 =$ falso, $x_2 =$ verdadero, escribe la solución que le corresponde en cada instancia: el independiente, el coloreo y el subconjunto con sus holguras. ¿En cuál de las tres instancias hay más de una solución para esa misma asignación? (17, 18, 19)

---

La fórmula tiene $n = 3$ variables y $m = 2$ cláusulas: $C_1 = (x_1 \lor x_2 \lor \lnot x_3)$ y $C_2 = (\lnot x_1 \lor x_2 \lor x_3)$. La asignación es $x_1 = $ falso, $x_2 = $ verdadero, $x_3 = $ falso. En $C_1$ son verdaderos $x_2$ y $\lnot x_3$, y en $C_2$ son verdaderos $\lnot x_1$ y $x_2$: cada cláusula tiene **dos** literales verdaderos. `extra 02/generate.py` construye las tres instancias con el código de los capítulos y enumera las soluciones.

## 1. Conjunto independiente (capítulo 18, §2)

**Construcción.** Hay un vértice por aparición: $(j, i)$ es el literal $i$ de la cláusula $j$. Cada cláusula forma un triángulo, y hay una arista entre apariciones de literales opuestos en cláusulas distintas. Se pide $k = m = 2$.

- **Tamaño:** 6 vértices y 8 aristas. Son 6 aristas de los dos triángulos y 2 de conflicto: $x_1@C_1$ con $\lnot x_1@C_2$, y $\lnot x_3@C_1$ con $x_3@C_2$.
- **Solución para la asignación.** El teorema 1 toma, en cada cláusula, una aparición de un literal verdadero. En $C_1$ puede ser $x_2$ o $\lnot x_3$, y en $C_2$ puede ser $\lnot x_1$ o $x_2$. Las cuatro combinaciones son independientes, porque ninguna arista de conflicto une dos literales verdaderos:
  $$\{x_2@C_1, \lnot x_1@C_2\},\ \{x_2@C_1, x_2@C_2\},\ \{\lnot x_3@C_1, \lnot x_1@C_2\},\ \{\lnot x_3@C_1, x_2@C_2\}.$$
  Hay **4 soluciones** para esta misma asignación.

## 2. 3-coloración (capítulo 18, §8)

**Construcción.** El triángulo de la paleta $T, F, B$; un triángulo $x_i, \lnot x_i, B$ por variable; y un gadget de 6 vértices internos y 12 aristas por cláusula, con entradas $a, b, c$ en los literales de la cláusula.

- **Tamaño:** $3 + 2n + 6m = 21$ vértices y $3 + 3n + 12m = 36$ aristas.
- **Solución para la asignación.** El teorema 6 colorea la paleta con sus nombres, los literales verdaderos con $T$ y los falsos con $F$:
  - $x_1 = F$, $\lnot x_1 = T$;
  - $x_2 = T$, $\lnot x_2 = F$;
  - $x_3 = F$, $\lnot x_3 = T$.

  Cada gadget se colorea con el lema 5:
  - $C_1$ tiene entradas $(a, b, c) = (x_1, x_2, \lnot x_3) = (F, T, T)$. Su gadget tiene **4** coloreos internos. El primero que encuentra la enumeración es $p_1 = T,\ q_1 = F,\ r_1 = B,\ p_2 = F,\ q_2 = B,\ r_2 = T$.
  - $C_2$ tiene entradas $(\lnot x_1, x_2, x_3) = (T, T, F)$. Su gadget tiene **2** coloreos internos. El primero es $p_1 = F,\ q_1 = B,\ r_1 = T,\ p_2 = F,\ q_2 = B,\ r_2 = T$.

  El script comprueba que el coloreo completo armado así respeta las 36 aristas. Con la paleta y los literales ya fijados, hay $4 \cdot 2 = 8$ coloreos del grafo para esta asignación, y $6 \cdot 8 = 48$ si además se cuentan las $3!$ formas de elegir qué color es $T$, $F$ y $B$.

## 3. Suma de subconjuntos (capítulo 19, §8)

**Construcción.** Hay una columna por variable y una por cláusula, en base 10. $y_i$ (literal $x_i$) y $z_i$ (literal $\lnot x_i$) tienen un 1 en la columna de $x_i$ y un 1 en cada cláusula donde aparece su literal. Las holguras $g_j$ y $h_j$ tienen un 1 y un 2 en la columna de $C_j$. La meta tiene un 1 por variable y un 4 por cláusula.

- **Tamaño:** $2n + 2m = 10$ números de $n + m = 5$ dígitos, más la meta $T = 11144$.

| | $x_1$ | $x_2$ | $x_3$ | $C_1$ | $C_2$ | número |
|---|---|---|---|---|---|---|
| $y_1$ | 1 | 0 | 0 | 1 | 0 | 10010 |
| $z_1$ | 1 | 0 | 0 | 0 | 1 | 10001 |
| $y_2$ | 0 | 1 | 0 | 1 | 1 | 1011 |
| $z_2$ | 0 | 1 | 0 | 0 | 0 | 1000 |
| $y_3$ | 0 | 0 | 1 | 0 | 1 | 101 |
| $z_3$ | 0 | 0 | 1 | 1 | 0 | 110 |
| $g_1$ | 0 | 0 | 0 | 1 | 0 | 10 |
| $h_1$ | 0 | 0 | 0 | 2 | 0 | 20 |
| $g_2$ | 0 | 0 | 0 | 0 | 1 | 1 |
| $h_2$ | 0 | 0 | 0 | 0 | 2 | 2 |
| $T$ | 1 | 1 | 1 | 4 | 4 | 11144 |

- **Solución para la asignación.** Se eligen $z_1, y_2, z_3$. Las columnas de cláusula suman $t_1 = 2$ ($y_2$ y $z_3$) y $t_2 = 2$ ($z_1$ y $y_2$). Las holguras tienen que completar $4 - t_j = 2$, y la única forma de sumar 2 con $\{1, 2\}$ es tomar $h_j$ solo. El subconjunto es $\{z_1, y_2, z_3, h_1, h_2\}$, con holguras $h_1 = 20$ y $h_2 = 2$, y su suma es $10001 + 1011 + 110 + 20 + 2 = 11144$.

## ¿En cuál hay más de una solución para la misma asignación?

En el **conjunto independiente**, con 4 soluciones, y en la **3-coloración**, con 8 coloreos de los gadgets una vez fijados la paleta y los literales. En la **suma de subconjuntos** hay exactamente 1, y la enumeración de todos los subconjuntos que suman $T$ lo confirma.

**Por qué.** Lo decide lo que cada reducción hace con una cláusula que tiene más de un literal verdadero:

- **Independiente:** el independiente elige **un testigo** por cláusula. Si la cláusula tiene $t_j$ literales verdaderos, hay $t_j$ testigos posibles, y el número de soluciones es $\prod_j t_j = 2 \cdot 2 = 4$. Elegir un testigo es una decisión que la asignación no fija.
- **3-coloración:** el gadget es un "O" que no **calcula** la función, solo la permite: los lemas 4 y 5 garantizan que hay un coloreo cuando alguna entrada es $T$, pero no que sea único. Por ejemplo, con entradas $T$ y $F$, la salida del primer O puede tomar varios colores. Los vértices internos tienen libertad.
- **Suma de subconjuntos:** la columna de cada cláusula **cuenta** los literales verdaderos, $t_j$, en lugar de elegir uno, y las holguras completan $4 - t_j \in \{1, 2, 3\}$ de una sola manera, su escritura en binario con $g_j = 1$ y $h_j = 2$. No queda nada por elegir: la asignación determina el subconjunto. En total hay 6 subconjuntos que suman $T$, uno por cada una de las 6 asignaciones que cumplen $\varphi$.

**Conclusión.** Las tres instancias tienen 6 vértices y 8 aristas (independiente, con $k = 2$), 21 vértices y 36 aristas (3-coloración), y 10 números de 5 dígitos con $T = 11144$ (suma de subconjuntos). Para $x_1 = x_3 = $ falso y $x_2 = $ verdadero, el independiente tiene 4 soluciones, una por cada elección de testigo; la coloración tiene 8 coloreos internos, por la libertad de los gadgets; y la suma de subconjuntos tiene una sola, $\{z_1, y_2, z_3, h_1, h_2\}$, porque cuenta los literales verdaderos en vez de elegir uno, y las holguras se completan de una sola forma.

## Código

**`fig1_independientes.png` (los independientes).** Los dos triángulos del grafo de conjunto independiente, con las aristas de conflicto punteadas, y las 4 soluciones que corresponden a la asignación.

**`fig2_tabla_suma.png` (la tabla de suma de subconjuntos).** La tabla de la reducción, con las filas del único subconjunto que corresponde a la asignación marcadas.
