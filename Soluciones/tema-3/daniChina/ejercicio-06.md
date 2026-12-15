# Ejercicio-06

## Enunciado

 Un compañero propone una aproximación para el
TSP con distancias simétricas arbitrarias: reemplazar cada \(d(u, v)\)
por \(d^*(u, v)\), el costo del camino más corto de \(u\) a \(v\),
correr Christofides con \(d^*\), y devolver el recorrido que sale. Dice
que, como \(d^*\) es métrica, la razón es \(3/2\). (a) Demuestra que
\(d^*\) es métrica. (b) Su afirmación contradiría que, si \(P \ne NP\),
el TSP general no admite ninguna razón constante. Encuentra el paso de
su argumento que falla. Después construye una entrada de cuatro
ciudades y una ejecución de Christofides con \(d^*\) (un árbol mínimo,
un emparejamiento mínimo y un circuito euleriano entre los que el
algoritmo permite elegir cuando hay empates) cuyo recorrido, medido
con \(d\), cueste más que \(3/2\) del óptimo. (c) Si se permite pasar
más de una vez por una ciudad, y se quiere el paseo cerrado más barato
que visite todas, demuestra que la propuesta sí da razón \(3/2\). ¿Qué
tiene que ver esto con los atajos del doble árbol?

El código está en `ejercicio-06.py`. Las figuras salen en `figuras/`.

## Idea del ejercicio

Hay dos TSP, y solo uno admite razón constante.

El **TSP de decisión** (¿hay un ciclo hamiltoniano de costo \(\le B\)?)
es NP-completo ya con distancias \(1\) y \(2\). Esas distancias son
métricas, así que el TSP métrico también es NP-completo. La
aproximación los separa: con desigualdad triangular se puede atajar
un circuito euleriano y el costo no sube; sin ella, un atajo puede
costar más que el camino que reemplaza, y se abre un hueco
arbitrariamente grande.

El compañero hace lo correcto en el primer paso: \(d^*\) borra ese
hueco. El camino más corto siempre cumple la triangular, porque
concatenar \(u \to v\) con \(v \to w\) es un paseo de \(u\) a \(w\).
Christofides, corrido con \(d^*\), produce una gira \(\tau\) con

\[
\mathrm{costo}_{d^*}(\tau) \le \tfrac32\,\mathrm{OPT}^*.
\]

El paso que falla es leer eso como \(\mathrm{costo}_d(\tau) \le
\tfrac32\,\mathrm{OPT}\). Cada arista de \(\tau\) se **mide** con \(d\),
no con \(d^*\). Si \(d(u, w) \gg d^*(u, w)\), el atajo \(u \to w\) es
barato en \(d^*\) y caro en \(d\).

![cuatro ciudades: el camino más corto rellena la diagonal cara](figuras/ejercicio-06-clausura.png)

La figura de la izquierda no es métrica: \(d(0, 2) = 100 > 1 + 1\). A
la derecha, \(d^*(0, 2) = 2\). Christofides, con un MST empatado, ataja
por esa diagonal y el hamiltoniano paga \(103\). El óptimo recorre el
cuadrado y paga \(4\). La razón es \(103/4 > 3/2\).

Si en vez de atajar se **expande** cada arista de \(\tau\) al camino
más corto, sale un paseo cerrado (con repeticiones) cuyo costo en \(d\)
coincide con el de \(\tau\) en \(d^*\). Ese sí está a \(3/2\) del
paseo óptimo. Es exactamente no aplicar los atajos.

## El problema: NP-completo; la propuesta: polinomial, sin razón

**CICLO-HAMILTONIANO.** Dado \(G = (V, E)\), ¿hay un ciclo que visita
cada vértice exactamente una vez?

*Pertenencia a NP.* El certificado es una permutación de \(V\). El
verificador comprueba que cada arista consecutiva (y la que cierra)
está en \(E\): \(O(n)\).

