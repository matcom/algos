# Pregunta 5: 

Aplica la §10 a $(x_1 \lor \lnot x_2 \lor x_3 \lor x_4 \lor \lnot x_5)$. Para una asignación en la que $x_3$ es el único literal verdadero, da una extensión que cumpla todas las partes y di si es única. Después rellena una cláusula de un literal $(\ell)$ con dos variables nuevas en cuatro cláusulas de tres literales y demuestra las dos direcciones. Por último, generaliza la partición a $k$-SAT con $k \ge 3$: ¿cuántas cláusulas y variables nuevas da una cláusula de $m$ literales?

---

**La §10.** Una cláusula $(c_1 \lor \cdots \lor c_m)$ con $m \ge 4$ se reemplaza por una cadena de $m - 2$ cláusulas de 3 literales con $m - 3$ variables nuevas $y_1, \dots, y_{m-3}$, que no aparecen en ninguna otra cláusula:

$$(c_1 \lor c_2 \lor y_1)\,(\lnot y_1 \lor c_3 \lor y_2)\,\cdots\,(\lnot y_{m-4} \lor c_{m-2} \lor y_{m-3})\,(\lnot y_{m-3} \lor c_{m-1} \lor c_m).$$

## La cláusula $(x_1 \lor \lnot x_2 \lor x_3 \lor x_4 \lor \lnot x_5)$

Con $m = 5$ son 3 cláusulas y 2 variables nuevas:

$$(x_1 \lor \lnot x_2 \lor y_1)\ \land\ (\lnot y_1 \lor x_3 \lor y_2)\ \land\ (\lnot y_2 \lor x_4 \lor \lnot x_5).$$

**Una asignación con $x_3$ como único literal verdadero:** $x_1 = 0$, $x_2 = 1$, $x_3 = 1$, $x_4 = 0$, $x_5 = 1$. Entonces $x_1$, $\lnot x_2$, $x_4$ y $\lnot x_5$ son falsos.

- La primera cláusula queda $(y_1)$, así que $y_1 = 1$.
- La tercera queda $(\lnot y_2)$, así que $y_2 = 0$.
- La segunda, $(\lnot y_1 \lor x_3 \lor y_2)$, se cumple por $x_3$.

La extensión $y_1 = 1$, $y_2 = 0$ cumple las tres partes, y **es única**, porque la primera y la tercera cláusula fuerzan los dos valores.

**En general.** Si hay exactamente un literal verdadero, la extensión es única: las cláusulas anteriores a la suya fuerzan $y = 1$ de izquierda a derecha, y las posteriores fuerzan $y = 0$ de derecha a izquierda. Con más de un literal verdadero puede no serlo. El script recorre las 32 asignaciones de $x_1, \dots, x_5$:

| literales verdaderos | asignaciones | extensiones que cumplen las partes |
|---|---|---|
| 0 | 1 | 0 |
| 1 | 5 | 1 en las 5 |
| 2 | 10 | 1 en 2, 2 en 4, 3 en 4 |
| 3 | 10 | 2 en 2, 3 en 4, 4 en 4 |
| 4 | 5 | 3 en 1, 4 en 4 |
| 5 | 1 | 4 |

Con dos literales verdaderos hay una sola extensión cuando los dos caen en la misma cláusula de la cadena: $c_1$ y $c_2$, o $c_4$ y $c_5$.

## Rellenar una cláusula de un literal

$(\ell)$ se reemplaza, con dos variables nuevas $y$ y $z$, por

$$(\ell \lor y \lor z)\,(\ell \lor y \lor \lnot z)\,(\ell \lor \lnot y \lor z)\,(\ell \lor \lnot y \lor \lnot z).$$

**Lema 1.** Una asignación de las variables originales hace verdadera a $(\ell)$ si y solo si se puede extender a $y$ y $z$ de modo que las cuatro cláusulas sean verdaderas.

*Demostración.*

(⇒) Si $\ell$ es verdadero, las cuatro cláusulas lo contienen y son verdaderas con **cualquier** valor de $y$ y $z$.

(⇐) Si $\ell$ es falso, las cuatro cláusulas se reducen a $(y \lor z)$, $(y \lor \lnot z)$, $(\lnot y \lor z)$ y $(\lnot y \lor \lnot z)$. Para cualquier valor de $(y, z)$, la cláusula cuyos dos literales son los opuestos de esos valores es falsa. Por ejemplo, con $y = z = 0$ es falsa $(y \lor z)$. Así que ninguna extensión funciona. Por contrarrecíproco, si hay una extensión, $\ell$ es verdadero. $\square$

Lo mismo funciona con cualquier número $s$ de literales que falten: se agregan $s$ variables nuevas y las $2^s$ combinaciones de signos. Con $s = 1$ es la regla de la §10 para dos literales.

## La partición para $k$-SAT

En $k$-SAT las cláusulas tienen $k \ge 3$ literales. Sea una cláusula de $m$ literales.

