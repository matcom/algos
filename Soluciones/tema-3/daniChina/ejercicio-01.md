# Ejercicio-01

## Enunciado

Sea $C_5$ el ciclo de vértices $0, 1, 2, 3, 4$ con aristas
$(0,1),\ (1,2),\ (2,3),\ (3,4),\ (0,4)$, en ese orden. (a) Corre
`cubrimiento_emparejamiento`. (b) Corre `cover_k` con $k = 2$ y con $k = 3$, y
dibuja los dos árboles con su número de nodos. (c) Encuentra el óptimo de la
relajación lineal y demuestra que lo es, y aplica el redondeo que toma
$\{v : x_v \ge 1/2\}$. (d) Con el lema del complemento, da un conjunto
independiente máximo. Escribe en una tabla el tamaño que devuelve cada método,
el óptimo y la razón. ¿Cuál de los métodos con garantía $2$ queda más cerca de
su garantía en esta entrada, y por qué?

## Idea del ejercicio

Vertex cover pregunta por el menor conjunto de vértices que toca todas las
aristas. En general es NP-completo: no hay algoritmo polinomial exacto salvo
que $P = NP$. Eso no impide tratar **una** entrada, y $C_5$ es la más chica
donde las cuatro herramientas del tema no coinciden.

Un ciclo impar no tiene emparejamiento perfecto, la relajación se va a $1/2$
en todos los vértices, y el cubrimiento mínimo vale $3$, no $2$. Por eso el
emparejamiento (razón $4/3$) y el redondeo (razón $5/3$) se separan, el árbol
de $k = 2$ sale todo $\times$ y el de $k = 3$ encuentra un cubrimiento, y el
complemento da un independiente de tamaño $2$. La tabla al final no es
decoración: es la pregunta, y la respuesta es que el redondeo se pega más a
su garantía $2$.

![El ciclo $C_5$](figuras/ejercicio-01-c5.png)

## El problema, NP-completo, polinomial en esta entrada

**VERTEX-COVER.** Dado $G = (V, E)$ y un entero $k$, ¿hay $C \subseteq V$ con
$|C| \le k$ que toque toda arista?

*Pertenencia a NP.* El certificado es la lista de a lo sumo $k$ vértices. El
verificador recorre las aristas y comprueba que cada una tiene un extremo en
la lista: tiempo $O(|V| + |E|)$.

*Problema conocido.* CONJUNTO-INDEPENDIENTE, que es NP-completo.

*Construcción.* $(G, k) \mapsto (G, n - k)$, con $n = |V|$. Copiar el grafo y
restar cuesta tiempo lineal.

*Lema del complemento.* $S \subseteq V$ es independiente si y solo si $V - S$
es un vertex cover. Si $S$ es independiente, toda arista tiene un extremo fuera
de $S$, o sea en $V - S$. Si $V - S$ cubre y $u, v \in S$, el par $\{u, v\}$ no
puede ser arista: no tendría extremo en $V - S$.

*Si la original es sí, la construida es sí.* Un independiente $S$ con
$|S| \ge k$ da el cubrimiento $V - S$ de tamaño $n - |S| \le n - k$.

*Si la construida es sí, la original es sí.* Un cubrimiento $T$ con
$|T| \le n - k$ da el independiente $V - T$ de tamaño $n - |T| \ge k$.

Por lo tanto VERTEX-COVER es NP-completo. La versión de optimización
(el menor cubrimiento) es NP-dura: un algoritmo polinomial exacto decidiría
el $k$ por búsqueda binaria.

**Sobre $C_5$ el problema es polinomial.** Hay $5$ vértices: enumerar los
$2^5 = 32$ subconjuntos decide cualquier pregunta en $O(1)$. Los cuatro
métodos de abajo también son polinomiales **como algoritmos**, con garantías
distintas, y sobre $n = 5$ todos caben en una hoja.

## Cota mínima de esta entrada

Antes de correr nada, $\mathrm{OPT} \ge 3$. Tres cotas, de más floja a más
justa.

**Conteo.** Cada vértice cubre $2$ aristas y hay $5$ aristas, así que
$2|C| \ge 5$ y $|C| \ge 3$. Es un argumento de palomar: dos vértices cubren a
lo sumo $4$ aristas.

**Emparejamiento.** Si $M$ es un emparejamiento y $C$ un cubrimiento, la
función que a cada arista de $M$ le asigna un extremo en $C$ es inyectiva,
porque las de $M$ no comparten extremos: $|C| \ge |M|$. En $C_5$ el mayor
emparejamiento tiene tamaño $2$, así que $\mathrm{OPT} \ge 2$. Más floja que
el palomar, y es la cota que usa el algoritmo de (a).

**Relajación.** El programa lineal de (c) vale $5/2$. Como $\mathrm{OPT}$ es
entero, $\mathrm{OPT} \ge 3$. Esta sí alcanza.

