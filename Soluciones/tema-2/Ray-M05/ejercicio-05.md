# Ejercicio 5. Dinic y el emparejamiento después de algunas fases

> **Enunciado.** [demostración] (capítulos 10 y 13) Sea $M$ el emparejamiento que tiene Dinic sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto. Demuestra que $|M| \ge \frac{j}{j+1}|M^*|$, con los Lemas 5 y 6 y la descomposición en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic si se detiene después de $p$ fases.

## Respuesta

- **(a)** $M$ es maximal y $|M| \ge \tfrac12 |M^*|$, igual que el goloso del capítulo 10, §10.
- **(b)** $|M| \ge \frac{j}{j+1}|M^*|$.
- **(c)** Después de $p$ fases, $|M| \ge \frac{p}{p+1}|M^*|$.

### Justificación

La red tiene $s \to a$ (capacidad 1) para cada vértice $a$ de la izquierda, $a \to b$ (capacidad 1) para cada arista del grafo, y $b \to t$ (capacidad 1) para cada vértice $b$ de la derecha. Un flujo entero es un emparejamiento, y $M$ es el conjunto de aristas $a \to b$ con flujo.

**(a)** Al comienzo todos los caminos de $s$ a $t$ tienen largo $3$ ($s, a, b, t$), así que el grafo de niveles de la primera fase es toda la red. La fase termina con un flujo bloqueante: cada camino $s, a, b, t$ del grafo de niveles tiene una arista saturada. Supongamos una arista $(a, b)$ con $a$ y $b$ libres después de la fase. Entonces $s \to a$ y $b \to t$ no están saturadas, y $a \to b$ tampoco (no tiene flujo), así que $s, a, b, t$ sería un camino del grafo de niveles sin arista saturada. Eso contradice el bloqueo. Así que $M$ es maximal.

Todo emparejamiento maximal cumple $|M^*| \le 2|M|$: cada arista de $M^*$ tiene al menos un extremo cubierto por $M$ (si no, sus dos extremos estarían libres); cada vértice cubierto por $M$ está en a lo sumo una arista de $M^*$; y $M$ cubre $2|M|$ vértices. Entonces se garantiza $|M| \ge \frac12|M^*|$. Es lo mismo que el goloso del capítulo 10, §10 (ejercicio 10): el emparejamiento es la intersección de dos matroides de partición (a lo sumo una arista por vértice izquierdo, a lo sumo una por vértice derecho), y el goloso, que devuelve un emparejamiento maximal, garantiza la mitad. La primera fase de Dinic es, de hecho, un goloso. La garantía es justa: en un camino de tres aristas, $M$ puede ser la arista del medio y $|M^*| = 2$.

**(b)** Sea $f = M$ como flujo. Por el Lema 5, la red residual de $f$ es otra red unitaria, y por el Lema 6 su flujo máximo vale $|M^*| - |M|$. Por la descomposición de la §12, ese flujo se descompone en $k = |M^*| - |M|$ caminos de $s$ a $t$, que no comparten vértices internos.

Un camino de aumento con $j'$ aristas de $M$ (recorridas al revés) tiene $2j' + 2$ vértices internos y largo $2j' + 3$. Como el más corto tiene $j$ aristas de $M$, cada camino de la descomposición tiene al menos $j$. Los caminos no comparten vértices internos, y los dos extremos de una arista de $M$ son internos, así que no comparten aristas de $M$. Entonces

$$
k\, j \le |M| \quad\Longrightarrow\quad (|M^*| - |M|)\, j \le |M| \quad\Longrightarrow\quad |M| \ge \frac{j}{j+1}\,|M^*| .
$$

**(c)** Todo camino de $s$ a $t$ en la red residual alterna izquierda y derecha: $s, a_1, b_1, \dots, a_q, b_q, t$ tiene largo $2q + 1$, siempre impar. Al empezar la fase $1$ la distancia es $3$. Por el Lema 3 del capítulo 13, la distancia crece estrictamente en cada fase, y por ser impar crece al menos $2$. Después de $p$ fases es al menos $2p + 3$. El camino de aumento más corto tiene entonces largo $2j + 3 \ge 2p + 3$, o sea $j \ge p$, y por (b),

$$
|M| \ge \frac{p}{p+1}\,|M^*| .
$$

Con $p = 1$ se recupera la mitad de (a). Si no queda camino de aumento, $M$ es máximo.
