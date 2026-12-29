# Pregunta 7: 

**[entrada que rompe]** (capítulos 10 y 11) Para el conjunto independiente de peso máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5. ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

---

**Convenciones.** Los independientes de un árbol son los conjuntos de vértices sin dos vecinos. El goloso es el del enunciado: mientras queden vértices, toma el de mayor peso, lo agrega y borra a ese vértice y a sus vecinos. Es el goloso del capítulo 10, §1 sobre este sistema de independencia: recorrer de mayor a menor peso y agregar $v$ si el conjunto sigue independiente es lo mismo que agregar $v$ si ninguno de sus vecinos fue tomado, es decir, si $v$ sigue sin borrar. Los empates se rompen por el menor índice. La recurrencia del capítulo 11, §3 es

$$\mathrm{tom}(v) = w(v) + \sum_{c} \mathrm{no}(c), \qquad \mathrm{no}(v) = \sum_c \max\bigl(\mathrm{tom}(c), \mathrm{no}(c)\bigr),$$

sobre los hijos $c$ de $v$, con $\mathrm{tom} = w$ y $\mathrm{no} = 0$ en las hojas, y la respuesta es $\max(\mathrm{tom}(r), \mathrm{no}(r))$ en la raíz $r$.

## (a) El camino de tres vértices

**Dónde falla (I3).** En el camino $a - b - c$ los independientes son $\varnothing$, $\{a\}$, $\{b\}$, $\{c\}$ y $\{a, c\}$. Con $A = \{b\}$ y $B = \{a, c\}$, $|A| = 1 < 2 = |B|$, pero $b$ es vecino de $a$ y de $c$: ni $\{a, b\}$ ni $\{b, c\}$ son independientes. (I3) falla, y es el único par posible: (I3) solo puede fallar con $|B| = 2$, y $\{a, c\}$ es el único independiente de tamaño 2.

**Los pesos del Teorema 2** (capítulo 10, §6): $|A| + 2 = 3$ en $A$ y $|A| + 1 = 2$ en $B \setminus A$:

$$w(a) = 2, \quad w(b) = 3, \quad w(c) = 2.$$

**El goloso** toma $b$, el más pesado, y borra a $a$ y $c$: devuelve $\{b\}$, de peso **3**.

**La recurrencia**, con raíz $a$ (el padre de $b$ es $a$ y el de $c$ es $b$):

| vértice | $\mathrm{tom}$ | $\mathrm{no}$ |
|---|---|---|
| $c$ (hoja) | $2$ | $0$ |
| $b$ | $3 + \mathrm{no}(c) = 3$ | $\max(2, 0) = 2$ |
| $a$ | $2 + \mathrm{no}(b) = 4$ | $\max(3, 2) = 3$ |

La respuesta es $\max(4, 3) = $ **4**, con $a$ tomado, $b$ no y $c$ tomado: $\{a, c\}$. El goloso pierde 3 contra 4, como predice el Teorema 2.

## (b) Una familia donde el goloso obtiene una fracción tan chica como se quiera

**La familia.** La estrella $K_{1,k}$, con $k \ge 2$: el centro pesa 2 y cada una de las $k$ hojas pesa 1.

- *El goloso.* El centro es el único vértice de peso máximo, sin empate. El goloso lo toma y borra todas las hojas: obtiene **2**.
- *El óptimo.* Con raíz en el centro, cada hoja tiene $\mathrm{tom} = 1$ y $\mathrm{no} = 0$; el centro tiene $\mathrm{tom} = 2 + 0 = 2$ y $\mathrm{no} = k \cdot \max(1, 0) = k$. El óptimo es $\max(2, k) = $ **$k$**: todas las hojas.

La fracción es $2/k$, que tiende a 0 cuando $k \to \infty$. Para cualquier $\varepsilon > 0$, la estrella con $k > 2/\varepsilon$ hojas deja al goloso por debajo de $\varepsilon$ del óptimo. El script lo comprueba de $k = 2$ a $k = 12$.

**La familia necesita grado grande.** Sea $\Delta \ge 1$ el grado máximo del árbol.

**Lema.** El goloso obtiene al menos $\frac{1}{\Delta}$ del óptimo.

*Demostración.*

1. Sea $O$ un independiente óptimo y $G$ lo que devuelve el goloso. Cada $u \in O$ deja de estar disponible en algún momento, porque el goloso termina con todo borrado. Eso pasa cuando el goloso toma un vértice $v$ que es $u$ o un vecino de $u$. Le cargamos $u$ a ese $v$.
2. Cuando el goloso tomó $v$, $u$ seguía vivo, y el goloso eligió el de mayor peso entre los vivos: $w(v) \ge w(u)$.
3. Si $v \in O$, ningún vecino de $v$ está en $O$, así que $v$ recibe solo su propia carga. Si $v \notin O$, recibe cargas solo de sus vecinos, a lo sumo $\Delta$. En los dos casos, $v$ recibe a lo sumo $\Delta$ cargas, cada una de peso a lo sumo $w(v)$.
4. Sumando, $w(O) \le \sum_{v \in G} \Delta\, w(v) = \Delta\, w(G)$. $\square$