Las tres son cotas de **esta** entrada. La cota mínima del problema en
general es otra cosa: si $P \ne NP$, ningún algoritmo exacto es polinomial,
así que no hay $O(n^c)$ que resuelva vertex cover. Lo que sí hay son
algoritmos polinomiales con razón $2$, y un exacto en $O(2^k(n + m))$ con
parámetro $k$.

## (a) `cubrimiento_emparejamiento`

Recorre las aristas en el orden del enunciado. Cada vez que encuentra una
descubierta, mete **los dos** extremos.

| arista | $C$ al llegar | acción |
|---|---|---|
| $(0,1)$ | $\emptyset$ | descubierta: $C \leftarrow \{0,1\}$, $M \leftarrow \{(0,1)\}$ |
| $(1,2)$ | $\{0,1\}$ | $1$ ya está, se salta |
| $(2,3)$ | $\{0,1\}$ | descubierta: $C \leftarrow \{0,1,2,3\}$, $M \leftarrow \{(0,1),(2,3)\}$ |
| $(3,4)$ | $\{0,1,2,3\}$ | $3$ ya está |
| $(0,4)$ | $\{0,1,2,3\}$ | $0$ ya está |

Devuelve $C = \{0,1,2,3\}$, $|C| = 4$, y el emparejamiento $M$ de las dos
aristas gruesas. El vértice $4$ queda fuera.

![Emparejamiento maximal y cubrimiento de 4 vértices](figuras/ejercicio-01-emparejamiento.png)

**Correctitud.** Es un cubrimiento: cuando el recorrido pasa por una arista, o
ya estaba tocada o mete sus dos extremos, y $C$ solo crece. Las de $M$ no
comparten extremos: cada una se agregó con los dos extremos fuera de $C$, y
al agregarlas esos extremos entran, así que una posterior no puede usarlos.
Entonces $|C| = 2|M| \le 2\,\mathrm{OPT}$ por la cota del emparejamiento.

**Complejidad.** Un arreglo de marcas y un recorrido: $O(n + m)$ tiempo,
$O(n)$ memoria. Polinomial. La razón $2$ es de peor caso; aquí
$4/3 < 2$, porque el ciclo es impar y $M$ deja un vértice afuera.

## (b) `cover_k`

Una arista $\{u, v\}$ tiene que tener $u$ o $v$ en cualquier cubrimiento. El
algoritmo toma la primera arista que queda, gasta una unidad de $k$ en $u$ y
borra todo lo que toca a $u$; si eso no alcanza, prueba con $v$. Sin aristas,
responde sí. Con aristas y $k = 0$, no.

**Correctitud, por inducción en $k$.** Sin aristas el vacío cubre. Con aristas
y $k = 0$, ningún conjunto de tamaño $0$ cubre. Si $k > 0$ y hay un
cubrimiento $S$ de tamaño $\le k$, contiene a $u$ o a $v$; digamos $u$. Entonces
$S \setminus \{u\}$ cubre el resto con presupuesto $k - 1$, y la llamada sobre
$u$ dice sí. Al revés, un cubrimiento del resto más el vértice elegido cubre
la arista que se ramificó.

**Costo.** Cada llamada hace a lo sumo dos con $k - 1$: el árbol es binario de
profundidad $\le k$ y tiene $\le 1 + 2 + \cdots + 2^k = 2^{k+1} - 1$ nodos.
En cada nodo se filtra la lista de aristas en $O(m)$. Total
$O(2^k(n + m))$ tiempo, $O(km)$ memoria por las listas del resto en la pila.
No es polinomial en $n$ si $k$ crece con $n$; sí lo es para cada $k$ fijo
(FPT: la exponencial vive en $k$, no en el grado de $n$).

### $k = 2$: no, $7$ nodos

El árbol sale completo, $2^{3} - 1 = 7$. Las cuatro hojas llegan a $k = 0$
con aristas sin cubrir. Eso **demuestra** $\mathrm{OPT} > 2$, que es la cota
mínima de arriba hecha algoritmo.

![Árbol de `cover_k` con $k = 2$](figuras/ejercicio-01-arbol-k2.png)

La rama izquierda mete $0$ y después prueba $1$ y $2$; la derecha mete $1$ y
prueba $2$ y $3$. En las cuatro, al gastar el segundo vértice queda al menos
una arista (la opuesta del ciclo).

### $k = 3$: sí, $5$ nodos

Prueba primero $0$, después $1$, después $2$ (falla: queda $(3,4)$ con
$k = 0$) y después $3$ (el resto queda vacío). Camino $\{0,1,3\}$. Se detiene:
no abre la rama de meter $1$ en la raíz. Por eso $5$ nodos, no $15$.

![Árbol de `cover_k` con $k = 3$](figuras/ejercicio-01-arbol-k3.png)

![Cubrimiento exacto $\{0,1,3\}$](figuras/ejercicio-01-cover-k3.png)

