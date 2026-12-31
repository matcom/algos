# Ejercicio 5. Qué hipótesis refutaría cada resultado

> **[demostración]** (capítulos 16, 20, 21, 22 y 23) Para cada uno de los
> resultados hipotéticos siguientes, di si refutaría P ≠ NP, la ETH, la
> SETH, o ninguna de las tres, y demuéstralo citando la cadena de teoremas
> que usas.
> (a) Vertex cover en $O(1{,}1^k(n+m))$.
> (b) Conjunto independiente en $O(2^{\sqrt N})$ en grafos de $N$ vértices.
> (c) 3-SAT en $O(1{,}3^n)$.
> (d) Para todo $k$, $k$-SAT en $O(1{,}99^n)$.
> (e) Un FPTAS para el makespan con $m$ parte de la entrada.
> (f) Una $1{,}9$-aproximación polinomial para k-center métrico.
> (g) Un algoritmo polinomial para suma de subconjuntos cuando $T\le n^5$.
> (h) Una aproximación polinomial de razón $n$ para el TSP con distancias
> arbitrarias.
> (i) Una $1{,}5$-aproximación polinomial para vertex cover.
> (j) Una $1{,}4$-aproximación polinomial para vertex cover.

## Resumen

| Apartado | Refutación directa | Hipótesis refutadas por la cadena completa |
|---|---|---|
| (a) Vertex cover en $O(1{,}1^k(n+m))$ | Ninguna | Ninguna |
| (b) Independiente en $O(2^{\sqrt N})$ | ETH | ETH y SETH |
| (c) 3-SAT en $O(1{,}3^n)$ | Ninguna | Ninguna |
| (d) $k$-SAT en $O(1{,}99^n)$ para todo $k$ | SETH | SETH |
| (e) FPTAS para makespan | P ≠ NP | P ≠ NP, ETH y SETH |
| (f) Razón $1{,}9$ para k-center | P ≠ NP | P ≠ NP, ETH y SETH |
| (g) Suma de subconjuntos con $T\le n^5$ | Ninguna | Ninguna |
| (h) Razón $n$ para TSP general | P ≠ NP | P ≠ NP, ETH y SETH |
| (i) Razón $1{,}5$ para vertex cover | Ninguna | Ninguna |
| (j) Razón $1{,}4$ para vertex cover | P ≠ NP | P ≠ NP, ETH y SETH |

«Ninguna» indica que el resultado no contradice las cotas demostradas
o citadas en los capítulos 16 y 20 a 23. Las clasificaciones son
implicaciones sobre los algoritmos hipotéticos del enunciado. El epílogo
describe dos manuscritos de 2026, todavía por confirmar, que afectan a
esta tabla: uno sobre la ETH (§1) y otro sobre vertex cover (§4, apartado i).

[Capítulo 16. P, NP y reducciones](../../../Lectures/2026/16-p-np/notas.md) ·
[Capítulo 20. Algoritmos exactos, ETH y SETH](../../../Lectures/2026/20-exactos/notas.md) ·
[Capítulo 21. Aproximación](../../../Lectures/2026/21-aproximacion/notas.md) ·
[Capítulo 22. TSP](../../../Lectures/2026/22-tsp-lp/notas.md) ·
[Capítulo 23. Esquemas](../../../Lectures/2026/23-esquemas/notas.md) ·
[Capítulo 24. Epílogo](../../../Lectures/2026/24-epilogo/notas.md)

## 1. La relación entre las tres hipótesis

En el capítulo 20, §12, $s_k$ es el ínfimo de los exponentes $\delta$ para
los que $k$-SAT se puede resolver en tiempo $O(2^{\delta n})$, con $n$
variables. La ETH afirma $s_3>0$ y la SETH afirma $\lim_{k\to\infty}s_k=1$.
La cadena es

$$\mathrm{SETH}\Longrightarrow\mathrm{ETH}\Longrightarrow P\ne NP.$$

