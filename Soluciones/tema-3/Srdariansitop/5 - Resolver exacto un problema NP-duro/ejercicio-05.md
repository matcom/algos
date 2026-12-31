# Pregunta 5: 

[modelar] Mejora `independiente_max` con vértices de grado bajo. (a) Demuestra que un vértice de grado 0 o 1 está en algún conjunto independiente máximo, así que se puede meter sin ramificar. (b) Sea $v$ de grado 2 con vecinos $u$ y $w$. Demuestra que si $u$ y $w$ son adyacentes, hay un máximo que contiene a $v$; y si no lo son, hay un máximo que contiene a $v$ o contiene a $u$ y a $w$ a la vez. (c) Escribe el vector de la regla (b) cuando todos los grados son al menos 2 y usa el ejercicio 4. ¿Mejora la base del teorema 7 del algoritmo completo? Di qué rama manda y qué habría que cambiar para mejorarla.

---

## Modelo

**Convenciones.** $G = (V, E)$ es un grafo simple con $n$ vértices, $N(v)$ son los vecinos de $v$ y $N[v] = N(v) \cup \{v\}$. $\alpha(G)$ es el tamaño de un conjunto independiente máximo. `independiente_max` (§10) toma un vértice $v$ de grado máximo. Si su grado es $\le 2$, resuelve caminos y ciclos con el lema 5. Si no, ramifica con el lema 6:

$$\alpha(G) = \max\bigl(\alpha(G - v),\ 1 + \alpha(G - N[v])\bigr).$$

Con grado máximo $\ge 3$, la rama "sin $v$" quita 1 vértice y la rama "con $v$" quita al menos 4. Ese es el vector $(1, 4)$ del teorema 7, con base $\approx 1.3803$.

Las reglas nuevas se usan solo cuando el grado máximo es $\ge 3$. Con grado máximo $\le 2$ se sigue usando el lema 5.

## (a) Un vértice de grado 0 o 1 está en algún máximo

**Lema 1.** Si $\deg(v) \le 1$, existe un conjunto independiente máximo que contiene a $v$. Por tanto $\alpha(G) = 1 + \alpha(G - N[v])$, y se puede meter $v$ sin ramificar.

**Demostración.** Sea $I$ un independiente máximo. Si $v \in I$, ya está. Si no:

1. *$\deg(v) = 0$.* $I \cup \{v\}$ es independiente y tiene un elemento más que $I$, lo que contradice que $I$ sea máximo. Este caso no ocurre.
2. *$\deg(v) = 1$, con $N(v) = \{u\}$.* Si $u \notin I$, $I \cup \{v\}$ es independiente y mayor, lo que es una contradicción. Luego $u \in I$. Sea $I' = (I \setminus \{u\}) \cup \{v\}$. El único vecino de $v$ es $u$, que ya no está, así que $I'$ es independiente, tiene $|I'| = |I|$ y contiene a $v$.

Para la fórmula: si $I$ es un máximo con $v \in I$, entonces $I \setminus \{v\}$ es independiente en $G - N[v]$, y $\alpha(G) \le 1 + \alpha(G - N[v])$. A la inversa, un independiente de $G - N[v]$ más $v$ es independiente en $G$, y $\alpha(G) \ge 1 + \alpha(G - N[v])$. $\square$

## (b) Un vértice de grado 2

Sea $\deg(v) = 2$ con $N(v) = \{u, w\}$.

**Lema 2.** Si $u$ y $w$ son adyacentes, existe un máximo que contiene a $v$, y $\alpha(G) = 1 + \alpha(G - N[v])$.

**Demostración.** Sea $I$ un máximo con $v \notin I$. Como $uw \in E$, a lo sumo uno de $u$ y $w$ está en $I$.

1. Si ninguno está, $I \cup \{v\}$ es independiente y mayor, lo que es una contradicción.
2. Si está exactamente uno, digamos $u$, sea $I' = (I \setminus \{u\}) \cup \{v\}$. Los vecinos de $v$ son $u$, que se quitó, y $w$, que no está en $I$. Luego $I'$ es independiente, del mismo tamaño y contiene a $v$.

