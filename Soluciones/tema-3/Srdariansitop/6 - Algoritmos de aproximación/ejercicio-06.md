# Pregunta 6: 

★ En MAX-CUT se parte el conjunto de vértices de un grafo con $m$ aristas en dos lados, y se quiere maximizar el número de aristas que cruzan. La búsqueda local empieza con cualquier partición y, mientras algún vértice tenga más vecinos de su propio lado que del otro, lo cambia de lado. Demuestra que hace a lo sumo $m$ cambios y que al terminar cruzan al menos $m/2$ aristas. Deduce que es una $1/2$-aproximación, y di cuál fue la cota del óptimo.

---

## Notación

Sea $G = (V, E)$ un grafo con $|E| = m$ aristas, y $(L, R)$ la partición actual de los vértices. Llamamos $c(L, R)$ al número de aristas que cruzan el corte. Para un vértice $v$ de grado $d(v)$, sea $s(v)$ el número de vecinos que tiene **en su mismo lado**. Los otros $d(v) - s(v)$ vecinos están del otro lado. La búsqueda local cambia de lado a $v$ cuando $s(v) > d(v) - s(v)$.

## A lo sumo $m$ cambios

**Lema A.** Cada cambio aumenta $c(L, R)$ en al menos 1.

**Demostración.** Al pasar $v$ al otro lado, solo cambian las aristas que inciden en $v$. Las $s(v)$ que antes eran internas pasan a cruzar, y las $d(v) - s(v)$ que cruzaban pasan a ser internas. Las demás aristas no cambian. El corte varía en

$$\Delta = s(v) - \bigl(d(v) - s(v)\bigr) = 2s(v) - d(v).$$

La regla solo cambia $v$ cuando $s(v) > d(v) - s(v)$, es decir, cuando $2s(v) - d(v) > 0$. Como $\Delta$ es entero, $\Delta \ge 1$. $\square$

**Teorema B.** La búsqueda local termina después de a lo sumo $m$ cambios.

**Demostración.** El corte empieza en un valor de al menos 0 y nunca puede pasar de $m$, porque cruzan a lo sumo todas las aristas. Por el lema A, cada cambio lo sube al menos 1. Después de $k$ cambios, el corte vale al menos $k$, así que $k \le m$. $\blacksquare$

El costo de cada cambio es polinomial: basta recorrer los vértices y contar sus vecinos, en $O(n + m)$ por pasada. Como la búsqueda hace a lo sumo $m$ cambios, hay a lo sumo $m + 1$ pasadas, y el tiempo total es $O(m(n + m))$. Esto es lo que la convierte en un algoritmo de aproximación, porque una búsqueda local sin esta cota podría tardar un tiempo exponencial.

## Al terminar cruzan al menos $m/2$

**Teorema C.** Cuando la búsqueda se detiene, $c(L, R) \ge m/2$.

**Demostración.** Si la búsqueda se detuvo, ningún vértice cumple la condición para cambiar, así que $s(v) \le d(v) - s(v)$ para todo $v$. Sumamos esa desigualdad sobre todos los vértices.

- A la izquierda, $\sum_v s(v)$ cuenta cada arista interna dos veces, una por cada extremo. Vale $2I$, donde $I$ es el número de aristas internas.
- A la derecha, $\sum_v (d(v) - s(v))$ cuenta cada arista que cruza dos veces. Vale $2c$, donde $c = c(L, R)$.

Entonces $2I \le 2c$, es decir, $I \le c$. Como $I + c = m$, queda $m - c \le c$, o sea, $c \ge m/2$. $\blacksquare$

## Es una $1/2$-aproximación

**Corolario D.** La búsqueda local es una $1/2$-aproximación de MAX-CUT.

**Demostración.** Corre en tiempo polinomial por el teorema B. Ningún corte puede tener más aristas cruzando que aristas tiene el grafo, así que

$$\mathrm{OPT} \le m.$$

Con el teorema C,

$$c(L, R) \ge \frac{m}{2} \ge \frac12\,\mathrm{OPT}. \qquad \blacksquare$$

**La cota del óptimo.** La cota fue $\mathrm{OPT} \le m$, el número total de aristas. Como MAX-CUT es un problema de maximizar, la cota es superior, y es la análoga a "el óptimo es a lo sumo $k$" de MAX-3SAT en la §12. Es la más simple que hay.

**La razón $1/2$ es justa para esta búsqueda.** En el ciclo $C_4$, con vértices $0{-}1{-}2{-}3{-}0$, empezamos con la partición $\{0, 1\} \mid \{2, 3\}$. Cada vértice tiene un vecino de su lado y uno del otro, así que $s(v) = 1 = d(v) - s(v)$ y nadie cambia. El corte vale 2. El óptimo $\{0, 2\} \mid \{1, 3\}$ corta las 4 aristas. La razón es exactamente $1/2$, y lo mismo pasa con cualquier número de copias disjuntas de $C_4$. Aquí la cota $\mathrm{OPT} \le m$ es exacta ($\mathrm{OPT} = m = 4$), y lo que falla es el algoritmo: se queda en un óptimo local que solo garantiza $m/2$.

## Comprobación con código

`extra 06/generate.py` implementa la búsqueda local. La mitad de las veces empieza con todos los vértices del mismo lado, que es el corte 0, y la otra mitad con una partición al azar.

- **Al azar.** En 1947 grafos al azar con $n$ de 3 a 12, comparados con el óptimo por fuerza bruta, siempre se cumplen las tres afirmaciones: a lo sumo $m$ cambios, corte final de al menos $m/2$, y corte de al menos $\mathrm{OPT}/2$. Además, cada cambio subió el corte en exactamente $2s(v) - d(v) \ge 1$. La peor razón medida fue $1/2$, y el mayor cociente entre cambios y aristas fue 1. Ese caso es el de una sola arista con los dos extremos del mismo lado: se necesita un cambio, y $m = 1$.
- **El ejemplo de la figura 1.** Con $n = 14$ y $m = 35$, empezando con todos del mismo lado, la búsqueda hace 10 cambios. El corte pasa de 0 a 26, que en esta entrada es el óptimo, por encima de $m/2 = 17.5$.
- **La entrada ajustada.** En $C_4$ y en 2 a 5 copias de $C_4$, la razón fue exactamente $1/2$.

**Conclusión.** Cada cambio sube el corte en al menos 1, así que hay a lo sumo $m$ cambios. En el óptimo local, cada vértice tiene al menos la mitad de sus vecinos del otro lado, y al sumar sobre los vértices cruzan al menos $m/2$ aristas. Con la cota $\mathrm{OPT} \le m$, eso es una $1/2$-aproximación, y $C_4$ muestra que no se puede mejorar para esta búsqueda. El experimento respalda la demostración, pero no la sustituye.

## Código

**`fig1_corte_por_cambio.png` (a lo sumo $m$ cambios).** El corte después de cada cambio en el grafo de 14 vértices y 35 aristas. Sube en escalones de al menos 1, desde 0. Se marcan $m/2$, $\mathrm{OPT}$ y la cota $m$.

**`fig2_c4_ajustado.png` (la razón $1/2$ es justa).** $C_4$ en el óptimo local $\{0,1\} \mid \{2,3\}$, con 2 aristas que cruzan, y en el óptimo $\{0,2\} \mid \{1,3\}$, con 4.
