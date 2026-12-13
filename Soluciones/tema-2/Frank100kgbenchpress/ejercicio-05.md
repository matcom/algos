## (a) Después de la primera fase: matching maximal y fracción $1/2$

En la red bipartita del capítulo 13, la primera fase de Dinic trabaja sobre el grafo de niveles:

$$
s\longrightarrow L\longrightarrow R\longrightarrow t.
$$

Como todas las capacidades son unitarias, el flujo obtenido es entero y cada camino de flujo corresponde a una arista del emparejamiento. Por tanto, un flujo en el grafo de niveles corresponde a un emparejamiento $M$.

Un flujo bloqueante significa que todos los caminos de $s$ a $t$ del grafo de niveles contienen alguna arista saturada.

Supongamos que existiera una arista $uv$, con $u\in L$ y $v\in R$, cuyos dos extremos estuvieran libres, es decir, que ninguno perteneciera a una arista de $M$. Entonces las aristas $s\to u$, $u\to v$ y $v\to t$ no estarían saturadas, por lo que seguiría existiendo el camino:

$$
s\to u\to v\to t.
$$

Esto contradice que el flujo sea bloqueante.

Por tanto, después de la primera fase no queda ninguna arista cuyos dos extremos estén libres. En consecuencia, $M$ es un emparejamiento maximal.

Ahora, sea $M^*$ un emparejamiento máximo. Como $M$ es maximal, cada arista de $M^*$ debe tener al menos un extremo cubierto por alguna arista de $M$; de lo contrario, podríamos agregarla a $M$, contradiciendo su maximalidad.

Además, cada arista de $M$ puede cubrir como máximo dos aristas de $M^*$, una por cada extremo, porque $M^*$ también es un emparejamiento.

Por tanto:

$$
|M^*|\leq 2|M|.
$$

Reordenando:

$$
\boxed{|M|\geq\frac{1}{2}|M^*|}.
$$

La cota es ajustada.

Consideremos el camino:

$$
a_1-b_1-a_2-b_2.
$$

El emparejamiento:

$$
M=\{a_2b_1\}
$$

es maximal, porque los dos vértices libres, $a_1$ y $b_2$, no están conectados por una arista.

Sin embargo, el emparejamiento máximo es:

$$
M^*=\{a_1b_1,a_2b_2\}.
$$

Por tanto:

$$
|M|=1,\qquad |M^*|=2.
$$

Se alcanza exactamente la fracción:

$$
\frac{|M|}{|M^*|}=\frac{1}{2}.
$$

El algoritmo goloso del capítulo 10, §10, también produce un emparejamiento maximal y, por el mismo argumento, garantiza al menos la mitad del óptimo. El ejercicio 10 del capítulo 10 muestra que esta garantía es ajustada.

En conclusión, después de una sola fase, Dinic no mejora la garantía de peor caso del algoritmo goloso: ambos garantizan al menos una fracción $1/2$ del emparejamiento máximo, y esta cota puede alcanzarse.

---

## (b) Cota con $j$: $\displaystyle |M|\geq\frac{j}{j+1}|M^*|$

Sea $M$ el emparejamiento actual y $M^*$ un emparejamiento máximo.

Si $M=M^*$, la desigualdad se cumple trivialmente. Supongamos entonces que $M$ no es máximo.

Consideramos la diferencia simétrica:

$$
M\triangle M^*=(M\setminus M^*)\cup(M^*\setminus M).
$$

Como ambos conjuntos son emparejamientos, sus componentes conexas son ciclos alternantes y caminos alternantes.

Los caminos alternantes pueden tener igual número de aristas de ambos emparejamientos o tener una arista más de uno de ellos.

Sin embargo, no puede existir un camino con una arista más de $M$ que de $M^*$, porque dicho camino sería aumentante respecto de $M^*$, contradiciendo que $M^*$ es máximo.

Por tanto, los únicos caminos que contribuyen a la diferencia de cardinalidades son los que tienen una arista más de $M^*$ que de $M$. Estos son precisamente caminos aumentantes respecto de $M$.

Como:

$$
|M^*|-|M|
$$

es la diferencia entre las cantidades de aristas de ambos emparejamientos, existe exactamente:

$$
|M^*|-|M|
$$

caminos aumentantes respecto de $M$.

Además, estos caminos son disjuntos en vértices, porque pertenecen a componentes conexas distintas de la diferencia simétrica.

Sea $j$ el número de aristas de $M$ que contiene un camino aumentante más corto respecto de $M$.

Por definición, cualquier camino aumentante respecto de $M$ tiene al menos $j$ aristas de $M$.

Como los caminos aumentantes considerados son disjuntos en vértices, ninguna arista de $M$ puede pertenecer a dos de ellos.