*NP-completo.* 3-SAT se reduce a ciclo hamiltoniano con un vértice de
separación por cláusula y una fila por variable: el ciclo recorre cada
fila hacia adelante o hacia atrás según el valor, y entra a una
cláusula solo por un literal verdadero. Tiempo polinomial.

**TSP (decisión).** Dadas distancias simétricas \(d\) y un entero
\(B\), ¿hay un ciclo hamiltoniano de costo \(\le B\)?

*Pertenencia a NP.* El mismo certificado; se suma \(d\) en las \(n\)
aristas del ciclo y se compara con \(B\).

*NP-completo.* Desde ciclo hamiltoniano: \(d(u, v) = 1\) si \(\{u, v\}
\in E\), y \(d(u, v) = 2\) si no. El grafo tiene ciclo hamiltoniano si
y solo si hay un recorrido de costo \(n\). Las distancias \(1\) y \(2\)
cumplen la triangular, así que **el TSP métrico ya es NP-completo**.
El TSP general también: es el mismo problema de decisión, con más
instancias.

Encontrar el recorrido de costo mínimo es NP-duro. No está en P, salvo
que \(P = NP\).

**Cota de aproximación del TSP general.** Si \(P \ne NP\), no hay
algoritmo polinomial de razón \(\alpha\) para ningún \(\alpha\)
constante (ni siquiera para \(\alpha(n)\) calculable en polinomio). La
reducción abre un hueco: sobre las aristas de \(G\) se pone peso \(1\),
y fuera se pone \((\alpha - 1)n + 2\). Si \(G\) tiene ciclo
hamiltoniano, \(\mathrm{OPT} = n\). Si no, todo recorrido usa al menos
una no-arista y \(\mathrm{OPT} \ge n - 1 + (\alpha - 1)n + 2 >
\alpha n\). Una \(\alpha\)-aproximación distinguiría los dos casos y
decidiría el ciclo hamiltoniano. Por eso **no puede** haber razón
\(3/2\) para distancias arbitrarias.

**La propuesta del compañero es polinomial.** Floyd–Warshall calcula
\(d^*\) en \(O(n^3)\). Prim calcula un MST en \(O(n^2)\). El
emparejamiento perfecto mínimo de Edmonds es polinomial. Hierholzer
recorre el multigrafo euleriano en \(O(n)\). Atajar es un paseo. Todo
junto es polinomial. Lo que **no** es, para giros hamiltonianos medidos
con \(d\), es una \(3/2\)-aproximación. Si lo fuera, contradiría la
cota anterior.

El TSP métrico sí tiene algoritmos polinomiales con razón: el doble
árbol da \(2\), Christofides da \(3/2\). Eso no se hereda al TSP
general.

| | en NP | dificultad | aproximación |
|---|---|---|---|
| ciclo hamiltoniano | sí | NP-completo | — |
| TSP decisión, \(d \in \{1, 2\}\) | sí | NP-completo (ya métrico) | — |
| TSP métrico (optimización) | — | NP-duro | polinomial, razón \(3/2\) |
| TSP general (optimización) | — | NP-duro | ninguna razón constante si \(P \ne NP\) |
| propuesta: Christofides(\(d^*\)), medir con \(d\) | — | polinomial | **sin** razón constante |
| la misma, devolver el paseo expandido | — | polinomial | razón \(3/2\) del paseo óptimo |

## Cota mínima

**Exacto.** Si \(P \ne NP\), no hay algoritmo polinomial que calcule
\(\mathrm{OPT}\) ni en el métrico ni en el general. Held–Karp es
\(O(n^2 2^n)\); no es polinomial.

**Aproximar el TSP general.** La cota es que **ninguna** razón
constante es posible. El hueco de la reducción se puede hacer tan
grande como se quiera: el peso de las no-aristas es
\((\alpha - 1)n + 2\). Por eso una afirmación de razón \(3/2\) para
distancias arbitrarias no puede ser cierta, y hay que encontrar el
paso que miente.