Entonces en caminos ($\Delta = 2$) el goloso nunca baja de la mitad, y cualquier familia donde la fracción tienda a 0 necesita grado no acotado. La estrella es el caso extremo: con el centro de peso $1 + \delta$ la fracción es $(1+\delta)/k$, tan cerca de $1/\Delta$ como se quiera. En 3 000 árboles al azar (hasta 11 vértices, pesos de 1 a 9) la cota del Lema se cumple siempre.

## (c) ¿Las estrellas atrapan a este goloso?

**Sí.** El script repite las ocho baterías de la §5 del capítulo 11 (árboles al azar, caminos, estrellas y árboles de altura 2, cada uno con pesos 1 y con pesos al azar de 1 a 9; 100 árboles de hasta 10 vértices por batería) contra el goloso y contra la variante plantada $\mathrm{no}(v) = \sum_c \mathrm{tom}(c)$:

| batería | goloso | variante plantada |
|---|---|---|
| azar, pesos 1 | 40 | 7 |
| azar, al azar | 27 | 38 |
| camino, pesos 1 | 0 | 0 |
| camino, al azar | 17 | 27 |
| **estrella, pesos 1** | **87** | **0** |
| **estrella, al azar** | **17** | **0** |
| altura 2, pesos 1 | 40 | 3 |
| altura 2, al azar | 14 | 19 |

(Fallos en 100 árboles. Los árboles los genera este script, así que los números de la variante no son los de la §5, pero el patrón es el mismo: 0 en las estrellas y en los caminos sin pesos.) Con pesos 1 el resultado del goloso depende del desempate: el centro es el vértice 0 y el goloso lo toma primero. En $K_{1,5}$ con pesos 1 toma 1 vértice si desempata por el menor índice y 5 si desempata por el mayor.

**Por qué la respuesta es distinta.** Los dos errores quitan casos distintos.

- *La variante plantada* conserva $\mathrm{tom}(v)$ y cambia $\mathrm{no}(v)$: si $v$ no se toma, obliga a tomar a todos sus hijos. Es incorrecta solo cuando conviene dejar fuera a un vértice **y** a un hijo suyo para tomar algo más abajo. En una estrella eso nunca pasa: sus hojas no tienen hijos, y los únicos candidatos razonables son "el centro" o "todas las hojas", que son justamente $\mathrm{tom}$ y $\mathrm{no}$ de la variante. Por eso la §5 necesita árboles con al menos tres niveles, o caminos con pesos.
- *El goloso* compara pesos de **un vértice contra un vértice**: toma $v$ si pesa más que cada vecino vivo, aunque pese menos que **la suma** de sus vecinos. Falla exactamente cuando un vértice gana a cada vecino por separado y pierde contra todos juntos, y la estrella es el caso más puro de eso: un centro contra $k$ hojas. Por el Lema de (b), el daño crece con el grado, y en la estrella el grado es todo.

En resumen, la estrella no ve a la variante porque es demasiado baja (dos niveles), y sí ve al goloso porque es ancha (grado alto). Cada batería encuentra solo los errores que su forma puede mostrar.

**Conclusión.** En el camino $a - b - c$, (I3) falla con $A = \{b\}$ y $B = \{a, c\}$; con los pesos $(2, 3, 2)$ del Teorema 2 el goloso da 3 y la recurrencia de la §3 da 4. En la estrella $K_{1,k}$ con centro 2 y hojas 1 el goloso obtiene $2/k$ del óptimo, que tiende a 0; como el goloso siempre obtiene al menos $1/\Delta$, toda familia así necesita grado no acotado. Las estrellas atrapan a este goloso (87 y 17 fallos de 100) y no a la variante de la §5 (0 y 0): la variante solo se equivoca cuando hace falta profundidad, y el goloso cuando hace falta ancho.

## Código

`extra 07/generate.py` implementa la recurrencia tom/no del capítulo 11 (y su variante plantada), el goloso y la fuerza bruta, y genera las cuatro formas de árbol. La salida está en `salida.txt`. Las baterías respaldan las demostraciones, pero no las sustituyen.

**`fig1_estrellas.png` (b).** A la izquierda, $K_{1,6}$ con el centro que toma el goloso (naranja) y las hojas del óptimo (azul). A la derecha, la fracción goloso/óptimo en $K_{1,k}$ para $k = 2, \dots, 12$, sobre la curva $2/k$ y por encima de la cota $1/\Delta = 1/k$.

**`fig2_baterias.png` (c).** Los fallos del goloso (naranja) y de la variante plantada (rojo) en las ocho baterías: la variante no falla nunca en las estrellas, y el goloso falla en 87 y 17 de 100.
