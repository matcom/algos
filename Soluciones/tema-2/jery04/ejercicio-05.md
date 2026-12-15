# Ejercicio 5: Cuánto garantiza Dinic si se detiene antes

> **Enunciado:** Sea $M$ el emparejamiento que tiene Dinic sobre la red bipartita después de algunas fases, y $M^*$ uno máximo. (a) Demuestra que después de la primera fase $M$ es maximal. ¿Qué fracción de $|M^*|$ garantiza? Compáralo con el goloso del capítulo 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto. Demuestra que $|M| \ge \frac{j}{j+1}|M^*|$. (c) Di qué fracción de $|M^*|$ garantiza Dinic si se detiene después de $p$ fases.


## 1. Enunciado preciso del problema

**Qué es la entrada.** Un grafo bipartito con lados $X$ e $Y$ y su red (capítulo 13, §12): $s \to x$, $x \to y$ por cada arista, $y \to t$, todo con capacidad 1.

**Qué es la salida.** Cotas inferiores para $|M| / |M^*|$, donde $|M|$ es el valor del flujo tras las fases ejecutadas.

**Supuesto.** El grafo tiene al menos una arista (si no, todo es trivial).

## 2. Observación clave

La red es unitaria, y la residual de un flujo entero en una red unitaria también lo es (Lema 5). Por el Lema 6, lo que falta por emparejar es el valor del flujo máximo de la residual, y ese flujo se descompone en caminos sin vértices internos comunes. Si esos caminos son largos, no pueden ser muchos.

## 3. Procedimiento

### (a) La primera fase deja un emparejamiento maximal

En la primera fase el flujo es cero, la distancia de $s$ a $t$ es 3 y el grafo de niveles contiene todos los caminos $s \to x \to y \to t$. La fase termina con un flujo bloqueante.

Supongo que al terminar existe una arista $xy$ con $x$ e $y$ libres. Entonces $s \to x$ y $y \to t$ no llevan flujo, y $x \to y$ tampoco. El camino $s\,x\,y\,t$ es un camino del grafo de niveles sin ninguna arista saturada, lo que contradice que el flujo sea bloqueante. Por tanto $M$ es maximal. $\square$

**Fracción garantizada.** $M$ cubre $2|M|$ vértices. Cada arista de $M^*$ toca al menos uno de ellos (por maximalidad), y dos aristas de $M^*$ no comparten vértice. Luego $|M^*| \le 2|M|$, es decir,

$$|M| \ge \tfrac{1}{2}\,|M^*|.$$

**Comparación con el capítulo 10.** El goloso sobre la intersección de dos matroides de partición garantiza también $1/2$ (§10 y ejercicio 10), y esa garantía vale para cualquier función de peso no negativa. La primera fase de Dinic da lo mismo solo en cardinal. La diferencia es que Dinic no se queda allí: las fases siguientes pueden deshacer decisiones usando aristas inversas, y el goloso no.

### (b) La cota $j/(j+1)$

Un camino de aumento más corto con $j$ aristas de $M$ alterna $j+1$ aristas libres con $j$ aristas emparejadas. En la red tiene $1 + (2j+1) + 1 = 2j+3$ arcos.

Por el Lema 6, el flujo máximo de la residual vale $|M^*| - |M|$. Por el Lema 5 la residual es unitaria, así que ese flujo se descompone en $|M^*| - |M|$ caminos de $s$ a $t$ sin vértices internos comunes (§12).

Cada uno de esos caminos es un camino de aumento, así que tiene al menos $2j+3$ arcos. En un camino simple de la residual, los arcos que van de $Y$ a $X$ son aristas de $M$ recorridas al revés, y un camino de $2L+3$ arcos usa $L$ de ellas. Por tanto cada camino usa al menos $j$ aristas de $M$. Como no comparten vértices, no comparten aristas de $M$:

$$j\,\bigl(|M^*| - |M|\bigr) \le |M|.$$

Despejando, $j\,|M^*| \le (j+1)\,|M|$, o sea

$$|M| \ge \frac{j}{j+1}\,|M^*|. \qquad \square$$

### (c) Después de $p$ fases

**Paridad.** Asigno a $s$ la capa 0, a $X$ la 1, a $Y$ la 2 y a $t$ la 3. Todo arco residual, directo o inverso, une capas consecutivas, así que cambia la capa en $\pm 1$. Un camino de $s$ a $t$ avanza en total 3 capas y por eso tiene longitud impar.

**Crecimiento.** Por el Lema 3, la distancia de $s$ a $t$ sube estrictamente en cada fase. Al ser siempre impar, sube al menos 2. La primera fase tiene distancia 3, así que después de $p$ fases la distancia es al menos

$$3 + 2p = 2p + 3,$$

o bien $t$ ya no es alcanzable y $M$ es máximo.

Un camino de aumento más corto tiene entonces $2j+3 \ge 2p+3$ arcos, es decir, $j \ge p$. Como $j/(j+1)$ crece con $j$, de (b) se obtiene

$$\boxed{\,|M| \ge \frac{p}{p+1}\,|M^*|\,}$$

Para $p = 1$ da $1/2$, que coincide con (a).

## Interpretación

| fases | garantía |
|---|---|
| 1 | $1/2$ |
| 2 | $2/3$ |
| 9 | $9/10$ |

Cada fase cuesta $O(E)$, así que para obtener una fracción $1 - \varepsilon$ del máximo bastan $p = \lceil 1/\varepsilon \rceil - 1$ fases y $O(E/\varepsilon)$ tiempo, sin depender de $\sqrt{V}$. Detener Hopcroft-Karp antes de tiempo da un algoritmo de aproximación con garantía.
