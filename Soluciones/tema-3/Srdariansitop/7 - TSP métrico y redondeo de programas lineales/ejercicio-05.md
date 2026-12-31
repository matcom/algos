# Pregunta 5: 

Demuestra que en todo grafo (o multigrafo) finito el número de vértices de grado impar es par. ¿Dónde usa esto el algoritmo de Christofides, y qué fallaría en el paso 2 si no fuera cierto?

---

## El lema de los apretones de manos

Sea $G = (V, E)$ un multigrafo finito, con aristas repetidas permitidas. Si hay lazos, cada lazo $\{v, v\}$ cuenta 2 en el grado de $v$, que es la convención usual: un lazo sale de $v$ y entra en $v$.

**Lema A.** $\displaystyle\sum_{v \in V} \deg(v) = 2|E|$.

**Demostración.** Contamos de dos maneras los pares $(v, e)$ en que $v$ es un extremo de la arista $e$, contando dos veces el par cuando $e$ es un lazo en $v$.

- Agrupando por vértice, cada $v$ aparece en exactamente $\deg(v)$ pares, así que el total es $\sum_v \deg(v)$.
- Agrupando por arista, cada arista aparece en exactamente 2 pares: uno por cada extremo, o dos veces el mismo vértice si es un lazo. El total es $2|E|$.

Las dos cuentas cuentan lo mismo, así que son iguales. $\square$

**Teorema B.** El número de vértices de grado impar es par.

**Demostración.** Sean $I$ los vértices de grado impar y $P$ los de grado par. Por el lema A,

$$\sum_{v \in I} \deg(v) = 2|E| - \sum_{v \in P} \deg(v).$$

La derecha es par, porque es una resta de números pares. La izquierda es una suma de $|I|$ números impares, y una suma de números impares es par si y solo si tiene una cantidad par de sumandos, porque módulo 2 vale $|I| \cdot 1$. Así que $|I|$ es par. $\blacksquare$

## Dónde lo usa Christofides

El paso 2 pide un **emparejamiento perfecto** sobre el conjunto $I$ de vértices de grado impar del árbol $T$: una partición de $I$ en parejas. Esa partición existe si y solo si $|I|$ es par. El teorema B, aplicado a $T$, garantiza que lo es, así que el emparejamiento existe. Además, con $n \ge 2$, $I \ne \varnothing$, porque todo árbol con al menos dos vértices tiene al menos dos hojas.

El teorema se usa también en otros dos puntos:

- **El lema 4.** Numera las ciudades de $I$ en el orden del recorrido óptimo como $u_1, \dots, u_{2m}$, y parte los tramos de $R_I$ en dos emparejamientos, el de los tramos de posición impar y el de los de posición par. Esa partición funciona porque el ciclo $R_I$ tiene un número par de tramos. Con $|I|$ impar, el último tramo, $u_{|I|} u_1$, quedaría sin pareja, y los "emparejamientos" no serían perfectos.
- **El paso 3.** Para que $T + M$ tenga todos los grados pares, cada vértice de $I$ tiene que recibir exactamente una arista de $M$, y cada vértice fuera de $I$, ninguna. Eso es exactamente que $M$ sea un emparejamiento perfecto de $I$.

## Qué fallaría en el paso 2

Si $|I|$ pudiera ser impar, **no habría emparejamiento perfecto** de $I$: en cualquier conjunto de parejas disjuntas queda al menos un vértice de $I$ sin pareja. El paso 2 no tendría solución.

- El código del capítulo lo muestra: `emparejamiento_minimo` sobre tres vértices llega a un estado con un solo vértice libre, no encuentra ninguna pareja, y `min` de la lista vacía lanza `ValueError`.
- Si se siguiera adelante igual, emparejando lo que se pueda, un vértice $v \in I$ sin pareja conservaría grado impar en $T + M$. Por el teorema B aplicado a $T + M$, habría por lo menos otro vértice impar. Un multigrafo con vértices impares no tiene circuito euleriano, porque cada paso por un vértice usa dos de sus aristas, una para entrar y otra para salir, y el vértice de partida también. Como mucho tiene un camino euleriano abierto. Así que el paso 3 también fallaría.

El teorema B garantiza que esto nunca ocurre: los impares de cualquier árbol, y en general de cualquier multigrafo, siempre se pueden emparejar.

## Comprobación con código

`extra 05/generate.py` hace tres comprobaciones.

- **Multigrafos al azar.** En 5000 multigrafos al azar, con hasta 12 vértices, 30 aristas, aristas repetidas y lazos, la suma de los grados es siempre $2|E|$ y el número de impares es siempre par.
- **Árboles de Christofides.** En 3000 árboles mínimos de puntos al azar, con $n$ de 3 a 40, $|I|$ tomó solo valores pares, de 2 a 24.
- **Un conjunto impar.** `emparejamiento_minimo` del capítulo sobre $|I| = 3$ lanza `ValueError` ("min() iterable argument is empty"). En una estrella con centro 0 y hojas 1, 2, 3, si solo se emparejara $\{1, 2\}$, $T + M$ tendría grados $3, 2, 2, 1$: dos vértices impares, sin circuito euleriano.

**Conclusión.** Contar los extremos de las aristas da $\sum \deg = 2|E|$, que es par, y por eso los vértices de grado impar son una cantidad par. Christofides lo necesita en el paso 2, para que exista un emparejamiento perfecto de los impares del árbol, y en el lema 4, para partir $R_I$ en dos emparejamientos. Sin eso, algún vértice impar quedaría sin pareja, $T + M$ no tendría todos los grados pares y el circuito euleriano del paso 3 no existiría. El código respalda la demostración, pero no la sustituye.

## Código

**`fig1_impares.png` (los impares de los árboles).** El histograma de $|I|$ en los 3000 árboles mínimos al azar. Las barras de los valores impares valen 0.