La fórmula sale como en el lema 1. $\square$

**Lema 3.** Si $u$ y $w$ no son adyacentes, existe un máximo que contiene a $v$, o uno que contiene a $u$ y a $w$ a la vez. Por tanto

$$\alpha(G) = \max\bigl(1 + \alpha(G - N[v]),\ 2 + \alpha(G - N[u] - N[w])\bigr).$$

**Demostración.** Sea $I$ un máximo. Si $v \in I$ o $\{u, w\} \subseteq I$, ya está. Si no, $v \notin I$ y a lo sumo uno de $u, w$ está en $I$.

1. Si ninguno está, $I \cup \{v\}$ es independiente y mayor, lo que es una contradicción.
2. Si está exactamente uno, digamos $u$, entonces $I' = (I \setminus \{u\}) \cup \{v\}$ es independiente, del mismo tamaño y contiene a $v$, por el mismo argumento que en el lema 2.

*La fórmula.* Cada término es el tamaño de un independiente, así que $\alpha(G)$ es mayor o igual que los dos: $\{v\}$ más un independiente de $G - N[v]$, y $\{u, w\}$ (independiente porque $uw \notin E$) más un independiente de $G - N[u] - N[w]$. Recíprocamente, el máximo de la primera parte contiene a $v$, y entonces $\alpha(G) = 1 + \alpha(G - N[v])$, o contiene a $u$ y $w$, y entonces $\alpha(G) = 2 + \alpha(G - N[u] - N[w])$. $\square$

**La segunda rama hace falta.** En el camino $u - v - w$ el único máximo es $\{u, w\}$, y ningún máximo contiene a $v$. No se puede meter $v$ sin ramificar.

## (c) El vector de la regla (b) y la base del algoritmo completo

**El vector.** Supongamos que el grado mínimo es al menos 2, porque la regla (a) ya se aplicó.

- Rama "meter $v$": se borra $N[v] = \{v, u, w\}$, es decir, **3** vértices.
- Rama "meter $u$ y $w$": se borra $N[u] \cup N[w] \supseteq \{u, v, w\}$. Además, $\deg(u) \ge 2$, así que $u$ tiene un vecino $x \ne v$, y $x \ne w$ porque $uw \notin E$. Se borran al menos **4** vértices. Pueden ser exactamente 4, si $u$ y $w$ comparten su otro vecino, como en un ciclo de 4.
- Si $u \sim w$, no hay ramificación (lema 2): una sola llamada que quita 3 vértices.

El vector es $(3, 4)$, y por el ejercicio 4, $\beta_{(3,4)} \approx 1.2207$, la raíz de $x^4 = x + 1$.

**¿Mejora la base del teorema 7?** **No**, si cada regla se analiza por separado. El algoritmo completo aplica (a), después (b), y solo ramifica en un vértice de grado máximo cuando todos los grados son $\ge 3$. Sus vectores son:

| situación | vector | $\beta$ |
|---|---|---|
| reglas sin ramificación (grado $\le 1$, o grado 2 con $u \sim w$) | $(1)$ | 1 |
| regla (b), $u \not\sim w$ | $(3, 4)$ | 1.2207 |
| ramificar en un vértice de grado $d \ge 3$ | $(1, d+1)$, en el peor caso $(1, 4)$ | 1.3803 |

La base de un algoritmo con varias reglas es la mayor de las bases. La razón: la inducción del ejercicio 4 con la cota $K\beta^n - 1$ funciona para un vector cuando $\sum_i \beta^{-a_i} \le 1$, y esa suma es decreciente en $\beta$. Con $\beta = 1.3803$ funcionan todas las reglas, y con un $\beta$ menor falla la de grado 3. **Manda la rama "sin $v$" de un vértice de grado 3**: quita un solo vértice, mientras que la otra rama quita 4. La regla (b) solo actúa en grafos con vértices de grado 2, y ese no es el peor caso.

## Qué habría que cambiar para mejorarla