**Aproximar el métrico.** El árbol mínimo pesa a lo sumo \(\mathrm{OPT}\)
(un recorrido menos una arista es un árbol). Duplicarlo y atajar da
razón \(2\). Christofides agrega un emparejamiento de los impares,
\(w(M) \le \mathrm{OPT}/2\), y baja la razón a \(3/2\). Menos de
\(123/122\) es NP-duro: esa cota no se usa aquí, pero dice que
\(3/2\) no es el final de la historia del métrico. El ejercicio no
pide mejorarla.

**El paseo (c).** El óptimo del paseo cerrado que visita todas las
ciudades (con repeticiones) es a lo sumo el del TSP, porque un
recorrido es un paseo. La propuesta expandida da \(3/2\) de ese
óptimo, no del hamiltoniano.

## (a) \(d^*\) es métrica

Sea \(d : V \times V \to \mathbb{R}_{\ge 0}\) simétrica, con
\(d(u, u) = 0\). Defino

\[
d^*(u, v) = \text{costo de un }u\text{–}v\text{ camino más corto en }d.
\]

Si no hay camino, \(d^*(u, v) = \infty\); en el TSP las distancias son
finitas y el grafo completo, así que siempre hay camino.

**No negatividad y ceros.** Un camino no puede costar menos que \(0\).
El camino vacío de \(u\) a \(u\) cuesta \(0\), luego \(d^*(u, u) = 0\).

**Simetría.** Si \(d\) es simétrica, invertir un camino no cambia el
costo, luego \(d^*(u, v) = d^*(v, u)\).

**Triangular.** Sean \(P_{uv}\) un \(u\)–\(v\) más corto y \(P_{vw}\) un
\(v\)–\(w\) más corto. Concatenarlos es un \(u\)–\(w\) paseo de costo
\(d^*(u, v) + d^*(v, w)\). El más corto de \(u\) a \(w\) no cuesta más:

\[
d^*(u, w) \le d^*(u, v) + d^*(v, w).
\]

Eso es exactamente que \(d^*\) es métrica.

Además \(d^* \le d\): el camino de una sola arista \(u \to v\) es un
candidato, así que \(d^*(u, v) \le d(u, v)\). Floyd–Warshall calcula
\(d^*\) en \(O(n^3)\).

En las cuatro ciudades, \(d(0, 2) = 100\) y \(d^*(0, 2) = 2\) (por
\(0\)–\(1\)–\(2\) o por \(0\)–\(3\)–\(2\)). El resto de las entradas no
cambia. \(d\) no es métrica; \(d^*\) sí.

## (b) El paso que falla, y cuatro ciudades

**El argumento del compañero, escrito por pasos.**

1. \(d^*\) es métrica. (Cierto: inciso (a).)
2. Christofides, corrido con una métrica, devuelve una gira \(\tau\)
   con \(\mathrm{costo}(\tau) \le \tfrac32\,\mathrm{OPT}\). (Cierto
   **si** costo y OPT se miden con **la misma** métrica.)
3. Por lo tanto \(\mathrm{costo}_d(\tau) \le \tfrac32\,\mathrm{OPT}_d\).
   (Falso.)

**Dónde se rompe.** El teorema de Christofides compara contra la
métrica con la que se construyó el árbol, el emparejamiento y los
atajos. Garantiza

\[
\mathrm{costo}_{d^*}(\tau) \le \tfrac32\,\mathrm{OPT}^*,
\]

donde \(\mathrm{OPT}^*\) es el TSP óptimo **de \(d^*\)**. Como
\(d^* \le d\), se tiene \(\mathrm{OPT}^* \le \mathrm{OPT}_d\): un
recorrido óptimo de \(d\) es un recorrido factible de \(d^*\) y no
cuesta más. También \(\mathrm{costo}_{d^*}(\tau) \le
\mathrm{costo}_d(\tau)\), por la misma desigualdad punto a punto. Las
dos desigualdades van **en la dirección que no sirve** para pasar de
\(d^*\) a \(d\):