Para la primera implicación, supón $s_3=0$. Fijados $k$ y $\eta>0$,
el lema de esparcimiento del capítulo 20, §12, con parámetro $\eta/4$,
da a lo sumo $2^{\eta n/4}$ fórmulas con $O(n)$ cláusulas cada una.
Partir las cláusulas largas como en el capítulo 17, §10 produce
fórmulas de ancho a lo sumo 3 con como máximo $cn$ variables, donde $c$
depende de $k$ y $\eta$. Como $s_3=0$, para cada fórmula se puede usar
un tiempo $O(2^{(\eta/(4c))cn})$. Al multiplicar por el número de
fórmulas y absorber los factores polinomiales, queda $O(2^{\eta n})$.
Esto vale para todo $\eta>0$, de modo que $s_k=0$ para todo $k$ fijo,
lo cual refuta la SETH. Para la segunda implicación, si $P=NP$, 3-SAT
se resuelve en tiempo polinomial. Con ancho fijo hay solo un número
polinomial de cláusulas distintas en $n$, así que se obtiene $s_3=0$.

Estas implicaciones no dependen de que las hipótesis sean ciertas. El
manuscrito "The Exponential Time Hypothesis is False" (capítulo 20, §12,
y epílogo, §4), del 25 de octubre de 2026, afirma un algoritmo en
$2^{o(n)}$ para $k$-SAT con cada $k$ fijo. Si es correcto, la ETH y la
SETH son falsas, y los tiempos de (c) y (d) se alcanzan. El de (b) no se
deduce de él, porque la reducción va de 3-SAT a conjunto independiente.

[Capítulo 17, §10. Paso a 3-SAT](../../../Lectures/2026/17-cook-levin/notas.md)

## 2. Tiempos de ejecución (a–d)

**(a) Vertex cover con base $1{,}1$.** El capítulo 20, §8, da un
algoritmo en $O(2^k(n+m))$, y la §9 cita el de Chen, Kanj y Xia, en
$O(1{,}2738^k+kn)$. El resultado hipotético mejora otra vez la base, que
sigue siendo mayor que 1. El ejercicio 9 del mismo capítulo excluye,
bajo ETH, un tiempo $2^{o(k)}n^{O(1)}$. Aquí
$1{,}1^k=2^{(\log_2 1{,}1)k}$ tiene exponente lineal en $k$, y
$k$ puede crecer linealmente con $n$. Estas cotas no excluyen la mejora.

**(b) Conjunto independiente en $2^{\sqrt N}$.** Como
$\sqrt N/N\to0$, es un tiempo $2^{o(N)}$. El teorema 8 del capítulo 20
lo excluye bajo ETH. La cadena usa esparcimiento de 3-SAT y luego la
reducción a conjunto independiente del capítulo 18, §2: las fórmulas
esparcidas tienen $O(n)$ cláusulas y producen grafos de $O(n)$ vértices.
Probar todos los casos esparcidos con ese algoritmo fuerza $s_3=0$,
como muestra el teorema. Caen ETH y, por implicación, SETH.

[Capítulo 18, §2. De 3-SAT a conjunto independiente](../../../Lectures/2026/18-reducciones-grafos/notas.md)

**(c) 3-SAT con base $1{,}3$.** Solo da
$s_3\le\log_2(1{,}3)$, una constante positiva. Esto es compatible con
$s_3>0$. Tampoco impone una cota uniforme a los $s_k$ para anchos
arbitrarios. Partir cláusulas largas como en el capítulo 17, §10
introduce variables y el exponente del algoritmo pasa a medirse en
ese nuevo número de variables.

**(d) $k$-SAT con base uniforme $1{,}99$.** Para todo $k$ fijo se
obtendría $s_k\le\log_2(1{,}99)<1$. Por tanto, el límite es menor que
1 y cae la SETH. Las constantes del tiempo pueden depender de $k$,
pues la definición usa el exponente de cada ancho fijo. La cota
para $s_3$ sigue siendo positiva.

## 3. Makespan, k-center y suma de subconjuntos (e–g)

**(e) FPTAS para makespan.** El teorema 4 del capítulo 23, §8, reduce
3-PARTICIÓN a makespan con $m$ libre y prueba la fuerte NP-dureza.
Con tiempos enteros, $\mathrm{OPT}\le U=\sum_i t_i$. Pedir
$\varepsilon=1/(U+1)$ deja un error menor que 1, así que el valor
entero devuelto tiene que ser el óptimo. Como el FPTAS sería
polinomial en $1/\varepsilon$, esto da un algoritmo exacto
pseudopolinomial, como en el teorema 5. El teorema 3 y el corolario 6
dan $P=NP$. En particular, en las instancias de la reducción cuyos
números están acotados por un polinomio, también $U$ es polinomial.

