# Pregunta 4: 

La demostración del teorema 5 usa que en base 10 no hay acarreos. ¿Cuál es la base más chica en la que, con las mismas holguras y la misma meta, ningún subconjunto produce acarreos? Después, demuestra que la reducción sigue siendo correcta en algunas bases donde sí puede haber acarreos, y encuentra la más chica en que lo es. Pista: mira la columna de más a la derecha primero.

---

**Notación.** Se fija la reducción de la §8: holguras 1 y 2 por cláusula, meta 1 en cada columna de variable y 4 en cada columna de cláusula, pero se escriben los números en base $b$. Para un subconjunto $S$ de los números, $s_j$ es la suma de los dígitos de la columna $j$ (sin acarreos), $t_j$ es el dígito de $T$ en esa columna y $d_j = s_j - t_j$. Las columnas se numeran desde la derecha, con $j = 0$ la de $C_k$. Como cada número es $\sum_j (\text{dígito}_j)\, b^j$,

$$\sum_{x \in S} x = T \iff \sum_j d_j\, b^j = 0.$$

## Sin acarreos: base 7

- Una columna de variable recibe a lo sumo $y_i + z_i$: $s_j \le 2$.
- Una columna de cláusula recibe a lo sumo sus tres literales más las dos holguras: $s_j \le 3 + 1 + 2 = 6$.

Ese 6 se alcanza: basta elegir los tres números de los literales de una cláusula y sus dos holguras. Así que hay subconjuntos con acarreo en toda base $b \le 6$, y ninguno en base $b \ge 7$. **La base más chica sin acarreos es 7.**

## Correcta con acarreos: base 5 y 6

**Lema 1.** En cada columna, $|d_j| \le 4$.

*Demostración.* En una columna de variable, $s_j \in [0, 2]$ y $t_j = 1$, así que $d_j \in [-1, 1]$. En una de cláusula, $s_j \in [0, 6]$ y $t_j = 4$, así que $d_j \in [-4, 2]$. $\square$

**Teorema 2.** En toda base $b \ge 5$, un subconjunto suma $T$ si y solo si $s_j = t_j$ en todas las columnas. Por lo tanto, la reducción es correcta en toda base $b \ge 5$.

*Demostración.* Si $s_j = t_j$ en todas las columnas, la suma es $T$. Al revés, supongamos $\sum_j d_j b^j = 0$ y que algún $d_j$ no es cero. Se mira la columna con $d_j \ne 0$ **más a la derecha**, la de menor $j$; es la pista del enunciado. Dividiendo por $b^j$,

$$d_j + b \cdot (d_{j+1} + d_{j+2}\, b + \cdots) = 0,$$

así que $b$ divide a $d_j$. Pero $0 < |d_j| \le 4 < b$ por el Lema 1. Esa contradicción muestra que todos los $d_j$ son 0.

Con $s_j = t_j$ en todas las columnas, el resto es la demostración del teorema 5. Cada columna de variable da exactamente uno de $y_i, z_i$, y eso es una asignación. En cada columna de cláusula, los literales verdaderos más las holguras dan 4, y las holguras suman a lo sumo 3, así que hay al menos un literal verdadero. En la otra dirección, el subconjunto de una asignación que cumple, con sus holguras, tiene $s_j = t_j$ en todas las columnas, y suma $T$ en cualquier base. $\blacksquare$

En bases 5 y 6 sí puede haber acarreos, como el subconjunto que deja 6 en una columna de cláusula. Pero esos subconjuntos no suman $T$, y el Teorema 2 no necesita que no los haya.

## Por qué no alcanza la base 4

En base 4, $d_j = -4$ es múltiplo de la base, y el argumento del Teorema 2 se rompe justo en la columna de la derecha. Una cláusula sin literales verdaderos y sin holguras deja $d_0 = -4$. Eso se compensa con $d_1 = +1$ en la columna de su izquierda, que es otra cláusula con suma 5, porque $-4 + 4 \cdot 1 = 0$.

