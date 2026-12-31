# Ejercicio 3. El complemento de un cubrimiento aproximado

> **[demostración]** (capítulos 16 y 21) El algoritmo siguiente busca un
> conjunto independiente grande: calcula un vertex cover $C$ con
> `cubrimiento_emparejamiento` y devuelve $V-C$.
> (a) Demuestra que devuelve un conjunto independiente.
> (b) Da una familia de grafos, uno para cada $n$ par, donde devuelve el
> conjunto vacío y el máximo tiene $n/2$ vértices. Concluye que no tiene
> razón constante.
> (c) Demuestra que si el cubrimiento mínimo de $G$ tiene a lo sumo $n/3$
> vértices, el conjunto que devuelve tiene al menos la mitad de los
> vértices de uno máximo.
> (d) El teorema 6 del capítulo 16 usa la misma relación entre los dos
> problemas. Explica qué conserva esa reducción y qué no, y por qué eso
> no contradice que la reducción sea correcta.

## Resumen

El complemento siempre es independiente. Sobre $n/2$ aristas disjuntas
el algoritmo devuelve el vacío, aunque se puede elegir un vértice por
arista. Si el cubrimiento mínimo tiene tamaño a lo sumo $n/3$, la salida
tiene al menos la mitad del tamaño máximo y esa cota se alcanza. La
reducción de decisión conserva la respuesta sí o no y la correspondencia
entre óptimos mediante el complemento.

[Capítulo 16. Decisión y optimización (§2), lema 5 y teorema 6 (§10)](../../../Lectures/2026/16-p-np/notas.md) ·
[Capítulo 21. Cubrimiento por emparejamiento (§§2–3)](../../../Lectures/2026/21-aproximacion/notas.md)

## 1. Factibilidad del complemento

Sea $G=(V,E)$, con $n=|V|$, y sea $S=V-C$ la salida. Cuando el
algoritmo examina una arista, o ya tiene un extremo en $C$ o agrega
los dos. Como nunca quita vértices de $C$, al terminar todas las aristas
están cubiertas. Si una arista tuviera ambos extremos en $S$, quedaría
sin cubrir. Por tanto, $S$ es independiente, como afirma el lema 5 del
capítulo 16.

Escribimos $\tau(G)$ para el tamaño del cubrimiento mínimo y $\alpha(G)$
para el tamaño del independiente máximo. Tomar el complemento da una
correspondencia entre cubrimientos e independientes y transforma un
tamaño $s$ en $n-s$. De ahí sale $\alpha(G)=n-\tau(G)$.

## 2. Una familia sin garantía constante

Para cada $n=2m$ con $m\ge 1$, toma $m$ aristas disjuntas
$(0,1),(2,3),\ldots,(2m-2,2m-1)$ y ningún otro par adyacente.
Cada arista está descubierta cuando se examina, cualquiera sea el
orden. El algoritmo agrega ambos extremos de todas las aristas y
devuelve $S=\varnothing$.

Un independiente puede tomar a lo sumo un extremo de cada arista y
puede tomar exactamente uno de todas. Por tanto, $\alpha(G)=m=n/2$,
mientras que $|S|=0$. Para cualquier constante finita $\rho\ge 1$,
la garantía de maximización $|S|\ge\alpha(G)/\rho$ falla en esta familia.

## 3. La garantía cuando el cubrimiento mínimo es pequeño

Las aristas que escoge el algoritmo forman un emparejamiento $M$,
porque solo escoge aristas cuyos extremos están fuera de $C$.
Todo cubrimiento toca cada arista de $M$ en un vértice distinto, así
que $|M|\le\tau(G)$. El algoritmo agrega dos vértices por arista y
obtiene $|C|=2|M|\le2\tau(G)$, la cota del capítulo 21, §3.

Si $\tau(G)\le n/3$, entonces $\alpha(G)=n-\tau(G)\ge2\tau(G)$.
En consecuencia,

$$
|S|=n-|C|\ge n-2\tau(G)
=\alpha(G)-\tau(G)\ge\frac{\alpha(G)}{2}.
$$

La cota se alcanza. Para $n=3m$ con $m\ge1$, toma $m$ aristas
disjuntas y $m$ vértices aislados. El cubrimiento mínimo tiene tamaño
$m=n/3$. El algoritmo devuelve solo los $m$ aislados. Un independiente
máximo toma también un extremo de cada arista, para un total de $2m$.

## 4. Qué conserva la reducción

El teorema 6 del capítulo 16 transforma $(G,k)$ en $(G,n-k)$.
Por el lema 5 y la igualdad de tamaños de los complementos,

$$
G\text{ tiene un independiente de tamaño }\ge k
\quad\Longleftrightarrow\quad
G\text{ tiene un cubrimiento de tamaño }\le n-k.
$$

La transformación conserva la respuesta a la pregunta de decisión en
ambas direcciones. Un cubrimiento mínimo también se transforma en un
independiente máximo. Para cualquier cubrimiento factible $C$, el
complemento conserva la diferencia **aditiva** respecto al óptimo,

$$
\alpha(G)-|V-C|=|C|-\tau(G).
$$

La garantía del cubrimiento mide esa diferencia en proporción a
$\tau(G)$, mientras que la del independiente la mide en proporción a
$\alpha(G)$. En particular, $|C|\le2\tau(G)$ solo da
$|V-C|\ge\alpha(G)-\tau(G)$, que puede ser cero como en la familia de
aristas disjuntas.

Lo que la reducción no conserva es la **razón** de aproximación. Con $m$
aristas disjuntas, el mismo $C$ está a razón $2$ del cubrimiento mínimo, y su
complemento es vacío frente a un máximo de $m$ vértices. No hay contradicción,
porque $\le_p$ solo promete la misma respuesta en el problema de decisión y no
dice nada de soluciones aproximadas. La corrección del teorema 6 exige la
equivalencia exacta de los umbrales, y esa equivalencia se cumple.

## 5. Verificación numérica

El cuaderno [ejercicio-03.ipynb](ejercicio-03.ipynb) ejecuta el algoritmo
del capítulo 21 sobre las dos familias y enumera todos los grafos simples
etiquetados de hasta cinco vértices. En cada grafo pequeño calcula los
óptimos por fuerza bruta y comprueba la factibilidad y las cotas del
ejercicio. Ejecuta sus celdas con Python 3 y `matplotlib` para reproducir
los resultados y la figura.

![Figura 1. Dos familias de aristas disjuntas](ejercicio-03.png)

*Figura 1. Dos grafos de seis vértices. A la izquierda, el cubrimiento
goloso ocupa todos los vértices y el independiente devuelto es vacío.
A la derecha, quedan dos vértices aislados y un independiente máximo
puede añadir un extremo de cada una de las dos aristas.*

## 6. Conclusiones

La pérdida del independiente es exactamente el exceso del cubrimiento.
Si $\tau(G)\le n/3$, ese exceso puede consumir a lo sumo la mitad de un
independiente máximo. Cuando $\tau(G)\ge\alpha(G)$, la garantía de razón $2$
ya no excluye que el exceso lo consuma entero.
