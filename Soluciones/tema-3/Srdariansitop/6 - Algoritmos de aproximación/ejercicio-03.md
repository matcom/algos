# Pregunta 3: 

Para cada $k \ge 2$, construye una entrada de set cover con todos los costos iguales a 1, del orden de $2^k$ elementos, en la que el óptimo usa 2 conjuntos y el goloso de §10, sin empates en ningún paso, usa $k$. Deduce que la razón del goloso no está acotada por ninguna constante. (Pista: dos conjuntos grandes que parten el universo, y otros que crecen al doble.)

---

## La construcción

Sea $k \ge 2$. El universo se parte en $k$ grupos $G_1, \dots, G_k$, con $|G_i| = 2^i$, y cada grupo se parte en dos mitades iguales, $G_i = A_i \cup B_i$, con $|A_i| = |B_i| = 2^{i-1}$. Los conjuntos, todos de costo 1, son:

- $A = A_1 \cup \dots \cup A_k$ y $B = B_1 \cup \dots \cup B_k$, los dos conjuntos grandes que parten el universo, con $|A| = |B| = \sum_{i=1}^{k} 2^{i-1} = 2^k - 1$;
- $S_i = G_i$ para $i = 1, \dots, k$, los que crecen al doble: $|S_i| = 2^i$.

El universo tiene $n = \sum_{i=1}^k 2^i = 2^{k+1} - 2$ elementos, del orden de $2^k$, y hay $k + 2$ conjuntos.

## El óptimo usa 2 conjuntos

$A \cup B = U$, así que $\mathrm{OPT} \le 2$. Ningún conjunto solo cubre $U$: $A$ no tiene los elementos de $B$, $B$ no tiene los de $A$, y $S_i$ no tiene los de $G_j$ para $j \ne i$, que existen porque $k \ge 2$. Luego $\mathrm{OPT} = 2$.

## El goloso usa $k$, sin empates

Con costos 1, el precio de la §10 es $1/|S \cap R|$, donde $R$ son los elementos que faltan. Minimizar el precio es elegir el conjunto que cubre **más elementos nuevos**.

**Lema A.** Antes del paso $t$ ($t = 1, \dots, k$), los elementos sin cubrir son exactamente $G_1 \cup \dots \cup G_i$, con $i = k - t + 1$. En ese paso, el goloso elige $S_i$, y es el único conjunto de precio mínimo.

**Demostración.** Por inducción en $t$. Para $t = 1$ no hay nada cubierto, es decir, $R = G_1 \cup \dots \cup G_k$. Supongamos que $R = G_1 \cup \dots \cup G_i$. Los elementos nuevos que ofrece cada conjunto son:

- $A$: $|A_1| + \dots + |A_i| = 1 + 2 + \dots + 2^{i-1} = 2^i - 1$. Lo mismo para $B$.
- $S_j$ con $j \le i$: $2^j$.
- $S_j$ con $j > i$: 0, porque ya está cubierto entero.

El máximo es $2^i$, el de $S_i$, y es **estricto**: $2^i > 2^i - 1$ (frente a $A$ y $B$) y $2^i > 2^j$ para $j < i$. El goloso elige $S_i$ sin que haya empate posible, y después quedan $G_1 \cup \dots \cup G_{i-1}$, que es la afirmación para $t + 1$. $\square$

Por el lema A, el goloso elige $S_k, S_{k-1}, \dots, S_1$, en ese orden, y termina después de $k$ pasos, cuando ya no falta nada. Usa $k$ conjuntos.

**Ejemplo, $k = 4$, $n = 30$.**

| paso | nuevos que ofrece cada conjunto | elige |
|---|---|---|
| 1 | $A{:}15$, $B{:}15$, $S_1{:}2$, $S_2{:}4$, $S_3{:}8$, $S_4{:}16$ | $S_4$ |
| 2 | $A{:}7$, $B{:}7$, $S_1{:}2$, $S_2{:}4$, $S_3{:}8$ | $S_3$ |
| 3 | $A{:}3$, $B{:}3$, $S_1{:}2$, $S_2{:}4$ | $S_2$ |
| 4 | $A{:}1$, $B{:}1$, $S_1{:}2$ | $S_1$ |

En cada paso, $A$ y $B$ pierden por un solo elemento. Ese es el truco: cada $S_i$ tiene un elemento más que lo que queda de $A$, y el goloso, que solo mira el paso actual, nunca ve que $A$ y $B$ juntos lo cubren todo.

## La razón no está acotada

$$\frac{\text{goloso}}{\mathrm{OPT}} = \frac{k}{2} = \frac{\log_2(n + 2) - 1}{2},$$

que crece sin límite con $n$. Para cualquier constante $\alpha$, la entrada con $k > 2\alpha$ tiene razón mayor que $\alpha$, así que el goloso no es una $\alpha$-aproximación para ninguna constante. Es coherente con el teorema 9: $k/2 \le H_n$ (con $k = 12$, $n = 8190$, la razón es 6 y $H_n \approx 9.59$). La familia muestra que la razón $\Theta(\log n)$ del goloso es real y no un defecto de la demostración.

## Comprobación con código

`extra 03/generate.py` construye la entrada para $k = 2, \dots, 12$ y corre el `set_cover_goloso` del capítulo, registrando en cada paso si el precio mínimo está empatado. En todos los casos, $n = 2^{k+1} - 2$, el goloso elige $S_k, \dots, S_1$ ($k$ conjuntos) sin ningún empate, y el óptimo por fuerza bruta es 2. La razón va de $1$ ($k = 2$) a $6$ ($k = 12$).

**Conclusión.** Con dos mitades $A$ y $B$ de $2^k - 1$ elementos y grupos $S_i$ de $2^i$, el goloso prefiere siempre al $S_i$ más grande que queda, porque tiene un elemento más que lo que queda de $A$ o de $B$. Usa $k$ conjuntos donde bastan 2, y la razón $k/2 = \Theta(\log n)$ no la acota ninguna constante.

## Código

**`fig1_construccion.png` (la construcción).** Para $k = 4$, el universo como un rectángulo de dos filas, $A$ arriba y $B$ abajo, en verde discontinuo, y cuatro columnas de anchos $8, 4, 2, 1$, que son los $S_i$, en naranja, con el paso en que el goloso elige cada uno.

**`fig2_razon.png` (la razón no está acotada).** La razón $k/2$ del goloso contra $n$, en escala logarítmica, junto a $H_n$ y a $(\log_2(n+2) - 1)/2$. La razón crece como $\log n$, siempre por debajo de $H_n$.