El vector $(1, 4)$ aparece solo cuando se ramifica en un vértice de grado exactamente 3 y todos los grados son $\ge 3$, es decir, cuando el grafo es **3-regular**. Hay dos observaciones:

1. *Grado $\ge 4$.* Si el grado máximo es $\ge 4$, la rama "con $v$" quita al menos 5 vértices, y el vector es $(1, 5)$, con $\beta \approx 1.3247$ por el ejercicio 4. El algoritmo ya elige un vértice de grado máximo, así que esto no cambia nada en el código.
2. *3-regular.* En la rama "sin $v$", los tres vecinos de $v$ pasan a tener grado 2 y los demás vértices siguen con grado 3. La llamada siguiente sobre $G - v$ no ramifica en grado 3: aplica la regla (b) a un vecino de $v$. Hay dos casos. Si $G - v$ tiene grado máximo $\le 2$, es una sola llamada. Si no, como en $G - v$ el grado mínimo es 2, la regla (b) quita 3 y al menos 4 vértices de los $n - 1$ que quedan. Contando juntos los dos niveles, el vector de un vértice de grado 3 es $(4, 4, 5)$: "con $v$" queda en $n - 4$, y "sin $v$" se abre en $n - 4$ y $n - 5$. Su base es la raíz de $2x^{-4} + x^{-5} = 1$, es decir, de $x^5 = 2x + 1$: $\beta \approx 1.2906$. Si los dos vecinos de grado 2 son adyacentes, el vector es $(4, 4)$, con $\beta = 2^{1/4} \approx 1.1892$.

Lo que cambia es el **análisis**, no la ramificación: hay que mirar dos niveles juntos en el caso 3-regular, y para eso las reglas (a) y (b) tienen que aplicarse antes de volver a ramificar.

**Teorema A.** `independiente_max` con las reglas (a) y (b), aplicadas antes de ramificar, hace a lo sumo $2\beta^n - 1$ llamadas sobre un grafo de $n$ vértices, con $\beta = \beta_{(1,5)} \approx 1.3247$.

**Demostración.** Por inducción sobre $n$. Sea $L(G)$ el número de llamadas, y $\Phi(m) = 2\beta^m - 1$, que es creciente en $m$. Basta comprobar en cada caso que $L(G) \le \Phi(n)$, suponiendo la cota para los grafos con menos vértices.

1. *Grado máximo $\le 2$.* $L(G) = 1 \le \Phi(n)$, porque $\beta^n \ge 1$.
2. *Una sola llamada hija* (regla (a), o regla (b) con $u \sim w$). La hija tiene a lo sumo $n - 1$ vértices: $L(G) \le 1 + \Phi(n-1) = 2\beta^{n-1} \le \Phi(n)$, porque $2\beta^{n-1} \le 2\beta^n - 1 \iff 1 \le 2\beta^{n-1}(\beta - 1)$. Esto vale para $n \ge 4$, ya que con grado máximo $\ge 3$ hay al menos 4 vértices, y $2 \cdot 1.3247^3 \cdot 0.3247 \approx 1.51 \ge 1$.
3. *Regla (b) con $u \not\sim w$.* $L(G) \le 1 + \Phi(n-3) + \Phi(n-4) = 2\beta^n(\beta^{-3} + \beta^{-4}) - 1 \le \Phi(n)$, porque $\beta \ge \beta_{(3,4)}$ implica $\beta^{-3} + \beta^{-4} \le 1$.
4. *Ramificar en un vértice de grado $\ge 4$.* $L(G) \le 1 + \Phi(n-1) + \Phi(n-5) = 2\beta^n(\beta^{-1} + \beta^{-5}) - 1 = \Phi(n)$, por la definición de $\beta$.
5. *Ramificar en grado 3.* Ninguna regla se aplicó, así que todos los grados son $\ge 3$ y el máximo es 3: $G$ es 3-regular. Por la observación 2, $L(G - v) \le 1 + \Phi(n-4) + \Phi(n-5)$ (si $G - v$ tiene grado máximo $\le 2$, $L(G - v) = 1$, que es menor). Luego

   $$L(G) \le 1 + \Phi(n-4) + L(G - v) \le 2 + 2\Phi(n-4) + \Phi(n-5) = 2\beta^n(2\beta^{-4} + \beta^{-5}) - 1 \le \Phi(n),$$

   porque $\beta \ge \beta_{(4,4,5)}$. $\blacksquare$

