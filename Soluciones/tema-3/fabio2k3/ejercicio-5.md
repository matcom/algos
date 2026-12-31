# Solución Ejercicio 5

- ETH: afirma que 3-SAT no puede resolverse en tiempo 2^o(n)
- SETH: afirma que, ∀ 𝜖 > 0, existe algún k para el que k-SAT no puede resolverse en O(2^((1-𝜖)n))
- P != NP: se contradice si el resultado permite resovler en tiempo polinomial un problema NP-completo.

## A

Vertex cover en O(1.1^k * (n + m))

Nor efuta ninguna de las tres hipótesis.

El algoritmo es exponencial respecto al paramétro k, proque: 1.1^k = 2^(k log(1.1))

El exponente es proporcional a k, por lo que el tiempo no es 2^o(k)

La cadena de resultados del capítulo 20 establece que, bajo ETH, vertex cover no puede resovlerse en tiempo 2^o(k) * n^O(1), sin embargo O(1.1^k * (n + m)) no cumple esa condición: sigue siendo exponencial en k

Por lo tanto el resutlado es compatible con ETH y no implica un algoritmo polinomial para un problema NP-completo

## B

No refuta ninguna de las tres hiótesis

El agloritmo de fuerza bruta puede examinar todos los subconjuntos de los N vértices: 2^N

El teorema 8 del capitulo 20 establece que, si ETH se cumple, conjunto independiente no puede resolverse en tiempo 2^o(N), pero 2^N != 2^o(N)

El algoritmo propuesto tiene precisamente un tiempo exponencial de ese tipo, así que no contradice el teorema ni ninguna de las hipótesis.

## C

No refuta ninguna de las tres hiótesis

ETH establece 3-SAT no puede resolverse en tiempo subexponencial: 2^o(N), sin embargo 1.3^n = 2^(n log(1.3))

como log(1.3) > 0 el exponente sigue siendo proporcional a n, por tanto, el algoritmo continúa siendo exponenecial.

Tampoco refuta SETH: esta hipótesis se refiere a la existencia de algún k para el que no se pueda alcanzar una base exponencial inferior a 2. Un algoritmo más rápido únicamente para 3-SAT no contradice esa afirmación.

## D

REfuta SETH

La definición de SETH establece que: ∀𝜖 > 0, ∃k: k-SAT no se resuelve en O(2^(1-𝜖)n)

Ahora bien, el resultado propuesto proporciona un algoritmo para todo k con tiempo: O(1.99^n)

Elegimos 𝜖 > 0 tal que: 1.99 = 2^(1-𝜖)

Equivalente a e = 1 - log(1.99) > 0

así para ese 𝜖, el resultado proporciona un algoritmo O(2^(1-𝜖)n) para todo k, contradiciendo directamente SETH

No refuta ETH, porque 1.99^n no es subexponenecial, ni demuestra P = NP

## E

refuta las 3

La cadena de teoremas del capítulo 22 es: 

- Teorema 4: makespan con m libre es fuertemente NP-duro, mediante una reducción desde 3-PARTICIÓN

- Teorema 5: si un problema de optimización con objetivo entero tiene un FPTAS y su óptimo está acotado polinomialmente por el tamaño y los valores de la entrada, entonces tiene un algoritmo exacto pseudopolinomial.

- Coloraio 6: un problema fuertemente NP-duro con esas condiciones no puede tener un FPTAS salvo que P = NP.

En makespan se cumple: OPT <= ∑ ti <= n * Max(I)

Por tanto, un FPTAS permitiría obtener la solución exacta en tiempo pseudopolinomial. Esto contradice la dureza fuerte del problema, salvo que: P = NP. Y si P = NP, SAT tendría un algoritmo polinomial , que también sería 2^o(n) y O(2^(1-𝜖)n), por lo tanto también quedarían refutadas ETH y SETH

## F

El teorema 7 del capítulo 21, establece que, si P != NO no existe una aproximación polinomial para k-center métrico de razón 2 - 𝜖, para ningún 𝜖 > 0, como: 1.9 = 2 - 0.1 una aproximación de razón 1.9 contradice directamente el teorema

La demostración utiliza la reducción desde conjunto dominante: construye una instancia métrica cuyo óptimo es como máximo 1 si existe un conjunto dominante de tamaño k, y es 2 en caso contrario. Una aproximación con razón menor que 2 permitiría distinguir ambos casos y resolver un problema NP-completo en tiempo polinomial. Por lo tanto, el resultado implica P = NP y, en consecuencia, también refuta ETH y SETH

## G

No refuta ninguna de las 3:

el algoritmo de programación dinámica para suma de subconjuntos tiene complejidad: O(nT), si se cumple T <= n^5, entonces O(nT) = O(n^6)

Esto es polinomial pero solamente para las instancias en las que el objetivo T está acostado por n^5.

La suma de subconjuntos es un problema débilmente NP-completo y admite algoritmos pseudopolinomiales. Resolver eficientemente esta familia restringida de entradas no implica que todas las instancias puedan resolverse en tiempo polinomial.

Por lo tanto , no se deduce P = NP, ni se contradicen ETH o SETH

## H

no refuta ninguna de las 3

El teorema 1 del capítulo 23 establece que , si P != NP, no existe una aproximación polinomial de razón constatne para TSO con distancias simétricas arbitrarias, pero el resultado propuesto tiene razón: a(n) = n

Esta razón no es constante: crece con el tamaño de la entrada

La demostración del teorema 1 construye distancias suficientemente grandes para que cualquier aproximación de razón constante permita decidir CICLO-HAMILTONIANO. Sin embargo, no permite concluir que una aproximación cuya razón crece con n produzca esa misma distinción. Por lo tanto una aproximación de razón n no contradice el teorema

## I
No refuta ninguna de las tres, utilizando el umbral √(2) de dureza de aproximación recogido en el material.

La dureza establece que aproximar vertex cover con razón: √(2) - 𝜖, es NP-duro para cualquier 𝜖 > 0.

Sin embargo: 1.5 > √(2) ≈ 1.4142

Por lo tanto una aproximación de razón 1.5 no alcanza el umbral de dureza conocido en ese resultado. No se puede concluir que implique P = NP, ni que contradiga ETH o SETH

## J

Refuta las tres

utilizamos el mismo resultado de dureza: √(2) - 𝜖, como 1.4 < √(2), podemos elegir 𝜖 > 0 suficiemtemente pequeño para que: 1.4 < √(2) - 𝜖 

Una aproximación de razón 1.4 sería también una aproximación de razón √(2) - 𝜖 o mejor, contradiciendo el resultado de dureza.

Por lo tanto el resutlado implicaría: P = NO y como en los incisos (e) y (f), esto también contradice ETH y SETH