# Ejercicio 5. Garantía de Dinic antes de terminar un emparejamiento

> **[demostración]** (capítulos 10 y 13) Sea $M$ el emparejamiento que tiene Dinic
> sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno
> máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista
> del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con
> lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto.
> Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con los Lemas 5 y 6 y la descomposición
> en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las
> distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic
> si se detiene después de $p$ fases.

## Resumen

Una fase de Dinic basta para obtener un emparejamiento maximal y al menos la
mitad de la cardinalidad máxima. Si un camino de aumento más corto usa $j$
aristas del emparejamiento actual, la garantía sube a $j/(j+1)$. Después de $p$
fases resulta al menos $p/(p+1)$ de la cardinalidad máxima.

[Capítulo 10. Matroides](../../../Lectures/2026/10-matroides/notas.md) ·
[Capítulo 13. Flujo máximo con Dinic](../../../Lectures/2026/13-dinic/notas.md)

## 1. La primera fase y el factor $1/2$

En la red del capítulo 13, §12, todas las capacidades son $1$. Con flujo cero y
al menos una arista bipartita, la distancia de $s$ a $t$ es $3$. Para cada arista
$xy$ del grafo hay un camino $s\to x\to y\to t$ en ese grafo de niveles. Si al
terminar la fase ambos extremos de $xy$ quedaran libres, las tres aristas del
camino seguirían con capacidad residual positiva, contradiciendo que el flujo
de la fase es bloqueante. Sin aristas el emparejamiento vacío ya es máximo.
Además, $M$ sigue siendo maximal en las fases siguientes, porque un aumento cambia
las parejas de los vértices que recorre, pero no deja libre a ninguno que ya
estuviera emparejado.

Por maximalidad, toda arista de $M^*$ toca algún extremo de una arista de $M$.
Podemos cargarla a cualquiera de esas aristas de $M$. Como $M^*$ es un
emparejamiento, cada arista de $M$ recibe a lo sumo dos cargas, una por extremo.
Así, $|M^*|\le 2|M|$. La mitad se alcanza en un camino de tres aristas cuando la
primera fase elige solo la central y el óptimo elige las dos exteriores.

El goloso del capítulo 10, §10, con pesos unitarios también deja un
emparejamiento maximal y garantiza la misma fracción. Con pesos no negativos,
procesar aristas por peso decreciente permite cargar cada arista óptima rechazada
a una arista elegida antes que pesa al menos lo mismo, con el mismo límite de dos
cargas. El ejercicio 10 del capítulo 10 generaliza el factor $1/2$ a la
intersección de dos matroides con pesos. La primera fase de Dinic aquí garantiza
cardinalidad. Con pesos arbitrarios, el orden en que busca caminos no ofrece
esa garantía de peso. Por ejemplo, en un camino de dos aristas con pesos $1$ y
$3$, puede elegir la primera y obtener solo $1/3$ del peso óptimo.

## 2. Lo que cuesta cada unidad de flujo residual

En la residual, un camino simple de aumento sale de $s$ hacia un vértice
izquierdo libre y llega a $t$ desde un vértice derecho libre. Entre ambos
extremos alterna aristas libres de izquierda a derecha y aristas de $M$ recorridas
al revés. Con $i$ aristas de $M$ tiene $i+1$ libres y $2i+3$ aristas contando las
dos que tocan $s,t$. Si $j$ corresponde al camino más corto, todo camino de
aumento usa al menos $j$ aristas de $M$.

Sea $k=|M^*|-|M|$. El Lema 6 del capítulo 13 dice que este es el valor del flujo
máximo residual. Por el Lema 5 y la descomposición de §12, se puede representar
con $k$ caminos de aumento sin vértices internos comunes. En particular, las
aristas de $M$ que usan los caminos son distintas entre caminos. Por tanto,

$$j(|M^*|-|M|)=jk\le |M|,
\qquad |M|\ge\frac{j}{j+1}|M^*|.$$

Si no hay camino residual, el Lema 6 da $k=0$ y $M$ ya es máximo.

## 3. Garantía después de $p$ fases

Todas las distancias finitas de $s$ a $t$ en esta red tienen la forma $2i+3$.
Por el Lema 3 del capítulo 13, tras una fase la nueva distancia es estrictamente
mayor si sigue siendo finita. Por paridad sube al menos $2$. Como empieza en
$3$, después de $p$ fases, si todavía hay un camino, su longitud mínima es al
menos $3+2p$. Entonces $2j+3\ge3+2p$, y por ello $j\ge p$. La fracción garantizada es

$$|M|\ge\frac{p}{p+1}|M^*|.$$

La misma desigualdad vale si Dinic ya terminó. Para ver que el factor es ajustado
como garantía uniforme, usemos las escaleras de §12. En una de tamaño $m\ge 2$, la
primera fase puede emparejar $m-1$ aristas y dejar un único camino de aumento de
longitud $2m+1$ en la red. Para $p\ge1$, tomamos una escalera de cada tamaño
$2,\ldots,p$ y $r$ escaleras de tamaño $p+1$, todas disjuntas entre sí. Las cortas
se completan en las fases $2,\ldots,p$. Las largas se mantienen con $p$ aristas cada
una hasta la fase $p+1$. Las cortas hacen que la distancia suba solo de $2$ en $2$.
Sin ellas, la segunda fase ya completaría las largas. Si $S=\sum_{m=2}^{p}m$, la
razón al terminar la fase $p$ es $(S+rp)/(S+r(p+1))$, que tiende a $p/(p+1)$ al
crecer $r$.

## 4. Verificación numérica

El cuaderno [`ejercicio-05.ipynb`](ejercicio-05.ipynb) usa el Dinic de la
conferencia y compara sus flujos finales con un oráculo de emparejamientos en
los 512 grafos bipartitos de $3$ por $3$. También comprueba las garantías en los
estados intermedios. En el ejemplo de la figura, con escaleras de tamaños
$2,3,4,5,5,5$, el emparejamiento de Dinic tiene 21 aristas tras la cuarta fase,
frente a las 24 del óptimo, y la distancia residual es $11$. Python 3 y
`matplotlib` permiten reproducir los resultados y la figura.

![Figura 1](ejercicio-05.png)

*Figura 1. Fracción del óptimo tras cada fase en las escaleras y longitud del
siguiente camino más corto mientras queda flujo por aumentar.*

## 5. Conclusiones

Los caminos residuales largos consumen más aristas del emparejamiento actual
por cada unidad de mejora. El aumento de la distancia en Dinic, junto con su
paridad en la red bipartita, cuantifica cuánto puede faltar para el óptimo.