**(f) Razón $1{,}9$ para k-center métrico.** El teorema 7 del capítulo
21, §9, reduce conjunto dominante al problema de radio. Con $k<n$,
el radio óptimo es 1 en los casos sí y 2 en los casos no. Una razón
$1{,}9$ obliga a devolver radio a lo sumo $1{,}9$ en el primer caso.
Como los radios son enteros, se devuelve a lo sumo 1. En el segundo
caso todo radio es 2. Decidir conjunto dominante en tiempo polinomial
implica $P=NP$.

**(g) Suma de subconjuntos con $T\le n^5$.** La tabla del ejercicio 10
del capítulo 16 ya usa $O(nT)$ operaciones para $T\ge1$, que en esta
restricción son $O(n^6)$, además de leer la entrada. La reducción a
suma de subconjuntos del capítulo 19, §§8–9, usa una meta decimal con
una columna por variable y por cláusula. Su valor puede ser
exponencial, y la reducción no garantiza $T\le n^5$.

[Capítulo 19, §§8–9. Suma de subconjuntos](../../../Lectures/2026/19-reducciones-numeros/notas.md)

## 4. Razones para TSP y vertex cover (h–j)

**(h) Razón $n$ para el TSP con distancias arbitrarias.** Usamos la
reducción desde ciclo hamiltoniano de los capítulos 19, §§6–7, y 22,
§2, con la extensión a razones que dependen de $n$ del capítulo 23,
§12. A partir de un grafo con $n$ vértices, damos costo 1 a las
aristas y costo $c=(n-1)n+2$ a los demás pares. Estos costos se
escriben con $O(\log n)$ bits. Si hay ciclo hamiltoniano,
$\mathrm{OPT}=n$ y el algoritmo devuelve costo a lo sumo $n^2$.
Si no hay ciclo, todo recorrido cuesta al menos
$(n-1)+c=n^2+1$. Comparar la salida con $n^2$ decide ciclo
hamiltoniano en tiempo polinomial y da $P=NP$.

**(i) Razón $1{,}5$ para vertex cover.** Mejoraría la garantía 2 del
capítulo 21, §3. La cota de dureza citada en el capítulo 23, §12,
excluye razones menores que $\sqrt2$ si $P\ne NP$. Como
$1{,}5>\sqrt2$, esa cota permite el resultado hipotético.

La respuesta cambiaría con "The Unique Games Theorem", un manuscrito del
23 de septiembre de 2026 que describe el epílogo, §8. Afirma que
aproximar vertex cover con cualquier razón fija menor que 2 es NP-duro.
Si es correcto, una razón $1{,}5$ implicaría $P=NP$ y, por la cadena de
§1, también refutaría la ETH y la SETH.

**(j) Razón $1{,}4$ para vertex cover.** Ahora $1{,}4<\sqrt2$. Se
puede tomar el $\varepsilon=\sqrt2-1{,}4>0$ en la cota de NP-dureza
para razón $\sqrt2-\varepsilon$ citada en el capítulo 23, §12.
Un algoritmo polinomial con esa garantía implica $P=NP$.

## 5. Verificación numérica

El cuaderno [ejercicio-05.ipynb](ejercicio-05.ipynb) verifica las
comparaciones de exponentes y razones, y comprueba la separación
de costos de (h) en grafos pequeños. También comprueba con
fracciones exactas que la precisión de (e) deja un error menor que
1. Ejecuta sus celdas con Python 3 y `matplotlib` para reproducir
los cálculos y la figura.

![Figura 1. Umbrales de aproximación](ejercicio-05.png)

*Figura 1. La razón $1{,}9$ de k-center y la razón $1{,}4$ de vertex
cover quedan por debajo de sus respectivos umbrales de dureza. La
razón $1{,}5$ de vertex cover queda por encima.*

## 6. Conclusiones

Las cotas de tiempo dependen de qué variable aparece en el exponente
y de si la base es uniforme en el ancho de las cláusulas. Para
trasladar una garantía de aproximación a un algoritmo de decisión
hay que conservar una separación que la garantía pueda distinguir.