Por tanto, el número total de aristas de $M$ utilizadas por estos caminos es al menos:

$$
j\bigl(|M^*|-|M|\bigr).
$$

Sin embargo, ese número no puede superar el total de aristas de $M$. Luego:

$$
j\bigl(|M^*|-|M|\bigr)\leq |M|.
$$

Desarrollando:

$$
j|M^*|-j|M|\leq |M|.
$$

Reordenando:

$$
j|M^*|\leq (j+1)|M|.
$$

Finalmente:

$$
\boxed{|M|\geq\frac{j}{j+1}|M^*|}.
$$

---

## (c) Fracción garantizada después de $p$ fases

En la red de flujo construida para el emparejamiento bipartito, las aristas de la red residual tienen una estructura particular:

* Las aristas no pertenecientes a $M$ están orientadas de $L$ hacia $R$.
* Las aristas pertenecientes a $M$ tienen su dirección invertida, de $R$ hacia $L$.

Además, las aristas residuales que salen de $s$ llegan a vértices libres de $L$, y las que llegan a $t$ proceden de vértices libres de $R$.

Por tanto, cualquier camino residual simple de $s$ a $t$ tiene la forma:

$$
s\to L\to R\to L\to R\to\cdots\to R\to t.
$$

Es decir, alterna entre aristas que no pertenecen al emparejamiento y aristas que sí pertenecen a él.

Si un camino aumentante tiene $j$ aristas pertenecientes a $M$, entonces tiene $j+1$ aristas que no pertenecen a $M$. En la red de flujo se añaden las dos aristas correspondientes a $s$ y $t$.

Por tanto, su longitud es:

$$
d=1+(j+1)+j+1.
$$

Simplificando:

$$
\boxed{d=2j+3}.
$$

Inicialmente, cuando $M=\varnothing$, si existe al menos una arista en el grafo bipartito, la distancia mínima de $s$ a $t$ es:

$$
d_0=3.
$$

Por el Lema 3 del capítulo 13, después de cada fase de Dinic, la distancia mínima de $s$ a $t$ en la red residual crece estrictamente.

Además, como todas las distancias posibles entre $s$ y $t$ son impares, ese crecimiento es de al menos dos unidades por fase.

Por tanto, si después de $p$ fases todavía existe un camino aumentante, la distancia mínima satisface:

$$
d_p\geq 3+2p.
$$

Por otra parte, sabemos que:

$$
d_p=2j+3.
$$

Combinando ambas expresiones:

$$
2j+3\geq 3+2p.
$$

Entonces:

$$
2j\geq 2p,
$$

y finalmente:

$$
\boxed{j\geq p}.
$$

Aplicando el resultado del apartado (b):

$$
|M_p|\geq\frac{j}{j+1}|M^*|.
$$

Como la función $j/(j+1)$ es creciente para $j\geq 0$, podemos sustituir $j$ por su cota inferior $p$:

$$
\boxed{
|M_p|\geq\frac{p}{p+1}|M^*|
}.
$$

Si después de $p$ fases ya no existe ningún camino aumentante, entonces $M_p=M^*$, por lo que la misma desigualdad se cumple trivialmente.

En conclusión, después de $p$ fases de Dinic, la fracción del emparejamiento máximo garantizada es:

$$
\boxed{|M_p|\geq\frac{p}{p+1}|M^*|}.
$$

### Relación con Hopcroft–Karp

Para $p=1$, recuperamos la cota del apartado (a):

$$
|M_1|\geq\frac{1}{2}|M^*|.
$$

Para $p=\lceil\sqrt{|V|}\rceil$, obtenemos:

$$
|M_p|\geq
\frac{\lceil\sqrt{|V|}\rceil}
{\lceil\sqrt{|V|}\rceil+1}|M^*|.
$$

Además, el número de aristas que faltan para alcanzar un emparejamiento máximo queda acotado por:

$$
\begin{aligned}
|M^*|-|M_p|
&\leq |M^*|-\frac{p}{p+1}|M^*|\\
&=\frac{|M^*|}{p+1}\\
&\leq\frac{|V|}{2(p+1)},
\end{aligned}
$$

porque un emparejamiento puede tener como máximo $|V|/2$ aristas.

Si $p=\lceil\sqrt{|V|}\rceil$, quedan como máximo $O(\sqrt{|V|})$ aumentos por realizar. Como cada fase adicional que se ejecute aumenta el tamaño del emparejamiento al menos en una unidad, hacen falta como máximo $O(\sqrt{|V|})$ fases adicionales.

Esta es precisamente la idea que permite obtener la cota habitual de $O(\sqrt{|V|})$ fases de Hopcroft–Karp.