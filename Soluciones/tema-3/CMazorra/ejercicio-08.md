# Ejercicio 8. Dos cotas para branch and bound de vertex cover

> **[implementar y medir] ★** (capítulos 20, 21 y 22) Escribe un
> branch and bound para vertex cover mínimo, que ramifica en una
> arista como `cover_k` y poda un nodo cuando lo elegido más una
> cota inferior del grafo que queda no mejora lo mejor visto.
> Usa dos cotas: el tamaño de un emparejamiento maximal del grafo
> que queda (21, lema 1), y el óptimo de la relajación lineal con
> `relajacion` del capítulo 22, §11.
> (a) Demuestra que las dos son cotas inferiores válidas, y que
> para todo emparejamiento $M$ de un grafo la relajación vale al
> menos $|M|$.
> (b) Demuestra que el algoritmo es exacto, adaptando el teorema 3
> del capítulo 20 a minimizar.
> (c) Mide nodos y tiempo con cada cota en grafos al azar de
> 10 a 30 vértices, y di cuándo compensa la cota más fuerte su costo.

## Resumen

La relajación lineal da una cota inferior al menos tan fuerte
como la de cualquier emparejamiento. Ambas variantes ramifican
en la primera arista pendiente, podan usando una solución
factible y devuelven un cubrimiento mínimo. En la muestra de
45 grafos, la relajación redujo hasta unas 20 veces la mediana
de nodos, pero su cálculo con el simplex no compensó en tiempo en
los grafos con aristas. La misma cota, calculada con un
emparejamiento bipartito, sí compensa en los grafos dispersos
más grandes que medimos.

[Capítulo 20, §§3 y 8. Poda y ramificación](../../../Lectures/2026/20-exactos/notas.md) ·
[Capítulo 21, §§2–3. Cota por emparejamiento](../../../Lectures/2026/21-aproximacion/notas.md) ·
[Capítulo 22, §§10–11. Relajación lineal](../../../Lectures/2026/22-tsp-lp/notas.md)

## 1. Dos cotas inferiores