\[
\mathrm{costo}_{d^*}(\tau)
\le \tfrac32\,\mathrm{OPT}^*
\le \tfrac32\,\mathrm{OPT}_d
\le \tfrac32\,\mathrm{costo}_d(\tau).
\]

La última no acota \(\mathrm{costo}_d(\tau)\). El atajo usa una arista
\(uw\) con \(d^*(u, w)\) chico y \(d(u, w)\) grande. Medida con \(d^*\),
la gira está bien; medida con \(d\), se pasa.

Si el paso 3 valiera, habría una \(3/2\)-aproximación polinomial del
TSP general, y eso contradice la cota de la sección anterior si
\(P \ne NP\). El paso 3 es el que tiene que ser falso. Abajo hay una
entrada que lo muestra a mano, sin hipótesis.

**Christofides, para fijar la ejecución.** Árbol mínimo \(T\) de
\(d^*\). Vértices de grado impar \(I\) en \(T\). Emparejamiento
perfecto mínimo \(M\) de \(I\) con pesos \(d^*\). El multigrafo
\(T \cup M\) es euleriano. Un circuito euleriano, y atajos: la primera
vez que aparece cada vértice, en ese orden. Cuando hay empates, el
ejercicio permite elegir cualquiera de los árboles, emparejamientos o
circuitos de costo mínimo.

**La entrada.** Cuatro ciudades \(\{0, 1, 2, 3\}\).

\[
\begin{align*}
d(0,1) = d(1,2) = d(2,3) = d(3,0) &= 1,\\
d(1,3) &= 1,\\
d(0,2) &= 100.
\end{align*}
\]

El resto es simétrico, y la diagonal vale \(0\). Entonces

\[
d^*(0, 2) = 2,
\]

y \(d^* = d\) en las demás parejas.

Los recorridos hamiltonianos, salvo rotación y sentido, son tres:

| gira | costo con \(d\) |
|---|---|
| \(0\)–\(1\)–\(2\)–\(3\)–\(0\) | \(1+1+1+1 = 4\) |
| \(0\)–\(1\)–\(3\)–\(2\)–\(0\) | \(1+1+1+100 = 103\) |
| \(0\)–\(2\)–\(1\)–\(3\)–\(0\) | \(100+1+1+1 = 103\) |

\(\mathrm{OPT}_d = 4\). El ciclo del cuadrado. \(\tfrac32 \cdot 4 = 6\).
Cualquier gira que use la diagonal \(0\)–\(2\) ya se pasa.

**Un MST empatado.** En \(d^*\) todas las aristas salen \(1\) salvo
\(0\)–\(2\), que sale \(2\). Un árbol mínimo pesa \(3\). Prim, si
arranca en \(0\), puede tomar \(0\)–\(1\), después \(1\)–\(3\) o
\(1\)–\(2\), etc. El ejercicio permite elegir entre empates. Tomamos

\[
T = \{(0,1),\,(1,3),\,(3,2)\}.
\]

Pesos \(1+1+1 = 3\). Grados: \(0\) y \(2\) tienen grado \(1\) (impar);
\(1\) y \(3\) tienen grado \(2\). Los impares son \(I = \{0, 2\}\). El
único emparejamiento perfecto de dos vértices es

\[
M = \{(0, 2)\}, \qquad d^*(0, 2) = 2.
\]

El multigrafo \(T \cup M\) tiene las aristas
\((0,1), (1,3), (3,2), (0,2)\). Es un \(C_4\). Un circuito euleriano es

\[
0 \to 2 \to 3 \to 1 \to 0.
\]

(El otro sentido, o empezar en otro vértice, da la misma gira.) Los
atajos no borran nada: el circuito ya visita cada vértice una vez. La
gira es

\[
\tau = (0, 2, 3, 1).
\]

**Costo con \(d^*\).** \(2 + 1 + 1 + 1 = 5 \le \tfrac32 \cdot
\mathrm{OPT}^*\). \(\mathrm{OPT}^* = 4\) (el mismo cuadrado). \(5 \le 6\):
Christofides cumple su garantía **en \(d^*\)**.