**Si $m > k$.** Se corta la cláusula en bloques $B_1, \dots, B_r$: $B_1$ con $k - 1$ literales, $B_2, \dots, B_{r-1}$ con $k - 2$ cada uno, y $B_r$ con el resto, a lo sumo $k - 1$. Con $r - 1$ variables nuevas, la cadena es

$$(B_1 \lor y_1)\,(\lnot y_1 \lor B_2 \lor y_2)\,\cdots\,(\lnot y_{r-2} \lor B_{r-1} \lor y_{r-1})\,(\lnot y_{r-1} \lor B_r).$$

Las cláusulas de los extremos cubren $k - 1$ literales cada una y las del medio $k - 2$, así que hacen falta

$$r = \left\lceil \frac{m - 2}{k - 2} \right\rceil \text{ cláusulas de a lo sumo } k \text{ literales}, \qquad r - 1 \text{ variables nuevas}.$$

Con $k = 3$ es la §10: $m - 2$ cláusulas y $m - 3$ variables.

**Lema 2.** Una asignación hace verdadera a la cláusula original si y solo si se extiende a $y_1, \dots, y_{r-1}$ de modo que toda la cadena sea verdadera.

*Demostración.*

(⇒) Sea un literal verdadero del bloque $B_j$. Se pone $y_i = 1$ para $i < j$ e $y_i = 0$ para $i \ge j$.

- La cláusula $j$ es verdadera por $B_j$.
- Una cláusula $i < j$ contiene $y_i = 1$.
- Una cláusula $i > j$ contiene $\lnot y_{i-1}$ con $i - 1 \ge j$, es decir, $\lnot y_{i-1} = 1$.

(⇐) Si todos los literales originales son falsos, la primera cláusula obliga a $y_1 = 1$, y cada cláusula intermedia $(\lnot y_{i-1} \lor B_i \lor y_i)$, con $B_i$ falso, es la implicación $y_{i-1} \to y_i$. Así que $y_{r-1} = 1$, y la última cláusula, $(\lnot y_{r-1} \lor B_r)$, es falsa. $\square$

**Si se exige exactamente $k$ literales.** La última cláusula tiene $k - s$ literales, con $s = (k - 2) r + 2 - m$ huecos, y $0 \le s < k - 2$. Si $s > 0$, se rellena como en el Lema 1 con $s$ variables nuevas y $2^s$ cláusulas, y el total queda en $r - 1 + 2^s$ cláusulas y $r - 1 + s$ variables nuevas.

**Si $m \le k$.** Con $m = k$ la cláusula se deja como está. Con $m < k$ se rellena: $2^{k - m}$ cláusulas y $k - m$ variables nuevas, un número constante porque $k$ está fijo.

En todos los casos son $O(m)$ cláusulas y variables nuevas por cláusula, así que SAT $\le_p$ $k$-SAT con una fórmula de tamaño lineal. Las variables nuevas de una cláusula no aparecen en otra, así que los Lemas 1 y 2, aplicados cláusula por cláusula, dan que la fórmula original y la partida son equisatisfacibles.

**Comprobación.** Para $k = 3, 4, 5$ y $m = 1, \dots, 9$, el script parte una cláusula, comprueba que todas las partes tienen exactamente $k$ literales y verifica, en todas las asignaciones de las variables originales, que la cláusula es verdadera si y solo si hay una extensión. No hay fallos, y los conteos coinciden con las fórmulas cerradas. Por ejemplo, con $k = 4$ y $m = 1, \dots, 9$ los pares (cláusulas, variables nuevas) son $(8,3)$, $(4,2)$, $(2,1)$, $(1,0)$, $(3,2)$, $(2,1)$, $(4,3)$, $(3,2)$ y $(5,4)$.

**Conclusión.** La cláusula de 5 literales se parte en 3 cláusulas con 2 variables nuevas. Si $x_3$ es el único literal verdadero, la extensión es $y_1 = 1$, $y_2 = 0$, y es única porque las cláusulas de los extremos la fuerzan. Una cláusula $(\ell)$ se rellena con dos variables y las cuatro combinaciones de signos: si $\ell$ es falso, cada valor de $(y, z)$ hace falsa una de ellas. En $k$-SAT, una cláusula de $m > k$ literales da $\lceil (m-2)/(k-2) \rceil$ cláusulas y una variable nueva menos, más un relleno constante si se exigen exactamente $k$ literales.

## Código

`extra 05/generate.py` implementa la partición con relleno para cualquier $k$. Cuenta las extensiones de la cláusula del enunciado en las 32 asignaciones, comprueba el relleno de $(\ell)$ y verifica la partición de $k$-SAT por fuerza bruta. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_particion.png` (la cláusula de 5 literales).** Las tres cláusulas de la partición con la asignación en que $x_3$ es el único literal verdadero: en verde los literales verdaderos, con borde azul los de variables nuevas.

**`fig2_k_sat.png` (la partición para $k$-SAT).** Cláusulas y variables nuevas contra $m$, para $k = 3, 4, 5, 6$. Las líneas son la cadena con cláusulas de a lo sumo $k$ literales, y los puntos, la versión con exactamente $k$ literales, con relleno.
