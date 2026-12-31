# Ejercicio 4. Conjunto dominante, set cover y k-center

> **[demostración]** (capítulos 18 y 21) Un **conjunto dominante** de $G$
> es un $D\subseteq V$ tal que todo vértice está en $D$ o tiene un vecino
> en $D$. (a) Escribe el problema del dominante mínimo como un caso de
> set cover que conserva el costo de cada solución, y deduce un algoritmo
> polinomial de razón $H_n$. (b) El capítulo 21, §9 reduce el dominante a
> k-center con distancias 1 y 2, y k-center tiene una 2-aproximación.
> Un compañero concluye que el dominante mínimo tiene una aproximación
> de razón constante. Encuentra el paso que falla en su argumento:
> di qué mide la razón en cada problema y qué hace la reducción con cada
> medida.

## Resumen

En set cover, cada vértice aporta su vecindad cerrada como conjunto de
costo 1. Esto conserva exactamente el costo y permite usar el goloso de
razón $H_n$. En k-center se fija el número $k$ de centros y se aproxima
el radio. Un radio 2 puede cumplir la garantía aunque los centros elegidos
dejen vértices sin dominar.

[Capítulo 18. Reducción a set cover (§5) y conjunto dominante (ejercicio 5)](../../../Lectures/2026/18-reducciones-grafos/notas.md) ·
[Capítulo 21. k-center y set cover (§§8–11)](../../../Lectures/2026/21-aproximacion/notas.md)

## 1. De conjunto dominante a set cover

Sea $G=(V,E)$, con $n=|V|$. Tomamos como universo $U=V$. Para cada
vértice $v$ incluimos un conjunto etiquetado por $v$, de costo 1,

$$
S_v=N[v]=\{v\}\cup\{u\in V:\{u,v\}\in E\}.
$$

El propio $v$ aparece en $S_v$ porque un vértice elegido se domina a sí
mismo. En particular, si $v$ está aislado, la fila $S_v=\{v\}$ garantiza
que toda cobertura de $U$ lo elija. Las etiquetas permiten recuperar
los vértices elegidos aunque dos vecindades sean iguales.

Para cualquier $D\subseteq V$, la familia etiquetada $(S_v)_{v\in D}$
cubre $U$ si y solo si cada vértice está en $D$ o tiene un vecino en
$D$. El costo de esa familia es $\sum_{v\in D}1=|D|$. A la inversa,
las etiquetas de cualquier cobertura dan un dominante con ese mismo
costo. Por tanto, el óptimo de set cover es el tamaño $\gamma(G)$ del
dominante mínimo.

El goloso de las §§10–11 del capítulo 21 elige en cada paso el conjunto
de menor costo por elemento nuevo. Con costos unitarios, elige un
vértice cuya vecindad cerrada contiene la mayor cantidad de vértices
aún sin dominar. Por el teorema 9, devuelve un dominante de tamaño
a lo sumo $H_n\gamma(G)$, donde $H_n=\sum_{i=1}^n 1/i$.
La construcción tiene $n$ conjuntos con $n+2|E|$ incidencias.
Se puede implementar el goloso con a lo sumo $n$ iteraciones, cada
una examinando $n$ conjuntos de tamaño a lo sumo $n$, en tiempo
$O(n^3)$.

## 2. Qué mide la reducción a k-center

En dominante mínimo, la factibilidad exige dominar todo $V$ y la razón
mide $|D|/\gamma(G)$. En k-center, se fija de antemano $|C|=k$ y se
minimiza el radio $r(C)=\max_{u\in V}\min_{v\in C}d(u,v)$.
La razón compara ese radio con el menor radio $r_k^*$ alcanzable
con $k$ centros, cuando $r_k^*>0$.

Para $1\le k\le n$, la construcción de la §9 usa $d(u,u)=0$, distancia
1 para vecinos y 2 para pares distintos sin arista. Es una métrica.
Con tres vértices distintos el lado izquierdo de cualquier desigualdad
triangular es a lo sumo 2 y los dos sumandos son al menos 1 cada uno.
Si se repite un vértice, la desigualdad se cumple por simetría y por
los ceros de la diagonal.

Para cualquier elección de $k$ centros, $r(C)\le1$ si y solo si
$C$ domina $V$. Si existe un dominante con menos de $k$ vértices, se
puede completar hasta $k$. Por tanto,

$$
\gamma(G)\le k
\quad\Longleftrightarrow\quad
r_k^*\le1.
$$

Cuando $k<n$, el radio óptimo vale 1 en el caso sí y 2 en el caso no.
Para $k=n$, elegir todos los vértices da radio 0. En particular,
$\gamma(G)$ es el menor $k$ con radio óptimo a lo sumo 1.

## 3. Por qué el factor 2 del radio no pasa al tamaño

Para pasar de los centros a un dominante hay que exigir $r(C)\le1$.
Si $k<n$ y $r_k^*=1$, una 2-aproximación solo garantiza
$r(C)\le2$. Esa cota la cumple **cualquier** elección de $k$ centros
en esta métrica, también cuando $r_k^*=2$. Así, recibir radio 2 no
permite distinguir si había un dominante de tamaño a lo sumo $k$.
El paso que falla es usar una garantía sobre el radio como si
garantizara que los centros dominan el grafo con ese presupuesto.

Por ejemplo, en una estrella con al menos dos hojas, para $k=1$ su
centro es un dominante y tiene radio 1. Si el algoritmo del más
lejano empieza en una hoja, termina allí porque solo se pide un
centro. La otra hoja está a distancia 2 de la elegida en la métrica
de la reducción. Esa salida tiene razón 2 en radio, pero la hoja
elegida deja sin dominar a todas las demás hojas.

Probar $k=1,2,\ldots$ hasta que el algoritmo devuelva radio a lo sumo $1$
sí da un dominante, pero sin razón constante. En la estrella con $h\ge2$
hojas, empezando en una hoja, mientras quede una hoja sin elegir está a
distancia $2$ y se elige antes que el centro. El radio baja a $1$ solo con
$k=h$, así que se obtiene un dominante de $h$ vértices cuando $\gamma(G)=1$.

## 4. Verificación numérica

El cuaderno [ejercicio-04.ipynb](ejercicio-04.ipynb) verifica en los
1100 grafos simples etiquetados de hasta cinco vértices que la
cobertura por vecindades conserva el costo, que el goloso cumple la
cota armónica y que el radio óptimo cruza el umbral 1 exactamente
cuando $k\ge\gamma(G)$. También reproduce el ejemplo de la estrella.
Ejecuta sus celdas con Python 3 y `matplotlib` para obtener la figura.

![Figura 1. Vecindades cerradas y radios en una estrella](ejercicio-04.png)

*Figura 1. Cada fila de la tabla indica los vértices dominados por una
elección. Elegir el centro de la estrella cubre todo el universo y da
radio 1. Elegir una hoja da radio 2 y deja las otras hojas sin dominar.*

## 5. Conclusiones

La reducción a set cover conserva la cantidad de vértices elegidos
como costo y transfiere la razón $H_n$. Para set cover general, el goloso
está a un término de orden menor de lo mejor posible (capítulo 21, §11).
La reducción a k-center
representa la factibilidad mediante el umbral de radio 1 con $k$
fijo. El factor 2 permite cruzar ese umbral aun cuando el óptimo
sea 1.