**Costo con \(d\).** \(d(0, 2) + d(2, 3) + d(3, 1) + d(1, 0) = 100 + 1
+ 1 + 1 = 103\). Y \(103 > 6 = \tfrac32 \cdot 4\). La razón es
\(103/4 = 25{,}75\).

![Christofides con \(d^*\) ataja por la diagonal y paga \(100\)](figuras/ejercicio-06-christofides.png)

El árbol (azul) conecta \(0\)–\(1\)–\(3\)–\(2\). El emparejamiento
(naranja) es la diagonal cara **vista como camino de costo \(2\)**. Al
atajar, esa diagonal se materializa como arista de \(d\), y el
hamiltoniano se va a \(103\).

Otra ejecución empatada podría devolver el cuadrado y pagar \(4\). El
ejercicio pide **una** ejecución, entre las que el algoritmo permite,
que se pase. Esta se pasa.

## (c) Con repeticiones, la propuesta sí da \(3/2\)

Ahora el objetivo cambia. Se busca un **paseo cerrado** que visite
todas las ciudades, y se permite repetir vértices y aristas. Sea
\(\mathrm{OPT}_W\) el costo mínimo de un tal paseo, medido con \(d\).
Un recorrido hamiltoniano es un paseo, luego \(\mathrm{OPT}_W \le
\mathrm{OPT}_d\).

**Algoritmo.** Calcular \(d^*\). Correr Christofides con \(d^*\),
obtener \(\tau = (v_0, v_1, \dots, v_{n-1})\). Por cada tramo
\(v_i \to v_{i+1}\) (índices módulo \(n\)), reemplazar la arista por
un \(v_i\)–\(v_{i+1}\) camino más corto en \(d\). Concatenar. Sale un
paseo cerrado \(W\).

**Factibilidad.** Cada vértice de \(\tau\) aparece en \(W\), y \(\tau\)
visita todas las ciudades. \(W\) cierra porque el último camino vuelve
a \(v_0\).

**Costo.** El camino que reemplaza \(v_i \to v_{i+1}\) cuesta exactamente
\(d^*(v_i, v_{i+1})\). Sumando,

\[
\mathrm{costo}_d(W) = \mathrm{costo}_{d^*}(\tau) \le \tfrac32\,\mathrm{OPT}^*.
\]

**Cota del óptimo del paseo.** Un paseo óptimo \(W^*\) visita todas las
ciudades. Entre dos visitas consecutivas de ciudades distintas, los
tramos de \(W^*\) son caminos de \(d\). Recortando repeticiones de
vértices (o, más simple: tomando el orden de la primera visita de cada
ciudad y cerrando) se obtiene un recorrido hamiltoniano \(\sigma\) de
\(d^*\) cuyo costo no supera \(\mathrm{costo}_d(W^*)\), porque cada
tramo de \(\sigma\) es un más corto y \(W^*\) ya conecta esas ciudades
con algún paseo. En particular \(\mathrm{OPT}^* \le \mathrm{OPT}_W\).

Otra forma, sin recortar. El árbol mínimo de \(d^*\) pesa a lo sumo
\(\mathrm{OPT}_W\): de un paseo que visita todos se extrae un árbol
de caminos más cortos, y su peso no supera el del paseo. El
emparejamiento de los impares, como en Christofides, se acota con el
paseo óptimo restringido a los impares, partido en dos emparejamientos:
\(w(M) \le \mathrm{OPT}_W / 2\). El circuito euleriano de \(T \cup M\),
**sin atajar**, es un paseo de costo \(w(T) + w(M) \le
\tfrac32\,\mathrm{OPT}_W\). Expandir \(\tau\) a caminos más cortos es
otro paseo de ese mismo costo (o menor, si hay cancelaciones). En
cualquier caso

\[
\mathrm{costo}_d(W) \le \tfrac32\,\mathrm{OPT}_W.
\]

