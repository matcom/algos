# Ejercicio 5: ¿cuánto garantiza cada fase de Dinic?

> 5. **[demostración]** (capítulos 10 y 13) Sea $M$ el emparejamiento que tiene Dinic
>    sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno
>    máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista
>    del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con
>    lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto.
>    Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con los Lemas 5 y 6 y la descomposición
>    en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las
>    distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic
>    si se detiene después de $p$ fases.

**Código:** [`ejercicio-05.py`](ejercicio-05.py). Ejecuta Dinic en las escaleras
del capítulo 13 y compara cada fase con el emparejamiento diagonal.
En caminos largos, la DFS recursiva de `aumentar` puede alcanzar el límite
de recursión de Python. En esos casos conviene usar una pila explícita.

**Resultado.** Después de $p$ fases, $|M|\ge \frac{p}{p+1}|M^*|$. Si Dinic
termina antes, ya alcanzó el máximo, incluso si el grafo no tiene aristas.

**Intuición.** Al principio basta unir dos vértices libres para ganar una
arista. Después hay que deshacer parejas. Cuantas más parejas exige cada
aumento, menos aumentos disjuntos caben en el emparejamiento actual.

## (a) La primera fase

Con flujo cero, cada arista $xy$ del grafo da un camino de tres aristas
$s\to x\to y\to t$ en el grafo de niveles. Si al terminar la fase $x$ e $y$
siguieran libres, las tres aristas conservarían su capacidad. Eso contradice
que el flujo de la fase sea bloqueante. Luego $M$ es maximal.

Cada arista de $M^*$ toca alguna de $M$. Asignémosla a una que toque.
Cada arista de $M$ recibe a lo sumo dos, una por extremo, porque $M^*$ es
un emparejamiento. Así $|M^*|\le 2|M|$. La mitad se alcanza en un camino
de tres aristas si se elige primero la del medio: las dos exteriores
forman un máximo.

Es la misma garantía del goloso del capítulo 10, §10, con pesos unitarios.
Su ejercicio 10 garantiza la mitad del **peso** óptimo para pesos no negativos
al procesar las aristas por peso decreciente: las restricciones de cada lado
definen dos matroides de partición. Dinic aquí solo cuenta aristas.

## (b) Cuántos aumentos quedan

Sea $\Delta=|M^*|-|M|$. Por el Lema 6, el flujo máximo residual vale
$\Delta$. Podemos verlo en la **diferencia simétrica** $M\triangle M^*$:
al quitar las aristas comunes, cada vértice tiene grado a lo sumo dos y
las aristas alternan entre ambos emparejamientos. Los ciclos y los caminos
pares aportan cero a la diferencia de tamaños. Ningún camino puede tener
una arista más de $M$, pues intercambiar sus aristas aumentaría $M^*$.
Quedan, por tanto, $\Delta$ caminos con una arista más de $M^*$.

Cada uno empieza en un $x$ libre de $M$ y acaba en un $y$ libre de $M$
si lo recorremos desde el lado izquierdo. Al añadir $s\to x$ e $y\to t$
obtenemos un camino residual: avanzamos por aristas de $M^*$ y retrocedemos
por aristas de $M$. Estos caminos realizan la descomposición del flujo
máximo residual de la §12. En general, el Lema 5 asegura que la residual
es unitaria, así que dos caminos de la descomposición entera no pueden
compartir un vértice interno: por él pasa a lo sumo una unidad.

Si $\Delta=0$, ya tenemos el óptimo. En otro caso, un camino con $r$
aristas de $M$ tiene $r+1$ fuera de $M$ y dos incidentes a $s$ y $t$:
su longitud es $2r+3$. Por minimalidad del camino más corto, cada uno de
los $\Delta$ caminos usa al menos $j$ aristas de $M$, todas distintas
entre caminos. Por tanto,

$$
j(|M^*|-|M|)\le |M|
\quad\Longrightarrow\quad
|M|\ge \frac{j}{j+1}|M^*|.
$$

## (c) De la distancia a la garantía

La distancia inicial de $s$ a $t$ es 3 si hay alguna arista. Por el Lema 3
crece estrictamente tras cada fase. Como toda distancia finita es impar
por la cuenta anterior, crece al menos en dos. Después de $p$ fases, si
todavía hay camino de aumento, $2j+3\ge 3+2p$, de donde $j\ge p$.
Por (b),

$$
|M|\ge \frac{j}{j+1}|M^*|\ge \frac{p}{p+1}|M^*|.
$$

Si ya no hay camino, el Lema 6 da $\Delta=0$. En la red unitaria cada fase
cuesta $O(E)$ según la §12, así que las primeras $p$ fases cuestan $O(pE)$.

## Comprobación

En la escalera de tamaño $m$, las $m$ diagonales $x_i y_i$ cubren ambos
lados. Para $m=1,\dots,k$ el óptimo total es, pues, $k(k+1)/2$. Con el
orden de la §12, la primera fase completa la escalera de tamaño 1 y en
cada otra elige $x_i y_{i-1}$ para $i>1$. Queda un solo camino de aumento
por escalera incompleta, de longitud $2m+1$. Como los largos son distintos,
cada fase siguiente completa una escalera. Para $k=4$ el programa obtiene
los tamaños $7,8,9,10$ frente al óptimo 10. En cada fase comprueba
$p|M^*|\le(p+1)|M|$ con enteros.
