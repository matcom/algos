# Ejercicio-08

## Enunciado
Escribe un branch and bound para vertex
cover mínimo, que ramifica en una arista como `cover_k` y poda un nodo
cuando lo elegido más una cota inferior del grafo que queda no mejora
lo mejor visto. Usa dos cotas: el tamaño de un emparejamiento maximal
del grafo que queda, y el óptimo de la relajación lineal. (a)
Demuestra que las dos son cotas inferiores válidas, y que para todo
emparejamiento \(M\) de un grafo la relajación vale al menos \(|M|\).
(b) Demuestra que el algoritmo es exacto, adaptando el argumento de la
mochila (maximizar) a minimizar. (c) Mide nodos y tiempo con cada cota
en grafos al azar de 10 a 30 vértices, y di cuándo compensa la cota
más fuerte su costo.

El código está en `ejercicio-08.py`. Las figuras salen en `figuras/`.

## Idea del ejercicio

`cover_k` decide si hay un cubrimiento de tamaño \(\le k\). Aquí se
quiere el \(k\) mínimo. El árbol es el mismo: una arista \(\{u, v\}\)
obliga a meter \(u\) o meter \(v\). Lo que cambia es la **poda**.

Se guarda `mejor`, el tamaño del mejor cubrimiento factible visto (se
arranca con el de los dos extremos de un emparejamiento maximal, que
ya es una 2-aproximación). En un nodo se ha elegido un conjunto \(C_0\)
y queda un grafo \(G'\). Cualquier forma de completar \(C_0\) cuesta
al menos \(|C_0| + B(G')\), si \(B\) es una cota inferior de
\(\tau(G')\). Si eso ya no mejora `mejor`, el subárbol se cierra.

Hace falta que \(B\) sea de verdad una cota. El emparejamiento da una,
barata. La relajación lineal da otra, más apretada y más cara. El
inciso (a) las demuestra y las compara. El (b) dice por qué, con
cualquiera de las dos, no se pierde el óptimo. El (c) mide cuándo
vale la pena pagar el simplex.

![ \(C_5\): \(|M|=2\), LP \(=5/2\), OPT \(=3\); LP \(\geq |M|\) ](figuras/ejercicio-08-cotas.png)

En \(C_5\) se ven los tres números a la vez. Un emparejamiento maximal
tiene dos aristas: \(\tau \ge 2\). La relajación pone \(x_v = 1/2\) y
vale \(5/2\). El óptimo entero es 3. La LP está en el medio: mejor
cota, mismo orden de magnitud.

## El problema: NP-completo; el algoritmo: exacto, no polinomial

**VERTEX-COVER (decisión).** Dado \(G = (V, E)\) y un entero \(k\),
¿hay \(C \subseteq V\) con \(|C| \le k\) que toque todas las aristas?

*Pertenencia a NP.* El certificado es la lista de a lo sumo \(k\)
vértices. El verificador mira cada arista: \(O(n + m)\).

*NP-completo.* Desde 3-SAT, un triángulo por cláusula y una arista
entre literales opuestos: independiente máximo \(\Leftrightarrow\)
cubrimiento mínimo por complemento. O desde ciclo hamiltoniano, da
igual: el problema de decisión es NP-completo. Encontrar \(\tau(G) =
\min |C|\) es NP-duro.

**Cota mínima del exacto.** Si \(P \ne NP\), no hay algoritmo
polinomial que calcule \(\tau(G)\). `cover_k` es FPT:
\(O(2^k(n + m))\), polinomial para cada \(k\) fijo, exponencial si
\(k\) crece con \(n\). El branch and bound de este ejercicio recorre
un árbol de la misma forma; la poda recorta ramas, no cambia el peor
caso: hay familias donde casi no se poda, y se visitan
\(\Theta(2^{\tau})\) nodos. No está en P.

Lo que sí es polinomial es cada cota: el emparejamiento maximal en
\(O(n + m)\), la relajación lineal (elipsoide; aquí, simplex).

| | tiempo por nodo | nodos, peor caso | exacto | en P |
|---|---|---|---|---|
| `cover_k` | \(O(m)\) | \(\le 2^{k+1}-1\) | decisión | no, si \(k=\Theta(n)\) |
| BB, cota \(\lvert M\rvert\) | \(O(m)\) | \(O(2^n)\) | sí | no |
| BB, cota LP | simplex | \(O(2^n)\), suele menos | sí | no |
| cubrimiento por emparejamiento | \(O(n+m)\) | 1 | no, razón 2 | sí |
| relajación + redondeo \(1/2\) | polinomial | 1 | no, razón 2 | sí |
| \(\tau(G)\) exacto | NP-duro | — | sí | no, si \(P \ne NP\) |

## Cota mínima

Dos números que se calculan sin conocer \(\tau\):

\[
|M| \le \mathrm{LP} \le \tau(G) = \mathrm{OPT}.
\]

\(|M|\) es el tamaño de cualquier emparejamiento (el algoritmo toma
uno maximal, porque se obtiene al pasar una vez). \(\mathrm{LP}\) es el
óptimo de

\[
\min \sum_v x_v \quad\text{s.a.}\quad x_u + x_v \ge 1 \ \forall \{u,v\}\in E,
\quad 0 \le x_v \le 1.
\]

Como \(\mathrm{OPT}\) es entero, también \(\lceil \mathrm{LP}\rceil
\le \mathrm{OPT}\). En \(C_5\), \(\lceil 5/2\rceil = 3 =\mathrm{OPT}\):
la LP, redondeada hacia arriba, ya es justa.

## (a) Las dos cotas, y \(\mathrm{LP} \ge |M|\)

**Lema (emparejamiento).** Si \(M\) es un emparejamiento y \(C\) un
vertex cover, \(|C| \ge |M|\). En particular \(\mathrm{OPT} \ge |M|\).

*Demostración.* Cada arista de \(M\) tiene un extremo en \(C\), porque
\(C\) cubre. La función que a cada arista de \(M\) le asigna uno de
esos extremos es inyectiva: dos aristas de \(M\) no comparten
vértices, no pueden recibir el mismo. Una inyección \(M \to C\) da
\(|M| \le |C|\). 

El paso que se salta es la inyectividad, y es el único que usa que
\(M\) sea emparejamiento. Un maximal se calcula recorriendo las
aristas y guardando las descubiertas: \(O(m)\). Maximal no es lo mismo
que máximo; para la cota da igual, el lema vale para todos.

**Lema (relajación).** \(\mathrm{LP} \le \mathrm{OPT}\).

*Demostración.* El vector característico de un cubrimiento óptimo
cumple \(0 \le x_v \le 1\) y \(x_u + x_v \ge 1\) en cada arista: es
factible para la relajación y vale \(\mathrm{OPT}\). El mínimo de la
relajación no puede ser mayor.

Se calcula pasando a \(z_v = 1 - x_v\): maximizar \(\sum z_v\) con
\(z_u + z_v \le 1\), \(0 \le z \le 1\), que el origen cumple, y
\(\mathrm{LP} = n - \max \sum z\). Simplex con la regla de Bland.

**Lema (\(\mathrm{LP} \ge |M|\)).** Para **todo** emparejamiento \(M\),
no solo el maximal, \(\mathrm{LP} \ge |M|\).

*Demostración.* Sea \(x\) un óptimo de la relajación. Para cada
\(\{u, v\} \in M\), \(x_u + x_v \ge 1\). Sumando sobre \(M\),

\[
\sum_{\{u,v\} \in M} (x_u + x_v) \ge |M|.
\]

A la izquierda cada vértice aparece en a lo sumo un sumando, porque
\(M\) es emparejamiento. Entonces esa suma es \(\sum_{v \in V(M)} x_v
\le \sum_{v \in V} x_v = \mathrm{LP}\). Luego \(\mathrm{LP} \ge |M|\).


![para todo emparejamiento, LP es al menos |M|](figuras/ejercicio-08-lp-matching.png)

Las dos aristas de \(M\) no se pisan. Cada una aporta al menos 1 a la
LP. La suma no cuenta ningún \(x_v\) dos veces. Por eso la LP **nunca
es peor** que el emparejamiento, y a veces es estrictamente mejor
(\(C_5\), el triángulo: \(|M|=1\), \(\mathrm{LP}=3/2\)).

Juntando: \(|M| \le \mathrm{LP} \le \mathrm{OPT}\). Las dos son cotas
inferiores. La LP es más fuerte (o igual). El emparejamiento es un
caso particular de la LP: poner \(x = 1\) en un extremo de cada arista
de \(M\) y 0 en el resto no tiene por qué ser factible; la desigualdad
de arriba no construye una solución, compara valores.

## (b) El algoritmo es exacto

**Algoritmo.** `mejor` empieza en \(2|M|\) (el cubrimiento de los dos
extremos de un emparejamiento maximal) o 0 si no hay aristas. En un
nodo con elegidos \(C_0\) y resto \(G'\):

1. Si \(G'\) no tiene aristas, \(C_0\) es un cubrimiento. Si
   \(|C_0| <\) `mejor`, se actualiza.
2. Si no, \(B = |M'|\) o \(B = \mathrm{LP}(G')\), según la cota. Si
   \(|C_0| + B \ge\) `mejor`, se poda.
3. Si no, se toma una arista \(\{u, v\}\) de \(G'\) y se ramifica:
   meter \(u\) (borrar lo que toca a \(u\)) o meter \(v\).

Es el árbol de `cover_k` sin el presupuesto \(k\) a priori, con una
poda contra `mejor`.

**Factibilidad.** Toda vez que se actualiza `mejor`, el resto no tenía
aristas: \(C_0\) cubre. El valor que se devuelve es el tamaño de un
cubrimiento.

**Teorema.** `cover_bb` devuelve \(\mathrm{OPT}\).

*Demostración.* (Adaptación del argumento de la mochila, de maximizar
a minimizar.)

Todo valor que guarda `mejor` es el de un cubrimiento factible, así
que el resultado es \(\ge \mathrm{OPT}\).

Para la otra desigualdad, toma un cubrimiento óptimo \(S^*\) y un
camino en el árbol coherente con \(S^*\): en cada arista \(\{u, v\}\)
por la que se ramifica, \(S^*\) contiene a \(u\) o a \(v\); se sigue
la rama de un vértice de \(S^*\). Ese camino existe porque todo
cubrimiento cubre esa arista.

Si la búsqueda llega a la hoja de ese camino, `mejor` pasa a
\(|S^*| = \mathrm{OPT}\).

Si no, algún nodo del camino se podó. En ese nodo se tenía
\(|C_0| + B(G') \ge\) `mejor` (en ese momento). \(C_0 \subseteq S^*\)
y \(S^* \setminus C_0\) cubre \(G'\), luego

\[
\mathrm{OPT} = |S^*| = |C_0| + |S^* \setminus C_0| \ge |C_0| + B(G'),
\]

porque \(B\) es cota inferior de \(\tau(G')\) por el inciso (a).
Entonces `mejor` \(\le |C_0| + B(G') \le \mathrm{OPT}\). Como `mejor`
siempre es el tamaño de un cubrimiento, `mejor` \(\ge \mathrm{OPT}\).
Queda `mejor` \(= \mathrm{OPT}\) ya en el momento de la poda, y nunca
sube. 

La diferencia con la mochila es el sentido: allá se poda si
`val` \(+\) cota superior \(\le\) `mejor` (no se puede **ganar** más);
aquí si \(|C_0| +\) cota inferior \(\ge\) `mejor` (no se puede
**gastar** menos). En los dos, la cota tiene que ser válida sobre
**cualquier** forma de completar el nodo, en particular sobre la que
sigue a \(S^*\). Si la cota se pasa (si \(B > \tau(G')\)), se puede
podar el camino óptimo y el teorema cae.

**Sin cota.** \(B = 0\). Solo se poda cuando \(|C_0|\) ya alcanza
`mejor`. El árbol es esencialmente el de `cover_k` con \(k =\) `mejor`.
Sigue siendo exacto; visita más nodos.

![branch and bound en \(K_3\): la LP poda en la raíz](figuras/ejercicio-08-arboles.png)

En el triángulo, `mejor` arranca en 2. Con \(|M|\) la raíz tiene
\(\mathrm{lb}=1 < 2\) y se abre; las dos ramas suman 2 y se podan.
Con la LP, \(\lceil 3/2\rceil = 2\) ya empata a `mejor`: se cierra
sin ramificar. Los dos devuelven 2. En \(C_5\) el resto después de
sacar un vértice es un camino, que es bipartito: \(\mathrm{LP}=|M|\)
y los árboles coinciden. El hueco aparece donde hay ciclos impares.

El código poda con \(\lceil \mathrm{LP}\rceil\), que sigue siendo
\(\le \mathrm{OPT}\) porque el óptimo es entero.

## (c) Nodos y tiempo

Se miden grafos \(G(n, p)\) con \(p = 0{,}25\). Las dos cotas, \(n\)
de 10 a 22 (tres grafos por tamaño). El emparejamiento solo, hasta
30: el simplex con fracciones exactas se hincha y no llega ahí en
tiempo razonable. `--completo` estira la LP hasta 24.

![nodos y tiempo contra n](figuras/ejercicio-08-medida.png)

La LP visita **menos nodos**: es una cota más apretada, poda antes. El
emparejamiento visita más, pero cada nodo es un paseo \(O(m)\). El
simplex recorre un tableau de tamaño \(\Theta((n+m)^2)\) por pivote.
En \(n = 10\) a \(22\) el matching gana **siempre** el reloj (cientos
de veces), aunque pierda el árbol (hasta catorce veces más nodos). El
simplex de las notas es caro: un nodo LP cuesta del orden de
\(10^4\) nodos matching.

![la LP compensa cuando ahorra tantos nodos como cuesta cada simplex](figuras/ejercicio-08-compensa.png)

Un punto por grafo: eje \(x =\) nodos\(_M /\) nodos\(_{\mathrm{LP}}\),
eje \(y =\) tiempo\(_{\mathrm{LP}} /\) tiempo\(_M\). La raya \(y=1\)
es el empate. Todos los puntos de la medición quedan **por encima**:
con este solver la LP no llega a compensar. Compensaría cuando

\[
\frac{\text{nodos}_M}{\text{nodos}_{\mathrm{LP}}}
\ >\
\frac{\text{costo por nodo}_{\mathrm{LP}}}{\text{costo por nodo}_M}.
\]

Eso pide un árbol del matching de cientos de miles de nodos (grafos
donde \(|M|\) se queda lejos de \(\mathrm{OPT}\) y la LP no: muchos
ciclos impares) o un solver lineal más rápido. En bipartitos las dos
cotas empatan y el simplex es puro gasto: la LP no compensa nunca.

El ejercicio no pide cambiar el solver. Pide ver la cuenta, y la
cuenta en estas entradas es clara: **nodos, gana la LP; reloj, gana
el emparejamiento.**

## Demostración de correctitud, junta

**(a).** \(|M| \le \mathrm{OPT}\) por inyección de extremos.
\(\mathrm{LP} \le \mathrm{OPT}\) porque el óptimo entero es factible
fraccionario. \(\mathrm{LP} \ge |M|\) sumando \(x_u + x_v \ge 1\) sobre
las aristas de \(M\), que no se pisan.

**(b).** `mejor` siempre es un cubrimiento. Un óptimo tiene un camino
en el árbol. Si se recorre, `mejor` baja a \(\mathrm{OPT}\). Si un
nodo de ese camino se poda, la cota válida implica que `mejor` ya era
\(\le \mathrm{OPT}\), luego igual. Vale para las dos cotas, y para
\(B=0\).

**(c).** Las dos variantes devuelven el mismo \(\mathrm{OPT}\) (por
(b)). Difieren en nodos y en tiempo. La más fuerte poda más y cobra
más por nodo.

**Ramificación.** Si hay un cubrimiento de \(G'\) de tamaño \(t\),
contiene un extremo de la arista que se ramifica; esa rama encuentra
un cubrimiento de tamaño \(\le t+1\) del grafo de arriba. Al revés,
un cubrimiento del resto más el vértice elegido cubre. Es el mismo
invariante de `cover_k`.

## Complejidad temporal y espacial

Peor caso del árbol: binario de profundidad \(\le n\), \(O(2^n)\)
nodos, aunque `mejor` arranque en \(2|M| \le n\). Cada nodo filtra
aristas en \(O(m)\). Memoria: la pila guarda \(O(n)\) listas de
aristas, \(O(nm)\).

Cota \(|M|\): \(O(m)\) extra por nodo. Total \(O(2^n m)\).

Cota LP: simplex sobre el subgrafo incidente. Tableau
\(O((n'+m') \times (n'+m'))\) con \(n' \le n\). Peor caso del simplex
exponencial en \(n'\); en las entradas de la medición cabe. Total, en
práctica, \(O(\#\text{nodos} \cdot \mathrm{poly}(n, m))\); no se
afirma polinomio del simplex.

La decisión de vertex cover sigue NP-completa. Este algoritmo la
resuelve exacta, sin estar en P.

| | tiempo | memoria | garantía |
|---|---|---|---|
| emparejamiento maximal | \(O(n+m)\) | \(O(n)\) | \(\lvert M\rvert \le \mathrm{OPT}\) |
| relajación (simplex) | empírico, polinomial con elipsoide | \(O((n+m)^2)\) | \(\mathrm{LP} \le \mathrm{OPT}\) |
| BB + \(\lvert M\rvert\) | \(O(2^n m)\) peor | \(O(nm)\) | exacto |
| BB + LP | \(O(2^n \cdot T_{\mathrm{LP}})\) peor | \(O((n+m)^2 + nm)\) | exacto |
| `cover_k` | \(O(2^k(n+m))\) | \(O(km)\) | decisión exacta |
| \(\tau(G)\) | NP-duro | — | exacto |

`ejercicio-08.py` comprueba \(|M| \le \mathrm{LP} \le \mathrm{OPT}\) y
que las tres variantes (matching, LP, sin cota) coinciden con la
fuerza bruta en grafos de hasta 8 vértices, en \(C_5\), en la estrella
y en \(K_3\).
