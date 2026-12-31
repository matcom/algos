# Solución Ejercicio 6

## Inciso A

d*(u, v) es el costo del camino más corto entre u y v, utilizando las distancias originales d.

Demostremos las propiedades de una métrica:

1. No negatividad: como todas las distancias originales son no negativas, el costo de cualquier camino también es no negativo, por lo tanto:

d*(u, v) >= 0.

2. Identidad: el camino de una ciudad hacia sí misma tiene costo cero: d*(u, v) = 0

si las distancias originales entre ciudades distintas son estrictamente positivas, entonces d*(u, v) > 0 para u != v.

3. Simetría: como las distancias originales son simétricas, cualquier camnino de u a v puede recorrerse en sentido contrario con el mismo costo => d*(u, v) = d*(v, u)

4. DEsigualdad triangular:

Consideremos tres ciudades u, v, w. Podemos construir un camino de u a w recorriendo primero el camino más corto de u a v y después el camino más corto de v a w. Como d*(u, w) es el costro del camino más corto entre ambas ciudades:

d*(u, w) <= d*(u, v) + d*(v, w)

por tanto d* cumple las propiedades de una métrica

## Inciso B

El teorema 5 del capítulo 22 establece que Christofides garantiza una aproximación de razón 3/2 cuando las distancias son métricas. El error del compañero consiste en aplicar esa garantía sobre d* y asumir que también se cumple al medir el recorrido resultante con d

En realidad , Christofies garantiza: w_d*(C) <= 3/2 * (OPT_d*)

Pero tenemos que medir el recorrido utilizando las distancias originales d.

Sabemos que: d*(u, v) <= d*(u, v)

por lo tanto => una arista directa puede costar mucho más que el camino más corto que la conecta, no podemos conlcuir que w_d(C) <= 3/2 * (OPT_d)

Un contraejemplo sería:
-----------------------

Consideremos cuatro ciudades A, B, C, D con las siguientes distancias:

| d | A | B | C | D |
|---|---|---|---|---|
| A | 0 | 3 | 5 | 5 |
| B | 3 | 0 | 19 | 10 |
| C | 5 | 19 | 0 | 38 |
| D | 5 | 10 | 38 | 0 |

Calculando los caminos más cortos obtenemos la siguiente matriz de distancia d*

| d* | A | B | C | D |
|---|---|---|---|---|
| A | 0 | 3 | 5 | 5 |
| B | 3 | 0 | 8 | 8 |
| C | 5 | 8 | 0 | 10 |
| D | 5 | 8 | 10 | 0 |

por ejemplo d*(B, C) = d(B, A) + d(A, C) = 3 + 5 = 8

y d*(C, D) = d(C, A) + d(A, D) = 5 + 5 = 10

ahora ejecutamos Christofides sobre d*

- Árbol generador mínimo: 

elegimos el siguiente => T = {AB, AC, AD} y su costo es w(T) = 3 + 5 + 5 = 13

es un árbol generador mínimo.

- Emparejamiento perfecto mínimo:
Los 4 vértices tienen grado impar en el árbol: I {A, B, C, D}

podemos elegir el emparejaiento: M = {AB, CD}, su costo es: w(M) = d*(A, B) + d*(C, D) = 3 + 10 = 13

es un emparejamiento perfecto mínimo, de hecho los otros dos emparejamientos también tienen costo 13, por lo que existe un empate

- Circuito euleriano

en el multigrafo T + M , podemos elegir el siguiente circuito euleriano: 

A -> B -> A -> C -> D -> A, utiliza todas las aristas exactamente una vez

- Aplicamos atajos: eliminando las ciudades repetidas obtenemos: A -> B -> C -> D -> A

ahora medimos este recorrido con las distancias originales d:

w_d(C) = d(A, B) + d(B, C) + d(C, D) + d(D, A) = 3 + 19 + 38 + 5 = 65

por otro lado, el recorrido óptimo con las distancias originales es: A -> C -> B -> D -> A

su costo es de: OPT_d = 5 + 19 + 10 + 5 = 39

COmprobando los otros recorridos posibles, este es efectivamente el óptimo, por lo tnaod:

w_d(C) / OPT_d = 65/39 = 1.667 y como 5/3 > 3/2, queda demostrado que la propuesta no garantiza una aproximación de razón 3/2 para el TSP con distancias originales.

El algoritmo puede producir un recorrido cuyo costo supera 3/2 del óptimo.

## Inciso C

Ahora: ya no exigimos visitar cada ciudad exactamente una vez, permitimos pasar varias veces por una ciudad y buscamos el paseo cerrado más barato que visite todas.

Sea (OPT_d)^paseo  el costo del paseo cerrado óptimo que visita todas las ciudades utilizando las distancias originales d.

Primero obtenemos lo siguiente: OPT_d* <= (OPT_d)^paseo

cualquier paseo cerrado que visista todas las ciudades puede transformarse en un recorrido que visita cada ciudad una sola vez, aplicando atajos. Como d* es métrica, esos atajos no aumentan el costo medido con d*. Por lo tanto el óptimo del TSP métrico no puede ser mayor que el costo del paseo original. Ahora ejecutemos Christofide sobre d*, por el teorema 5 del cap. 22: 

w_d*(C) <= 3/2*OPT_d*

Pero queremos construir un paseo utilizando las distancias originales d. Para ello sustituimos cada arista u -> v del recorrido de Christofides por un camino más corto entre u y v, calculado con las distancias originales

El costo de ese camino es exactamente: d*(u, v), por lo tanto el paseo resultante puede repetir ciudades, pero su costo total utilizando d es: w_d(P) = w_d*(C), juntando las desigualdades:

w_d(P) = w_d*(C) <= 3/2 * OPT_d* <= 3/2 * (OPT_d)^paseo

por lo tanto: w_d(P) <= 3/2 * (OPT_d)^paseo

La propuesta sí garantiza una aproximación de razón 3/2 para el problema que permite repetir ciudades.

En el capítulo 22 §4, los atajos permiten convertir un paseo que repite ciudades en un recorrido sin repeticiones. La desigualdad triangular garantiza que esos atajos no aumentan el costo cuando las distancias son métricas.

aquí ocurre algo complementario: 
1. En el TSP métrico, podemos eliminar visitas repetidas mediante atajos sin aumentar el costo.

2. En el TSP con distancias arbitrarias, no podemos garantizar que una arista directa sea más barata que el camino que sustituye.

3. En cambio, si permitimos repetir ciudades, podemos expandir cada arista de d* en su camino más corto original, conservando exactamente su costo.

Así la diferencia fundamental es que eliminar ciudades repetidas mediante atajos puede aumentar el costo con d, mientras que expandir las aristas de d* produce un paseo válido cuyo costo se conserva