$\{0,1,3\}$ cubre: $(0,1)$ por $0$ o $1$, $(1,2)$ por $1$, $(2,3)$ por $3$,
$(3,4)$ por $3$, $(0,4)$ por $0$. Con la cota $\mathrm{OPT} \ge 3$ y este
cubrimiento de tamaño $3$, $\mathrm{OPT} = 3$.

## (c) Relajación lineal y redondeo

$$
\begin{align*}
\mathrm{LP} = \min \quad &\sum_{v} x_v \\
\text{s.a.} \quad &x_u + x_v \ge 1 && \text{para cada arista }\{u,v\},\\
&0 \le x_v \le 1 && \text{para cada }v.
\end{align*}
$$

Todo cubrimiento entero es factible, así que $\mathrm{LP} \le \mathrm{OPT}$.
El simplex (con $z_v = 1 - x_v$, que manda el origen al poliedro del
independiente) devuelve
$$x = \bigl(\tfrac12,\tfrac12,\tfrac12,\tfrac12,\tfrac12\bigr), \qquad
\mathrm{LP} = \tfrac52.$$

**Es óptimo.** El dual es $\max \sum_e y_e$ con $\sum_{e \ni v} y_e \le 1$ y
$y_e \ge 0$. Poner $y_e = 1/2$ en las cinco aristas: cada vértice toca dos, la
suma es $1$, y el dual vale $5/2$. Un primal factible y un dual factible del
mismo valor son los dos óptimos. Intuición: en un ciclo impar no se puede
bajar de $1/2$ en ningún vértice sin romper una arista, y subir alguno
encarece.

El redondeo toma $C = \{v : x_v \ge 1/2\}$. Aquí son los cinco. Es un
cubrimiento porque si los dos extremos de una arista fueran $< 1/2$ sumarían
$< 1$. El peso cumple $w(C) \le 2\,\mathrm{LP} \le 2\,\mathrm{OPT}$, porque
cada $v \in C$ tiene $1 \le 2x_v$. Razón $2$, polinomial (resolver el LP).

![Relajación $x_v = 1/2$ y redondeo de los cinco](figuras/ejercicio-01-relajacion.png)

El paso que se salta: hay que tomar **$\ge 1/2$**, no $> 1/2$. En $C_5$ todos
valen exactamente $1/2$; si se redondeara con `round`, $C$ saldría vacío y no
cubriría nada.

Tiempo del simplex sobre un tableau de $O(n + m)$ filas: polinomial en la
práctica para este tamaño; en teoría el elipsoide ya lo es. Memoria del
tableau: $O((n + m)^2)$.

## (d) Independiente máximo por el complemento

El lema dice que $S$ es independiente si y solo si $V - S$ es cubrimiento.
Tomando el cubrimiento mínimo $\{0,1,3\}$ de (b),
$$I = V \setminus \{0,1,3\} = \{2,4\}.$$
No hay arista entre $2$ y $4$. Como $\alpha(G) = n - \mathrm{OPT} = 2$, es
máximo. Tiempo $O(n)$ una vez que se tiene $C$.

![Independiente $\{2,4\}$ (naranja) y cubrimiento $\{0,1,3\}$ (azul)](figuras/ejercicio-01-independiente.png)

## Tabla, razones, cuál se pega a la garantía $2$

| método | lo que devuelve | tamaño | óptimo | razón | garantía | tiempo | memoria |
|---|---|---|---|---|---|---|---|
| emparejamiento | $\{0,1,2,3\}$ | $4$ | $3$ | $4/3$ | $2$ | $O(n+m)$ | $O(n)$ |
| redondeo LP | $\{0,1,2,3,4\}$ | $5$ | $3$ | $5/3$ | $2$ | polinomial | $O((n+m)^2)$ |
| `cover_k`, $k=2$ | no | — | $3$ | — | exacto | $O(2^k(n+m))$ | $O(km)$ |
| `cover_k`, $k=3$ | $\{0,1,3\}$ | $3$ | $3$ | $1$ | exacto | $O(2^k(n+m))$ | $O(km)$ |
| independiente | $\{2,4\}$ | $2$ | $2$ | $1$ | exacto | $O(n)$ dado $C$ | $O(n)$ |

![Tamaños contra OPT y contra $2\cdot\mathrm{OPT}$](figuras/ejercicio-01-razones.png)

Los dos de garantía $2$ son el emparejamiento y el redondeo. En esta entrada
el redondeo queda **más cerca de su garantía**: $5/3 \approx 1{,}67$ está a
$1/3$ de $2$, y $4/3 \approx 1{,}33$ está a $2/3$. El emparejamiento es
mejor solución; el redondeo es el que más se parece a su peor caso.

¿Por qué? $C_5$ es un ciclo impar. El único óptimo de la relajación es
$x_v = 1/2$ en todos, así que el redondeo se lleva el grafo entero y paga
$5/3$. El emparejamiento maximal tiene tamaño $2$, no $n/2$, y deja un
vértice afuera: paga $4/3$. En un $C_{2t}$ los dos coincidirían en tomar
todos los vértices y razón $2$. El impar es justo el dibujo donde se
separan.