Sea $S$ el conjunto de vértices ya elegidos en un nodo. El grafo
residual $G'$ contiene las aristas que no tienen extremos en $S$.
Completar $S$ requiere un cubrimiento de $G'$. Si $\tau(G')$ es
el tamaño mínimo de ese cubrimiento, cualquier cota inferior
$B(G')\le\tau(G')$ da un costo total mínimo de al menos
$|S|+B(G')$.

Para un emparejamiento $M$ en $G'$, todo cubrimiento necesita un
extremo de cada arista de $M$. Esos extremos son distintos.
Luego $|M|\le\tau(G')$, como en el lema 1 del capítulo 21.
Usamos el emparejamiento maximal que devuelve el goloso de la §3.
La prueba también vale para un emparejamiento que no sea maximal.

La relajación minimiza $\sum_v x_v$ con $0\le x_v\le1$ y
$x_u+x_v\ge1$ para cada arista residual $uv$. El vector indicador
de un cubrimiento es factible, así que $\mathrm{LP}(G')\le\tau(G')$.
Por otra parte, para cualquier solución factible $x$ y cualquier
emparejamiento $M$,

$$
\sum_v x_v\ge \sum_{uv\in M}(x_u+x_v)\ge |M|.
$$

La primera desigualdad usa que no se repiten extremos y que
todos los $x_v$ son no negativos. La segunda suma las
restricciones de las aristas de $M$. Por tanto,
$|M|\le\mathrm{LP}(G')\le\tau(G')$. Como $\tau(G')$ es entero,
también podemos usar $\lceil\mathrm{LP}(G')\rceil$ en la poda.

## 2. Ramificación y correctitud

Inicializamos el mejor cubrimiento con los extremos del
emparejamiento goloso del grafo completo. Como el emparejamiento
es maximal, ninguna arista queda descubierta. Las dos variantes
usan ese mismo cubrimiento inicial. En cada llamada:

1. Si $|S|$ ya alcanza el tamaño del mejor cubrimiento, podamos.
2. Si no quedan aristas y $S$ mejora el mejor cubrimiento, lo
   guardamos.
3. Si $|S|+\lceil B(G')\rceil$ ya alcanza el mejor tamaño, podamos.
4. Si queda la primera arista $uv$, abrimos una rama que elige
   $u$ y otra que elige $v$. En cada rama borramos las aristas
   incidentes al vértice elegido.

Al ramificar, cualquier cubrimiento que extienda $S$ debe
contener a $u$ o a $v$, porque $uv$ sigue pendiente. La búsqueda
es finita, ya que cada rama elige un vértice nuevo y elimina al
menos esa arista.

Para adaptar el teorema 3 del capítulo 20, sigue un cubrimiento
óptimo $C^*$ por una rama que siempre elija un vértice de $C^*$.
Si se alcanza una hoja, el conjunto elegido cubre todo y está
contenido en $C^*$, así que tiene tamaño óptimo. Si se poda
antes, la cota inferior total en ese nodo es a lo sumo $|C^*|$,
pues $C^*\setminus S$ cubre el grafo residual. Para que haya poda,
el mejor tamaño conocido tiene que ser a lo sumo esa cota.
La misma comparación vale cuando podamos solo por $|S|$.
Como el mejor tamaño pertenece a un cubrimiento factible,
en ese momento ya es óptimo y así queda hasta el final.

Con el mismo orden de aristas, la variante lineal nunca visita más
nodos que la del emparejamiento. Una poda por cota válida solo
descarta ramas sin ningún cubrimiento menor que el mejor conocido, así
que no cambia qué soluciones se guardan ni en qué orden. Las dos
variantes llegan entonces a cada nodo común con el mismo mejor tamaño.
Como $\lceil\mathrm{LP}(G')\rceil\ge|M|$, donde el emparejamiento poda
también poda la relajación, y sus nodos son un subconjunto de los otros.

En la variante lineal quitamos de la entrada al simplex los
vértices aislados del residual y renumeramos los demás. Una
variable aislada puede valer 0 en un óptimo, así que eso
conserva el valor de la relajación.

## 3. Protocolo de medición

Generamos grafos $G(n,p)$ con $n\in\{10,15,20,25,30\}$ y
$p\in\{0{,}04,0{,}12,0{,}18\}$, con tres grafos por combinación
y semilla 82026. Cada arista se incluye de manera independiente
con probabilidad $p$. La función del capítulo 21 baraja las
aristas y ambas variantes reciben exactamente el mismo orden.

Un nodo es una llamada recursiva, incluida la raíz, las hojas
y las llamadas podadas. Medimos el tiempo total con
`perf_counter`, incluida la inicialización y el cálculo de
las cotas. Alternamos el orden de las variantes y hacemos una
ejecución por variante y grafo. Presentamos medianas por
combinación de tamaño y probabilidad. La relajación usa el
simplex con fracciones exactas de la conferencia. Los tiempos
publicados corresponden a Python 3.13.17 en Windows x64.

## 4. Resultados

| $p$ | $n$ | Nodos M | Nodos LP | Tiempo M (ms) | Tiempo LP (ms) |
|---:|---:|---:|---:|---:|---:|
| 0,04 | 10 | 5 | 5 | 0,006 | 0,209 |
| 0,04 | 15 | 7 | 7 | 0,010 | 0,510 |
| 0,04 | 20 | 11 | 11 | 0,015 | 1,966 |
| 0,04 | 25 | 49 | 27 | 0,087 | 30,704 |
| 0,04 | 30 | 165 | 57 | 0,251 | 52,311 |
| 0,12 | 10 | 9 | 9 | 0,012 | 1,546 |
| 0,12 | 15 | 13 | 13 | 0,024 | 6,631 |
| 0,12 | 20 | 55 | 29 | 0,137 | 23,274 |
| 0,12 | 25 | 253 | 75 | 0,536 | 343,056 |
| 0,12 | 30 | 3047 | 157 | 7,172 | 2278,393 |
| 0,18 | 10 | 15 | 15 | 0,036 | 11,022 |
| 0,18 | 15 | 17 | 17 | 0,050 | 21,735 |
| 0,18 | 20 | 123 | 35 | 0,363 | 180,083 |
| 0,18 | 25 | 887 | 77 | 3,316 | 1362,787 |
| 0,18 | 30 | 2783 | 139 | 15,048 | 13858,699 |

Con $n=30$ y $p=0{,}18$, la relajación bajó la mediana de
2783 a 139 nodos, alrededor de 20 veces. Aun así, la mediana de
tiempo pasó de unos 15 milisegundos a casi 14 segundos. El
emparejamiento fue más rápido en todos los grafos con aristas.
En un grafo sin aristas ambas variantes terminaron en la raíz
sin calcular la cota. La diferencia allí fue de unos tres
microsegundos.

Para una instancia, sean $N_M,N_{\mathrm{LP}}$ los nodos y
$T_M,T_{\mathrm{LP}}$ los tiempos totales. Decir que la relajación es
más rápida, $T_{\mathrm{LP}}<T_M$, equivale a decir que ahorra más en
nodos de lo que encarece cada uno:

$$
\frac{N_M}{N_{\mathrm{LP}}}>
\frac{T_{\mathrm{LP}}/N_{\mathrm{LP}}}{T_M/N_M}.
$$

Con las medianas de $n=30$ y $p=0{,}18$, el lado izquierdo vale unas 20
veces y el derecho, unas 18 000: cada nodo cuesta cerca de 100
milisegundos con el simplex y unos 5 microsegundos con el
emparejamiento. Con esta implementación, la cota más fuerte no compensa
en ningún grafo con aristas de la muestra.

Los conteos son reproducibles para la semilla y el orden dados. Los
tiempos dependen de la máquina y de la implementación del simplex, y
cambian de una corrida a otra.

## 5. La misma cota sin simplex

El costo anterior es del simplex y no de la cota. Sea $D$ el grafo
bipartito con dos copias $v,v'$ de cada vértice de $G'$ y las aristas
$uv'$ y $vu'$ por cada arista $uv$. Si $\nu(D)$ es el tamaño de su
emparejamiento máximo, entonces

$$\mathrm{LP}(G')=\tfrac12\,\nu(D).$$

Para ver que $\mathrm{LP}(G')\ge\nu(D)/2$, toma una solución factible $x$
de $G'$ y da el valor $x_v$ a las dos copias de $v$. Es una solución
factible de la relajación de $D$, de costo $2\sum_v x_v$, que por la §1
es al menos $\nu(D)$. Para la otra desigualdad, el teorema de König
(capítulo 18, ejercicio 6) da un cubrimiento $K$ de $D$ con $\nu(D)$
vértices. Pon $x_v$ igual a la mitad del número de copias de $v$ que
están en $K$. Por cada arista $uv$, $K$ cubre $uv'$ y $vu'$, que no
comparten extremos, así que $x_u+x_v\ge1$. El costo de $x$ es
$\nu(D)/2$.

Repetimos la búsqueda con esta forma de calcular la cota. Las filas con
$p=0{,}12$ y $p=0{,}18$ usan los grafos de la §4, y las demás, tres grafos
nuevos cada una. Tomamos el menor de tres tiempos por grafo y damos
medianas.

| $p$ | $n$ | Nodos M | Nodos LP | Tiempo M (ms) | Tiempo LP bipartita (ms) |
|---:|---:|---:|---:|---:|---:|
| 0,12 | 20 | 55 | 29 | 0,07 | 0,11 |
| 0,12 | 30 | 3047 | 157 | 6,97 | 1,83 |
| 0,18 | 30 | 2783 | 139 | 8,70 | 2,97 |
| 0,08 | 40 | 18097 | 207 | 53,60 | 3,10 |
| 0,06 | 50 | 31989 | 187 | 71,97 | 2,63 |
| 0,50 | 20 | 5305 | 1083 | 12,25 | 13,35 |
| 0,80 | 20 | 42423 | 16447 | 85,20 | 150,75 |

En esta muestra, la cota fuerte compensa en los grafos dispersos de 30 o
más vértices, donde ahorra entre 19 y 171 veces en nodos. Con 20 vértices
no compensa: en el disperso el emparejamiento ya visita pocos nodos, y en
los densos el ahorro es de menos de 5 veces.

## 6. Reproducción

El cuaderno [ejercicio-08.ipynb](ejercicio-08.ipynb) contiene la
implementación, comprueba las dos variantes en 88 grafos contra un oráculo
de fuerza bruta y verifica que devuelven cubrimientos del mismo
tamaño sobre la muestra medida. También comprueba en 150 grafos que la
cota de la §5 coincide con `relajacion`. Ejecuta sus celdas con Python 3
y `matplotlib` para repetir el experimento.

![Figura 1. Nodos y tiempo con cada cota](ejercicio-08.png)

*Figura 1. Medianas por tamaño y probabilidad de arista. Cada
panel usa una escala logarítmica vertical ajustada a sus datos.*

## 7. Conclusiones

El emparejamiento recorre una lista de aristas y cuando la cota
basta, su cálculo es barato. La relajación puede evitar muchas
ramas, pero resolver el programa lineal con el simplex en cada nodo
evaluado tuvo más peso en el tiempo total de este experimento. Que una
cota más fuerte compense depende de cuántos nodos ahorra y también del
algoritmo con que se calcula.