**Un contraejemplo en base 4.** La fórmula con las 8 cláusulas sobre $x_1, x_2, x_3$ es insatisfacible. En el orden

$$(x_1 \lor x_3 \lor x_2)(\lnot x_1 \lor x_3 \lor \lnot x_2)(x_1 \lor \lnot x_3 \lor \lnot x_2)(\lnot x_1 \lor \lnot x_3 \lor \lnot x_2)(x_1 \lor \lnot x_3 \lor x_2)(\lnot x_1 \lor \lnot x_3 \lor x_2)(x_1 \lor x_3 \lor \lnot x_2)(\lnot x_1 \lor x_3 \lor x_2)$$

y con una cuarta variable $x_4$ que no aparece, tiene un subconjunto que suma $T$ en base 4. Ese subconjunto corresponde a la asignación $x_1 = 1$, $x_2 = x_3 = 0$ ($y_1, z_2, z_3, y_4$):

- las cláusulas $C_1$ a $C_6$ se completan a 4 con sus holguras;
- $C_7 = (x_1 \lor x_3 \lor \lnot x_2)$ tiene dos literales verdaderos, y con $g_7 + h_7$ suma **5**;
- $C_8 = (\lnot x_1 \lor x_3 \lor x_2)$ es falsa, no recibe holguras y suma **0**.

Las diferencias son $d = (0, \dots, 0, +1, -4)$, y las dos últimas columnas valen $5 \cdot 4 + 0 = 20 = 4 \cdot 4 + 4$, igual que en $T$. La reducción dice "sí" para una fórmula insatisfacible.

**Bases 3 y 2.** También fallan, con cadenas de diferencias más largas que se cancelan. Con la misma fórmula, en base 3 un subconjunto deja $d = (0, 0, 0, 1, -3, 0, 0, 1, -2, -2, -2, -3)$, y en base 2 uno deja $d = (0, 1, -1, 0, -2, -2, -2, -2, -2, -2, -3, -2)$. En los dos casos, $\sum_j d_j b^j = 0$.

**La base más chica en que la reducción es correcta es 5.** Desde la 5 es correcta por el Teorema 2, y las bases 2, 3 y 4 tienen contraejemplos. Sin acarreos hace falta base 7.

**Comprobación.** Se probaron 100 fórmulas insatisfacibles: 60 como las de la §10 (las 8 cláusulas sobre tres variables más 0 a 2 al azar, en orden al azar) y las 8 cláusulas sobre $x_1, x_2, x_3$ en 40 órdenes distintos.

- En las bases 2, 3 y 4, las 100 tienen un subconjunto que suma $T$.
- En las bases 5 a 10, ninguna lo tiene.
- En 100 fórmulas al azar con 3 a 5 variables, la respuesta en bases 5 y 6 coincide con la satisfacibilidad en todas.

**Conclusión.** La columna más cargada suma 6, así que con base 7 no hay acarreos. Pero la reducción es correcta desde la base 5: la diferencia entre la suma de una columna y su meta está entre $-4$ y $2$, y mirando la columna de la derecha primero, una diferencia no nula tendría que ser múltiplo de la base. En base 4, una cláusula falsa ($d = -4$) se compensa con una cláusula vecina que suma 5 ($d = +1$), y la reducción acepta fórmulas insatisfacibles.

## Código

`extra 04/generate.py` construye la instancia de la §8 en cada base de 2 a 10 y cuenta, partiendo los números en dos mitades, los subconjuntos que suman $T$ en fórmulas insatisfacibles. También compara con la satisfacibilidad en bases 5 y 6, y muestra las diferencias por columna de los contraejemplos. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_bases.png` (por qué no alcanza la base 4).** Para cada base, cuántas de las 100 fórmulas insatisfacibles tienen un subconjunto que suma $T$: todas en las bases 2 a 4, ninguna desde la 5.

**`fig2_diferencias.png` (correcta con acarreos).** El rango de la suma de cada tipo de columna y su meta. La diferencia queda entre $-4$ y $2$, que es lo que usa el Teorema 2.