Ahora la base la manda la rama de grado $\ge 4$, con el vector $(1, 5)$. Bajarla más exige reglas para los vértices de grado 4, que es lo que hacen los algoritmos más finos que cita el capítulo.

## Comprobación con código

`extra 05/generate.py` implementa `independiente_max` como en la §10 y la versión con las reglas (a) y (b).

- **Las reglas.** En 1500 grafos al azar con $n \le 9$ se revisaron, contra todos los máximos, 1472 vértices de grado 0, 2114 de grado 1, 637 de grado 2 con vecinos adyacentes y 1144 con vecinos no adyacentes. Siempre existe un máximo de la forma que dicen los lemas 1, 2 y 3. En 286 casos con vecinos no adyacentes ningún máximo contiene a $v$, así que la segunda rama del lema 3 es necesaria.
- **Correctitud.** En 600 grafos con $n \le 13$, las dos versiones coinciden con la fuerza bruta.
- **Las bases.** La bisección da $1.380278$ para $(1, 4)$, $1.220744$ para $(3, 4)$, $1.324718$ para $(1, 5)$, $1.290649$ para $(4, 4, 5)$ y $1.189207$ para $(4, 4)$. La recurrencia del teorema 7, $C(n) = 1 + C(n-1) + C(n-4)$, crece con cociente $1.380278$. La del análisis fino, $D(n)$, que toma el máximo de los cuatro casos del teorema A, crece con cociente $1.324718$.
- **Llamadas medidas** (peor de 5 grafos). En grafos 3-regulares con $n = 50$, el capítulo hace 20 217 llamadas y la versión con reglas 618. En grafos al azar de grado medio 4, 3715 contra 124. Ninguna medición pasa de $C(n)$ ni de $D(n)$.

La comprobación respalda las demostraciones, pero no las sustituye.

**Conclusión.** Los vértices de grado 0 y 1, y los de grado 2 con vecinos adyacentes, se meten sin ramificar. Un vértice de grado 2 con vecinos no adyacentes da el vector $(3, 4)$, con base 1.2207. Eso no mejora el teorema 7, porque manda la rama "sin $v$" de un vértice de grado 3, con vector $(1, 4)$ y base 1.3803. Para mejorarla hay que ver que esa rama solo ocurre en grafos 3-regulares y que deja vecinos de grado 2, de modo que la regla (b) actúa enseguida: el vector conjunto es $(4, 4, 5)$, con base 1.2906, y la base del algoritmo baja a la de grado $\ge 4$, $\beta_{(1,5)} \approx 1.3247$.

## Código

**`fig1_reglas.png` ((a) y (b)).** Las cuatro situaciones: grado 1, grado 2 con vecinos adyacentes y las dos ramas de grado 2 con vecinos no adyacentes. En rojo, lo que entra al conjunto. En gris punteado, lo que se borra. En la rama "meter $u$ y $w$" se borran $u$, $v$, $w$ y los otros vecinos de $u$ y $w$, al menos 4 vértices si el grado mínimo es 2.

**`fig2_bases.png` ((c) y qué habría que cambiar).** La base $\beta$ de cada vector. En rojo, $(1, 4)$, la que manda en el teorema 7. En naranja, $(1, 5)$, la que manda después del análisis fino. En azul, las de la regla (b) y del caso 3-regular, que quedan por debajo.

**`fig3_llamadas.png` (comprobación experimental).** Llamadas a `rec`, peor de 5 grafos, en grafos 3-regulares y en grafos al azar de grado medio 4, en escala logarítmica: el capítulo en verde y la versión con reglas en azul. Las líneas discontinuas son $C(n)$, con base 1.3803, y $D(n)$, con base 1.3247.
