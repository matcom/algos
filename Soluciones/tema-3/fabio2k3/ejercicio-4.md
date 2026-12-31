# Solución Ejercicio 4

Sea G = (V, E) con n = |V|

un conjunto dominante D ⊆ V cumple que cada vértice pertenece a D o tiene al menos un vecino en D.

## Inciso A

Vamos a construir la instancia de Set cover, por ende definimos:

- Universo => U = V

- Para cada vértice v ∈ V contruimos un conjunto formado por él mismoy sus vecinos.

=> S_v = N[v] = {v} U N(v)

- Asignamos costo unitario a cada conjunto: c(Sv) = 1

Demostremos que conserva el costo de cada solución:
---------------------------------------------------

Sea D ⊆ V. Si D es un conjnuto dominante, entonces cada vértice pertenece a algún conjunto S_v, con v ∈ D, por lo tanto (U S_v) = V v∈D

por ende, D corresponde a una solución factible de Set Cover

REcíprocamente, si una colección de conjnutos {S_v: v ∈ D} cubre U = V entonces cada vértice pertenece a algún S_v lo que significa que pertenece a D o es vecino de algún vértice de D, por lo tanto D es dominante

Además como cada conjunto tiene costo 1 => ∑c(S_V) = |D| v∈D

por consiguiente => OPT_set cover = OPT_dominating set

la transformación conserva exactamente el costo de cada solución

Algoritmo de aproximación:
---------------------------

Aplicamos el algoritmo goloso de Set Cover:

1. Incializamos R = U, el conjnuto de elementos todavía no cubiertos
2. Seleccionamos el conjunto que minimiza: c(S_v)/|S_v ∩ R|
3. Eliminamos de R los elementos recién cubiertos.
4. Repetimos hasta cubrir todo el universo

Como todos los costosson unitarios, seleccionamos en cada paso el vértice que domina la mayor cantidad de vértices todavía no cubiertos

por el teorema 9 que vimos en el caítulo 21, el algoritmo goloso de Set Cover tiene garantía: ALG <= H_n * OPT  donde Hn = 1 + 1/2 + 1/3 + ... + 1/n , por tanto obtenemos ALG <= H_n * OPT

Como H_n <= 1 + ln(n) , la razón es O(log n).

Por ende , el problema de conjunto dominante mínimo admite una aproximación polinomial de razón H_n

## Inciso B

El compañero afirma que como k-center tiene una 2-aproximación y existe una reducción desde conjunto dominante entonces conjunto dominante también tiene una aproximación de razón constante.

El error está en asumir que la reducción conserva la razón de aproximación

En conjunto dominante mínimo, el objetivo es minimizar la cantidad de véritces seleccionados: OPT_D = min |D|,

la razón de aproximación compara: |D_alg| / OPT_D

En k-center, el objetivo es minimizar el radio máximo de atención: r(C) = max min d(p,c) p∈V c∈C

su razón de aproximación compara: r(C_alg) / OPT_KC

Por lo tanto, los dos problemas miden objetivos diferentes: cantidad de vértices frente a distancia máxima

Por ende, ¿qué hace la reducción?

=> la reducción del capítulo 21, construye una instancia de k-center a partir de un grafo G y un entero k:

- cada vértice se convierte en un punto
- si dos vértices son adyacentes, su distancia es 1
- si no son adyacentes y son distintos => su disntacia es 2
- la distancia de un punto a sí mismo es 0
- se buscan exactametne k enteros

La reducción garantiza => OPT_D <= k => OPT_KC = 1 y OPT_D > k => OPT_KC = 2

Es decir transforma la existencia de un conjunto dominante de tamaño a lo sumo k en una instancia cuyo radio óptimo es 1; de lo contrario, el radio óptimo es 2.

Entonces, ¿dónde falla el argumento?

La 2-aproximación de k.center garantiza: r(C_alg) <= 2OPT_KC

si existe un conjunto dominate de tamaño a los sumo k => r(C_alg) <= 2(1) = 2

pero si no existe el radio óptimo es 2 y también tenemos:  r(C_alg) <= 2(2) = 4

En ambos casos la garantía permite un radio de 2 o más, por lo tatno , no podemos distinguir los ods casos ni obtener una aproximación de razón constante para conjunto dominante.