En las cuatro ciudades, \(\tau = (0, 2, 3, 1)\) se expande así: el
tramo \(0\)–\(2\) se reemplaza por \(0\)–\(1\)–\(2\) (costo \(2\)); el
resto son aristas de peso \(1\). El paseo es

\[
0 \to 1 \to 2 \to 3 \to 1 \to 0,
\]

costo \(5\). \(\mathrm{OPT}_W = 4\) (el cuadrado, sin repetir). \(5 \le
6\). La razón del paseo es \(5/4 < 3/2\). El hamiltoniano de (b) pagaba
\(103\) por el mismo atajo.

![atajar rompe la razón; el paseo sin atajar hereda \(3/2\)](figuras/ejercicio-06-atajo.png)

**Qué tiene que ver con los atajos del doble árbol.** El doble árbol
duplica el MST, obtiene un circuito euleriano de costo \(2w(T) \le
2\,\mathrm{OPT}\), y **ataja** las repeticiones: cada vez que el
circuito vuelve a un vértice ya visitado, se salta al siguiente nuevo.
La desigualdad triangular dice que ese salto no cuesta más que el
paseo que se borra:

\[
d(u, w) \le d(u, v) + d(v, w).
\]

Sin triangular, el salto puede costar más, y el hamiltoniano deja de
ser una \(2\)-aproximación (aquí, deja de ser una \(3/2\)). Christofides
usa el mismo atajo, con \(T \cup M\) en vez del árbol duplicado.

La propuesta de (c) es **no atajar**: devolver el circuito euleriano
(o su versión expandida a caminos de \(d\)). Ese objeto sí tiene
costo \(\le \tfrac32\,\mathrm{OPT}_W\), métrica o no, porque nunca
reemplazó un camino por una cuerda más cara. En \(d^*\) la cuerda y el
camino cuestan igual, y por eso Christofides puede atajar en \(d^*\)
sin pagar de más; el error del compañero es atajar otra vez, ahora con
las aristas de \(d\).

![sin desigualdad triangular el atajo alarga](figuras/ejercicio-06-triangular.png)

Intuición: \(d^*\) “aplana” el grafo. En el plano aplanado, ir de \(u\)
a \(w\) por \(v\) o en línea recta cuesta lo mismo o menos en recta.
Al volver al grafo original, la línea recta puede ser un puente de
costo \(100\). El paseo se queda en el terreno aplanado; el
hamiltoniano intenta copiar la recta con la arista original.

## Demostración de correctitud, junta

**(a).** Concatenar más cortos da un paseo, y el más corto no cuesta
más. Simetría y ceros salen de \(d\). Luego \(d^*\) es métrica.

**(b).** Christofides garantiza la razón en la métrica con la que se
corrió. Pasar el costo de \(d^*\) a \(d\) usa \(d \ge d^*\) en el
sentido que agranda el numerador. En la entrada de cuatro ciudades,
\(T = \{(0,1),(1,3),(3,2)\}\), \(M = \{(0,2)\}\), \(\tau = (0,2,3,1)\),
\(\mathrm{costo}_d(\tau) = 103 > 6 = \tfrac32\,\mathrm{OPT}_d\).

**(c).** Expandir \(\tau\) a caminos más cortos produce un paseo \(W\)
con \(\mathrm{costo}_d(W) = \mathrm{costo}_{d^*}(\tau) \le
\tfrac32\,\mathrm{OPT}^* \le \tfrac32\,\mathrm{OPT}_W\). Equivale a
quedarse con el euleriano y no aplicar los atajos que el doble árbol
(y Christofides) usan para borrar repeticiones.

**Factibilidad de Christofides en \(d^*\).** \(T\) conecta. \(|I|\) es
par (la suma de grados es par). \(T \cup M\) tiene todos los grados
pares y es conexo, luego euleriano. Los atajos recorren cada vértice
una vez y cierran: es una gira. En (c) no se ataja con \(d\); se
expande.

**Cota que usa Christofides, en \(d^*\).** \(w(T) \le \mathrm{OPT}^*\)
porque borrar una arista de un recorrido óptimo deja un árbol.
\(w(M) \le \mathrm{OPT}^*/2\): el recorrido óptimo, restringido a
\(I\) (atajando los pares), es un ciclo sobre los impares; las aristas
alternas forman dos emparejamientos perfectos de \(I\), y el más
barato no supera la mitad del ciclo. El euleriano pesa
\(w(T) + w(M) \le \tfrac32\,\mathrm{OPT}^*\). En \(d^*\) los atajos no
aumentan el costo, por la triangular de (a).

## Complejidad temporal y espacial

Todo lo que corre el compañero es polinomial. El problema exacto no lo
es, si \(P \ne NP\).

**Clausura \(d^*\).** Floyd–Warshall: tres bucles de \(n\), tiempo
\(O(n^3)\), memoria \(O(n^2)\) para la matriz. Dijkstra desde cada
vértice, con matriz de adyacencia, es \(O(n^3)\) también.

**MST.** Prim sobre la matriz: \(O(n^2)\) tiempo, \(O(n)\) extra.
Kruskal con las \(\binom{n}{2}\) aristas ordenadas: \(O(n^2 \log n)\).

**Emparejamiento.** Edmonds es polinomial (tiempo \(O(n^4)\) basta
para este curso; hay implementaciones más rápidas). En
`ejercicio-06.py` el emparejamiento es DP sobre subconjuntos de los
impares: \(O(2^{|I|}|I|^2)\). Con \(|I| \le n\) es exponencial; para
la entrada de cuatro ciudades, \(|I| = 2\), y el único emparejamiento
es \(\{(0, 2)\}\). La razón \(3/2\) del análisis asume Edmonds, para
que el algoritmo entero sea polinomial.

**Euler y atajos.** Hierholzer recorre cada arista dos veces en la
lista de adyacencia: \(O(n)\) aquí, porque hay \(n - 1 + |I|/2 =
O(n)\) aristas. Atajar es un paseo de esa longitud. Expandir a caminos
más cortos: \(O(n)\) caminos, cada uno de \(O(n)\) aristas si se
reconstruye sobre la matriz, \(O(n^2)\) en total.

**Memoria.** La matriz \(d^*\) es \(\Theta(n^2)\). El resto es \(O(n)\),
salvo el DP de emparejamiento, que guarda \(O(2^{|I|})\) estados.

| | tiempo | memoria | qué garantiza |
|---|---|---|---|
| Floyd–Warshall | \(O(n^3)\) | \(O(n^2)\) | \(d^*\) métrica, \(d^* \le d\) |
| Prim | \(O(n^2)\) | \(O(n)\) | MST de \(d^*\) |
| emparejamiento (Edmonds) | polinomial | \(O(n^2)\) | \(M\) mínimo de los impares |
| emparejamiento (DP del `.py`) | \(O(2^{\lvert I\rvert}\lvert I\rvert^2)\) | \(O(2^{\lvert I\rvert})\) | exacto; exponencial en \(\lvert I\rvert\) |
| Hierholzer + atajos | \(O(n)\) | \(O(n)\) | gira hamiltoniana |
| expandir a caminos | \(O(n^2)\) | \(O(n)\) | paseo de costo \(\mathrm{costo}_{d^*}(\tau)\) |
| propuesta, gira medida con \(d\) | polinomial | \(O(n^2)\) | **sin** razón constante |
| propuesta, paseo expandido | polinomial | \(O(n^2)\) | \(\le \tfrac32\,\mathrm{OPT}_W\) |
| TSP exacto | NP-duro | — | óptimo |

La entrada de cuatro ciudades se enumera: \((n-1)!/2 = 3\) recorridos.
`ejercicio-06.py` confirma \(d^*\) métrica en matrices al azar, que el
hamiltoniano de esta ejecución cuesta \(103\) contra \(\mathrm{OPT} =
4\), y que el paseo expandido cuesta \(5 \le 6\).

